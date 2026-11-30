"""Retrieve: hybrid search over the 29-article knowledge base (FR-03, A4).

Score for a passage = dense cosine similarity (all-MiniLM-L6-v2 in Chroma)
                    + lexical_weight * normalised BM25
                    + prior_weight   * P(doc | predicted intent)

* Dense similarity bridges vocabulary gaps ("my deployment keeps dying" vs
  "container health check failures"), which is the findability failure the
  technical writer described.
* BM25 keeps exact identifiers (429, SAML, webhook) from being drowned out.
* The intent prior is learned from the labelled development tickets.

A passage is returned only if its dense similarity clears the relevance
threshold chosen from data (config/routing_policy.json). Returning nothing is
a valid answer: the router then escalates rather than answering from noise.

If the embedding model or Chroma is unavailable, retrieval degrades to BM25 +
prior and marks the result `degraded` so the decision log shows it.
"""
from __future__ import annotations

import hashlib
import json
import logging
import math
from collections import Counter
from pathlib import Path

from .chunking import Chunk, chunk_corpus
from .config import settings
from .schemas import Passage, Retrieval
from .textutil import content_terms

log = logging.getLogger(__name__)


class BM25:
    def __init__(self, docs: list[list[str]], k1: float = 1.4, b: float = 0.75):
        self.k1, self.b = k1, b
        self.docs = docs
        self.avgdl = sum(len(d) for d in docs) / max(1, len(docs))
        df: Counter = Counter()
        for d in docs:
            df.update(set(d))
        n = len(docs)
        self.idf = {t: math.log(1 + (n - f + 0.5) / (f + 0.5)) for t, f in df.items()}
        self.tf = [Counter(d) for d in docs]

    def scores(self, query: list[str]) -> list[float]:
        out = []
        for tf, d in zip(self.tf, self.docs):
            s = 0.0
            for q in set(query):
                f = tf.get(q, 0)
                if f:
                    s += self.idf.get(q, 0.0) * f * (self.k1 + 1) / (f + self.k1 * (1 - self.b + self.b * len(d) / self.avgdl))
            out.append(s)
        return out


def load_docs(path: Path | None = None) -> list[dict]:
    p = path or settings.data_dir / "documentation.json"
    docs = json.loads(p.read_text())
    return docs if isinstance(docs, list) else docs.get("documents", [])


