# Clean directory rehearsal

A fresh /tmp/cloudserve-rehearsal copy excluded .venv, storage, results, .git, secrets and caches. A separate Python 3.11.14 virtual environment was created with uv and synced from the 112-package requirements.lock. No original model or vector store was copied.

Commands executed: bootstrap --no-dense with DENSE_RETRIEVAL_ENABLED=false and LLM_PROVIDER=extractive; python -m pytest; evaluation.harness on the 500 development tickets with --no-dense. All 52 tests passed. The batch produced 500 decisions, 69.0% auto share, 31.0% escalation, 82.6% retrieval hit@k and no private outbound data or must-not-auto violations. Log reconciliation passed. This lower fallback performance is reported rather than attributed to the dense production candidate.

This verifies a fresh dependency environment and source directory on the same computer. A different operating system and Docker engine have not been tested. No three-week Git history was manufactured.

A packaged-source Git clone was also verified. The first clone caught a build/ ignore rule excluding prompts/build; it was corrected to /build/. The corrected clone contained both runtime prompts, bootstrapped from development data, passed all 52 tests and completed the 500-record offline batch with exact logging. The defect and repair were local and pre-publication.
