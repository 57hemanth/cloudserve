# Architecture

D-01, serves FR-01–FR-09: a typed LangGraph workflow runs ingest → classify → retrieve → route → generate → validate. Routing can end the graph early with a contextual handoff. A preflight injection and sensitive-topic gate runs before any provider call. Every exit passes through durable SQLite logging before an API response is returned.

D-02, serves FR-02: use word/character TF-IDF logistic regression with grouped nested cross-validation for calibration. Exact normalized duplicates stay together. No ticket ID, historical outcome, customer tier, region, fluency label or expected label is used for inference.

D-03, serves FR-03 and FR-05: compare section, fixed and whole-document chunks; hybrid dense/BM25/prior scoring is selected on development data. Only eligible passages reach generation. Offline generation quotes the retrieved resolution; provider generation is constrained to exact evidence spans with citations. This limits fluency but makes factual support mechanically checkable. Paraphrase-rich generation would need a separately validated semantic checker.

D-04, serves FR-06–FR-09: SQLite WAL, redacted audit summaries, access-controlled API, local kill-switch file, bounded provider retries/cache/circuit breaker, and a second kill-switch check immediately before reply release. Storage errors fail closed. Original inputs are kept in memory for handoff; stored customer text is redacted and hashes preserve reconciliation. No conversational memory is needed.

Alternatives rejected: free-form chat cannot prove grounding; rules alone miss phrasing variation; unbounded agent tools add account-action risk without serving the use case. Full managed services exceed the free local capstone scope.
