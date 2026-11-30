"""Chunking strategies for the knowledge base (FR-03).

Every article has the same structure: title, applies-to line, Symptoms,
Common causes, Resolution (numbered steps) and Notes. The chosen strategy,
`section`, keeps each of those sections whole, so a resolution sequence is
never split mid-way, and prefixes every chunk with the article title so the
passage is meaningful on its own. `scripts/build_policy.py` compares it
with a fixed-size character splitter and with whole-document chunks; the
measured results are recorded in config/routing_policy.json.
"""
from __future__ import annotations

import re
from dataclasses import dataclass


@dataclass(frozen=True)
class Chunk:
    chunk_id: str
    doc_id: str
    title: str
    section: str
    text: str  # passage text as shown to the generator and used for citation checks
    embed_text: str  # text that is embedded / indexed (title-prefixed)


def _slug(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", s.lower()).strip("_") or "body"


def split_sections(content: str) -> list[tuple[str, str]]:
    """Split a markdown article on '## ' headings. The preamble becomes 'overview'."""
    sections: list[tuple[str, str]] = []
    current, buf = "overview", []
    for line in content.splitlines():
        m = re.match(r"^##\s+(.+?)\s*$", line)
        if m:
            if "".join(buf).strip():
                sections.append((current, "\n".join(buf).strip()))
            current, buf = m.group(1).strip(), []
        elif re.match(r"^#\s+", line):
            continue  # the H1 title is carried separately
        else:
            buf.append(line)
    if "".join(buf).strip():
        sections.append((current, "\n".join(buf).strip()))
    return sections


def section_chunks(doc: dict) -> list[Chunk]:
    title = doc.get("title", "")
    out = []
    for section, body in split_sections(doc.get("content", "")):
        if section == "overview":
            body = re.sub(r"\*\*Applies to:\*\*", "Applies to:", body)
        out.append(
            Chunk(
                chunk_id=f"{doc['doc_id']}#{_slug(section)}",
                doc_id=doc["doc_id"],
                title=title,
                section=section,
                text=body,
                embed_text=f"{title}. {section}: {body}",
            )
        )
    return out


def fixed_chunks(doc: dict, size: int = 800, overlap: int = 120) -> list[Chunk]:
    """Character windows, breaking on whitespace: the setup guide's baseline."""
    content = doc.get("content", "")
    out, start, i = [], 0, 0
    while start < len(content):
        end = min(len(content), start + size)
        if end < len(content):
            space = content.rfind(" ", start + size // 2, end)
            end = space if space > 0 else end
        piece = content[start:end].strip()
        if piece:
            out.append(Chunk(f"{doc['doc_id']}#w{i}", doc["doc_id"], doc.get("title", ""), f"window {i}", piece,
                             f"{doc.get('title', '')}. {piece}"))
            i += 1
        if end >= len(content):
            break
        start = max(end - overlap, start + 1)
    return out


def document_chunks(doc: dict) -> list[Chunk]:
    content = doc.get("content", "")
    return [Chunk(f"{doc['doc_id']}#all", doc["doc_id"], doc.get("title", ""), "all", content,
                  f"{doc.get('title', '')}. {content}")]


STRATEGIES = {"section": section_chunks, "fixed": fixed_chunks, "document": document_chunks}


def chunk_corpus(docs: list[dict], strategy: str = "section") -> list[Chunk]:
    fn = STRATEGIES[strategy]
    chunks: list[Chunk] = []
    for d in docs:
        if not d.get("doc_id") or not d.get("content"):
            continue
        chunks.extend(fn(d))
    return chunks
