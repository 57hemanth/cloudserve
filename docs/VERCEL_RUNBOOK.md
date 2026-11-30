# Vercel deployment

This branch deploys the complete authenticated FastAPI simulator, including Gemini drafting, classification, dense/BM25 retrieval, decision logging, review, author effort and the local browser recording studio. No customer messages or account changes are performed.

Live application: [cloudserve-delta.vercel.app](https://cloudserve-delta.vercel.app). See [measured hosted checks](vercel/verification.md).

## Runtime and data

- Vercel project: `cloudserve`, team `exclusive1s-projects`; branch `vercel`.
- Vercel requires Python 3.12; `.python-version` selects it. Native Python 3.11 remains supported through `requirements.lock`.
- Neon `cloudserve-db`, free plan, Singapore. `DATABASE_URL` is a server-side Vercel secret. Durable decisions, reviewer credentials (hashes), judgments, effort and the automation switch live in Postgres.
- The 80 existing redacted Gemini validation decisions were copied with their original IDs and payloads. This is migration of measured evidence, not a new evaluation or fabricated review.
- Runtime uses a read-only MiniLM dense index bundled at build time. Its scores and passage order match native Chroma on all 500 development queries. The same BM25/prior fusion, policy and guardrails apply. Chroma remains available for native use through `requirements-native.txt` and the native lock.
- Classifier training uses only the 500 development tickets during the build. The pinned upstream embedding archive is SHA-256 checked. No classifier pickle from another platform is reused.
- Provider cache is ephemeral and disabled for the hosted runtime. Provider retry/rate/circuit state is per worker. This is an authenticated capstone deployment, not a multitenant customer service. Public support request budgets are shared through Postgres.
- Prometheus `/metrics` is authenticated and available for an external scraper. The native Prometheus/Grafana daemons are not hosted inside a Vercel Function.

## Secrets and access

`DATABASE_URL`, `ADMIN_TOKEN`, `GEMINI_API_KEY`, `LLM_PROVIDER=gemini`, `GEMINI_MODEL`, and bounded provider settings are configured server-side. The hosted ticket form uses the optional public support intake endpoint when `PUBLIC_TICKETS_ENABLED=true`, so recording does not require a token. The shared Postgres budget allows at most 50 tickets per UTC day and six per minute by default, enforced atomically across workers. `/tickets`, administrative controls, metrics, reviewer records and effort logs retain their original authentication. For private/native operation leave public intake disabled and enter the operator token. Nothing embeds that token in HTML or JavaScript. Startup refuses a Vercel deployment without Postgres or the operator token. `.env*`, local virtual environments and runtime storage are excluded from uploads and source packages.

The hosted review account slots have separate private credentials in local `storage/reviewers/vercel-reviewer-1.token` and `vercel-reviewer-2.token`. Assign these to two real independent people. Existing native reviewer credentials are separate. No real judgments or hours are invented.

## Build, deploy and rollback

From this branch, with Vercel CLI authenticated:

```bash
uv sync --locked
uv run python -m scripts.build_vercel
vercel deploy --prod --yes --scope exclusive1s-projects
```

The Vercel build runs the asset command automatically. `uv.lock` pins the runtime graph. `requirements-vercel.lock` provides a standalone equivalent for isolated checks. Git-triggered builds are disabled in `vercel.json`; deployment is explicit from the Vercel branch. GitHub Actions are unchanged.

Check `/health`, `/ready`, missing-token rejection on `/tickets` and `/metrics`, actual routine/sensitive/injection requests, shared audit IDs and reviewer visibility. Credentials stay in private local configuration. Use `vercel rollback <previous-successful-deployment-url>` to restore an earlier successful application deployment; database records remain durable and additive. The earlier authenticated-only deployment is available for rollback; leave public intake disabled to restore private ticket operation.

Remaining capstone acceptance limits are unchanged: independent human review, actual effort/video and additional sparse-band calibration evidence. Cold-start latency and external availability are separate from the earlier local evaluation measurements.

## Private request pages

New public submissions return a `request_url` and redirect to `/requests/{public_id}#key=...`. The dedicated page displays the saved response, original redacted message, sources, category, priority and recorded timestamps. Refreshing or reopening reads the stored result without another provider call. `Copy private link` copies the complete link; anyone with that link can view that request.

The random access key is stored only as a SHA-256 digest in Postgres. Its URL fragment is not sent in page requests; the browser sends the key in `X-Ticket-Key` to `/api/requests/{public_id}`. Missing, incorrect and other-ticket keys return the same 404 response. The server does not accept a query-string key. Detail HTML and JSON use no-store, no-referrer and noindex headers. No public ticket-list endpoint is provided.

A request-page write failure returns 503 instead of an unsaved response link. Existing decision audit records remain unchanged; private pages are created for new public submissions. The original operator API keeps its existing response contract.
