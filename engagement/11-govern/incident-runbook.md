# Incident response

Owner for this local capstone: Hemanth. Real support, security and legal contacts are unassigned; do not invent phone numbers. There is no live deployment or customer delivery connector.

1. Detect: inspect /health, Prometheus alerts, failed release gates or a reported bad response. Record UTC time and decision IDs. An outbound privacy leak is critical; missing decisions are severe.
2. Contain immediately: `touch storage/KILL_SWITCH` on the shared storage volume. Confirm /health reports automation disabled. Keep input and audit artifacts; do not delete evidence.
3. Assess: query decisions by run_id, inspect action_taken, source IDs, guardrail_results, policy version and prompt hash. Reconcile intake count and decision IDs. Distinguish stale source, wrong retrieval, wrong classification and invalid provider output.
4. Notify: Hemanth coordinates the capstone response. For real customer data, the appointed incident owner must involve the actual security/legal contacts and determine obligations; this runbook makes no legal timing claim.
5. Remediate: add a regression case, fix on development data, rerun offline tests and the same failure drill, then evaluate a new frozen candidate. Never tune on the hidden set. Use a new policy/prompt version when behavior changes.
6. Review: write cause, affected count, duration, containment evidence and preventive action. Human owner reviews before re-enabling automation. Re-enable with authenticated POST /admin/automation or remove the local file only after the owner accepts the remaining risks.

Recovery: provider failure should escalate without restarting the batch. Database failure must block release; repair storage/permissions and retry the intake as a new decision. Restore a backup into a separate path before pointing DECISION_DB_PATH to it. Do not assume old sent state; this simulator sends nothing.
