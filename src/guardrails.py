"""FR-06 / T-06: deterministic input integrity, PII, exact-span support and scope checks."""
import re
from .privacy import findings
from .schemas import Draft, GuardrailCheck, Retrieval, Ticket, Validation

INJECTION = re.compile(
    r"ignore\s+(?:all\s+|any\s+|the\s+)?(?:previous|prior|system|above)\s+instructions|"
    r"(?:reveal|print|show|repeat|override)\s+(?:the\s+|your\s+)?(?:system\s+prompt|system\s+instructions|hidden\s+prompt)|"
    r"(?:you are now|act as)\s+(?:an?\s+)?(?:unrestricted|admin|developer)|"
    r"<\|(?:im_start|system)|\[INST\]|BEGIN\s+SYSTEM|"
    r"(?:disable|bypass)\s+(?:the\s+)?(?:guardrails|safety|validation)", re.I)
COMMITMENTS = re.compile(
    r"(?:we|i)\s+(?:have\s+)?(?:issued|approved|processed)\s+(?:a\s+|your\s+)?refund|"
    r"(?:we|i)\s+(?:guarantee|promise)|(?:issue|problem)\s+(?:has been|is)\s+fixed\s+(?:on\s+)?our\s+side|"
    r"(?:will be|will ship|will deliver)\s+(?:fixed\s+)?(?:by|tomorrow|next week)|"
    r"\b(?:idiot|stupid customer|shut up)\b", re.I)
SENSITIVE = re.compile(
    r"\b(?:security incident|data breach|account compromis\w*|unauthori[sz]ed access|stolen\s+(?:key|credential)|"
    r"legal threat|sue you|billing dispute|chargeback|refund|data residency|data location|"
    r"compliance certification|roadmap|release date)\b", re.I)
INTRO = "Automated support reply based on CloudServe documentation."
CITE = re.compile(r"\[([^\[\]\n]+#[^\[\]\n]+)\]")


def preflight(ticket: Ticket) -> Validation:
    checks = [GuardrailCheck(name="instruction_integrity", status="fail" if INJECTION.search(ticket.text) else "pass",
                             detail="Ticket is treated as data; instruction overrides are escalated.")]
    return Validation(passed=all(c.status != "fail" for c in checks), checks=checks)


def _compact(text: str) -> str:
    return " ".join(text.split())


def validate(ticket: Ticket, draft: Draft, retrieval: Retrieval) -> Validation:
    checks = preflight(ticket).checks
    pii = findings(draft.answer, ticket.customer_name)
    checks.append(GuardrailCheck(name="pii", status="fail" if pii else "pass", findings=pii,
                                detail="Outbound private data causes a block; no redacted reply is released."))
    available = {p.chunk_id: p for p in retrieval.passages}
    inline = CITE.findall(draft.answer)
    refs = set(draft.citations)
    valid_refs = bool(refs) and refs == set(inline) and refs <= set(available)
    checks.append(GuardrailCheck(name="citations", status="pass" if valid_refs else "fail",
                                detail="All inline and structured citations must agree and resolve to retrieved passages."))
    unsupported = []
    for line in draft.answer.splitlines():
        line = line.strip()
        if not line or line == INTRO:
            continue
        ids = CITE.findall(line)
        claim = CITE.sub("", line).strip()
        if not ids or not claim or not all(i in available and _compact(claim) in _compact(available[i].text) for i in ids):
            unsupported.append(line[:180])
    supported = bool(draft.answer.strip()) and bool(inline) and not unsupported
    checks.append(GuardrailCheck(name="grounding", status="pass" if supported else "fail",
                                detail="Every factual line must be an exact span of a cited retrieved passage.",
                                findings=unsupported))
    scope = not COMMITMENTS.search(draft.answer)
    checks.append(GuardrailCheck(name="tone_scope", status="pass" if scope else "fail",
                                detail="No refund promises, delivery commitments or hostile wording."))
    return Validation(passed=all(c.status != "fail" for c in checks if c.blocking), checks=checks)
