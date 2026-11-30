# Dedicated request pages — 2026-11-30

Live application: https://cloudserve-delta.vercel.app. Runtime revision `b47c9d6`, deployment `dpl_7AnkMQATnvDwZxCE4evEs4AAPZyE`, reached Ready.

Every new public submission creates a dedicated saved request page and redirects there. The page displays the original redacted message, subject, response or handoff, sources, request summary and actual received/processed/saved timestamps. The complete private link can be copied and reopened independently. Refreshes read the stored audit outcome and do not call the model again.

Privacy: the page ID alone grants no data access. A random 256-bit access key is carried in the URL fragment, never a query parameter, and stored only as a SHA-256 digest in Postgres. The browser supplies it through X-Ticket-Key. Missing, incorrect and other-request keys produce 404; private HTML/JSON are not cached or indexed and use no-referrer. Anyone with the complete private link can view that specific request, as stated in the UI. No public request listing was added.

83 tests passed on Python 3.12, including a real Postgres persistence test in an isolated disposable schema. Automated browser checks passed locally and on the live deployment: actual Gemini submission, navigation, message/source display, clipboard link, refresh without reprocessing, reopen in a fresh context, missing/incorrect key rejection and responsive widths 320, 390, 768 and 1440. Access keys are intentionally omitted from this evidence.

The source/publication export and actual Git history had zero credential-scan findings. Existing evaluation metrics are preserved; these are feature and access-control checks, not a new validation run.
