"""FR-02/FR-04/FR-05/FR-06/FR-09/NFR-02: calibration certificates and independent-review boundaries."""
import json
import sqlite3
from pathlib import Path
from dataclasses import replace
import pytest
from fastapi.testclient import TestClient
from src.api import create_app
from src.calibration import certify_bands,confidence_certified
from src.config import settings,Settings
from src.decision_log import DecisionStore
from src.reviews import Review,ReviewStore
from src.route import route
from src.schemas import Classification,Retrieval,Passage
from src.ingest import normalise


def test_uncertain_band_cannot_certify_automation():
    c=certify_bands([{'band':'0.9-1.0','n':1,'stated':1.,'observed':1.,'gap':0.}])
    assert not c['automatic_ranges']
    assert c['bands'][0]['status']=='insufficient_support'


def test_certified_range_needs_statistical_and_point_support():
    c=certify_bands([{'band':'0.9-1.0','n':100,'stated':.99,'observed':1.,'gap':-.01}])
    assert confidence_certified(.95,c) and confidence_certified(1,c)
    assert not confidence_certified(.89,c)
    c=certify_bands([{'band':'0.9-1.0','n':100,'stated':.98,'observed':.7,'gap':.28}])
    assert not confidence_certified(.99,c)


def test_route_escalates_even_high_score_without_certificate():
    t=normalise({'channel':'email','body':'A routine question'})
    c=Classification(intent='routine',intent_confidence=.99,urgency='low',urgency_confidence=.9)
    r=Retrieval(passages=[Passage(chunk_id='D#r',doc_id='D',title='A',section='resolution',text='Example',score=1)])
    p={'confidence_threshold':.7,'always_escalate_intents':[],'calibration_certificate':{'automatic_ranges':[]}}
    assert route(t,c,r,p).rule=='uncertified_confidence'


@pytest.fixture
def review_store(tmp_path):
    store=DecisionStore(tmp_path/'decisions.db')
    reviews=ReviewStore(store.path)
    for name in ['first','second','third']:
        reviews.provision(name,tmp_path/(name+'.token'))
    with store.connect() as db:
        for i in range(50):
            payload={'decision_id':f'd-{i}','ticket_id':f't-{i}','input_summary':'Question',
                     'response':'Supported answer [D#all]','sources_used':[{'chunk_id':'D#all','text':'Supported answer'}]}
            db.execute('INSERT INTO decisions VALUES (?,?,?,?,?,?,?,?)',(f'd-{i}','frozen-run',f't-{i}',str(i).zfill(3),'auto_respond',0,'hash',json.dumps(payload)))
    return reviews


def review(i,**kw):
    return Review(**({'decision_id':f'd-{i}','supported':True,'correct':True,'completeness':5,'tone':5,
                     'human_attestation':True}|kw))


def test_tokens_are_private_and_hash_only(review_store,tmp_path):
    token=(tmp_path/'first.token').read_text().strip()
    assert review_store.identity(token)=='first'
    assert review_store.identity('incorrect') is None
    assert (tmp_path/'first.token').stat().st_mode&0o777==0o600
    with review_store.connect() as db:
        assert token not in str(db.execute('SELECT * FROM reviewers').fetchall())
    with pytest.raises(ValueError):review_store.provision('another',tmp_path/'first.token')


def test_reviews_are_blind_and_skip_only_own_judgments(review_store):
    review_store.submit('first',review(0,notes='PRIVATE REVIEWER NOTE'))
    first=review_store.items('frozen-run','first')
    second=review_store.items('frozen-run','second')
    assert len(first)==49 and len(second)==50
    assert 'PRIVATE REVIEWER NOTE' not in json.dumps(second)
    assert 'reviewer_id' not in second[0]


def test_duplicate_review_is_not_silently_overwritten(review_store):
    review_store.submit('first',review(0))
    with pytest.raises(sqlite3.IntegrityError):review_store.submit('first',review(0,supported=False))


def test_human_attestation_and_target_are_mandatory(review_store):
    with pytest.raises(ValueError):review_store.submit('first',review(0,human_attestation=False))
    with pytest.raises(ValueError):review_store.submit('first',review(0,decision_id='missing'))
    assert review_store.summary('frozen-run')['reviews_submitted']==0


def test_fifty_reviews_by_one_identity_do_not_satisfy_two_reviewers(review_store):
    for i in range(50):review_store.submit('first',review(i))
    assert not review_store.summary('frozen-run')['complete']


def test_two_consistent_reviewers_produce_measured_agreement(review_store):
    for i in range(50):
        review_store.submit('first',review(i))
        review_store.submit('second',review(i))
    s=review_store.summary('frozen-run')
    assert s['complete'] and s['quality_passed']
    assert s['paired_responses']==50 and s['rubric_score_mean']==5
    assert s['support_exact_agreement']==1 and s['support_cohen_kappa'] is None


def test_review_quality_failure_is_preserved(review_store):
    for i in range(50):
        review_store.submit('first',review(i))
        review_store.submit('second',review(i,supported=i>=5,correct=i>=5))
    s=review_store.summary('frozen-run')
    assert s['complete'] and not s['quality_passed']
    assert s['unsupported_response_rate']==.1


