# Native CloudServe workspace

Run from the source directory on Python 3.11. No Docker or Ollama model is used by this launcher.

```bash
uv venv --python 3.11
uv pip sync requirements.lock
cp -n .env.example .env
.venv/bin/python -m src.bootstrap
.venv/bin/python -m scripts.run_native --port 8011 --monitoring --install-tools
```

Prometheus must be available as a native executable (`brew install prometheus` on macOS, or your OS package manager). `--install-tools` downloads the pinned official Grafana build, verifies its published SHA-256, and installs it under ignored `storage/native/tools`. Later starts do not need this flag. The launcher stops its own children on Ctrl-C. It does not stop unrelated services. All interfaces bind to loopback.

- Application: [localhost:8011](http://127.0.0.1:8011)
- Author workspace: [localhost:8011/author](http://127.0.0.1:8011/author)
- Human answer review: [frozen Gemini validation review](http://127.0.0.1:8011/review?run_id=8137d88c-e6c7-4ed1-aafa-1204520cb57a)
- Recording studio: [localhost:8011/record](http://127.0.0.1:8011/record)
- Prometheus: [localhost:9091](http://127.0.0.1:9091)
- Grafana: [localhost:3001](http://127.0.0.1:3001), username `admin`.

The launcher generates ADMIN_TOKEN and GRAFANA_PASSWORD in the ignored, mode-600 `.env` file when they are blank. Use ADMIN_TOKEN in the application operator-token fields. Use GRAFANA_PASSWORD to log into Grafana. No credential belongs in a screenshot, report, Git commit or chat message.

For Gemini, set `LLM_PROVIDER=gemini`, `GEMINI_API_KEY`, and `GEMINI_MODEL=gemini-3.5-flash-lite` in `.env`. The configured model was verified against the actual account; an older catalog-listed model rejected new users, and that failure is preserved separately. Google's [OpenAI-compatible API](https://ai.google.dev/gemini-api/docs/openai) is used by the common provider client. Current defaults retain deterministic extractive mode in the public example configuration; the user's local runtime is configured for Gemini.

Verify native services and an actual guarded request:

```bash
.venv/bin/python -m scripts.verify_native
.venv/bin/python -m scripts.verify_gemini --model gemini-3.5-flash-lite
```

## Independent human review

Two placeholder accounts have been provisioned locally, with private tokens under `storage/reviewers/reviewer-1.token` and `reviewer-2.token`. These are account slots, not claims that named people reviewed anything. Assign one token to each genuinely independent reviewer. To create named accounts instead:

```bash
.venv/bin/python -m scripts.review provision --reviewer actual-reviewer-name --token-file storage/reviewers/named-reviewer.token
```

Each reviewer opens `/review`, enters their own token, chooses the frozen Gemini validation run `8137d88c-e6c7-4ed1-aafa-1204520cb57a`, and personally evaluates at least 50 replies against the displayed sources. Scores are blind, authenticated, attested and immutable. The application never generates human judgments. Operator summary:

```bash
.venv/bin/python -m scripts.review summary \
  --run-id 8137d88c-e6c7-4ed1-aafa-1204520cb57a \
  --output docs/verification-round2/human_review_summary.json
```

The summary computes paired sample size, exact agreement, Cohen's kappa where estimable, unsupported/incorrect response rates and rubric means. Independence must be real; two tokens alone do not establish two people. With no submissions, completion remains false.

## Recording and effort

`/author` records your actual human effort with an explicit attestation and exports CSV. AI wall-clock time and file timestamps are not invented as human hours.

`/record` provides an opt-in local screen/camera/microphone recorder and the timed run-of-show. You must grant browser capture permissions, choose the screen, appear on camera and deliver the presentation yourself. Keep the studio visible in a separate window. Nothing is uploaded. The recording prefers MP4 when supported, otherwise WebM. Convert a genuine recording locally:

```bash
.venv/bin/python -m scripts.convert_recording --input recording.webm --output Capstone_Video.mp4
```

Only the conversion pipeline was tested automatically with a clearly synthetic one-second fixture. No fake author presentation was generated. Review the real video for sound, 1080p legibility, an 18-22 minute duration and at least seven demonstration minutes.

## Calibration and evaluation

The original 80-ticket validation evidence remains in `docs/results/validation`. The second, frozen Gemini confirmation is in `docs/verification-round2/gemini-validation`. It processed all 80 tickets, produced 56 replies and 24 escalations, blocked one unsupported draft, logged exactly 80 decisions and observed zero outbound privacy patterns or must-not-auto violations. Its service p95 was 2,832.542 ms.

Development-only comparison retained temperature scaling (ECE 4.25%, versus 7.22% isotonic and 18.45% sigmoid). The policy now also requires statistically supported calibration ranges. Only [0.9,1.0] has the required development support and Wilson interval; other score ranges escalate. All raw band gaps remain reported. The one-case low-confidence validation band still cannot establish calibration and the original strict condition remains unmet; this has not been hidden by retuning on validation. Production acceptance needs more independent data and human review.
