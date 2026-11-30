"""FR-09: low-cardinality Prometheus telemetry, without customer identifiers."""
from prometheus_client import Counter, Histogram
DECISIONS = Counter("cloudserve_decisions", "Final decisions", ["action"])
BLOCKS = Counter("cloudserve_guardrail_blocks", "Blocking guardrail failures", ["guardrail"])
LATENCY = Histogram("cloudserve_latency_seconds", "End-to-end decision service time",
                    buckets=(.005, .01, .025, .05, .1, .25, .5, 1, 2, 3, 5, 10, 30))
