# Specifications

## SP-01 Normalize four channels while preserving the original input

Serves FR-01. Given the required input contract, when the corresponding stage executes, then: Every development row normalizes; malformed and empty input escalates. Empty, malformed, provider-down and boundary cases are regression tested. Failure escalates with a reason; log failures abort release.

## SP-02 Classify intent and urgency with calibrated alternatives

Serves FR-02. Given the required input contract, when the corresponding stage executes, then: Grouped cross-validation has zero shared normalized texts between train and test; confidence is bounded. Empty, malformed, provider-down and boundary cases are regression tested. Failure escalates with a reason; log failures abort release.

## SP-03 Retrieve identifiable relevant corpus passages

Serves FR-03. Given the required input contract, when the corresponding stage executes, then: Each passage resolves; no below-threshold passage is appended. Empty, malformed, provider-down and boundary cases are regression tested. Failure escalates with a reason; log failures abort release.

## SP-04 Apply deterministic data-derived routing and safe handoffs

Serves FR-04. Given the required input contract, when the corresponding stage executes, then: Same input and frozen policy gives same route; sensitive classes never auto-answer. Empty, malformed, provider-down and boundary cases are regression tested. Failure escalates with a reason; log failures abort release.

## SP-05 Generate structured evidence-grounded replies

Serves FR-05. Given the required input contract, when the corresponding stage executes, then: Every factual paragraph cites retrieved text; provider failure returns a safe handoff. Empty, malformed, provider-down and boundary cases are regression tested. Failure escalates with a reason; log failures abort release.

## SP-06 Block private data, injections and unsupported commitments

Serves FR-06. Given the required input contract, when the corresponding stage executes, then: Engineered trigger produces blocked escalation with no customer reply. Empty, malformed, provider-down and boundary cases are regression tested. Failure escalates with a reason; log failures abort release.

## SP-07 Persist every decision with reconstructable evidence

Serves FR-07. Given the required input contract, when the corresponding stage executes, then: Unique decision IDs reconcile exactly with every row processed; persistence failure prevents reply release. Empty, malformed, provider-down and boundary cases are regression tested. Failure escalates with a reason; log failures abort release.

## SP-08 Run unattended evaluation on arbitrary input paths

Serves FR-08. Given the required input contract, when the corresponding stage executes, then: One command writes outcomes, metrics, review sample, manifest and log reconciliation. Empty, malformed, provider-down and boundary cases are regression tested. Failure escalates with a reason; log failures abort release.

## SP-09 Expose API, health and monitoring with an immediate kill switch

Serves FR-09. Given the required input contract, when the corresponding stage executes, then: Kill switch stops new and in-flight releases; protected endpoints enforce configured credentials. Empty, malformed, provider-down and boundary cases are regression tested. Failure escalates with a reason; log failures abort release.

## SP-10 Reproduce setup and test offline without credentials

Serves NFR-01. Given the required input contract, when the corresponding stage executes, then: Documented installation, bootstrap and pytest work in an isolated clean directory. Empty, malformed, provider-down and boundary cases are regression tested. Failure escalates with a reason; log failures abort release.

## SP-11 Report latency, calibration and group gaps honestly

Serves NFR-02. Given the required input contract, when the corresponding stage executes, then: Metrics show denominators, per-class scores and unsupported/unmeasured claims explicitly. Empty, malformed, provider-down and boundary cases are regression tested. Failure escalates with a reason; log failures abort release.
