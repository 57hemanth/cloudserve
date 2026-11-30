# PRD revision log

Changes below are implementation decisions under the user-authorized capstone scope; no fictional stakeholder approval is claimed.

| ID | Requirement | Before | After | Evidence |
|---|---|---|---|---|
| CR-01 | FR-02 | Random row-level folds could share identical ticket text | Nested grouped folds by normalized text | E-08; 356/500 rows leaked under original row split |
| CR-02 | FR-03 | Resolution section could bypass the relevance threshold | Only already-eligible resolution passages are included | T-03 engineered threshold case |
| CR-03 | FR-05, FR-06 | Generation and validation were absent | Source-span replies, schema checks and blocking privacy/grounding guards | E-01, E-04; T-05, T-06 |
| CR-04 | FR-08, NFR-02 | Auto replies might be called real resolutions | Offline proxies and unmeasured live outcomes labeled separately | Evaluation Framework; T-11 |
| CR-05 | FR-07 | No persistent decision records | SQLite write before release and exact reconciliation | E-07; T-07 |

| CR-06 | FR-02, FR-04 | Confidence floor alone | Development-only statistical certification of allowed confidence ranges plus floor 0.90 | Calibration tail lacks support; alternative calibrators had higher development ECE |
| CR-07 | FR-05, FR-09, NFR-02 | Provider/monitoring and human quality workflow unverified | Real Gemini/native monitoring verified; blind review, author effort and local recording workflows implemented | User requested remaining work, native operation and Gemini; no human judgments are invented |
