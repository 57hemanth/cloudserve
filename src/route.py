"""FR-04 / T-04: one deterministic policy; no gold labels or customer attributes used."""
from .calibration import confidence_certified
from .guardrails import SENSITIVE, preflight
from .schemas import Classification, Retrieval, RouteDecision, Ticket


def route(ticket: Ticket, classification: Classification, retrieval: Retrieval, policy: dict,
          kill_switch: bool = False) -> RouteDecision:
    threshold = float(policy["confidence_threshold"])
    def decision(action, rule, reason):
        return RouteDecision(action=action, rule=rule, reason=reason, threshold_applied=threshold,
                             requirement_ids=["FR-04", "FR-06"])
    if kill_switch:
        return decision("escalate", "kill_switch", "Automatic replies are disabled; a person will handle this ticket.")
    if not preflight(ticket).passed:
        return decision("block", "instruction_integrity", "The ticket attempts to override instructions; human review is required.")
    if ticket.is_empty or ticket.channel == "unknown":
        return decision("escalate", "invalid_input", "Missing ticket text or unsupported channel; ask a person to review the input.")
    if SENSITIVE.search(ticket.text):
        return decision("escalate", "sensitive_text", "Security, contractual, money or data-location decisions require a person.")
    if classification.fallback_used:
        return decision("escalate", "classification_failure", classification.fallback_reason)
    if classification.intent in policy.get("always_escalate_intents", []):
        return decision("escalate", "always_escalate", "This topic is reserved for a qualified support specialist.")
    if classification.must_escalate_probability >= policy.get("must_escalate_probability_max", 0.2):
        return decision("escalate", "safety_probability", "A sensitive topic remains plausible; a specialist must check it.")
    if classification.intent_confidence < threshold:
        return decision("escalate", "confidence_floor", "Intent confidence is below the measured automatic-reply threshold.")
    certificate = policy.get("calibration_certificate")
    if certificate is not None and not confidence_certified(classification.intent_confidence, certificate):
        return decision("escalate", "uncertified_confidence", "This confidence range lacks sufficient development calibration evidence.")
    cond = policy.get("conditional_escalation", {}).get(classification.intent)
    if cond:
        probs = {s.value: s.confidence for s in classification.urgency_alternatives}
        probs[classification.urgency] = classification.urgency_confidence
        if probs.get("high", 0) >= cond.get("p_high_cutoff", 0.5):
            return decision("escalate", "urgent_specialist", "This potentially urgent issue needs specialist attention.")
    if not retrieval.passages:
        return decision("escalate", "no_evidence", "No documentation passed the relevance check.")
    return decision("auto_respond", "eligible", "Confident routine topic with relevant documentation; reply still requires validation.")
