# Vercel deployment verification — 2026-11-30

Live application: https://cloudserve-delta.vercel.app

Application revision: `76466f3` on branch `vercel`. Deployment `dpl_EVU9jHsLiyaroprfBWsJs9znzAg2` reached Ready. The later evidence-only commit does not change the deployed runtime. Production branch tracking is `vercel`; Git-triggered builds are intentionally disabled, and deployment uses the explicit CLI command.

- All 72 tests passed on Python 3.12, including two real Postgres tests in unique disposable schemas. Those schemas were dropped after the tests.
- Native SQLite regression suite passed before deployment. The existing native services remain separate from the hosted deployment.
- All 500 development-ticket query rankings matched between native Chroma and the immutable dense index; maximum absolute dense-score difference was approximately 0.000001. Identical queries and intents isolate backend equivalence; this is not a new held-out quality evaluation.
- Hosted root, review, author, recording, API docs, health and readiness returned success. The actual browser rendered the hosted support desk.
- Missing-token calls to tickets, metrics, reviewer runs and author records returned 401. Authenticated metrics worked.
- An actual hosted Gemini routine request produced a guarded reply with dense/BM25 retrieval. Security and injection requests escalated; injection was blocked.
- The shared Postgres kill switch disabled automation across requests, forced a routine request to escalate, and was restored to enabled in a finally block.
- All four hosted processing decisions were read directly from Postgres by exact IDs. The released routine reply was also read back through the separate reviewer API.
- The original frozen validation run exposed 50 pending review items. No human judgments or author hours were invented.
- The publication export and actual full Git history had zero secret-scan findings. Exact-value checks also found no local provider/operator/database credentials in tracked files. Vercel uploads excluded `.env*`, local environments, storage and submission packages.

Machine-readable hosted checks: `hosted_smoke.json`. Dense equivalence: `dense_parity.json`. Earlier capstone human-review and sparse-band calibration limits still apply; this is an authenticated hosted simulator, not approval for customer automation.
