"""Runtime configuration, read once from the environment (and .env if present).

Every value has a safe default so the system starts from a clean checkout with
nothing but `cp .env.example .env`. No credential is ever hardcoded here.
"""
from __future__ import annotations

import json
import math
import os
from dataclasses import dataclass, field
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env", override=False)


def _env(name: str, default: str = "") -> str:
    return os.getenv(name, default).strip()


def _float(name: str, default: float) -> float:
    try:
        value = float(_env(name, str(default)))
        return value if math.isfinite(value) else default
    except ValueError:
        return default


def _int(name: str, default: int) -> int:
    try:
        return int(_env(name, str(default)))
    except ValueError:
        return default


def _bool(name: str, default: bool) -> bool:
    raw = _env(name, "true" if default else "false").lower()
    return raw in {"1", "true", "yes", "on"}


def _path(name: str, default: str) -> Path:
    p = Path(_env(name, default))
    return p if p.is_absolute() else (ROOT / p).resolve()


PROVIDERS = {
    "gemini": ("https://generativelanguage.googleapis.com/v1beta/openai", "GEMINI_API_KEY", "GEMINI_MODEL", "gemini-3.5-flash-lite"),
    "groq": ("https://api.groq.com/openai/v1", "GROQ_API_KEY", "GROQ_MODEL", "llama-3.1-8b-instant"),
    "openrouter": (
        "https://openrouter.ai/api/v1",
        "OPENROUTER_API_KEY",
        "OPENROUTER_MODEL",
        "meta-llama/llama-3.3-70b-instruct:free",
    ),
    "openai_compatible": ("", "LLM_API_KEY", "LLM_MODEL", "llama3.1:8b"),
}


