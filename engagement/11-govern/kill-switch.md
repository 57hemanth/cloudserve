# Kill switch

FR-09, T-09. Local operator: Hemanth; deployment operators require explicit assignment. `touch storage/KILL_SWITCH` stops automatic replies; remove the file to restore the configured behavior. `AUTO_RESPOND_ENABLED=false` also disables them. Operational API POST /admin/automation requires ADMIN_TOKEN and logs the control event.

The file is checked at routing and again after generation immediately before logging/release. A ticket already generating is handed off instead. Store the file on the shared persistent volume for multiple workers. A process that cannot inspect its controls is not allowed to release replies. Filesystem operators must be restricted by OS permissions. Missing kill-switch file means enabled in the local simulator; this is intentional, not a production fail-safe configuration.

The tests toggle the file before processing and during generation and assert an empty customer response. A real deployment drill with the appointed on-call owner has not occurred.
