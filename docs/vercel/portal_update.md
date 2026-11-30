# Public support portal update — 2026-11-30

Live URL: https://cloudserve-delta.vercel.app

Runtime revision: `595da8b`; deployment `dpl_ErtpC1Vq44QkNBPfUZYXLgK9ztiA` is Ready. This update removes token entry from public support requests and presents a normal support portal without demo wording or controls.

Server configuration uses `PUBLIC_TICKETS_ENABLED=true`, a shared Postgres budget of 50 requests per UTC day and six per minute, plus the existing server-side Gemini and database credentials. Requests go to `/tickets/public`; `/tickets`, metrics, administrative controls, reviewer records and effort logs retain authentication. Budget allocation is atomic across workers and fails closed if persistence is unavailable. Public intake is disabled by default outside the explicit hosted configuration.

All 78 Python 3.12 tests passed, including live isolated Postgres tests and concurrent budget enforcement. Browser checks passed against the hosted application: token-free actual Gemini response, source display, clear/reset behavior, preserved input on a synthetic 429 response and retry-countdown recovery. The 429 was induced only in the test browser; it was not a fabricated evaluation result. Additional local browser tests verified no horizontal overflow at widths 320, 375, 390, 768, 1024 and 1440, and safe text rendering of hostile HTML fixtures without script execution.

Hosted security and injection cases escalated correctly. Their exact decision IDs were read back from Postgres. Missing-token calls to privileged routes still return 401. The source/publication history scan was clean; local credentials remain outside Git, Vercel uploads and the code-only source archives.

The redesigned UI has visible form labels, keyboard focus states, a skip link, loading and error states, source excerpts, copy/reset controls, reduced-motion support and progressive disclosure of request details. No customer notification or account-modification connector has been added. Existing calibration and real-customer outcome limitations remain unchanged.
