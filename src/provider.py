"""FR-05 / NFR-01: bounded OpenAI-compatible read client, cache, rate limit and circuit breaker."""
import hashlib
import json
import sqlite3
import threading
import time
import httpx
from .config import settings
from .privacy import findings


class ProviderUnavailable(RuntimeError):
    pass


class ProviderClient:
    def __init__(self, config=settings, transport=None, sleep=time.sleep, clock=time.monotonic):
        self.config = config
        self.provider, self.base_url, self.key, self.model = config.resolve_provider()
        self.sleep, self.clock = sleep, clock
        self.transport = transport
        self.lock = threading.Lock()
        self.last_request = -float("inf")
        self.failures, self.open_until = 0, 0.0
        self.path = config.llm_cache_db
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self._db() as db:
            db.execute("CREATE TABLE IF NOT EXISTS cache (key TEXT PRIMARY KEY, response TEXT NOT NULL)")

    def _db(self):
        return sqlite3.connect(self.path, timeout=10)

    def complete(self, system: str, user: str) -> tuple[str, bool]:
        cache_key = hashlib.sha256(json.dumps([self.base_url, self.model, system, user, self.config.llm_max_tokens]).encode()).hexdigest()
        if self.config.llm_cache_enabled:
            with self._db() as db:
                hit = db.execute("SELECT response FROM cache WHERE key=?", (cache_key,)).fetchone()
            if hit:
                return hit[0], True
        if self.provider == "extractive" or not self.base_url:
            raise ProviderUnavailable("No external provider configured")
        if self.clock() < self.open_until:
            raise ProviderUnavailable("Provider circuit is open")
        headers = {"Authorization": f"Bearer {self.key}"} if self.key else {}
        error = "provider unavailable"
        for attempt in range(max(0, min(self.config.llm_max_retries, 4)) + 1):
            with self.lock:
                delay = 60 / max(1, self.config.llm_rpm) - (self.clock() - self.last_request)
                if delay > 0:
                    self.sleep(delay)
                self.last_request = self.clock()
            try:
                with httpx.Client(timeout=self.config.llm_timeout_s, transport=self.transport) as client:
                    res = client.post(self.base_url + "/chat/completions", headers=headers,
                                      json={"model": self.model, "temperature": 0, "max_tokens": self.config.llm_max_tokens,
                                            "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
                                            "response_format": {"type": "json_object"}})
                if res.status_code == 429 or res.status_code >= 500:
                    error = f"provider HTTP {res.status_code}"
                    retry_after = min(5.0, max(0.0, float(res.headers.get("Retry-After", 0)))) if res.headers.get("Retry-After", "").replace('.', '', 1).isdigit() else 0
                    if attempt < min(self.config.llm_max_retries, 4):
                        self.sleep(max(retry_after, min(2 ** attempt, 5)))
                        continue
                    break
                res.raise_for_status()
                content = res.json()["choices"][0]["message"]["content"]
                if not isinstance(content, str):
                    raise ValueError("Provider returned non-text content")
                if self.config.llm_cache_enabled and not findings(content):
                    with self._db() as db:
                        db.execute("INSERT OR REPLACE INTO cache VALUES (?,?)", (cache_key, content))
                self.failures = 0
                return content, False
            except (httpx.TimeoutException, httpx.NetworkError):
                error = "provider timeout or network failure"
                if attempt < min(self.config.llm_max_retries, 4):
                    self.sleep(min(2 ** attempt, 5))
                    continue
            except (httpx.HTTPStatusError, ValueError, KeyError, IndexError):
                error = "provider rejected request or returned invalid envelope"
                break
        self.failures += 1
        if self.failures >= max(1, self.config.circuit_failures):
            self.open_until = self.clock() + self.config.circuit_cooldown_s
        raise ProviderUnavailable(error)
