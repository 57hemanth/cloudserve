| id | type | title | cites | status | file |
|---|---|---|---|---|---|
| E-01 | evidence | Support sponsor interview | — | verified | 02-discover/evidence.md |
| E-02 | evidence | Tier one interview | — | verified | 02-discover/evidence.md |
| E-03 | evidence | Tier two interview | — | verified | 02-discover/evidence.md |
| E-04 | evidence | Technical writer interview | — | verified | 02-discover/evidence.md |
| E-05 | evidence | Customer interview | — | verified | 02-discover/evidence.md |
| E-06 | evidence | Development data profile | — | verified | 02-discover/data-profile.json |
| E-07 | evidence | Supplied build specification | — | verified | 05-spec/prd-v1.md |
| E-08 | evidence | Duplicate text profile | — | verified | 02-discover/evidence.md |
| F-01 | finding | Knowledge delivery and context are the problem | E-01, E-02, E-03, E-04, E-06 | supported | 02-discover/problem-statement.md |
| FR-01 | requirement | Normalize four channels while preserving the original input | E-02, E-07 | must | 05-spec/prd-v1.md |
| SP-01 | specification | Normalize four channels while preserving the original input | FR-01 | implemented | 05-spec/specs.md |
| T-01 | test | Normalize four channels while preserving the original input | FR-01 | planned | ../tests/test_system.py |
| FR-02 | requirement | Classify intent and urgency with calibrated alternatives | E-07, E-08 | must | 05-spec/prd-v1.md |
| SP-02 | specification | Classify intent and urgency with calibrated alternatives | FR-02 | implemented | 05-spec/specs.md |
| T-02 | test | Classify intent and urgency with calibrated alternatives | FR-02 | planned | ../tests/test_system.py |
| FR-03 | requirement | Retrieve identifiable relevant corpus passages | E-04, E-07 | must | 05-spec/prd-v1.md |
| SP-03 | specification | Retrieve identifiable relevant corpus passages | FR-03 | implemented | 05-spec/specs.md |
| T-03 | test | Retrieve identifiable relevant corpus passages | FR-03 | planned | ../tests/test_system.py |
| FR-04 | requirement | Apply deterministic data-derived routing and safe handoffs | E-01, E-03 | must | 05-spec/prd-v1.md |
| SP-04 | specification | Apply deterministic data-derived routing and safe handoffs | FR-04 | implemented | 05-spec/specs.md |
| T-04 | test | Apply deterministic data-derived routing and safe handoffs | FR-04 | planned | ../tests/test_system.py |
| FR-05 | requirement | Generate structured evidence-grounded replies | E-04, E-05 | must | 05-spec/prd-v1.md |
| SP-05 | specification | Generate structured evidence-grounded replies | FR-05 | implemented | 05-spec/specs.md |
| T-05 | test | Generate structured evidence-grounded replies | FR-05 | planned | ../tests/test_system.py |
| FR-06 | requirement | Block private data, injections and unsupported commitments | E-01, E-03 | must | 05-spec/prd-v1.md |
| SP-06 | specification | Block private data, injections and unsupported commitments | FR-06 | implemented | 05-spec/specs.md |
| T-06 | test | Block private data, injections and unsupported commitments | FR-06 | planned | ../tests/test_system.py |
| FR-07 | requirement | Persist every decision with reconstructable evidence | E-01, E-07 | must | 05-spec/prd-v1.md |
| SP-07 | specification | Persist every decision with reconstructable evidence | FR-07 | implemented | 05-spec/specs.md |
| T-07 | test | Persist every decision with reconstructable evidence | FR-07 | planned | ../tests/test_system.py |
| FR-08 | requirement | Run unattended evaluation on arbitrary input paths | E-07 | must | 05-spec/prd-v1.md |
| SP-08 | specification | Run unattended evaluation on arbitrary input paths | FR-08 | implemented | 05-spec/specs.md |
| T-08 | test | Run unattended evaluation on arbitrary input paths | FR-08 | planned | ../tests/test_system.py |
| FR-09 | requirement | Expose API, health and monitoring with an immediate kill switch | E-01, E-07 | must | 05-spec/prd-v1.md |
| SP-09 | specification | Expose API, health and monitoring with an immediate kill switch | FR-09 | implemented | 05-spec/specs.md |
| T-09 | test | Expose API, health and monitoring with an immediate kill switch | FR-09 | planned | ../tests/test_system.py |
| NFR-01 | requirement | Reproduce setup and test offline without credentials | E-07 | must | 05-spec/prd-v1.md |
| SP-10 | specification | Reproduce setup and test offline without credentials | NFR-01 | implemented | 05-spec/specs.md |
| T-10 | test | Reproduce setup and test offline without credentials | NFR-01 | planned | ../tests/test_system.py |
| NFR-02 | requirement | Report latency, calibration and group gaps honestly | E-05, E-08 | must | 05-spec/prd-v1.md |
| SP-11 | specification | Report latency, calibration and group gaps honestly | NFR-02 | implemented | 05-spec/specs.md |
| T-11 | test | Report latency, calibration and group gaps honestly | NFR-02 | planned | ../tests/test_system.py |
| D-01 | decision | Architecture decision 1 | FR-02, FR-03, FR-06, FR-07 | implemented | 06-design/architecture.md |
| D-02 | decision | Architecture decision 2 | FR-02, FR-03, FR-06, FR-07 | implemented | 06-design/architecture.md |
| D-03 | decision | Architecture decision 3 | FR-02, FR-03, FR-06, FR-07 | implemented | 06-design/architecture.md |
| D-04 | decision | Architecture decision 4 | FR-02, FR-03, FR-06, FR-07 | implemented | 06-design/architecture.md |
| PR-01 | prompt | Structured reply v1.0 | FR-05, FR-06 | active | ../prompts/build/answer.md |
| PR-02 | prompt | Structured reply v1.0 | FR-05, FR-06 | active | ../prompts/build/repair.md |
| R-01 | risk | Governed capstone risk 1 | FR-06, FR-07 | Hemanth; mitigated locally, review pending | 11-govern/risk-register.md |
| R-02 | risk | Governed capstone risk 2 | FR-06, FR-07 | Hemanth; mitigated locally, review pending | 11-govern/risk-register.md |
| R-03 | risk | Governed capstone risk 3 | FR-06, FR-07 | Hemanth; mitigated locally, review pending | 11-govern/risk-register.md |
| R-04 | risk | Governed capstone risk 4 | FR-06, FR-07 | Hemanth; mitigated locally, review pending | 11-govern/risk-register.md |
| R-05 | risk | Governed capstone risk 5 | FR-06, FR-07 | Hemanth; mitigated locally, review pending | 11-govern/risk-register.md |
| R-06 | risk | Governed capstone risk 6 | FR-06, FR-07 | Hemanth; mitigated locally, review pending | 11-govern/risk-register.md |
| R-07 | risk | Governed capstone risk 7 | FR-06, FR-07 | Hemanth; mitigated locally, review pending | 11-govern/risk-register.md |
| R-08 | risk | Governed capstone risk 8 | FR-06, FR-07 | Hemanth; mitigated locally, review pending | 11-govern/risk-register.md |
| R-09 | risk | Governed capstone risk 9 | FR-06, FR-07 | Hemanth; mitigated locally, review pending | 11-govern/risk-register.md |
| R-10 | risk | Governed capstone risk 10 | FR-06, FR-07 | Hemanth; mitigated locally, review pending | 11-govern/risk-register.md |
| CR-01 | revision | Implementation revision 1 | FR-02, FR-03, FR-05, FR-07, FR-08 | implemented | 05-spec/revision-log.md |
| CR-02 | revision | Implementation revision 2 | FR-02, FR-03, FR-05, FR-07, FR-08 | implemented | 05-spec/revision-log.md |
| CR-03 | revision | Implementation revision 3 | FR-02, FR-03, FR-05, FR-07, FR-08 | implemented | 05-spec/revision-log.md |
| CR-04 | revision | Implementation revision 4 | FR-02, FR-03, FR-05, FR-07, FR-08 | implemented | 05-spec/revision-log.md |
| CR-05 | revision | Implementation revision 5 | FR-02, FR-03, FR-05, FR-07, FR-08 | implemented | 05-spec/revision-log.md |
| D-05 | decision | Certify automatic confidence ranges using development evidence | FR-02, FR-04, NFR-02 | implemented; strict global target still unmet | 06-design/calibration-certificate.md |
| CR-06 | revision | Add calibration certification before automatic replies | FR-02, FR-04 | implemented | 05-spec/revision-log.md |
| CR-07 | revision | Native Gemini verification and genuine human evidence workflows | FR-05, FR-09, NFR-02 | implemented; human inputs pending | 05-spec/revision-log.md |

| D-06 | Vercel runtime / Postgres persistence / immutable dense index | docs/VERCEL_RUNBOOK.md | FR-03, FR-07, FR-09 |
