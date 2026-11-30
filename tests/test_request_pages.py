"""Durable request pages cannot expose other tickets or rerun generation."""
import hashlib
from urllib.parse import urlsplit,parse_qs
from fastapi.testclient import TestClient
from test_public_intake import intake_app


def split_link(url):
    parsed=urlsplit(url)
    return parsed.path,parsed.path.rsplit('/',1)[1],parse_qs(parsed.fragment)['key'][0]


def test_request_link_survives_new_app_instance_and_reads_do_not_reprocess(tmp_path):
    app,calls=intake_app(tmp_path)
    with TestClient(app) as client:
        result=client.post('/tickets/public',json={'subject':'Login question','body':'How do I log in?'}).json()
        path,public_id,key=split_link(result['request_url'])
        shell=client.get(path)
        assert shell.status_code==200 and shell.headers['cache-control']=='no-store'
        assert shell.headers['referrer-policy']=='no-referrer'
        assert 'How do I log in?' not in shell.text
        read=client.get('/api/requests/'+public_id,headers={'X-Ticket-Key':key})
        assert read.status_code==200 and read.json()['request']['subject']=='Login question'
        assert read.json()['outcome']['decision_id']==result['decision_id']
        assert read.headers['cache-control']=='no-store' and len(calls)==1
    reopened,new_calls=intake_app(tmp_path)
    with TestClient(reopened) as client:
        for _ in range(2):assert client.get('/api/requests/'+public_id,headers={'X-Ticket-Key':key}).status_code==200
    assert not new_calls


def test_private_links_cannot_read_other_tickets_and_keys_are_hash_only(tmp_path):
    app,calls=intake_app(tmp_path)
    with TestClient(app) as client:
        first=client.post('/tickets/public',json={'body':'First request'}).json()
        second=client.post('/tickets/public',json={'body':'Second request'}).json()
        _,a,key_a=split_link(first['request_url']);_,b,key_b=split_link(second['request_url'])
        for target,key in [(a,''),(a,key_b),(b,key_a),('missing',key_a)]:
            r=client.get('/api/requests/'+target,headers={'X-Ticket-Key':key})
            assert r.status_code==404 and 'First request' not in r.text
        assert client.get('/api/requests/'+b+'?key='+key_b).status_code==404
        with app.state.pipeline.store.connect() as db:
            row=db.execute('SELECT key_hash,request_json FROM request_pages WHERE public_id=?',(a,)).fetchone()
            assert row[0]==hashlib.sha256(key_a.encode()).hexdigest()
            assert key_a not in ''.join(row)


def test_original_message_is_redacted_before_detail_page_storage(tmp_path):
    app,calls=intake_app(tmp_path)
    with TestClient(app) as client:
        result=client.post('/tickets/public',json={'subject':'Email person@example.com','body':'Contact person@example.com'}).json()
        _,public_id,key=split_link(result['request_url'])
        response=client.get('/api/requests/'+public_id,headers={'X-Ticket-Key':key})
        assert response.status_code==200 and 'person@example.com' not in response.text


def test_link_write_failure_never_returns_an_unsaved_response(tmp_path):
    app,calls=intake_app(tmp_path)
    with TestClient(app) as client:
        app.state.request_pages.publish=lambda *args:(_ for _ in ()).throw(RuntimeError('Storage unavailable'))
        r=client.post('/tickets/public',json={'body':'Question'})
        assert r.status_code==503 and 'request_url' not in r.text
    assert len(calls)==1


def test_private_portal_submission_requires_auth_and_opens_saved_page(tmp_path):
    app,calls=intake_app(tmp_path,enabled=False)
    with TestClient(app) as client:
        payload={'subject':'Private support','body':'An internal request'}
        assert client.post('/tickets/private',json=payload).status_code==401
        headers={'Authorization':'Bearer private-operator-token'}
        result=client.post('/tickets/private',json=payload,headers=headers)
        assert result.status_code==200
        _,public_id,key=split_link(result.json()['request_url'])
        assert client.get('/api/requests/'+public_id,headers={'X-Ticket-Key':key}).json()['request']['subject']=='Private support'
        legacy=client.post('/tickets',json={'ticket_id':'legacy-api','channel':'email','body':'Legacy API request'},headers=headers)
        assert legacy.status_code==200 and 'request_url' not in legacy.json()
