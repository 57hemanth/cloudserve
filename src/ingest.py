"""Ingest: normalise tickets from all four channels into one Ticket (FR-01, A2).

Channel quirks are removed here so nothing downstream needs to know which
channel a ticket came from:
  * email        quoted replies ("On ... wrote:", "> ..."), signatures, HTML
  * chat         no subject; transcript prefixes such as "Customer:" / "[10:02]"
  * docs_comment a "Page:" / URL reference to the article being commented on
  * forum        quoted earlier posts, "+1" noise, other users' replies

The original record and channel are preserved verbatim on the Ticket.
Nothing here raises on bad input: problems become ingest_warnings.
"""
from __future__ import annotations

import hashlib
import html
import json
import re
import unicodedata
from datetime import datetime
from pathlib import Path
from typing import Any, Iterable

from .schemas import Ticket

MAX_BODY_CHARS = 6000

CHANNEL_ALIASES = {
    "email": "email", "e-mail": "email", "mail": "email",
    "chat": "chat", "live_chat": "chat", "livechat": "chat", "live chat": "chat",
    "docs_comment": "docs_comment", "docs": "docs_comment", "documentation_comment": "docs_comment",
    "doc_comment": "docs_comment", "docs comment": "docs_comment",
    "forum": "forum", "community": "forum", "community_forum": "forum",
}
TIERS = {"enterprise", "business", "standard"}
REGIONS = {"north_america", "europe", "asia_pacific", "latin_america"}
FLUENCY = {"fluent", "non_fluent"}

_CTRL = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f​-‏  ﻿]")
_TAG = re.compile(r"<[^>]{1,200}>")
_WS = re.compile(r"[ \t]+")
_EMAIL_QUOTE_HEADER = re.compile(r"^\s*(on .{0,200} wrote:|-----\s*original message\s*-----|from: .+@.+)\s*$", re.I)
_SIGNATURE = re.compile(r"^\s*(--\s*|sent from my .+|best regards,?|kind regards,?|regards,?|thanks,?|cheers,?)\s*$", re.I)
_CHAT_PREFIX = re.compile(r"^\s*(\[\d{1,2}:\d{2}(:\d{2})?\]\s*)?(customer|user|visitor|me)\s*:\s*", re.I)
_CHAT_AGENT = re.compile(r"^\s*(\[\d{1,2}:\d{2}(:\d{2})?\]\s*)?(agent|bot|support|cloudserve)\s*:", re.I)
_DOCS_REF = re.compile(r"^\s*(page|article|url|re)\s*:\s*\S.*$", re.I)
_URL = re.compile(r"https?://\S+")
_FORUM_NOISE = re.compile(r"^\s*(\+1|same here|bump|me too)[.!]*\s*$", re.I)


def _as_text(value: Any) -> str:
    if value is None:
        return ""
    if isinstance(value, (list, tuple)):
        return "\n".join(_as_text(v) for v in value)
    if isinstance(value, dict):
        return _as_text(value.get("text") or value.get("body") or value.get("content") or "")
    return str(value)


def clean_text(raw: str) -> str:
    """Unicode-normalise, unescape HTML, strip tags and control characters."""
    text = unicodedata.normalize("NFKC", raw)
    if "<" in text and ">" in text:
        text = _TAG.sub(" ", text)
    text = html.unescape(text)
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = _CTRL.sub(" ", text)
    lines = [_WS.sub(" ", ln).strip() for ln in text.split("\n")]
    out, blank = [], False
    for ln in lines:
        if not ln:
            if not blank and out:
                out.append("")
            blank = True
            continue
        out.append(ln)
        blank = False
    return "\n".join(out).strip()


def _strip_email(text: str) -> str:
    kept = []
    for ln in text.split("\n"):
        if _EMAIL_QUOTE_HEADER.match(ln):
            break  # everything after the quote header is the earlier thread
        if ln.lstrip().startswith(">"):
            continue
        if _SIGNATURE.match(ln) and len(kept) > 0:
            break
        kept.append(ln)
    return "\n".join(kept).strip()


def _strip_chat(text: str) -> str:
    kept = []
    for ln in text.split("\n"):
        if _CHAT_AGENT.match(ln):
            continue  # our own side of the transcript is not the customer's question
        kept.append(_CHAT_PREFIX.sub("", ln))
    return "\n".join(kept).strip()


def _strip_docs(text: str) -> tuple[str, str]:
    ref, kept = "", []
    for ln in text.split("\n"):
        if _DOCS_REF.match(ln) and not ref:
            ref = ln.split(":", 1)[1].strip()
            continue
        kept.append(ln)
    return "\n".join(kept).strip(), ref


def _strip_forum(text: str) -> str:
    kept = []
    for ln in text.split("\n"):
        if ln.lstrip().startswith(">") or _FORUM_NOISE.match(ln):
            continue
        kept.append(ln)
    return "\n".join(kept).strip()


