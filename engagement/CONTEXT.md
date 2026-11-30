# CloudServe capstone

Started 2026-11-30. Current stage: build. Archetype: educational client engagement. Human lead: Hemanth. Ask: “Please build the project completely.”

Problem statement: evidence-supported draft in 02-discover/problem-statement.md, based on supplied interviews and development data; no fictional client sign-off. User authorization and supplied assessment criteria are the implementation baseline.

E-06: 357/500 documentation-answerable, 311/500 eligible labels. E-07: A1–A12 define acceptance. Decisions D-01–D-04 in 06-design/architecture.md. Pipeline is a bounded workflow with optional LLM drafting and deterministic policy. Validation is reserved for final confirmation.

Open questions: production risk acceptance, human quality review, actual customer satisfaction and real-world ownership. Hemanth owns these before any external deployment. Working assumption: local simulation only. No account modifications or customer messages.

Stage log 2026-11-30: supplied interviews read, development profile measured, scope/PRD/specs/architecture/eval plan written; proceeding under user's complete implementation authorization. Skills: fde, fde-discovery, fde-prd, fde-prompt-library, fde-rag, fde-agent-build, fde-evals, fde-governance, fde-ship.

Stage log 2026-11-30 completion: local implementation and evaluation complete; 52 tests pass in both installed and fresh environments. Validation once: 80/80, 59 replies, 21 handoffs, no processing errors, exact logs. Calibration one-case band fails and independent human review is pending. Report, original-format answered workbooks, run-of-show and draft source package prepared. Native demo on 8011. Local engineering is complete; production acceptance and author video/actual hours are not claimed.

Completion round 2, 2026-11-30: user requested native operation and no Ollama models; Docker remains deferred/stopped. Version 1.1 verifies actual Gemini 3.5 Flash Lite calls and an 80/80 Gemini confirmation (validation run 2): 56 replies, 24 escalations, one grounding block, exact logs, no observed PII/hard-safety violations, p95 2.833s. Native FastAPI, Prometheus scrape and Grafana datasource/dashboard pass real checks. 67 tests pass in original and fresh dependency environments. D-05 and CR-06/CR-07 add certified automatic ranges, blind authenticated human review, real effort capture and local recording workflows. No actual human review scores, working hours or author presentation are invented. Strict all-band calibration remains unmet for the one-case unsupported band; it escalates. The local software is complete; genuine human completion and production acceptance remain human responsibilities.

Vercel branch: user explicitly authorized hosted deployment. Target Python 3.12 (Vercel-supported), Neon free plan in Singapore, authenticated FastAPI and server-side Gemini. Native SQLite remains supported. Operational release here is an authenticated capstone demonstration; earlier human/calibration production-acceptance limits remain open.

Hosted Vercel verification passed: https://cloudserve-delta.vercel.app (runtime commit 76466f3). 72 Python 3.12 tests including isolated live Postgres; 500/500 dense retrieval parity; actual hosted Gemini, authentication, durable audit, blind review access and shared kill-switch checks passed. Secrets remain server-side. Evidence: docs/vercel/verification.md.
