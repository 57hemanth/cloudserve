"""FR-07 / T-07: durable write before release, unique decisions and redacted audit payloads."""
import hashlib
import json
import sqlite3
from pathlib import Path
from .privacy import redact, redact_tree
from .schemas import Outcome, Ticket
from .database import connect


class DecisionStore:
    def __init__(self, path: Path, database_url: str = ''):
        self.path = Path(path)
        self.database_url = database_url
        if not database_url:
            self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.connect() as db:
            if not database_url:
                db.execute("PRAGMA journal_mode=WAL")
            db.execute("""CREATE TABLE IF NOT EXISTS decisions (
                decision_id TEXT PRIMARY KEY, run_id TEXT NOT NULL, ticket_id TEXT NOT NULL,
                timestamp TEXT NOT NULL, action TEXT NOT NULL, blocked INTEGER NOT NULL,
                input_hash TEXT NOT NULL, payload TEXT NOT NULL)""")
            db.execute("CREATE INDEX IF NOT EXISTS decisions_run ON decisions(run_id)")
            db.execute("CREATE TABLE IF NOT EXISTS control_events (timestamp TEXT, action TEXT, actor TEXT)")
            db.execute('CREATE TABLE IF NOT EXISTS operational_settings (key TEXT PRIMARY KEY, value TEXT NOT NULL)')

    def connect(self):
        return connect(self.path, self.database_url)

    def write(self, ticket: Ticket, outcome: Outcome, policy_version: str, prompt_hash: str):
        input_hash = hashlib.sha256(json.dumps(ticket.original, sort_keys=True, default=str).encode()).hexdigest()
        c, r, v = outcome.classification, outcome.route, outcome.validation
        payload = {
            **outcome.model_dump(mode="json"), "timestamp": outcome.processed_at, "stage": "final",
            "input_summary": redact(ticket.text[:1000], ticket.customer_name),
            "input_hash": input_hash, "model": {"name": c.model_name if c else "", "version": c.model_version if c else ""},
            "prediction": {"value": c.intent, "confidence": c.intent_confidence} if c else {},
            "alternatives": [x.model_dump() for x in c.intent_alternatives] if c else [],
            "sources_used": [p.model_dump() for p in outcome.retrieval.passages] if outcome.retrieval else [],
            "threshold_applied": r.threshold_applied if r else None,
            "action_taken": "block" if outcome.blocked else outcome.action,
            "guardrail_results": v.summary() if v else {},
            "prompt_version": outcome.draft.prompt_version if outcome.draft else "not_called",
            "prompt_sha256": prompt_hash, "policy_version": policy_version,
            "requirement_ids": ["FR-01", "FR-02", "FR-03", "FR-04", "FR-05", "FR-06", "FR-07"],
        }
        safe = redact_tree(payload, ticket.customer_name)
        with self.connect() as db:
            db.execute("INSERT INTO decisions VALUES (?,?,?,?,?,?,?,?)",
                       (outcome.decision_id, outcome.run_id, ticket.ticket_id, outcome.processed_at,
                        outcome.action, int(outcome.blocked), input_hash, json.dumps(safe)))

    def count(self, run_id: str) -> int:
        with self.connect() as db:
            return db.execute("SELECT count(*) FROM decisions WHERE run_id=?", (run_id,)).fetchone()[0]

    def ids(self, run_id: str) -> set[str]:
        with self.connect() as db:
            return {x[0] for x in db.execute("SELECT decision_id FROM decisions WHERE run_id=?", (run_id,))}
