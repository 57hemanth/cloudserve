# Persistent decision records

FR-07, T-07. SQLite table `decisions` stores a primary decision_id, run_id, ticket_id, timestamp, action, blocked flag, SHA-256 input hash and redacted JSON payload. An index supports run-level reconciliation. Repeated ticket IDs are separate decisions; no ticket disappears through deduplication.

Payload includes classification, alternatives, urgency, passages and scores, routing rule/threshold/reason, draft, validation results, policy version, prompt version/hash, model version, requirement IDs, input summary and handoff. There is one terminal row per intake item covering the stage outputs. Pre-persistence processing latency is stored in the payload; returned/harness service latency includes the log write. Model/provider generation metadata stays distinct from classifier metadata.

Coverage compares exact decision IDs against independently accumulated outcomes and input row counts. SQLite write failure propagates before any reply is returned; API responds 503. No fallback response is released without durable logging. Audit text is redacted; hashes preserve identity without storing the raw input. Protect the database at rest and use backup/access/retention policies appropriate to real customer data before deployment. The local capstone does not assert legal retention requirements.
