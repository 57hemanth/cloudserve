"""NFR-01/NFR-02: actual author effort entries, with explicit attestation and no invented history."""
import sqlite3
import uuid
from datetime import date,datetime,timezone
from pathlib import Path
from typing import Literal
from pydantic import BaseModel,ConfigDict,Field
from .database import connect


class EffortEntry(BaseModel):
    model_config=ConfigDict(extra='forbid')
    work_date: date
    stage: Literal['discovery','requirements','design','build','evaluation','governance','presentation']
    task: str=Field(min_length=3,max_length=1000)
    actual_hours: float=Field(gt=0,le=24,allow_inf_nan=False)
    evidence: str=Field(default='',max_length=1000)
    actual_time_attestation: Literal[True]


class EffortStore:
    def __init__(self,path: Path,database_url: str=''):
        self.path=path
        self.database_url=database_url
        with self.connect() as db:
            db.execute('''CREATE TABLE IF NOT EXISTS effort_entries (
                entry_id TEXT PRIMARY KEY, recorded_at TEXT NOT NULL, work_date TEXT NOT NULL,
                stage TEXT NOT NULL, task TEXT NOT NULL, actual_hours REAL NOT NULL, evidence TEXT NOT NULL)''')

    def connect(self):return connect(self.path,self.database_url)

    def add(self,entry: EffortEntry):
        with self.connect() as db:
            if self.database_url:
                db.execute('SELECT pg_advisory_xact_lock(hashtext(?))',(entry.work_date.isoformat(),))
            else:
                db.execute('BEGIN IMMEDIATE')
            hours=db.execute('SELECT coalesce(sum(actual_hours),0) FROM effort_entries WHERE work_date=?',
                             (entry.work_date.isoformat(),)).fetchone()[0]
            if hours+entry.actual_hours>24:raise ValueError('Recorded actual hours for one day cannot exceed 24')
            identifier=str(uuid.uuid4())
            db.execute('INSERT INTO effort_entries VALUES (?,?,?,?,?,?,?)',(identifier,datetime.now(timezone.utc).isoformat(),
                       entry.work_date.isoformat(),entry.stage,entry.task,entry.actual_hours,entry.evidence))
        return identifier

    def report(self):
        with self.connect() as db:
            rows=db.execute('SELECT entry_id,recorded_at,work_date,stage,task,actual_hours,evidence FROM effort_entries ORDER BY work_date,recorded_at').fetchall()
        names=['entry_id','recorded_at','work_date','stage','task','actual_hours','evidence']
        entries=[dict(zip(names,r)) for r in rows]
        totals={}
        for row in entries:totals[row['stage']]=round(totals.get(row['stage'],0)+row['actual_hours'],4)
        return {'entries':entries,'hours_by_stage':totals,'total_actual_hours':round(sum(totals.values()),4),
                'limit':'These are author-attested human hours, not automatically inferred from AI execution or file timestamps.'}
