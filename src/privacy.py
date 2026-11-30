"""FR-06/FR-07: redact audit/provider inputs; outbound matches block, never redact-and-send."""
import re
from typing import Any

PATTERNS = {
    "google_api_key": re.compile(r"\bAIza[A-Za-z0-9_-]{35}(?![A-Za-z0-9_-])"),
    "email": re.compile(r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b", re.I),
    "secret": re.compile(r"\b(?:sk-[A-Za-z0-9_-]{8,}|gsk_[A-Za-z0-9]{8,}|(?:api[_ -]?key|password|access[_ -]?token|secret)\s*[:=]\s*[\"']?[A-Za-z0-9_./+\-=]{6,})", re.I),
    "card": re.compile(r"\b(?:\d[ -]?){13,19}\b"),
    "phone": re.compile(r"(?<!\w)(?:\+\d{1,3}[ -]?)?(?:\(?\d{3}\)?[ -])\d{3}[ -]\d{4}\b"),
    "ip_address": re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b"),
    "customer_id": re.compile(r"\bCUST-\d+\b"),
}


def findings(text: str, name: str = "") -> list[str]:
    found = [kind for kind, pattern in PATTERNS.items() if pattern.search(text)]
    if name and len(name.strip()) > 2 and name.casefold() in text.casefold():
        found.append("customer_name")
    return found


def redact(text: str, name: str = "") -> str:
    for kind, pattern in PATTERNS.items():
        text = pattern.sub(f"[REDACTED_{kind.upper()}]", text)
    if name and len(name.strip()) > 2:
        text = re.sub(re.escape(name), "[REDACTED_NAME]", text, flags=re.I)
    return text


def redact_tree(value: Any, name: str = "") -> Any:
    if isinstance(value, str):
        return redact(value, name)
    if isinstance(value, list):
        return [redact_tree(v, name) for v in value]
    if isinstance(value, dict):
        return {k: ("[REDACTED]" if k in {"customer_name", "customer_id"} else redact_tree(v, name))
                for k, v in value.items()}
    return value