def test_gemini_resolution_uses_google_endpoint(monkeypatch):
    monkeypatch.setenv('GEMINI_API_KEY','test-only-placeholder')
    monkeypatch.setenv('GEMINI_MODEL','gemini-test-model')
    config=replace(settings,llm_provider='gemini',llm_base_url='')
    provider,url,key,model=config.resolve_provider()
    assert provider=='gemini' and url=='https://generativelanguage.googleapis.com/v1beta/openai'
    assert model=='gemini-test-model'


def test_review_api_identity_and_access_controls(review_store,tmp_path):
    from types import SimpleNamespace
    cfg=replace(settings,decision_db=review_store.path,admin_token='operator-test-token')
    pipeline=SimpleNamespace(store=DecisionStore(review_store.path))
    first=(tmp_path/'first.token').read_text().strip()
    second=(tmp_path/'second.token').read_text().strip()
    with TestClient(create_app(cfg,pipeline)) as client:
        assert client.get('/review').status_code==200
        assert client.get('/reviews/runs').status_code==401
        assert client.get('/reviews/runs',headers={'Authorization':'Bearer operator-test-token'}).status_code==401
        h={'Authorization':'Bearer '+first}
        assert client.get('/reviews/runs',headers=h).json()['reviewer_id']=='first'
        assert client.post('/reviews',headers=h,json=review(0).model_dump()).status_code==201
        assert client.post('/reviews',headers=h,json=review(0).model_dump()).status_code==409
        bad=review(1).model_dump()|{'reviewer_id':'second'}
        assert client.post('/reviews',headers=h,json=bad).status_code==422
        assert client.get('/reviews/summary?run_id=frozen-run',headers=h).status_code==401
        other=client.get('/reviews/items?run_id=frozen-run',headers={'Authorization':'Bearer '+second}).json()
        assert len(other['items'])==50
        assert 'supported' not in json.dumps(other)
        report=client.get('/reviews/summary?run_id=frozen-run',headers={'Authorization':'Bearer operator-test-token'})
        assert report.status_code==200 and not report.json()['complete']


def test_actual_effort_requires_attestation_and_has_a_daily_limit(tmp_path):
    from src.authoring import EffortEntry,EffortStore
    from pydantic import ValidationError
    db=DecisionStore(tmp_path/'effort.db');store=EffortStore(db.path)
    data={'work_date':'2026-01-01','stage':'build','task':'Personally reviewed implementation',
          'actual_hours':2.5,'actual_time_attestation':True}
    with pytest.raises(ValidationError):EffortEntry(**(data|{'actual_time_attestation':False}))
    with pytest.raises(ValidationError):EffortEntry(**(data|{'actual_hours':float('nan')}))
    store.add(EffortEntry(**data));store.add(EffortEntry(**(data|{'actual_hours':1.5})))
    report=store.report()
    assert report['total_actual_hours']==4 and report['hours_by_stage']['build']==4
    with pytest.raises(ValueError):store.add(EffortEntry(**(data|{'actual_hours':21})))


def test_author_routes_and_csv_use_operator_auth(review_store):
    from types import SimpleNamespace
    cfg=replace(settings,decision_db=review_store.path,admin_token='operator-test-token')
    with TestClient(create_app(cfg,SimpleNamespace(store=DecisionStore(review_store.path)))) as client:
        for path in ['/author','/record']:assert client.get(path).status_code==200
        assert client.get('/author/effort').status_code==401
        h={'Authorization':'Bearer operator-test-token'}
        payload={'work_date':'2026-01-01','stage':'presentation','task':'Recorded actual introduction',
                 'actual_hours':.5,'actual_time_attestation':True}
        assert client.post('/author/effort',headers=h,json=payload).status_code==201
        assert client.get('/author/effort',headers=h).json()['total_actual_hours']==.5
        export=client.get('/author/effort.csv',headers=h)
        assert export.status_code==200 and 'Recorded actual introduction' in export.text


def test_native_port_check_does_not_claim_an_active_listener_is_free():
    import socket
    from scripts.run_native import available
    with socket.socket() as s:
        s.bind(('127.0.0.1',0));s.listen()
        with pytest.raises(RuntimeError,match='already in use'):available(s.getsockname()[1])


def test_gemini_keys_are_redacted_and_detected_without_label():
    from src.privacy import redact,findings
    fake='AIza'+'X'*35
    assert 'google_api_key' in findings('Here is a credential '+fake)
    assert fake not in redact('Credential: '+fake)
    assert 'google_api_key' in findings(fake[:-1]+'-')


def test_frozen_source_tracks_code_but_excludes_generated_results(tmp_path,monkeypatch):
    from evaluation import harness
    monkeypatch.setattr(harness,'ROOT',tmp_path)
    source=tmp_path/'src/example.py';source.parent.mkdir();source.write_text('value = 1')
    before=harness.source_snapshot()
    result=tmp_path/'evaluation/results/run/metrics.json';result.parent.mkdir(parents=True)
    result.write_text('{"processed": 500}')
    assert harness.source_snapshot()==before
    source.write_text('value = 2')
    assert harness.source_snapshot()!=before
