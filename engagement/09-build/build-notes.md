# Build notes

FR-01–FR-09 and NFR-01–NFR-02. Existing ingest/classify/retrieve/contracts were retained and repaired. Added routing, exact-span extractive/provider generation, input/output guards, durable SQLite logging, LangGraph orchestration, an authenticated local FastAPI desk, evaluation, operational controls, tests, monitoring and packaging.

Each stage is code except the supervised classification prediction and optional single drafting call with one repair. There are no autonomous tools or long-term conversational memories. Provider input is redacted; sources come only from the corpus. API and harness call the identical Pipeline.process method. Branches are bounded by a graph recursion limit; external retries and waits are bounded.

Model artifacts are locally generated from development records, not checked-in opaque pickles. Loading pickle is restricted to locally built trusted files. Grouped CV fixes duplicate-text leakage; evaluation distinguishes development-fit and held-out results. Retrieval no longer adds below-threshold resolution passages. The offline generator copies complete retrieved steps rather than inventing unsupported paraphrases.
