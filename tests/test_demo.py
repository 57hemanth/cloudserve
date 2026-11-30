"""Public demo stays bounded and cannot access privileged operations."""
from dataclasses import replace
from types import SimpleNamespace
import pytest
from fastapi.testclient import TestClient
from src.api import create_app
from src.config import settings
from src.decision_log import DecisionStore
from src.demo import DemoBudget,DemoLimit
from src.schemas import Outcome


def demo_app(tmp_path,enabled=True,daily_limit=2):
    cfg=replace(settings,decision_db=tmp_path/'demo.db',database_url='',admin_token='private-operator-token',
                demo_enabled=enabled,demo_daily_limit=daily_limit,demo_minute_limit=6)
    calls=[]
    def process(record):
        calls.append(record)
        return Outcome(run_id='test-run',decision_id=record['ticket_id'],ticket_id=record['ticket_id'],
                       channel=record['channel'],action='escalate',reason='Test double')
    pipeline=SimpleNamespace(store=DecisionStore(cfg.decision_db),process=process)
    return create_app(cfg,pipeline),calls


def test_public_demo_is_disabled_by_default_and_normal_tickets_require_auth(tmp_path):
    app,calls=demo_app(tmp_path,enabled=False)
    with TestClient(app) as client:
        assert client.get('/demo/config').json()=={'enabled':False}
        assert client.post('/demo/tickets',json={'body':'Question'}).status_code==404
        assert client.post('/tickets',json={'body':'Question'}).status_code==401
    assert not calls


def test_enabled_demo_accepts_no_token_but_never_exposes_privileged_routes(tmp_path):
    app,calls=demo_app(tmp_path)
    with TestClient(app) as client:
        config=client.get('/demo/config').json()
        assert config=={'enabled':True,'daily_limit':2,'minute_limit':6}
        response=client.post('/demo/tickets',json={'body':'Question'})
        assert response.status_code==200 and response.json()['ticket_id'].startswith('DEMO-')
        assert len(calls)==1
        for path in ['/metrics','/reviews/runs','/author/effort']:
            assert client.get(path).status_code==401
        assert client.post('/admin/automation',json={'enabled':False}).status_code==401
        assert client.post('/tickets',json={'body':'Question'}).status_code==401


def test_demo_budget_is_shared_between_app_instances_and_input_is_bounded(tmp_path):
    app,calls=demo_app(tmp_path,daily_limit=1)
    with TestClient(app) as first:
        assert first.post('/demo/tickets',json={'body':'x'*6001}).status_code==422
        assert first.post('/demo/tickets',json={'body':'Question','ticket_id':'caller-controlled'}).status_code==422
        assert first.post('/demo/tickets',json={'body':'Question'}).status_code==200
    other,other_calls=demo_app(tmp_path,daily_limit=1)
    with TestClient(other) as second:
        response=second.post('/demo/tickets',json={'body':'Another question'})
        assert response.status_code==429 and int(response.headers['retry-after'])>0
    assert len(calls)==1 and not other_calls


def test_budget_failure_does_not_fall_through_to_provider(tmp_path):
    app,calls=demo_app(tmp_path)
    with TestClient(app) as client:
        app.state.demo_budget.reserve=lambda:(_ for _ in ()).throw(RuntimeError('Database unavailable'))
        assert client.post('/demo/tickets',json={'body':'Question'}).status_code==503
    assert not calls


def test_budget_resets_windows_without_consuming_daily_slots_on_minute_rejection(tmp_path):
    path=tmp_path/'budget.db';DecisionStore(path)
    budget=DemoBudget(path,daily_limit=2,minute_limit=1)
    budget.reserve(now=0)
    with pytest.raises(DemoLimit):budget.reserve(now=1)
    budget.reserve(now=60)
    with pytest.raises(DemoLimit):budget.reserve(now=120)
    budget.reserve(now=86400)
