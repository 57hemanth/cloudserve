# CloudServe support automation

CloudServe's support backlog is largely a knowledge-access and handoff problem. This project normalizes tickets from four channels, classifies them, retrieves maintained documentation, and either produces a cited reply or escalates with context. A typed LangGraph workflow applies deterministic routing and blocking guards. SQLite records every decision before a reply can be returned.

This is a local capstone simulator: it sends no customer messages and changes no accounts. The default generator copies resolution steps from retrieved evidence; optional provider drafting uses the same strict source-span validation.

## Native completion workspace

The current native setup uses Gemini, Prometheus and Grafana without Docker or Ollama. See [the native runbook](docs/NATIVE_RUNBOOK.md) for startup, credentials, verified results and the human completion steps. All 69 tests pass in both the existing and fresh dependency environments. Version 1.1 adds blind two-person review, a real effort log, a local presentation recorder and development-certified confidence ranges. [Completion evidence](docs/verification-round2/completion_summary.json) preserves the exact remaining limits.

## Vercel branch

[Open the hosted app](https://cloudserve-delta.vercel.app). Public ticket submissions require no token when public intake is enabled; shared limits apply, and administrative/reviewer records remain protected. This branch includes the authenticated Vercel deployment with shared Postgres and a read-only dense index. See [the Vercel runbook](docs/VERCEL_RUNBOOK.md) for deployment, access and operational limits. Native setup remains available below.

New support submissions open a dedicated request page. Save its complete private link to revisit the response and sources; refreshing does not run Gemini again.

## Quick start

Run these commands from the `cloudserve-support` directory. Use Python 3.11 and [uv](https://docs.astral.sh/uv/), or the pip alternative below.

```bash
uv venv --python 3.11
uv pip sync requirements.lock
cp -n .env.example .env
.venv/bin/python -m src.bootstrap
.venv/bin/python -m pytest
.venv/bin/python -m src.api
```

If port 8000 is occupied, use `API_PORT=8011 .venv/bin/python -m src.api` and open port 8011 instead.

Open [the support desk](http://127.0.0.1:8000), [interactive API reference](http://127.0.0.1:8000/docs), or [health status](http://127.0.0.1:8000/health).

Bootstrap trains the classifier and derives the policy using **only the 500 development tickets**. It downloads the public MiniLM ONNX embedding model once, then indexes the 29 knowledge articles into local Chroma. If embeddings are unavailable it records lexical fallback. Bootstrap is idempotent; `--rebuild` explicitly retrains and reselects the policy.

For fully offline operation after installing dependencies, use `--no-dense` at bootstrap and set `DENSE_RETRIEVAL_ENABLED=false` for API and batch runs:

```bash
.venv/bin/python -m src.bootstrap --no-dense
DENSE_RETRIEVAL_ENABLED=false .venv/bin/python -m src.api
```

Pip alternative on Python 3.11:

```bash
python3.11 -m venv .venv
.venv/bin/python -m pip install -r requirements.lock
```

Then follow the configuration, bootstrap and run steps above. Network access is needed to install dependencies; offline here means no model API or embedding download at runtime. The lock resolves the full dependency graph. Rebuild artifacts when switching platforms or changing scikit-learn versions; never load someone else's pickle.

## Unattended evaluation

The same pipeline used by the API processes any supplied JSON array, JSON object/envelope, or JSONL file. No record is silently skipped; missing or malformed input becomes an escalation. Duplicate ticket IDs remain separate decisions.

```bash
.venv/bin/python -m evaluation.harness \
  --input data/development_tickets.json \
  --output evaluation/results/development \
  --split development
```

For the final provided validation set:

```bash
.venv/bin/python -m evaluation.harness \
  --input data/validation_tickets.json \
  --output evaluation/results/validation \
  --split validation
```

For an unseen assessment file, change `--input` and use `--split hidden`. Add `--no-dense` for no embedding access. Each run creates its own UUID directory containing `outcomes.jsonl`, `metrics.json`, `metrics.md`, `manifest.json` and `human_review.csv`. The output root also contains `latest.json` and an append-only run history. Existing reports are never overwritten. Decisions persist in `storage/decisions.db` and reconcile by exact decision ID.

Exit 0 means the run completed and reconciled; it does **not** mean all quality goals passed. `--strict` exits 2 if any release gate is unmet. Independent human review is deliberately pending until real reviewers supply their judgments. A logging failure stops release and fails the run rather than returning unlogged replies.

Metrics include volumes, FCR/automation proxies, escalation, mean/median/p95 reply service time, per-class precision/recall/F1 and confusion matrix, retrieval hit rates, exact-span citation support, guardrail activations, privacy checks, calibration and segment gaps with sample sizes. Actual FCR, customer satisfaction, repeat contacts, semantic citation quality and longitudinal availability are explicitly unmeasured. Historical resolution time is not mislabeled as first-response time.

## API and controls

- `GET /`: responsive support desk.
- `GET /health`: process configuration and automation state.
- `GET /ready`: audit-store readiness.
- `GET /docs`: typed API documentation.
- `POST /tickets`: one ticket object; returns a decision, reply or handoff, sources, validation and decision ID.
- `GET /metrics`: Prometheus metrics.
- `POST /admin/automation`: `{"enabled": false}` disables automation; `true` restores the configured state. Requires `ADMIN_TOKEN`.

The server binds to loopback by default. Set `ADMIN_TOKEN` in `.env` to require `Authorization: Bearer <token>` on ticket, metrics and admin endpoints. With no token, ticket access is loopback-only and admin changes are disabled. The local desk holds the token only in page memory.

```bash
curl -s http://127.0.0.1:8000/tickets \
  -H 'Content-Type: application/json' \
  -d '{"ticket_id":"DEMO-1","channel":"email","body":"Login fails after I changed my password. How do I clear the CLI session?"}'
```

When a token is configured, add your bearer header. Never paste real credentials into tickets. To stop automatic replies immediately without restarting:

```bash
touch storage/KILL_SWITCH
```

The switch is checked at routing and again after generation before release. Remove the file to restore the configured behavior. `AUTO_RESPOND_ENABLED=false` is a persistent configuration override. A failed audit write returns HTTP 503 and releases no reply.

## Optional model provider

Keep `LLM_PROVIDER=extractive` for deterministic zero-API-cost operation. To use Gemini, set `LLM_PROVIDER=gemini`, `GEMINI_API_KEY`, and `GEMINI_MODEL=gemini-3.5-flash-lite` in your ignored `.env`. The real Gemini integration was verified on development cases and an 80-ticket unattended validation run. Other configured providers use `LLM_PROVIDER=groq` and `GROQ_API_KEY`, or `openrouter` and `OPENROUTER_API_KEY`. For another compatible service set `LLM_PROVIDER=openai_compatible`, `LLM_BASE_URL`, `LLM_MODEL` and optional `LLM_API_KEY`. Choose a model currently available in your account; the example identifiers are configuration examples, not availability guarantees.

Provider access uses `httpx`, bounded retries for 429/5xx/timeouts, a rate limiter, a circuit breaker, and SQLite caching keyed by endpoint/model/prompt/input. Ticket text is redacted before leaving the process. A malformed answer gets one schema repair; then it escalates. Provider timeout/outage defaults to escalation; `ON_PROVIDER_FAILURE=extractive` explicitly opts into source-span fallback. Outbound private data always blocks the whole reply.

The external model may select and arrange exact evidence spans, but may not introduce unsupported paraphrases. This deliberately prioritizes auditable grounding over conversational polish. No live provider credentials are included. Offline tests cover provider behavior through transport doubles and a real closed-port outage.

## Architecture and evidence

```mermaid
flowchart LR
  A[Normalize ticket] --> B[Classify intent and urgency]
  B --> C[Retrieve ranked sources]
  C --> D{Deterministic route}
  D -->|eligible| E[Draft from evidence]
  E --> F{Blocking validation}
  D -->|uncertain or sensitive| G[Contextual handoff]
  F -->|fail| G
  F -->|pass| H[Recheck kill switch]
  H --> I[Durable decision log]
  G --> I
  I --> J[Return simulated outcome]
```

`src/` contains the stage contracts and implementation. `prompts/` contains versioned provider instructions. `config/routing_policy.json` records development-derived thresholds and retrieval experiments. `engagement/` contains evidence, PRD v1/v2, specs, design decisions, prompt register, build notes, evaluation plan, governance and operating instructions. `docs/` contains the measured results and acceptance evidence. `tests/` covers the observable behaviors and induced failures.

Classification uses word/character TF-IDF logistic regression. Nested grouped cross-validation keeps identical normalized ticket text in one fold. Development-fit batch accuracy is distinct from out-of-fold accuracy. Routing never consumes gold labels, history, customer tier, region or fluency metadata. Retrieval blends dense cosine, BM25 and a development-derived intent prior; no below-threshold resolution is reinserted. The experimental cost ratio is an explicit assumption, not a stakeholder-approved financial estimate.

## Test and verification

```bash
.venv/bin/python -m pytest
.venv/bin/python -m scripts.verify_source
```

Tests need no provider key, network connection or downloaded embedding model. They cover all four channels, malformed and empty records, relevance thresholds, route boundaries/determinism, source support, privacy, instruction injection, commitments, audit-store failure, duplicate inputs, in-flight kill switch, API auth, provider retries/caching/repair/circuit breaker and arbitrary-path harness reconciliation. CI performs these checks plus an offline development batch and container build. No hidden set is used by tests or CI.

## Container and monitoring

Docker Engine must be running. Set `ADMIN_TOKEN` and `GRAFANA_PASSWORD` in `.env` before Compose use; do not commit them.

```bash
docker compose up --build api
```

The API binds to host loopback on 8000; `/app/storage` is a persistent named volume. The image uses Python 3.11 and a non-root runtime user. Its default is lexical retrieval and extractive drafting, so no provider is required. Bootstrap runs on start if artifacts are missing.

For optional monitoring, create `.monitoring-token` containing the same admin token (restrict file permissions), then:

```bash
docker compose --profile monitoring up --build
```

Prometheus is at [localhost:9090](http://127.0.0.1:9090) and Grafana at [localhost:3000](http://127.0.0.1:3000). Monitoring config, dashboard provisioning and actionable alerts are under `monitoring/`. Image definitions are supplied; consult `docs/verification.md` for what was actually run in this environment.

## Submission and limitations

The supplied pack and its original workbooks are preserved in the parent directory. The generated submission materials include completed implementation workbooks, the evidence-based report, demo/run-of-show scripts and a source archive. Human sign-off, independent response review and a video showing the author on camera cannot be fabricated; they are listed as remaining assessment actions. No cloud deployment or live customer result is claimed.

The dataset contains repeated templates and conflicting urgency/answerability labels. Grouped cross-validation and overlap disclosures reduce misleading claims but do not make this a production benchmark. Regex privacy/injection checks have limits, and exact source copying does not prove article applicability. Real rollout requires an agreed policy, reviewed knowledge, operational ownership and human acceptance.

## Attribution

AI assistance: OpenAI Codex reviewed and extended the supplied partial implementation, generated tests and supporting documents, and ran the recorded verification. Hemanth must review, understand and disclose this assistance in the assessment. Existing partial code was retained where useful; the capstone pack supplies the fictional interviews, data and acceptance criteria. Third-party packages retain their own licenses; see dependency metadata. No invented human hours, signatures, interviews, quality scores or customer outcomes are included.
