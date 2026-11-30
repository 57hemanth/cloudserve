# Prompt register

| ID and version | Purpose | Category | Serves | Model | Inputs | Output | Tests | Weakness | Injection defense | File | Status |
|---|---|---|---|---|---|---|---|---|---|---|---|
| PR-01 v1.0 | Evidence-grounded answer | build | FR-05, FR-06 | Configured provider | Redacted ticket, retrieved passages | ReplyPayload JSON | T-05, T-06, T-10 | Exact spans limit natural phrasing; source applicability needs review | Data envelope, preflight, schema, downstream guard | prompts/build/answer.md | active |
| PR-02 v1.0 | One schema repair | build | FR-05, FR-06 | Configured provider | Original data envelope | ReplyPayload JSON | T-10 | Repair can fail and must escalate | No raw prior output promoted to system instructions | prompts/build/repair.md | active |

Version 1.0 on 2026-11-30: initial structured source-span task. Actual live-provider example runs have not been made without a configured credential; transport doubles exercise the runtime contract.

Completion round 2: PR-01/PR-02 v1.0 were exercised against real Gemini 3.5 Flash Lite on two development cases and the complete 80-ticket confirmation, with unchanged grounding guards. Evidence: docs/verification-round2/gemini_smoke_current.json and gemini-validation/. No prompt text was retuned on validation. One unsupported draft was correctly blocked in the full run.
