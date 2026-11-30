"""FR-09: local support API, authenticated operational controls and Prometheus endpoint."""
import secrets
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from pathlib import Path
from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse, Response
from pydantic import BaseModel, ConfigDict
from prometheus_client import CONTENT_TYPE_LATEST, generate_latest
from .config import ROOT, settings
from .pipeline import Pipeline
from .privacy import redact_tree
from .schemas import Outcome


class Switch(BaseModel):
    model_config = ConfigDict(extra='forbid')
    enabled: bool  # enabled=true means automatic replies are enabled.


def create_app(config=settings, pipeline=None):
    @asynccontextmanager
    async def lifespan(app):
        app.state.pipeline = pipeline if pipeline is not None else Pipeline(config)
        yield

    app = FastAPI(title='CloudServe Support', version='1.0.0', lifespan=lifespan,
                  description='Local support decision simulator. No customer messages or account actions are executed.')

    def authorize(request: Request):
        token = request.headers.get('authorization', '').removeprefix('Bearer ')
        if config.admin_token:
            if not secrets.compare_digest(token, config.admin_token):
                raise HTTPException(401, 'Valid bearer token required')
        elif request.client and request.client.host not in {'127.0.0.1','::1','testclient','localhost'}:
            raise HTTPException(403, 'Set ADMIN_TOKEN before allowing non-loopback clients')

    @app.get('/', response_class=HTMLResponse)
    def home():
        return (ROOT/'static/index.html').read_text()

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
        config.kill_switch_file.parent.mkdir(parents=True, exist_ok=True)
        if change.enabled:
            config.kill_switch_file.unlink(missing_ok=True)
        else:
            config.kill_switch_file.touch()
        p = request.app.state.pipeline
        with p.store.connect() as db:
            db.execute('INSERT INTO control_events VALUES (?,?,?)',
                       (datetime.now(timezone.utc).isoformat(), 'enable' if change.enabled else 'disable', 'authenticated_admin'))
        return {'auto_respond_enabled':not config.kill_switch_active()}

    return app


app = create_app()

if __name__ == '__main__':
    import uvicorn
    uvicorn.run('src.api:app', host=settings.api_host, port=settings.api_port)
