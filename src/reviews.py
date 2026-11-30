"""FR-05/FR-06/NFR-02: authenticated blind human review and measured agreement; no synthetic human scores."""
import hashlib
import json
import secrets
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from pydantic import BaseModel, ConfigDict, Field
from sklearn.metrics import cohen_kappa_score
from .database import connect


class Review(BaseModel):
    model_config=ConfigDict(extra='forbid',strict=True)
    decision_id: str
    supported: bool
    correct: bool
    completeness: int=Field(ge=1,le=5)
    tone: int=Field(ge=1,le=5)
    notes: str=Field(default='',max_length=3000)
    human_attestation: bool


class ReviewStore:
    def __init__(self,path: Path,database_url: str=''):
        self.path=Path(path)
        self.database_url=database_url
        if not database_url:self.path.parent.mkdir(parents=True,exist_ok=True)
        with self.connect() as db:
            db.execute('CREATE TABLE IF NOT EXISTS reviewers (reviewer_id TEXT PRIMARY KEY, token_hash TEXT UNIQUE NOT NULL, created_at TEXT NOT NULL)')
            db.execute('''CREATE TABLE IF NOT EXISTS reviews (
                decision_id TEXT NOT NULL, reviewer_id TEXT NOT NULL, created_at TEXT NOT NULL,
                supported INTEGER NOT NULL, correct INTEGER NOT NULL, completeness INTEGER NOT NULL,
                tone INTEGER NOT NULL, notes TEXT NOT NULL, human_attestation INTEGER NOT NULL,
                PRIMARY KEY (decision_id,reviewer_id),
                FOREIGN KEY (reviewer_id) REFERENCES reviewers(reviewer_id))''')

    def connect(self):
        return connect(self.path,self.database_url)

    def provision(self,reviewer_id: str,token_file: Path):
        if not reviewer_id.strip() or len(reviewer_id)>100:
            raise ValueError('A reviewer ID of 1-100 characters is required')
        if token_file.exists():raise ValueError('Token output already exists; refusing to overwrite a credential')
        token=secrets.token_urlsafe(32)
        token_file.parent.mkdir(parents=True,exist_ok=True)
        # Exclusive private file; the bearer token is never stored in the database or printed.
        with token_file.open('x') as fh:
            token_file.chmod(0o600)
            fh.write(token+'\n')
        try:
            with self.connect() as db:
                db.execute('INSERT INTO reviewers VALUES (?,?,?)',(reviewer_id,hashlib.sha256(token.encode()).hexdigest(),datetime.now(timezone.utc).isoformat()))
        except Exception:
            token_file.unlink(missing_ok=True)
            raise

    def identity(self,token: str) -> str | None:
        if not token:return None
        with self.connect() as db:
            row=db.execute('SELECT reviewer_id FROM reviewers WHERE token_hash=?',(hashlib.sha256(token.encode()).hexdigest(),)).fetchone()
        return row[0] if row else None

    def runs(self):
        with self.connect() as db:
            return [{'run_id':r[0],'answers':r[1],'created_at':r[2]} for r in db.execute(
                "SELECT run_id,count(*),max(timestamp) FROM decisions WHERE action='auto_respond' GROUP BY run_id ORDER BY max(timestamp) DESC")]

    def items(self,run_id: str,reviewer_id: str,limit: int=50):
        with self.connect() as db:
            rows=db.execute('''SELECT d.payload FROM decisions d WHERE d.run_id=? AND d.action='auto_respond'
                AND NOT EXISTS(SELECT 1 FROM reviews r WHERE r.decision_id=d.decision_id AND r.reviewer_id=?)
                ORDER BY d.timestamp,d.decision_id LIMIT ?''',(run_id,reviewer_id,min(max(limit,1),100))).fetchall()
        # Other reviewers' judgments are deliberately absent from this response.
        return [{'decision_id':x['decision_id'],'ticket_id':x['ticket_id'],'question':x['input_summary'],
                 'response':x['response'],'sources':x['sources_used']} for (payload,) in rows for x in [json.loads(payload)]]

    def submit(self,reviewer_id: str,review: Review):
        if not review.human_attestation:raise ValueError('The human reviewer must explicitly attest to personal review')
        with self.connect() as db:
            item=db.execute("SELECT payload FROM decisions WHERE decision_id=? AND action='auto_respond'",(review.decision_id,)).fetchone()
            if not item:raise ValueError('Review target is not an existing released reply')
            db.execute('INSERT INTO reviews VALUES (?,?,?,?,?,?,?,?,?)',(
                review.decision_id,reviewer_id,datetime.now(timezone.utc).isoformat(),int(review.supported),int(review.correct),
                review.completeness,review.tone,review.notes,int(review.human_attestation)))

    def summary(self,run_id: str,min_pairs: int=50):
        with self.connect() as db:
            rows=db.execute('''SELECT r.decision_id,r.reviewer_id,r.supported,r.correct,r.completeness,r.tone,r.human_attestation
                FROM reviews r JOIN decisions d USING(decision_id) WHERE d.run_id=? ORDER BY r.decision_id,r.reviewer_id''',(run_id,)).fetchall()
        grouped={}
        for row in rows:grouped.setdefault(row[0],[]).append(row[1:])
        # Pair the same two identities consistently across the run, not a mixture of unrelated reviewers.
        identities=sorted({r[1] for r in rows});candidate=[]
        for i,first in enumerate(identities):
            for second in identities[i+1:]:
                pairs=[]
                for decision,entries in grouped.items():
                    by_id={e[0]:e for e in entries}
                    if first in by_id and second in by_id:pairs.append((by_id[first],by_id[second]))
                candidate.append((len(pairs),first,second,pairs))
        selected=max(candidate,key=lambda x:(x[0],x[1],x[2])) if candidate else (0,None,None,[])
        n,a,b,pairs=selected
        supported_a=[p[0][1] for p in pairs];supported_b=[p[1][1] for p in pairs]
        agreement=sum(x==y for x,y in zip(supported_a,supported_b))/n if n else None
        variable=len(set(supported_a+supported_b))>1
        kappa=float(cohen_kappa_score(supported_a,supported_b)) if n and variable else None
        unsupported=sum(not p[0][1] or not p[1][1] for p in pairs)
        incorrect=sum(not p[0][2] or not p[1][2] for p in pairs)
        scores=[(e[3]+e[4])/2 for pair in pairs for e in pair]
        attested=all(p[0][5] and p[1][5] for p in pairs) if pairs else False
        complete=n>=min_pairs and attested
        quality=(complete and unsupported/n<=.05 and incorrect/n<=.05 and
                 sum(scores)/len(scores)>=4 and agreement>=.9)
        return {'run_id':run_id,'reviews_submitted':len(rows),'paired_responses':n,'minimum_pairs':min_pairs,
                'reviewer_ids':[a,b] if a else [],'complete':complete,'quality_passed':quality,
                'support_exact_agreement':agreement,'support_cohen_kappa':kappa,
                'kappa_note':None if variable else 'Not estimable with constant ratings; exact agreement is reported.',
                'unsupported_response_rate':unsupported/n if n else None,'incorrect_response_rate':incorrect/n if n else None,
                'rubric_score_mean':sum(scores)/len(scores) if scores else None,
                'limit':'Reviewer identities and personal-review attestations are recorded; the operator must appoint genuinely independent people. Scores are a review proxy, not live customer satisfaction.'}
