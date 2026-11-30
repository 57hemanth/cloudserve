# Focused request landing page — 2026-11-30

Live URL: https://cloudserve-delta.vercel.app. Runtime revision `abd87b1`, deployment `dpl_WCw5MsJDCdugh4c8rHuaTkv4G73n`, reached Ready.

The landing page now has a centered single-column request form. The Response/Awaiting request section and its unused inline rendering code have been removed. Responses, sources and request summaries remain on dedicated private request pages. The header and established CloudServe colors are preserved. Guidance was informed by https://www.uupm.cc/ and the local ui-ux-pro-max design-system search; the single primary task is request submission.

Forms retain visible labels, keyboard focus, privacy guidance, live character count, loading feedback, clear/reset, preserved input on failure and rate-limit recovery. Input borders contrast with white at approximately 3.31:1; placeholder text approximately 5.66:1. Inputs use 16px text to avoid mobile focus zoom. Reduced motion is respected.

All 84 Python 3.12 tests passed, including live isolated Postgres tests. A private portal endpoint preserves native authenticated form navigation while leaving the original operator `/tickets` API contract unchanged. Hosted browser checks passed for absence of the old response panel, layouts from 320 to 1440 pixels, token-free public intake, induced rate-limit recovery, clear/reset, actual submission-to-detail navigation and refresh. Synthetic rate limiting was injected only into the test browser and is not a claim about evaluation results.

The publication export and complete Git history scan reported zero credential findings. Source-only archives were refreshed without environment files, reports, workbooks or installed dependencies. Existing model policy and evaluation limitations are unchanged.
