"""FR-09: local support API, authenticated operational controls and Prometheus endpoint."""
import secrets
import uuid
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from pathlib import Path
from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse, Response, JSONResponse
from pydantic import BaseModel, ConfigDict, Field
from prometheus_client import CONTENT_TYPE_LATEST, generate_latest
from .config import ROOT, settings
from .pipeline import Pipeline
from .privacy import redact_tree
from .schemas import Outcome
from .reviews import Review, ReviewStore
from .authoring import EffortEntry, EffortStore
from .public_intake import IntakeBudget,IntakeLimit
from .request_pages import RequestPages
import csv
import io
import sqlite3


class Switch(BaseModel):
    model_config = ConfigDict(extra='forbid')
    enabled: bool  # enabled=true means automatic replies are enabled.


class PublicTicket(BaseModel):
    model_config=ConfigDict(extra='forbid')
    channel: str=Field(default='email',max_length=30)
    subject: str=Field(default='',max_length=200)
    body: str=Field(min_length=1,max_length=6000)


class PublicOutcome(Outcome):
    request_url: str


def create_app(config=settings, pipeline=None):
    @asynccontextmanager
    async def lifespan(app):
        app.state.pipeline = pipeline if pipeline is not None else Pipeline(config)
        app.state.reviews = ReviewStore(config.decision_db,config.database_url)
        app.state.effort = EffortStore(config.decision_db,config.database_url)
        app.state.request_pages=RequestPages(config.decision_db,config.database_url)
        if config.public_tickets_enabled:
            app.state.intake_budget=IntakeBudget(config.decision_db,config.database_url,config.public_daily_limit,config.public_minute_limit)
        yield

    app = FastAPI(title='CloudServe Support', version='1.1.0', lifespan=lifespan,
                  description='Local support decision simulator. No customer messages or account actions are executed.')

    def authorize(request: Request):
        token = request.headers.get('authorization', '').removeprefix('Bearer ')
        if config.admin_token:
            if not secrets.compare_digest(token, config.admin_token):
                raise HTTPException(401, 'Valid bearer token required')
        elif request.client and request.client.host not in {'127.0.0.1','::1','testclient','localhost'}:
            raise HTTPException(403, 'Set ADMIN_TOKEN before allowing non-loopback clients')

    def reviewer(request: Request):
        token=request.headers.get('authorization','').removeprefix('Bearer ')
        identity=request.app.state.reviews.identity(token)
        if not identity:raise HTTPException(401,'Valid reviewer bearer token required')
        return identity

    @app.get('/', response_class=HTMLResponse)
    def home():
        return (ROOT/'static/index.html').read_text()

    @app.get('/portal/config')
    def portal_config(request: Request):
        if not config.public_tickets_enabled:return {'enabled':False}
        budget=request.app.state.intake_budget
        return {'enabled':True,'daily_limit':budget.daily_limit,'minute_limit':budget.minute_limit}

    @app.post('/tickets/public',response_model=PublicOutcome)
    def public_ticket(record: PublicTicket,request: Request):
        if not config.public_tickets_enabled:raise HTTPException(404,'Public ticket intake is unavailable')
        try:request.app.state.intake_budget.reserve()
        except IntakeLimit as exc:
            raise HTTPException(429,str(exc),headers={'Retry-After':str(exc.retry_after)}) from None
        except Exception:
            raise HTTPException(503,'Support intake is temporarily unavailable. Please try again later.') from None
        return save_request_page(record,request)

    @app.post('/tickets/private',response_model=PublicOutcome,dependencies=[Depends(authorize)])
    def private_ticket(record: PublicTicket,request: Request):
        return save_request_page(record,request)

    def save_request_page(record: PublicTicket,request: Request):
        received_at=datetime.now(timezone.utc).isoformat()
        payload=record.model_dump()|{'ticket_id':'TICKET-'+str(uuid.uuid4())}
        outcome=ticket(payload,request)
        try:
            request_url=request.app.state.request_pages.publish(outcome['decision_id'],payload,received_at)
        except Exception:
            raise HTTPException(503,'Your response could not be saved for access. Please try again.') from None
        return JSONResponse(outcome|{'request_url':request_url},headers={'Cache-Control':'no-store','Referrer-Policy':'no-referrer'})

    @app.get('/requests/{public_id}',response_class=HTMLResponse)
    def request_page(public_id: str):
        return HTMLResponse((ROOT/'static/request.html').read_text(),headers={
            'Cache-Control':'no-store','Referrer-Policy':'no-referrer','X-Robots-Tag':'noindex, nofollow'})

    @app.get('/api/requests/{public_id}')
    def request_data(public_id: str,request: Request):
        try:
            data=request.app.state.request_pages.read(public_id,request.headers.get('x-ticket-key',''))
        except Exception:
            raise HTTPException(503,'This request is temporarily unavailable. Please try again later.',headers={'Cache-Control':'no-store'}) from None
        if data is None:
            raise HTTPException(404,'This request is unavailable. Use the complete private link.',headers={'Cache-Control':'no-store'})
        return JSONResponse(data,headers={'Cache-Control':'no-store','Referrer-Policy':'no-referrer','X-Robots-Tag':'noindex, nofollow'})

    @app.get('/review', response_class=HTMLResponse)
    def review_page():
        return (ROOT/'static/review.html').read_text()

    @app.get('/author', response_class=HTMLResponse)
    def author_page():
        return (ROOT/'static/author.html').read_text()

    @app.get('/record', response_class=HTMLResponse)
    def record_page():
        return (ROOT/'static/record.html').read_text()

    @app.get('/author/effort', dependencies=[Depends(authorize)])
    def effort_report(request: Request):
        if not config.admin_token:raise HTTPException(403,'Configure ADMIN_TOKEN before managing author records')
        return request.app.state.effort.report()

    @app.post('/author/effort', dependencies=[Depends(authorize)], status_code=201)
    def add_effort(entry: EffortEntry, request: Request):
        if not config.admin_token:raise HTTPException(403,'Configure ADMIN_TOKEN before managing author records')
        try:identifier=request.app.state.effort.add(entry)
        except ValueError as exc:raise HTTPException(422,str(exc)) from None
        return {'entry_id':identifier,'saved':True}

    @app.get('/author/effort.csv', dependencies=[Depends(authorize)])
    def effort_csv(request: Request):
        if not config.admin_token:raise HTTPException(403,'Configure ADMIN_TOKEN before managing author records')
        report=request.app.state.effort.report();buffer=io.StringIO()
        columns=['work_date','stage','task','actual_hours','evidence','recorded_at']
        writer=csv.DictWriter(buffer,fieldnames=columns,extrasaction='ignore',lineterminator='\n')
        writer.writeheader();writer.writerows(report['entries'])
        return Response(buffer.getvalue(),media_type='text/csv',headers={'Content-Disposition':'attachment; filename="effort-log.csv"'})

    @app.get('/reviews/runs')
    def review_runs(request: Request, identity=Depends(reviewer)):
        return {'reviewer_id':identity,'runs':request.app.state.reviews.runs()}

    @app.get('/reviews/items')
    def review_items(run_id: str, request: Request, identity=Depends(reviewer)):
        return {'reviewer_id':identity,'items':request.app.state.reviews.items(run_id,identity)}

    @app.post('/reviews', status_code=201)
    def submit_review(review: Review, request: Request, identity=Depends(reviewer)):
        try:request.app.state.reviews.submit(identity,review)
        except sqlite3.IntegrityError:raise HTTPException(409,'This reviewer already submitted a judgment for this decision') from None
        except ValueError as exc:raise HTTPException(422,str(exc)) from None
        return {'saved':True,'reviewer_id':identity,'decision_id':review.decision_id}

    @app.get('/reviews/summary', dependencies=[Depends(authorize)])
    def review_summary(run_id: str, request: Request):
        # Summaries are for the operator, not reviewers, so judgments remain blind.
        if not config.admin_token:raise HTTPException(403,'Configure ADMIN_TOKEN before reading review summaries')
        return request.app.state.reviews.summary(run_id)

    @app.get('/health')
    def health(request: Request):
        p = request.app.state.pipeline
        return {'status':'ok', 'auto_respond_enabled':not config.kill_switch_active(),
                'provider':p.generator.provider, 'dense_retrieval':p.retriever.collection is not None,
                'policy_version':p.policy['version'], 'simulation': True}

    @app.get('/metrics', dependencies=[Depends(authorize)])
    def prometheus():
        return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)

    @app.get('/ready')
    def ready(request: Request):
        try:
            with request.app.state.pipeline.store.connect() as db:
                db.execute('SELECT count(*) FROM decisions').fetchone()
        except Exception:
            raise HTTPException(503, 'Audit storage unavailable') from None
        return {'ready': True, 'simulation': True}

    @app.post('/tickets', dependencies=[Depends(authorize)], response_model=Outcome)
    def ticket(record: dict, request: Request):
        # Missing/unknown fields reach ingestion as malformed tickets rather than being silently dropped.
        try:
            outcome = request.app.state.pipeline.process(record)
        except Exception:
            raise HTTPException(503, 'Decision could not be persisted; no reply was released') from None
        return redact_tree(outcome.model_dump(mode='json'), str(record.get('customer_name') or ''))

    @app.post('/admin/automation', dependencies=[Depends(authorize)])
    def automation(change: Switch, request: Request):
        if not config.admin_token:
            raise HTTPException(403, 'ADMIN_TOKEN is required for operational changes; use the local kill-switch file otherwise')
        p = request.app.state.pipeline
        with p.store.connect() as db:
            if config.database_url:
                db.execute("INSERT INTO operational_settings VALUES ('automation_enabled',?) ON CONFLICT (key) DO UPDATE SET value=excluded.value",
                           ('true' if change.enabled else 'false',))
            else:
                config.kill_switch_file.parent.mkdir(parents=True, exist_ok=True)
                if change.enabled:config.kill_switch_file.unlink(missing_ok=True)
                else:config.kill_switch_file.touch()
            db.execute('INSERT INTO control_events VALUES (?,?,?)',
                       (datetime.now(timezone.utc).isoformat(), 'enable' if change.enabled else 'disable', 'authenticated_admin'))
        return {'auto_respond_enabled':not config.kill_switch_active()}

    return app


app = create_app()

if __name__ == '__main__':
    import uvicorn
    uvicorn.run('src.api:app', host=settings.api_host, port=settings.api_port)
