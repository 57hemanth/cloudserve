# Evaluation plan

Written before the completed pipeline's first run on 2026-11-30. T-08 serves FR-08 and NFR-02.

Development: 500 labeled tickets; grouped cross-validation for classifier and policy selection. Validation: 80 tickets, final confirmation only, no tuning. Hidden: 120 tickets are not supplied; harness accepts any input path. Reference responses: 200 development examples for required/forbidden phrase diagnostics only.

Report volume, auto-response share and correctness proxy, escalation rate, substantive-reply service time, latency median/p95, per-class precision/recall/F1 and confusion matrix, expected-document hit rate, exact-span citation support, privacy detections, log reconciliation, confidence bands and gaps by channel/tier/region/fluency/length. Historical resolution time is not a first-response baseline. Real FCR, repeat contacts, satisfaction, semantic hallucination rate and longitudinal availability are explicitly unmeasured.

No hidden run is claimed. Each run has a unique ID, input hash, source/config/prompt/model hashes, timestamp and database path. `--strict` fails measured release gates; default harness completion and quality readiness are distinct. A human review CSV supports two independent reviewers of at least 50 replies; no synthetic human scores are invented.

## Completion round 2 protocol

Before the second validation confirmation, compare calibration alternatives only on development grouped folds. Retain temperature scaling based on lower development ECE; require enough development support and a Wilson interval within five points before a confidence range may auto-respond. Freeze this policy before validation. Run one further 80-ticket validation confirmation through the verified Gemini integration, label it run 2, and keep the baseline run unchanged. Do not use those validation labels to select a calibrator or threshold. Independently submitted human reviews are supplementary evidence, never fabricated by code.
