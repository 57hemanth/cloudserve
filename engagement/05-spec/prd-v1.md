# Product requirements

2026-11-30. Implementation baseline authorized by the user; client sign-off remains unclaimed.

## Problem and users

F-01: reduce search and rewriting effort for tier-one agents and improve specialist handoffs. Customers need fast, sourced guidance and honest uncertainty.

## Requirements

| ID | Requirement | Evidence | Pass condition |
|---|---|---|---|
| FR-01 | Normalize four channels while preserving the original input | E-02, E-07 | Every development row normalizes; malformed and empty input escalates. |
| FR-02 | Classify intent and urgency with calibrated alternatives | E-07, E-08 | Grouped cross-validation has zero shared normalized texts between train and test; confidence is bounded. |
| FR-03 | Retrieve identifiable relevant corpus passages | E-04, E-07 | Each passage resolves; no below-threshold passage is appended. |
| FR-04 | Apply deterministic data-derived routing and safe handoffs | E-01, E-03 | Same input and frozen policy gives same route; sensitive classes never auto-answer. |
| FR-05 | Generate structured evidence-grounded replies | E-04, E-05 | Every factual paragraph cites retrieved text; provider failure returns a safe handoff. |
| FR-06 | Block private data, injections and unsupported commitments | E-01, E-03 | Engineered trigger produces blocked escalation with no customer reply. |
| FR-07 | Persist every decision with reconstructable evidence | E-01, E-07 | Unique decision IDs reconcile exactly with every row processed; persistence failure prevents reply release. |
| FR-08 | Run unattended evaluation on arbitrary input paths | E-07 | One command writes outcomes, metrics, review sample, manifest and log reconciliation. |
| FR-09 | Expose API, health and monitoring with an immediate kill switch | E-01, E-07 | Kill switch stops new and in-flight releases; protected endpoints enforce configured credentials. |
| NFR-01 | Reproduce setup and test offline without credentials | E-07 | Documented installation, bootstrap and pytest work in an isolated clean directory. |
| NFR-02 | Report latency, calibration and group gaps honestly | E-05, E-08 | Metrics show denominators, per-class scores and unsupported/unmeasured claims explicitly. |

## Metrics and rollout

The Evaluation Framework specifies FCR ≥60%, escalation ≤30%, first response <5 minutes, satisfaction proxy ≥4/5, intent precision ≥85%, citation accuracy ≥95%, hallucinations ≤5%, latency p95 <3s, PII zero and group gaps <5 points. These are goals, not claims of achievement. The brief elsewhere quotes FCR 65%, reply <2 hours and CSAT 4.2; this discrepancy is retained for human resolution. No live resolution, repeat-contact or satisfaction improvement is inferred from offline reply generation.

Owner: capstone author for evaluation; Marcus (proposed) for business acceptance. Measure at final validation on 2026-11-30; online windows require a pilot. Release stops on any private-data leak, unsafe automation or log mismatch. Pilot requires human review, risk acceptance and operational ownership. Availability needs an observation window, not one batch.

## Assumptions

The supplied corpus is the only authoritative support source. A wrong-answer cost of four versus one for an unnecessary escalation is an illustrative modeling assumption; Marcus's quoted fourfold escalation cost does not establish this ratio. No money or legal terms are committed. Offline first-contact resolution is reported only as a proxy beside reference-route correctness.
