"""OpenRouter client, fake client, and the real-call cap."""

from __future__ import annotations

import hashlib
import json
import re
import time
from dataclasses import dataclass
from pathlib import Path

from openai import APIConnectionError, APIStatusError, APITimeoutError, OpenAI


class BudgetExhausted(RuntimeError):
    pass


class LLMCallError(RuntimeError):
    pass


@dataclass
class LLMResult:
    text: str
    model: str
    real: bool


def _message_text(message: object) -> str:
    content = getattr(message, "content", None) or ""
    if content:
        return str(content)
    reasoning = getattr(message, "reasoning", None)
    return str(reasoning or "")


class Budget:
    def __init__(self, cap: int) -> None:
        self.cap = cap
        self.real_calls = 0

    def before_call(self) -> None:
        if self.real_calls >= self.cap:
            raise BudgetExhausted(f"real call cap {self.cap} reached")

    def after_call(self) -> None:
        self.real_calls += 1


class FakeLLM:
    """Deterministic stand-in. Counts zero real calls. Schema-valid per role."""

    def __init__(self) -> None:
        self.seen: list[str] = []
        self.call_count = 0

    def chat(
        self,
        messages: list[dict],
        *,
        model: str,
        max_tokens: int,
        role: str,
        temperature: float,
        fallbacks: list[str] | None = None,
    ) -> LLMResult:
        del model, max_tokens, temperature, fallbacks
        self.seen.append(role)
        self.call_count += 1
        user = messages[-1]["content"] if messages else ""
        if role == "judge":
            return LLMResult(text="yes", model="fake-judge", real=False)
        if role == "write":
            if "Consolidate the facts" in user or "higher-level notes" in user:
                return LLMResult(
                    text='{"notes":[{"text":"User has several recorded preferences and events."}]}',
                    model="fake-writer",
                    real=False,
                )
            if "Summarize the session" in user:
                return LLMResult(text="2023-01-01: Fake summary of the session.", model="fake-writer", real=False)
            if "ADD / UPDATE / DELETE" in user or "manage a memory of facts" in user:
                return LLMResult(
                    text='{"ops":[{"new":0,"op":"ADD","id":null,"text":null}]}',
                    model="fake-writer",
                    real=False,
                )
            if "<session id=" in user:
                # batched extraction: invent empty-but-valid sessions map from ids in prompt
                ids = re.findall(r'<session id="([^"]+)"', user)
                sessions = {sid: {"facts": [{"text": f"Fake fact for {sid}.", "turns": [0], "event_date": None, "entities": ["user"]}]} for sid in ids}
                return LLMResult(text=json.dumps({"sessions": sessions}), model="fake-writer", real=False)
            return LLMResult(
                text='{"facts":[{"text":"User mentioned a fake detail.","turns":[0],"event_date":null,"entities":["user"]}]}',
                model="fake-writer",
                real=False,
            )
        if role == "query":
            if "JSON list of 3 strings" in user:
                return LLMResult(text='["q1","q2","q3"]', model="fake-query", real=False)
            if "JSON list of strings" in user:
                return LLMResult(text='["subquery a","subquery b"]', model="fake-query", real=False)
            if "start" in user and "end" in user:
                return LLMResult(text='{"start":null,"end":null}', model="fake-query", real=False)
            if "Copy only the records" in user:
                return LLMResult(text=user.split("<memory>")[-1].split("</memory>")[0].strip() or "none", model="fake-query", real=False)
            if "2-3 sentences" in user:
                return LLMResult(text="I once said a plausible fake answer in chat.", model="fake-query", real=False)
            return LLMResult(text="fake search query", model="fake-query", real=False)
        return LLMResult(text="ANSWER: fake\nEVIDENCE: none\nCONFIDENCE: 0.5", model="fake-reader", real=False)


