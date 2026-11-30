"""Shared, atomic request budgets for the public support intake."""
import time
from .database import connect


class IntakeLimit(RuntimeError):
    def __init__(self,retry_after):
        self.retry_after=retry_after
        super().__init__('Too many requests. Please try again later.')


class IntakeBudget:
    def __init__(self,path,database_url='',daily_limit=50,minute_limit=6):
        self.path,self.database_url=path,database_url
        self.daily_limit=max(1,min(daily_limit,200))
        self.minute_limit=max(1,min(minute_limit,12))
        with connect(path,database_url) as db:
            db.execute('CREATE TABLE IF NOT EXISTS intake_budget (bucket TEXT PRIMARY KEY, requests INTEGER NOT NULL, expires_at BIGINT NOT NULL)')

    def reserve(self,now=None):
        now=int(time.time() if now is None else now)
        minute=now//60;day=now//86400
        windows=[('day:'+str(day),self.daily_limit,(day+1)*86400),
                 ('minute:'+str(minute),self.minute_limit,(minute+1)*60)]
        with connect(self.path,self.database_url) as db:
            if self.database_url:
                db.execute('SELECT pg_advisory_xact_lock(hashtext(?))',('cloudserve-intake-budget',))
            else:
                db.execute('BEGIN IMMEDIATE')
            db.execute('DELETE FROM intake_budget WHERE expires_at<=?',(now,))
            for bucket,limit,expiry in windows:
                row=db.execute('SELECT requests FROM intake_budget WHERE bucket=?',(bucket,)).fetchone()
                if row and row[0]>=limit:raise IntakeLimit(max(1,expiry-now))
            for bucket,limit,expiry in windows:
                db.execute('INSERT INTO intake_budget VALUES (?,?,?) ON CONFLICT (bucket) DO UPDATE SET requests=intake_budget.requests+1',
                           (bucket,1,expiry))
