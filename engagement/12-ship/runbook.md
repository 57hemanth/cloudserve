# Local operations

Serves FR-09 and NFR-01. Start from the README with Python 3.11. Bootstrap artifacts explicitly before running the service. `/health` reports policy, provider, dense retrieval and automation state; `/ready` additionally verifies audit storage. `/docs` describes the API. `/metrics` is bearer-protected when ADMIN_TOKEN is set. Start on loopback; a non-loopback client needs a token.

Provider failure: inspect configuration locally without printing key values. The fallback is escalation. Set LLM_PROVIDER=extractive for a deliberate offline run, not as a hidden provider-performance claim. Rotate keys in the provider console, replace the environment value and restart; no key is committed.

Storage failure: preserve the database and repair disk/permission errors. API 503 means no reply was released. Backup SQLite using its backup API while the service runs. Scope backup retention and encryption with the real data owner before using personal data.

Metrics contracts: any unavailable scrape → inspect service/process and keep automation off; p95 >3s for 5m → inspect provider wait and retrieval, consider handoff mode; any privacy/grounding blocks → inspect redacted decision IDs and evaluate the underlying cause; changing outcome mix → compare policy/model hashes and per-group evaluation. Proposed operator: Hemanth.

Container commands and monitoring setup are in README. Docker daemon availability is an environment prerequisite; no cloud deployment is claimed. Live provider calls require explicit configured credentials. Offline tests use transport doubles and include a real closed-port failure drill.