@dataclass
class Settings:
    public_tickets_enabled: bool = field(default_factory=lambda: _bool('PUBLIC_TICKETS_ENABLED',False))
    public_daily_limit: int = field(default_factory=lambda: _int('PUBLIC_DAILY_LIMIT',50))
    public_minute_limit: int = field(default_factory=lambda: _int('PUBLIC_MINUTE_LIMIT',6))
    database_url: str = field(default_factory=lambda: _env('DATABASE_URL'))
    readonly_dense_path: Path | None = None
    # paths
    data_dir: Path = field(default_factory=lambda: _path("DATA_DIR", "data"))
    storage_dir: Path = field(default_factory=lambda: _path("STORAGE_DIR", "storage"))
    chroma_path: Path = field(default_factory=lambda: _path("CHROMA_PATH", "storage/chroma"))
    decision_db: Path = field(default_factory=lambda: _path("DECISION_DB_PATH", "storage/decisions.db"))
    llm_cache_db: Path = field(default_factory=lambda: _path("LLM_CACHE_PATH", "storage/llm_cache.db"))
    model_dir: Path = field(default_factory=lambda: _path("MODEL_DIR", "storage/models"))
    policy_path: Path = field(default_factory=lambda: _path("ROUTING_POLICY_PATH", "config/routing_policy.json"))
    prompts_dir: Path = field(default_factory=lambda: _path("PROMPTS_DIR", "prompts"))
    kill_switch_file: Path = field(default_factory=lambda: _path("KILL_SWITCH_FILE", "storage/KILL_SWITCH"))

    # model provider
    llm_provider: str = field(default_factory=lambda: _env("LLM_PROVIDER", "auto").lower())
    llm_base_url: str = field(default_factory=lambda: _env("LLM_BASE_URL", ""))
    llm_timeout_s: float = field(default_factory=lambda: _float("LLM_TIMEOUT_SECONDS", 20.0))
    llm_max_retries: int = field(default_factory=lambda: _int("LLM_MAX_RETRIES", 3))
    llm_rpm: int = field(default_factory=lambda: _int("LLM_REQUESTS_PER_MINUTE", 25))
    llm_max_tokens: int = field(default_factory=lambda: _int("LLM_MAX_TOKENS", 600))
    llm_cache_enabled: bool = field(default_factory=lambda: _bool("LLM_CACHE_ENABLED", True))
    circuit_failures: int = field(default_factory=lambda: _int("CIRCUIT_BREAKER_FAILURES", 4))
    circuit_cooldown_s: float = field(default_factory=lambda: _float("CIRCUIT_BREAKER_COOLDOWN_SECONDS", 60.0))
    on_provider_failure: str = field(default_factory=lambda: _env("ON_PROVIDER_FAILURE", "escalate").lower())

    # embeddings / retrieval
    embedding_model: str = field(default_factory=lambda: _env("EMBEDDING_MODEL", "all-MiniLM-L6-v2"))
    retrieval_top_k: int = field(default_factory=lambda: _int("RETRIEVAL_TOP_K", 5))
    dense_retrieval_enabled: bool = field(default_factory=lambda: _bool("DENSE_RETRIEVAL_ENABLED", True))

    # behaviour switches
    auto_respond_enabled: bool = field(default_factory=lambda: _bool("AUTO_RESPOND_ENABLED", True))
    admin_token: str = field(default_factory=lambda: _env("ADMIN_TOKEN", ""))
    log_level: str = field(default_factory=lambda: _env("LOG_LEVEL", "INFO"))
    api_host: str = field(default_factory=lambda: _env("API_HOST", "127.0.0.1"))
    api_port: int = field(default_factory=lambda: _int("API_PORT", 8000))

    # optional override of the data-derived threshold (blank = use routing_policy.json)
    confidence_threshold_override: str = field(default_factory=lambda: _env("CONFIDENCE_THRESHOLD", ""))

    def resolve_provider(self) -> tuple[str, str, str, str]:
        """Return (provider, base_url, api_key, model). provider may be 'extractive'."""
        name = self.llm_provider
        if name == "auto":
            if _env("GEMINI_API_KEY"):
                name = "gemini"
            elif _env("GROQ_API_KEY"):
                name = "groq"
            elif _env("OPENROUTER_API_KEY"):
                name = "openrouter"
            elif _env("LLM_BASE_URL"):
                name = "openai_compatible"
            else:
                name = "extractive"
        if name in {"extractive", "none", "offline"}:
            return "extractive", "", "", "extractive-v1"
        if name not in PROVIDERS:
            raise ValueError(f"Unknown LLM_PROVIDER '{name}'")
        base, key_var, model_var, default_model = PROVIDERS[name]
        base = self.llm_base_url or base
        model = _env(model_var) or _env("MODEL_NAME") or default_model
        return name, base.rstrip("/"), _env(key_var), model

    def kill_switch_active(self) -> bool:
        """Checked per ticket, so it takes effect without a restart or deployment."""
        if self.database_url:
            from .database import connect
            with connect(self.decision_db,self.database_url) as db:
                row=db.execute("SELECT value FROM operational_settings WHERE key='automation_enabled'").fetchone()
            return not self.auto_respond_enabled or (row is not None and row[0]!='true')
        return (not self.auto_respond_enabled) or self.kill_switch_file.exists()

    def ensure_dirs(self) -> None:
        for p in (self.storage_dir, self.chroma_path, self.model_dir, self.decision_db.parent):
            p.mkdir(parents=True, exist_ok=True)


settings = Settings()


def load_policy(path: Path | None = None) -> dict:
    """The routing policy is a committed, data-derived artefact (scripts/build_policy.py)."""
    p = path or settings.policy_path
    policy = json.loads(p.read_text())
    if settings.confidence_threshold_override:
        try:
            value = float(settings.confidence_threshold_override)
            if not math.isfinite(value) or not 0.5 <= value <= 1.01:
                raise ValueError("Confidence threshold must be finite and between 0.5 and 1.01")
            policy["confidence_threshold"] = value
            policy["threshold_source"] = "CONFIDENCE_THRESHOLD environment override"
        except ValueError:
            raise ValueError("Invalid CONFIDENCE_THRESHOLD; refusing to weaken routing") from None
    value = float(policy["confidence_threshold"])
    if not math.isfinite(value) or not 0.5 <= value <= 1.01:
        raise ValueError("Policy confidence threshold is invalid")
    return policy