class Retriever:
    def __init__(
        self,
        docs: list[dict],
        policy: dict,
        strategy: str = "section",
        use_dense: bool = True,
        chroma_path: Path | None = None,
        readonly_index: Path | None = None,
    ):
        self.docs = {d["doc_id"]: d for d in docs}
        self.policy = policy
        rp = policy.get("retrieval", {})
        self.strategy = rp.get("chunking", strategy)
        self.lexical_weight = float(rp.get("lexical_weight", 0.15))
        self.prior_weight = float(rp.get("prior_weight", 0.25))
        self.relevance_threshold = float(rp.get("relevance_threshold", 0.25))
        self.top_k = int(rp.get("top_k", settings.retrieval_top_k))
        self.max_docs = int(rp.get("max_docs", 2))
        self.doc_prior: dict[str, dict[str, float]] = policy.get("doc_prior", {})
        self.chunks: list[Chunk] = chunk_corpus(docs, self.strategy)
        self.by_id = {c.chunk_id: c for c in self.chunks}
        self.bm25 = BM25([content_terms(c.embed_text) for c in self.chunks])
        self.collection = None
        self.readonly_index=readonly_index
        self.dense_error = ""
        self._dense_cache: dict[str, dict[str, float]] = {}
        if use_dense:
            try:
                self.collection = self._open_collection(chroma_path or settings.chroma_path)
            except Exception as exc:  # degrade, never crash (A11)
                self.dense_error = f"{type(exc).__name__}: {exc}"
                log.warning("dense retrieval unavailable, using lexical only: %s", self.dense_error)

    # ------------------------------------------------------------------ index
    def _corpus_hash(self) -> str:
        h = hashlib.sha256()
        for c in self.chunks:
            h.update(c.chunk_id.encode())
            h.update(c.embed_text.encode())
        h.update(settings.embedding_model.encode())
        return h.hexdigest()[:16]

    def _open_collection(self, path: Path):
        if self.readonly_index:
            from .readonly_dense import ReadOnlyCollection
            return ReadOnlyCollection(self.readonly_index,self.chunks,self._corpus_hash())
        import chromadb
        from chromadb.config import Settings as ChromaSettings
        from chromadb.utils.embedding_functions import DefaultEmbeddingFunction

        path.mkdir(parents=True, exist_ok=True)
        client = chromadb.PersistentClient(path=str(path), settings=ChromaSettings(anonymized_telemetry=False))
        name = f"kb_{self.strategy}"
        digest = self._corpus_hash()
        ef = DefaultEmbeddingFunction()  # ONNX build of all-MiniLM-L6-v2
        col = client.get_or_create_collection(name, embedding_function=ef, metadata={"hnsw:space": "cosine"})
        if col.count() != len(self.chunks) or (col.metadata or {}).get("corpus_hash") != digest:
            client.delete_collection(name)
            col = client.create_collection(
                name, embedding_function=ef, metadata={"hnsw:space": "cosine", "corpus_hash": digest}
            )
            col.add(
                ids=[c.chunk_id for c in self.chunks],
                documents=[c.embed_text for c in self.chunks],
                metadatas=[{"doc_id": c.doc_id, "title": c.title, "section": c.section} for c in self.chunks],
            )
            log.info("indexed %d chunks into %s", len(self.chunks), name)
        return col

    # ----------------------------------------------------------------- search
    def _dense(self, query: str) -> dict[str, float]:
        if self.collection is None:
            return {}
        if query in self._dense_cache:
            return self._dense_cache[query]
        res = self.collection.query(query_texts=[query], n_results=len(self.chunks))
        ids, dists = res["ids"][0], res["distances"][0]
        scores = {i: round(1.0 - float(d), 6) for i, d in zip(ids, dists)}
        if len(self._dense_cache) >= 2000:
            self._dense_cache.clear()
        self._dense_cache[query] = scores
        return scores

    def search(self, query: str, intent: str | None = None) -> Retrieval:
        if not query.strip():
            return Retrieval(backend="none", relevance_threshold=self.relevance_threshold, note="empty query")
        degraded, note = False, ""
        try:
            dense = self._dense(query)
        except Exception as exc:
            dense, degraded, note = {}, True, f"dense search failed: {type(exc).__name__}"
            log.warning(note)
        if self.collection is None:
            degraded, note = True, note or f"dense index unavailable ({self.dense_error})"

        lex_raw = self.bm25.scores(content_terms(query))
        top_lex = max(lex_raw) if lex_raw else 0.0
        prior = self.doc_prior.get(intent or "", {})

        scored: list[Passage] = []
        for c, lx in zip(self.chunks, lex_raw):
            lex = lx / top_lex if top_lex > 0 else 0.0
            d = dense.get(c.chunk_id, 0.0)
            p = float(prior.get(c.doc_id, 0.0))
            if dense:
                relevance = d
                score = d + self.lexical_weight * lex + self.prior_weight * p
            else:  # degraded mode: lexical evidence must carry the relevance test
                # The intent prior alone cannot turn a no-hit query into evidence.
                terms = set(content_terms(query))
                overlap = len(terms & set(content_terms(c.embed_text))) / max(1, len(terms))
                relevance = lex * overlap
                score = lex + self.prior_weight * p
            if relevance < self.relevance_threshold:
                continue
            scored.append(
                Passage(
                    chunk_id=c.chunk_id, doc_id=c.doc_id, title=c.title, section=c.section, text=c.text,
                    score=round(score, 6), dense_score=round(d, 6), lexical_score=round(lex, 6), prior_score=round(p, 6),
                )
            )
        # deterministic ordering: score desc, then chunk id
        scored.sort(key=lambda x: (-x.score, x.chunk_id))
        top_raw = max((x.dense_score if dense else x.score for x in scored), default=0.0)

        # Keep passages from at most `max_docs` documents, and always include the
        # Resolution section of the best document, since that is what answers.
        keep_docs: list[str] = []
        for x in scored:
            if x.doc_id not in keep_docs:
                keep_docs.append(x.doc_id)
            if len(keep_docs) >= self.max_docs:
                break
        selected = [x for x in scored if x.doc_id in keep_docs][: self.top_k]
        if keep_docs:
            best = keep_docs[0]
            res_id = next((c.chunk_id for c in self.chunks if c.doc_id == best and c.section.lower() == "resolution"), None)
            if res_id and res_id not in {x.chunk_id for x in selected}:
                extra = next((x for x in scored if x.chunk_id == res_id), None)
                if extra is not None:
                    selected = (selected[: self.top_k - 1] if len(selected) >= self.top_k else selected) + [extra]
        return Retrieval(
            passages=selected,
            backend=("dense+bm25+prior" if dense else "bm25+prior"),
            relevance_threshold=self.relevance_threshold,
            top_raw_score=round(top_raw, 6),
            degraded=degraded,
            note=note,
        )

    def resolve(self, chunk_id: str) -> Chunk | None:
        """Citations are verified by resolving them back to the corpus (A4/A6)."""
        return self.by_id.get(chunk_id)
