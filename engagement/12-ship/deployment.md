# Packaging and deployment status

Target: Python 3.11; port 8000 throughout API, image, Compose and health checks. Local storage: SQLite and Chroma; persist /app/storage. Provider default: deterministic extractive. Dense retrieval downloads the public MiniLM ONNX model at bootstrap; lexical mode needs no model download.

Direct dependencies are pinned in requirements.txt, and transitive dependencies in requirements.lock. Pins were selected from the installed environment and resolved with uv. CI uses the same test and harness commands, plus an image build. CI execution on GitHub requires a remote repository; the workflow is provided, no remote green run is claimed.

Dockerfile uses a non-root user and an explicit copy allowlist. Compose binds to loopback and requires a token. Monitoring images are pinned examples; production image security and the target platform must be reviewed before external deployment. No cloud service has been provisioned and no public endpoint is authorized by this capstone build.

The user explicitly requested publishing the completed build to https://github.com/57hemanth/cloudserve on 2026-11-30. The remote was empty and the authenticated GitHub account is its owner. This authorizes source publication, not a public application deployment. Runtime caches, model pickles, environments and secrets remain excluded.
