"""Private, durable request links. The access key lives in the URL fragment, not server logs."""
import hashlib
import json
import secrets
import uuid
from datetime import datetime,timezone
from urllib.parse import quote
from .database import connect
from .privacy import redact_tree
from .schemas import Outcome


class RequestPages:
    def __init__(self,path,database_url=''):
        self.path,self.database_url=path,database_url
        with connect(path,database_url) as db:
            db.execute('''CREATE TABLE IF NOT EXISTS request_pages (
                public_id TEXT PRIMARY KEY, decision_id TEXT UNIQUE NOT NULL,
                key_hash TEXT NOT NULL, request_json TEXT NOT NULL,
                FOREIGN KEY(decision_id) REFERENCES decisions(decision_id))''')

    def publish(self,decision_id,record,received_at):
        public_id=str(uuid.uuid4());key=secrets.token_urlsafe(32)
        details=redact_tree({'subject':record.get('subject',''),'body':record.get('body',''),
                            'channel':record.get('channel','email'),'received_at':received_at,
                            'saved_at':datetime.now(timezone.utc).isoformat()})
        with connect(self.path,self.database_url) as db:
            db.execute('INSERT INTO request_pages VALUES (?,?,?,?)',
                       (public_id,decision_id,hashlib.sha256(key.encode()).hexdigest(),json.dumps(details)))
        return '/requests/'+public_id+'#key='+quote(key,safe='')

    def read(self,public_id,key):
        if not key or len(key)>200:return None
        with connect(self.path,self.database_url) as db:
            row=db.execute('''SELECT r.request_json,d.payload FROM request_pages r
                JOIN decisions d ON d.decision_id=r.decision_id WHERE r.public_id=? AND r.key_hash=?''',
                (public_id,hashlib.sha256(key.encode()).hexdigest())).fetchone()
        if not row:return None
        # Expose the ticket's own outcome, not extra internal audit columns or other requests.
        payload=json.loads(row[1]);fields=Outcome.model_fields
        outcome=Outcome.model_validate({k:v for k,v in payload.items() if k in fields})
        return {'request':json.loads(row[0]),'outcome':outcome.model_dump(mode='json')}
