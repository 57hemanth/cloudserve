# Publication credential scan — version 1.1

The scan covered an export of every tracked and nonignored proposed source file together with the original repository's full Git history (all refs). The ignored private `.env` and local `storage/` runtime are intentionally excluded from publication. A separate exact-value check confirmed that local Gemini, operator and Grafana credentials are absent from every proposed published file.

- Findings: **0**
- Existing allowlist: one documented artificial test fixture only.
- No real credential fingerprint was allowlisted.
- Local private credentials remain outside Git and outside the source/submission archives.
