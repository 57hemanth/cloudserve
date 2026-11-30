"""Public support intake stays bounded and cannot access privileged operations."""
from dataclasses import replace
from types import SimpleNamespace
import pytest
from fastapi.testclient import TestClient
from src.api import create_app
from src.config import settings
from src.decision_log import DecisionStore
from src.public_intake import IntakeBudget,IntakeLimit
from src.schemas import Outcome
from src.ingest import normalise


def intake_app(tmp_path,enabled=True,daily_limit=2):
    cfg=replace(settings,decision_db=tmp_path/'intake.db',database_url='',admin_token='private-operator-token',
                public_tickets_enabled=enabled,public_daily_limit=daily_limit,public_minute_limit=6)
    calls=[]
    store=DecisionStore(cfg.decision_db)
    def process(record):
        calls.append(record)
        outcome=Outcome(run_id='test-run',decision_id=record['ticket_id'],ticket_id=record['ticket_id'],
                       channel=record['channel'],action='escalate',reason='Test double')
        store.write(normalise(record),outcome,'test','test')
        return outcome
    pipeline=SimpleNamespace(store=store,process=process)
    return create_app(cfg,pipeline),calls


def test_public_intake_is_disabled_by_default_and_normal_tickets_require_auth(tmp_path):
    app,calls=intake_app(tmp_path,enabled=False)
    with TestClient(app) as client:
        assert client.get('/portal/config').json()=={'enabled':False}
        assert client.post('/tickets/public',json={'body':'Question'}).status_code==404
        assert client.post('/tickets',json={'body':'Question'}).status_code==401
    assert not calls


def test_enabled_intake_accepts_no_token_but_never_exposes_privileged_routes(tmp_path):
    app,calls=intake_app(tmp_path)
    with TestClient(app) as client:
        config=client.get('/portal/config').json()
        assert config=={'enabled':True,'daily_limit':2,'minute_limit':6}
        response=client.post('/tickets/public',json={'body':'Question'})
        assert response.status_code==200 and response.json()['ticket_id'].startswith('TICKET-')
        assert len(calls)==1
        for path in ['/metrics','/reviews/runs','/author/effort']:
            assert client.get(path).status_code==401
        assert client.post('/admin/automation',json={'enabled':False}).status_code==401
        assert client.post('/tickets',json={'body':'Question'}).status_code==401


def test_intake_budget_is_shared_between_app_instances_and_input_is_bounded(tmp_path):
    app,calls=intake_app(tmp_path,daily_limit=1)
    with TestClient(app) as first:
        assert first.post('/tickets/public',json={'body':'x'*6001}).status_code==422
        assert first.post('/tickets/public',json={'body':'Question','ticket_id':'caller-controlled'}).status_code==422
        assert first.post('/tickets/public',json={'body':'Question'}).status_code==200
    other,other_calls=intake_app(tmp_path,daily_limit=1)
    with TestClient(other) as second:
        response=second.post('/tickets/public',json={'body':'Another question'})
        assert response.status_code==429 and int(response.headers['retry-after'])>0
    assert len(calls)==1 and not other_calls


def test_budget_failure_does_not_fall_through_to_provider(tmp_path):
    app,calls=intake_app(tmp_path)
    with TestClient(app) as client:
        app.state.intake_budget.reserve=lambda:(_ for _ in ()).throw(RuntimeError('Database unavailable'))
        assert client.post('/tickets/public',json={'body':'Question'}).status_code==503
    assert not calls


def test_budget_resets_windows_without_consuming_daily_slots_on_minute_rejection(tmp_path):
    path=tmp_path/'budget.db';DecisionStore(path)
    budget=IntakeBudget(path,daily_limit=2,minute_limit=1)
    budget.reserve(now=0)
    with pytest.raises(IntakeLimit):budget.reserve(now=1)
    budget.reserve(now=60)
    with pytest.raises(IntakeLimit):budget.reserve(now=120)
    budget.reserve(now=86400)
