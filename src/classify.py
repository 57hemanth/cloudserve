"""Classify: intent and urgency with calibrated confidence (FR-02, A3).

Design decision (see docs/architecture.md, ADR-02): a supervised TF-IDF +
logistic-regression model trained on the 500 labelled development tickets,
with probabilities calibrated by temperature scaling fitted on grouped
out-of-fold logits. Nested grouped folds provide development diagnostics. It is
deterministic (A5), runs in a millisecond, costs nothing, and keeps working
when the model provider is down. Word n-grams capture the vocabulary; character
n-grams make it robust to the misspellings and grammar of non-fluent tickets.

The classifier never raises: any failure returns the defined fallback
(unclear_request, confidence 0.0), which the router always escalates.
"""
from __future__ import annotations

import hashlib
import json
import logging
import math
import pickle
from pathlib import Path
from typing import Iterable

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedGroupKFold, cross_val_predict
from sklearn.pipeline import FeatureUnion, Pipeline

from .config import settings
from .schemas import Classification, Scored, Ticket

log = logging.getLogger(__name__)

MODEL_VERSION = "clf-2.0-grouped"
FALLBACK_INTENT = "unclear_request"
FALLBACK_URGENCY = "high"  # unknown urgency is treated as urgent so a human sees it quickly


def build_pipeline(C: float = 8.0) -> Pipeline:
    features = FeatureUnion(
        [
            ("word", TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True, min_df=1, lowercase=True)),
            ("char", TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 5), sublinear_tf=True, min_df=2)),
        ]
    )
    clf = LogisticRegression(C=C, max_iter=4000, class_weight="balanced")
    return Pipeline([("features", features), ("clf", clf)])


def _softmax(z: np.ndarray) -> np.ndarray:
    z = z - z.max(axis=1, keepdims=True)
    e = np.exp(z)
    return e / e.sum(axis=1, keepdims=True)


def _logits(model: Pipeline, texts: list[str]) -> np.ndarray:
    d = model.decision_function(texts)
    return d if d.ndim == 2 else np.stack([-d, d], axis=1)


def fit_temperature(logits: np.ndarray, y_idx: np.ndarray) -> float:
    """Grid-search the temperature minimising negative log-likelihood."""
    best_t, best_nll = 1.0, float("inf")
    for t in np.concatenate([np.linspace(0.05, 1.0, 96), np.linspace(1.05, 10.0, 180)]):
        p = _softmax(logits / t)[np.arange(len(y_idx)), y_idx]
        nll = float(-np.log(np.clip(p, 1e-12, 1.0)).mean())
        if nll < best_nll:
            best_t, best_nll = float(t), nll
    return round(best_t, 4)


class CalibratedHead:
    """A text classifier plus the temperature that calibrates its probabilities."""

    def __init__(self, model: Pipeline, temperature: float):
        self.model = model
        self.temperature = temperature
        self.classes_ = model.classes_

    @classmethod
    def fit(cls, texts: list[str], labels: list[str], C: float, seed: int = 0) -> tuple["CalibratedHead", np.ndarray]:
        # FR-02, T-02: identical normalized texts cannot cross a fold boundary.
        groups = np.array([hashlib.sha256(t.casefold().encode()).hexdigest() for t in texts])
        X, y = np.array(texts), np.array(labels)
        cv = StratifiedGroupKFold(n_splits=4, shuffle=True, random_state=seed)
        splits = list(cv.split(X, y, groups))
        classes = np.unique(y)
        oof = np.zeros((len(texts), len(classes)))
        calibrated_oof = np.zeros_like(oof)
        for train, test in splits:
            assert not set(groups[train]) & set(groups[test])
            inner = StratifiedGroupKFold(n_splits=3, shuffle=True, random_state=seed + 1)
            inner_splits = list(inner.split(X[train], y[train], groups[train]))
            inner_logits = cross_val_predict(build_pipeline(C), X[train], y[train], cv=inner_splits,
                                             method="decision_function")
            if inner_logits.ndim == 1:
                inner_logits = np.stack([-inner_logits, inner_logits], axis=1)
            temperature = fit_temperature(inner_logits, np.searchsorted(classes, y[train]))
            fold_model = build_pipeline(C).fit(X[train], y[train])
            oof[test] = _logits(fold_model, list(X[test]))
            calibrated_oof[test] = _softmax(oof[test] / temperature)
        model = build_pipeline(C).fit(texts, labels)
        oof = oof if oof.ndim == 2 else np.stack([-oof, oof], axis=1)
        y_idx = np.searchsorted(model.classes_, labels)
        t = fit_temperature(oof, y_idx)
        return cls(model, t), calibrated_oof

    def predict_proba(self, texts: list[str]) -> np.ndarray:
        return _softmax(_logits(self.model, texts) / self.temperature)


