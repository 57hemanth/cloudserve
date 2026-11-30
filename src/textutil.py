"""Small, dependency-free text helpers shared by retrieval and guardrails."""
from __future__ import annotations

import re

STOPWORDS = frozenset(
    """a about above after again against all am an and any are as at be because been before being below
    between both but by can could did do does doing down during each few for from further had has have
    having he her here hers him his how i if in into is it its itself just me more most my no nor not
    now of off on once only or other our ours out over own same she should so some such than that the
    their theirs them then there these they this those through to too under until up very was we were
    what when where which while who whom why will with would you your yours yourself please thanks
    thank hi hello dear also get got us let lets want need like know think
    """.split()
)

_TOKEN = re.compile(r"[a-z0-9]+(?:[-_'][a-z0-9]+)*")


def stem(w: str) -> str:
    for suf in ("ations", "ation", "ings", "ing", "edly", "ed", "ies", "es", "s", "ly"):
        if len(w) > len(suf) + 3 and w.endswith(suf):
            return w[: -len(suf)] + ("y" if suf == "ies" else "")
    return w


def tokens(text: str) -> list[str]:
    return [t for t in _TOKEN.findall(text.lower())]


def content_terms(text: str) -> list[str]:
    """Lower-cased, stop-word-free, lightly stemmed terms."""
    return [stem(t) for t in tokens(text) if t not in STOPWORDS and len(t) > 1]


_SENT = re.compile(r"(?<=[.!?])\s+(?=[A-Z0-9\"'(\[])|\n+")


def sentences(text: str) -> list[str]:
    parts = [p.strip() for p in _SENT.split(text) if p and p.strip()]
    return [p for p in parts if re.search(r"[A-Za-z]", p)]


NUMBER_WORDS = {
    "zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven",
    "twelve", "fifteen", "twenty", "thirty", "forty", "fifty", "sixty", "seventy", "ninety", "hundred",
    "thousand", "million",
}
