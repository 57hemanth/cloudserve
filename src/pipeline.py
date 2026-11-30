"""SP-01 through SP-09: bounded typed LangGraph with safe exits and durable release gate."""
import time
import uuid
from datetime import datetime, timezone
from typing import Any, TypedDict
from langgraph.graph import StateGraph, END
from .classify import TicketClassifier
from .config import settings, load_policy
from .decision_log import DecisionStore
from .generate import Generator
from .guardrails import preflight, validate
from .ingest import normalise
from .metrics import BLOCKS, DECISIONS, LATENCY
from .retrieve import Retriever, load_docs
from .route import route
from .schemas import Classification, Draft, GuardrailCheck, Outcome, Retrieval, RouteDecision, Ticket, Validation


class State(TypedDict, total=False):
    ticket: Ticket
    classification: Classification
    retrieval: Retrieval
    route: RouteDecision
    draft: Draft
    validation: Validation


class Pipeline:
    def __init__(self, config=settings, classifier=None, retriever=None, generator=None, store=None, policy=None):
        self.config = config
        self.policy = policy if policy is not None else load_policy(config.policy_path)
        self.classifier = classifier if classifier is not None else TicketClassifier.load(config.model_dir)
        self.retriever = retriever if retriever is not None else Retriever(load_docs(config.data_dir / "documentation.json"), self.policy,
                                                                         use_dense=config.dense_retrieval_enabled,
                                                                         chroma_path=config.chroma_path,
                                                                         readonly_index=config.readonly_dense_path)
        self.generator = generator if generator is not None else Generator(config)
        self.store = store if store is not None else DecisionStore(config.decision_db, config.database_url)
        graph = StateGraph(State)
        graph.add_node("classify", lambda s: {"classification": self.classifier.classify(s["ticket"], self.policy["always_escalate_intents"])})
        graph.add_node("retrieve", lambda s: {"retrieval": self.retriever.search(s["ticket"].text, s["classification"].intent)})
        graph.add_node("route", lambda s: {"route": route(s["ticket"], s["classification"], s["retrieval"], self.policy,
                                                         self.config.kill_switch_active())})
        graph.add_node("generate", lambda s: {"draft": self.generator.generate(s["ticket"], s["retrieval"])})
        graph.add_node("validate", lambda s: {"validation": validate(s["ticket"], s["draft"], s["retrieval"])})
        graph.set_entry_point("classify")
        graph.add_edge("classify", "retrieve")
        graph.add_edge("retrieve", "route")
        graph.add_conditional_edges("route", lambda s: "generate" if s["route"].action == "auto_respond" else "end",
                                    {"generate": "generate", "end": END})
        graph.add_edge("generate", "validate")
        graph.add_edge("validate", END)
        self.graph = graph.compile()

    def process(self, record: Any, index: int = 0, run_id: str | None = None) -> Outcome:
        started = time.perf_counter()
        ticket = normalise(record, index)
        run_id = run_id or str(uuid.uuid4())
        outcome = Outcome(run_id=run_id, decision_id=str(uuid.uuid4()), ticket_id=ticket.ticket_id,
                          channel=ticket.channel, action="escalate", reason="Processing failed safely.",
                          received_at=ticket.received_at.isoformat() if ticket.received_at else None)
        try:
            state = self.graph.invoke({"ticket": ticket}, {"recursion_limit": 12})
            outcome.classification, outcome.retrieval = state["classification"], state["retrieval"]
            outcome.route = state["route"]
            outcome.reason = state["route"].reason
            outcome.draft, outcome.validation = state.get("draft"), state.get("validation")
            if outcome.route.action == "block":
                outcome.blocked = True
                outcome.validation = preflight(ticket)
            if outcome.draft:
                if not outcome.draft.can_answer:
                    outcome.reason = outcome.draft.uncertainty or outcome.draft.error or "The evidence does not support a complete answer."
                elif outcome.validation and outcome.validation.passed:
                    outcome.action, outcome.response = "auto_respond", outcome.draft.answer
                    cited = set(outcome.draft.citations)
                    outcome.citations = [{"chunk_id": p.chunk_id, "doc_id": p.doc_id, "title": p.title, "text": p.text}
                                         for p in outcome.retrieval.passages if p.chunk_id in cited]
                else:
                    outcome.blocked = True
                    outcome.reason = "Reply blocked: " + ", ".join(c.name for c in outcome.validation.checks if c.status == "fail")
        except Exception as exc:
            # Never include exception messages which may contain provider payloads or secrets.
            outcome.error = type(exc).__name__
            outcome.reason = "A processing dependency failed; a support agent must review this ticket."
        # Recheck after generation: disabling automation covers an in-flight draft too.
        if self.config.kill_switch_active():
            outcome.action, outcome.response, outcome.citations = "escalate", "", []
            outcome.reason = "Automatic replies disabled before release."
        if outcome.action != "auto_respond":
            outcome.handoff = {"summary": ticket.text[:800], "reason": outcome.reason,
                               "uncertainty": outcome.draft.uncertainty if outcome.draft else outcome.reason,
                               "intent": outcome.classification.intent if outcome.classification else "unclear_request",
                               "urgency": outcome.classification.urgency if outcome.classification else "high",
                               "sources": [p.model_dump() for p in outcome.retrieval.passages] if outcome.retrieval else [],
                               "draft": outcome.draft.answer if outcome.draft else "",
                               "ingest_warnings": ticket.ingest_warnings}
        outcome.latency_ms = round((time.perf_counter() - started) * 1000, 3)
        outcome.processed_at = datetime.now(timezone.utc).isoformat()
        # Deliberately outside the exception handler: a log write failure must abort release (FR-07).
        self.store.write(ticket, outcome, self.policy["version"], getattr(self.generator, "prompt_hash", ""))
        outcome.latency_ms = round((time.perf_counter() - started) * 1000, 3)
        DECISIONS.labels(outcome.action).inc()
        LATENCY.observe((time.perf_counter() - started))
        if outcome.blocked and outcome.validation:
            for c in outcome.validation.checks:
                if c.status == "fail":
                    BLOCKS.labels(c.name).inc()
        return outcome