def ticket_text(t: Ticket) -> str:
    return t.text


class TicketClassifier:
    def __init__(self, intent_model: CalibratedHead, urgency_model: CalibratedHead, meta: dict):
        self.intent_model = intent_model
        self.urgency_model = urgency_model
        self.meta = meta

    # ---------------------------------------------------------------- training
    @classmethod
    def train(cls, tickets: list[Ticket], intents: list[str], urgencies: list[str]) -> "TicketClassifier":
        texts = [ticket_text(t) for t in tickets]
        intent_model, intent_oof = CalibratedHead.fit(texts, intents, C=8.0)
        urgency_model, urgency_oof = CalibratedHead.fit(texts, urgencies, C=4.0)
        digest = hashlib.sha256(json.dumps([texts, intents, urgencies, MODEL_VERSION]).encode()).hexdigest()[:12]
        meta = {
            "model_name": "tfidf-logreg-calibrated",
            "model_version": f"{MODEL_VERSION}+{digest}",
            "trained_on": len(texts),
            "intent_classes": sorted(set(intents)),
            "urgency_classes": sorted(set(urgencies)),
            "intent_temperature": intent_model.temperature,
            "urgency_temperature": urgency_model.temperature,
            "calibration_protocol": "4 outer grouped folds; 3 inner grouped folds; normalized-text groups",
        }
        obj = cls(intent_model, urgency_model, meta)
        obj.oof = {"intent": intent_oof, "urgency": urgency_oof}  # used by scripts/build_policy.py
        return obj

    def save(self, directory: Path | None = None) -> Path:
        d = directory or settings.model_dir
        d.mkdir(parents=True, exist_ok=True)
        path = d / "classifier.pkl"
        with path.open("wb") as fh:
            pickle.dump({"intent": self.intent_model, "urgency": self.urgency_model, "meta": self.meta}, fh)
        (d / "classifier_meta.json").write_text(json.dumps(self.meta, indent=2))
        return path

    @classmethod
    def load(cls, directory: Path | None = None) -> "TicketClassifier":
        d = directory or settings.model_dir
        with (d / "classifier.pkl").open("rb") as fh:
            obj = pickle.load(fh)  # local artefact produced by `python -m src.bootstrap`
        return cls(obj["intent"], obj["urgency"], obj["meta"])

    # --------------------------------------------------------------- inference
    @staticmethod
    def _ranked(model: CalibratedHead, text: str) -> list[Scored]:
        probs = model.predict_proba([text])[0]
        order = np.argsort(-probs, kind="stable")
        return [Scored(value=str(model.classes_[i]), confidence=round(float(probs[i]), 4)) for i in order]

    def classify(self, ticket: Ticket, must_escalate_intents: Iterable[str] = ()) -> Classification:
        name, version = self.meta.get("model_name", ""), self.meta.get("model_version", "")
        if ticket.is_empty or not ticket.text.strip():
            return fallback("empty ticket", name, version)
        try:
            intents = self._ranked(self.intent_model, ticket.text)
            urgencies = self._ranked(self.urgency_model, ticket.text)
            if not intents or not urgencies or any(math.isnan(s.confidence) for s in intents[:1] + urgencies[:1]):
                return fallback("classifier returned no usable probabilities", name, version)
            must = set(must_escalate_intents)
            p_must = round(sum(s.confidence for s in intents if s.value in must), 4)
            return Classification(
                intent=intents[0].value,
                intent_confidence=intents[0].confidence,
                intent_alternatives=intents[1:4],
                urgency=urgencies[0].value,
                urgency_confidence=urgencies[0].confidence,
                urgency_alternatives=urgencies[1:3],
                must_escalate_probability=p_must,
                model_name=name,
                model_version=version,
            )
        except Exception as exc:  # defined fallback, never an exception (spec: Classify)
            log.exception("classification failed for %s", ticket.ticket_id)
            return fallback(f"classifier error: {type(exc).__name__}", name, version)


def fallback(reason: str, name: str = "", version: str = "") -> Classification:
    return Classification(
        intent=FALLBACK_INTENT,
        intent_confidence=0.0,
        urgency=FALLBACK_URGENCY,
        urgency_confidence=0.0,
        must_escalate_probability=1.0,
        model_name=name,
        model_version=version,
        fallback_used=True,
        fallback_reason=reason,
    )
