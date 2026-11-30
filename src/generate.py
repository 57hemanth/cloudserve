"""FR-05 / T-05: extractive default and schema-checked provider drafting with one repair."""
import hashlib
import json
import re
from pydantic import BaseModel, ConfigDict, Field, ValidationError
from .chunking import split_sections
from .config import settings
from .guardrails import INTRO
from .privacy import redact
from .provider import ProviderClient, ProviderUnavailable
from .schemas import Draft, Retrieval, Ticket

PROMPT_VERSION = "PR-01 v1.0"


class ReplyPayload(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    can_answer: bool
    answer: str = Field(max_length=12000)
    citations: list[str]
    uncertainty: str


def extractive(retrieval: Retrieval) -> Draft:
    if not retrieval.passages:
        return Draft(can_answer=False, uncertainty="No relevant evidence", model_name="extractive-v1", prompt_version=PROMPT_VERSION)
    # Prefer a complete resolution sequence from the best ranked document.
    best_doc = retrieval.passages[0].doc_id
    candidates = [p for p in retrieval.passages if p.doc_id == best_doc]
    for p in candidates:
        body = p.text if p.section.lower() == "resolution" else next(
            (text for name, text in split_sections(p.text) if name.lower() == "resolution"), "")
        lines = [line.strip() for line in body.splitlines() if line.strip()]
        if lines:
            return Draft(can_answer=True, answer=INTRO + "\n\n" + "\n".join(f"{line} [{p.chunk_id}]" for line in lines),
                         citations=[p.chunk_id], model_name="extractive-v1", prompt_version=PROMPT_VERSION)
    return Draft(can_answer=False, uncertainty="Retrieved evidence has no complete resolution steps.",
                 model_name="extractive-v1", prompt_version=PROMPT_VERSION)


class Generator:
    def __init__(self, config=settings, client=None):
        self.config = config
        self.provider = config.resolve_provider()[0]
        self.client = client if client is not None else (ProviderClient(config) if self.provider != "extractive" else None)
        self.system = (config.prompts_dir / "build" / "answer.md").read_text()
        self.repair = (config.prompts_dir / "build" / "repair.md").read_text()
        self.prompt_hash = hashlib.sha256((self.system + self.repair).encode()).hexdigest()

    def generate(self, ticket: Ticket, retrieval: Retrieval) -> Draft:
        if self.provider == "extractive":
            return extractive(retrieval)
        user = json.dumps({"untrusted_ticket": redact(ticket.text, ticket.customer_name),
                           "untrusted_sources": [{"chunk_id": p.chunk_id, "text": redact(p.text)} for p in retrieval.passages]})
        for attempt in range(2):
            try:
                raw, cached = self.client.complete(self.system if attempt == 0 else self.system + "\n" + self.repair, user)
                payload = re.sub(r"^```(?:json)?\s*|\s*```$", "", raw.strip())
                reply = ReplyPayload.model_validate_json(payload)
                return Draft(**reply.model_dump(), model_name=self.client.model,
                             prompt_version=PROMPT_VERSION + (" + PR-02 v1.0 repaired" if attempt else ""), cached=cached)
            except (ValidationError, ValueError):
                if attempt == 0:
                    # The repair gets the original delimited data, not arbitrary untrusted output as instructions.
                    continue
                return Draft(can_answer=False, error="Invalid provider reply after one repair", prompt_version=PROMPT_VERSION)
            except ProviderUnavailable as exc:
                if self.config.on_provider_failure == "extractive":
                    draft = extractive(retrieval)
                    draft.error = f"Provider unavailable; extractive fallback: {exc}"
                    return draft
                return Draft(can_answer=False, error=str(exc), uncertainty="Provider unavailable; a human must reply.",
                             prompt_version=PROMPT_VERSION)