def _parse_time(value: Any) -> datetime | None:
    if not value:
        return None
    try:
        s = str(value).strip().replace("Z", "+00:00")
        return datetime.fromisoformat(s)
    except ValueError:
        return None


def _fallback_id(record: Any, index: int) -> str:
    digest = hashlib.sha256(json.dumps(record, sort_keys=True, default=str).encode()).hexdigest()[:10]
    return f"ANON-{index:05d}-{digest}"


def normalise(record: Any, index: int = 0) -> Ticket:
    """Turn one raw record from any channel into a Ticket. Never raises."""
    warnings: list[str] = []
    if not isinstance(record, dict):
        warnings.append(f"record is {type(record).__name__}, not an object")
        raw_text = _as_text(record) if isinstance(record, (str, list)) else ""
        record = {"body": raw_text} if raw_text else {}
        original: dict[str, Any] = {"_raw": raw_text}
    else:
        original = record

    ticket_id = str(record.get("ticket_id") or record.get("id") or "").strip()
    if not ticket_id:
        ticket_id = _fallback_id(record, index)
        warnings.append("missing ticket_id; generated a deterministic one")

    channel_raw = str(record.get("channel") or "").strip()
    channel = CHANNEL_ALIASES.get(channel_raw.lower().replace("-", "_"), None)
    if channel is None:
        channel = CHANNEL_ALIASES.get(channel_raw.lower(), "unknown")
    if channel == "unknown":
        warnings.append(f"unrecognised channel '{channel_raw}'")

    subject = clean_text(_as_text(record.get("subject")))
    body_raw = clean_text(_as_text(record.get("body") or record.get("message") or record.get("content")))
    if len(body_raw) > MAX_BODY_CHARS:
        warnings.append(f"body truncated from {len(body_raw)} to {MAX_BODY_CHARS} characters")
        body_raw = body_raw[:MAX_BODY_CHARS]

    docs_ref = ""
    if channel == "email":
        body = _strip_email(body_raw) or body_raw
    elif channel == "chat":
        body = _strip_chat(body_raw) or body_raw
        subject = ""  # chat has no subject by design
    elif channel == "docs_comment":
        body, docs_ref = _strip_docs(body_raw)
        body = body or body_raw
    elif channel == "forum":
        body = _strip_forum(body_raw) or body_raw
    else:
        body = body_raw

    # The body is what the customer is asking. Subjects are frequently stale or
    # mismatched in the data (e.g. a forum thread title), so models use the body
    # and only fall back to the subject when the body is empty.
    text = _URL.sub(" ", body).strip()
    is_empty = not text
    if is_empty and subject:
        text = subject
        warnings.append("empty body; using subject")
        is_empty = False
    if is_empty:
        warnings.append("empty ticket: no body and no subject")

    def pick(key: str, allowed: set[str]) -> str:
        val = str(record.get(key) or "").strip().lower()
        if val not in allowed:
            if val:
                warnings.append(f"unexpected {key} '{val}'")
            return "unknown"
        return val

    received_raw = record.get("received_at")
    received = _parse_time(received_raw)
    if received_raw and received is None:
        warnings.append("unparseable received_at")
    if docs_ref:
        original = {**original, "_docs_reference": docs_ref}

    return Ticket(
        ticket_id=ticket_id,
        channel=channel,  # type: ignore[arg-type]
        channel_raw=channel_raw,
        subject=subject,
        body=body,
        text=text,
        received_at=received,
        customer_id=str(record.get("customer_id") or ""),
        customer_name=str(record.get("customer_name") or ""),
        customer_tier=pick("customer_tier", TIERS),
        customer_region=pick("customer_region", REGIONS),
        language_fluency=pick("language_fluency", FLUENCY),
        is_empty=is_empty,
        ingest_warnings=warnings,
        original=original,
    )


def load_records(path: str | Path) -> list[Any]:
    """Load a ticket file: a JSON array, {"tickets": [...]}, or JSON Lines.

    Lines of a JSONL file that fail to parse are kept as raw strings so that
    they surface as malformed tickets rather than disappearing.
    """
    p = Path(path)
    raw = p.read_bytes().decode("utf-8", errors="replace").lstrip("﻿")
    stripped = raw.strip()
    if not stripped:
        return []
    try:
        data = json.loads(stripped)
        if isinstance(data, dict):
            for key in ("tickets", "data", "items", "records"):
                if isinstance(data.get(key), list):
                    return data[key]
            return [data]
        if isinstance(data, list):
            return data
        return [data]
    except json.JSONDecodeError:
        records: list[Any] = []
        for line in raw.splitlines():
            if not line.strip():
                continue
            try:
                records.append(json.loads(line))
            except json.JSONDecodeError:
                records.append(line)
        return records


def iter_tickets(records: Iterable[Any]) -> Iterable[Ticket]:
    for i, rec in enumerate(records):
        yield normalise(rec, i)
