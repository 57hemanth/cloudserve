"""Serverless persistence boundaries; optional live Postgres tests use a disposable isolated schema."""
import json
import os
import sqlite3
import uuid
from dataclasses import replace
from pathlib import Path
import numpy as np
import pytest
from src.config import settings
from src.decision_log import DecisionStore
from src.ingest import normalise
from src.schemas import Outcome


def test_readonly_dense_index_checks_corpus_and_orders_cosine_results(tmp_path,monkeypatch):
    from types import SimpleNamespace
    from src import readonly_dense
    chunks=[SimpleNamespace(chunk_id='a'),SimpleNamespace(chunk_id='b')]
    (tmp_path/'index.json').write_text(json.dumps({'ids':['a','b'],'corpus_hash':'expected'}))
    vectors=np.zeros((2,384),dtype=np.float32);vectors[0,0]=1;vectors[1,1]=1
    np.save(tmp_path/'vectors.npy',vectors)
    class Encoder:
        def __init__(self,path):pass
        def encode(self,texts):return vectors[[1]]
    monkeypatch.setattr(readonly_dense,'MiniLM',Encoder)
    with pytest.raises(ValueError,match='corpus'):readonly_dense.ReadOnlyCollection(tmp_path,chunks,'wrong')
    index=readonly_dense.ReadOnlyCollection(tmp_path,chunks,'expected')
    result=index.query(['query'],2)
    assert result['ids']==[['b','a']] and result['distances']==[[0.,1.]]


@pytest.fixture
def postgres_url():
    url=os.getenv('TEST_DATABASE_URL')
    if not url:pytest.skip('Set TEST_DATABASE_URL for isolated live Postgres tests')
    import psycopg
    from psycopg import sql
    from psycopg.conninfo import make_conninfo
    schema='cloudserve_test_'+uuid.uuid4().hex
    with psycopg.connect(url,autocommit=True) as db:
        db.execute(sql.SQL('CREATE SCHEMA {}').format(sql.Identifier(schema)))
    try:
        yield make_conninfo(url,options='-c search_path='+schema)
    finally:
        with psycopg.connect(url,autocommit=True) as db:
            db.execute(sql.SQL('DROP SCHEMA {} CASCADE').format(sql.Identifier(schema)))


def test_postgres_decisions_survive_connections_and_kill_switch_is_shared(postgres_url,tmp_path):
    store=DecisionStore(tmp_path/'never-created.db',postgres_url)
    record=normalise({'ticket_id':'pg-test','channel':'email','body':'Example question'})
    outcome=Outcome(decision_id='pg-decision',run_id='pg-run',ticket_id='pg-test',channel='email',
                    action='escalate',reason='Integration test',processed_at='2026-11-30T00:00:00Z')
    store.write(record,outcome,'test-policy','test-prompt')
    reopened=DecisionStore(store.path,postgres_url)
    assert reopened.ids('pg-run')=={'pg-decision'}
    cfg=replace(settings,database_url=postgres_url)
    with store.connect() as db:
        db.execute("INSERT INTO operational_settings VALUES ('automation_enabled',?)",('false',))
    assert cfg.kill_switch_active()
    with store.connect() as db:
        db.execute("UPDATE operational_settings SET value=? WHERE key='automation_enabled'",('true',))
    assert not cfg.kill_switch_active()
    assert not store.path.exists()


def test_postgres_reviews_and_effort_are_durable_and_transactional(postgres_url,tmp_path):
    from src.reviews import ReviewStore,Review
    from src.authoring import EffortStore,EffortEntry
    store=DecisionStore(tmp_path/'never-created.db',postgres_url)
    reviews=ReviewStore(store.path,postgres_url);token_file=tmp_path/'test-reviewer.token'
    reviews.provision('automated-test-only',token_file)
    assert ReviewStore(store.path,postgres_url).identity(token_file.read_text().strip())=='automated-test-only'
    payload={'decision_id':'d','ticket_id':'t','input_summary':'Test','response':'Test','sources_used':[]}
    with store.connect() as db:
        db.execute('INSERT INTO decisions VALUES (?,?,?,?,?,?,?,?)',('d','r','t','now','auto_respond',0,'hash',json.dumps(payload)))
    judgment=Review(decision_id='d',supported=True,correct=True,completeness=5,tone=5,human_attestation=True)
    reviews.submit('automated-test-only',judgment)
    with pytest.raises(sqlite3.IntegrityError):reviews.submit('automated-test-only',judgment)
    assert reviews.summary('r')['reviews_submitted']==1
    effort=EffortStore(store.path,postgres_url)
    entry=EffortEntry(work_date='2026-01-01',stage='build',task='Synthetic test in disposable schema',
                      actual_hours=20,actual_time_attestation=True)
    effort.add(entry)
    with pytest.raises(ValueError):effort.add(entry)
    assert EffortStore(store.path,postgres_url).report()['total_actual_hours']==20


def test_postgres_intake_budget_is_atomic_across_concurrent_workers(postgres_url,tmp_path):
    from concurrent.futures import ThreadPoolExecutor
    from src.public_intake import IntakeBudget,IntakeLimit
    budget=IntakeBudget(tmp_path/'never-created.db',postgres_url,daily_limit=2,minute_limit=2)
    def request(_):
        try:budget.reserve(now=1000);return True
        except IntakeLimit:return False
    with ThreadPoolExecutor(max_workers=6) as pool:
        assert sum(pool.map(request,range(10)))==2


def test_postgres_private_request_link_survives_new_connections(postgres_url,tmp_path):
    from src.request_pages import RequestPages
    from urllib.parse import urlsplit,parse_qs
    store=DecisionStore(tmp_path/'unused.db',postgres_url)
    record={'ticket_id':'request-link-test','channel':'email','body':'A test question'}
    outcome=Outcome(run_id='link-test-run',decision_id='link-test-decision',ticket_id=record['ticket_id'],
                    channel='email',action='escalate',reason='Test case',processed_at='2026-11-30T00:00:00Z')
    store.write(normalise(record),outcome,'test','test')
    pages=RequestPages(store.path,postgres_url)
    link=urlsplit(pages.publish(outcome.decision_id,record,'2026-11-30T00:00:00Z'))
    public_id=link.path.rsplit('/',1)[1];key=parse_qs(link.fragment)['key'][0]
    reopened=RequestPages(store.path,postgres_url)
    assert reopened.read(public_id,key)['outcome']['decision_id']==outcome.decision_id
    assert reopened.read(public_id,'incorrect') is None
