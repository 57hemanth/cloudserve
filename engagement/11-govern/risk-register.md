# Risk register

Scores are engineering judgments, not observed incident frequencies. Proposed owner is Hemanth for the capstone; real operational assignments remain pending. No residual risk has been accepted for production.

| ID | Risk | Likelihood 1–5 | Impact 1–5 | Score | Control and evidence | Owner | Status |
|---|---|---|---|---|---|---|---|
| R-01 | Confident incorrect or incomplete advice | 3 | 5 | 15 | FR-04, FR-06; threshold, exact-span support, contextual human handoff; T-04, T-06 | Hemanth | Mitigated locally; human review pending |
| R-02 | Private data in reply or trace | 3 | 5 | 15 | FR-06, FR-07; PII block, redacted provider inputs and audit fields; T-06, T-07 | Hemanth | Pattern coverage limited; no production approval |
| R-03 | Ticket overrides instructions | 3 | 4 | 12 | FR-06; input gate, data separation, schema and exact spans; T-06 | Hemanth | Mitigated, adversarial detection incomplete |
| R-04 | Unequal quality across groups | 3 | 4 | 12 | NFR-02; group metrics with counts/intervals; T-11 | Hemanth | Evaluate; no unsupported fairness claim |
| R-05 | Stale or inapplicable knowledge | 3 | 4 | 12 | FR-03; authoritative corpus, hash invalidation, Ines proposed for review | Hemanth | Review cycle needs real owner |
| R-06 | Provider outage or quota | 4 | 3 | 12 | FR-05; retry bound, circuit breaker, explicit escalation, offline mode; T-10 | Hemanth | Failure tests cover outage |
| R-07 | Slow responses under load | 3 | 3 | 9 | FR-09; latency histogram, bounded provider waits, synchronous worker threads; T-09 | Hemanth | Load test required; no availability SLA claimed |
| R-08 | Unexpected provider cost | 2 | 3 | 6 | NFR-01; extractive default, cache, rate limit, no paid credentials included | Hemanth | Actual external usage unmeasured |
| R-09 | Lost audit record | 2 | 5 | 10 | FR-07; durable write before release, exact ID reconciliation; T-07 | Hemanth | Storage failure returns 503 |
| R-10 | Data-template leakage inflates results | 4 | 4 | 16 | FR-02; grouped nested CV; development vs validation overlap disclosed | Hemanth | Mitigated; synthetic domain limits remain |