class OpenRouterLLM:
    def __init__(self, *, api_key: str, budget: Budget, temperature: float, cache_dir: Path | None = None) -> None:
        if not api_key:
            raise LLMCallError("OPENROUTER_API_KEY is not set")
        self.budget = budget
        self.temperature = temperature
        self.cache_dir = cache_dir
        if cache_dir is not None:
            cache_dir.mkdir(parents=True, exist_ok=True)
        self.cache_hits = 0
        self.client = OpenAI(
            base_url="https://openrouter.ai/api/v1",
            api_key=api_key,
            timeout=180.0,
            max_retries=0,
        )

    def _cache_path(self, *, model: str, role: str, messages: list[dict], max_tokens: int, temperature: float) -> Path | None:
        if self.cache_dir is None:
            return None
        blob = json.dumps({"model": model, "role": role, "messages": messages, "max_tokens": max_tokens, "temperature": temperature}, sort_keys=True)
        digest = hashlib.sha256(blob.encode("utf-8")).hexdigest()
        # role and first 8 of hash keep directories shallow but partitioned
        return self.cache_dir / role / f"{digest}.json"

    def chat(
        self,
        messages: list[dict],
        *,
        model: str,
        max_tokens: int,
        role: str,
        temperature: float | None = None,
        fallbacks: list[str] | None = None,
    ) -> LLMResult:
        temp = self.temperature if temperature is None else temperature
        models = [model, *(fallbacks or [])]
        last_error: Exception | None = None
        for candidate in models:
            # Cache write/query only. Reader and judge must hit the API every Gate-1 run
            # so accuracy is not a replay of another architecture's answers.
            use_cache = role in {"write", "query"}
            cache_path = (
                self._cache_path(model=candidate, role=role, messages=messages, max_tokens=max_tokens, temperature=temp)
                if use_cache
                else None
            )
            if cache_path is not None and cache_path.exists():
                data = json.loads(cache_path.read_text(encoding="utf-8"))
                self.cache_hits += 1
                return LLMResult(text=data["text"], model=data.get("model") or candidate, real=False)
            try:
                result = self._call(candidate, messages, max_tokens, temp)
                if cache_path is not None:
                    cache_path.parent.mkdir(parents=True, exist_ok=True)
                    cache_path.write_text(json.dumps({"text": result.text, "model": result.model}), encoding="utf-8")
                return result
            except LLMCallError as exc:
                last_error = exc
                if not _fallbackable(exc):
                    raise
        raise LLMCallError(f"all models failed: {last_error}")

    def _call(self, model: str, messages: list[dict], max_tokens: int, temperature: float) -> LLMResult:
        delay = 1.0
        last: Exception | None = None
        for _attempt in range(8):
            self.budget.before_call()
            try:
                response = self._create(model, messages, max_tokens, temperature, reasoning=True)
            except (APITimeoutError, APIConnectionError) as exc:
                last = exc
                time.sleep(delay)
                delay *= 2
                continue
            except APIStatusError as exc:
                if _daily_limit(exc):
                    raise BudgetExhausted(str(exc)) from exc
                if exc.status_code in {401, 402, 403, 404}:
                    raise LLMCallError(str(exc)) from exc
                if exc.status_code == 400 and "reasoning" in str(exc).lower():
                    try:
                        response = self._create(model, messages, max_tokens, temperature, reasoning=False)
                    except APIStatusError as again:
                        raise LLMCallError(str(again)) from again
                elif exc.status_code == 429 or exc.status_code >= 500:
                    last = exc
                    # Free OpenRouter pools often need a longer cool-down than 1s.
                    wait = max(delay, 8.0) if "free-models-per-min" in str(exc).lower() else delay
                    time.sleep(wait)
                    delay = min(delay * 2, 60.0)
                    continue
                else:
                    raise LLMCallError(str(exc)) from exc
            self.budget.after_call()
            choice = response.choices[0].message
            used = getattr(response, "model", None) or model
            return LLMResult(text=_message_text(choice), model=str(used), real=True)
        raise LLMCallError(str(last))

    def _create(self, model: str, messages: list[dict], max_tokens: int, temperature: float, *, reasoning: bool):
        kwargs: dict = {
            "model": model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
            "seed": 0,
        }
        if reasoning:
            kwargs["extra_body"] = {"reasoning": {"enabled": False}}
        return self.client.chat.completions.create(**kwargs)


def _daily_limit(exc: APIStatusError) -> bool:
    if exc.status_code != 429:
        return False
    text = str(exc).lower()
    # Per-minute free-pool limits are retried. Only hard daily / credit caps stop the run.
    if "free-models-per-min" in text or "per-min" in text or "per minute" in text:
        return False
    return "daily" in text or "quota" in text or "credits" in text


def _fallbackable(exc: LLMCallError) -> bool:
    text = str(exc).lower()
    return any(token in text for token in ("401", "402", "403", "404", "timeout", "connection", "429"))
