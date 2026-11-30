"""OpenRouter client, fake client, and the real-call cap."""

from __future__ import annotations

import hashlib
import json
import os
import re
import time
from dataclasses import dataclass
from pathlib import Path

from openai import APIConnectionError, APIStatusError, APITimeoutError, OpenAI

CACHE_SCHEMA = 2
PROMPT_VERSION_DEFAULT = "v1"
# OpenRouter free tier is ~20 req/min shared across free models. Stay under it.
_FREE_MIN_INTERVAL_S = 3.5
_FREE_LAST_CALL_AT = 0.0


class BudgetExhausted(RuntimeError):
    pass


class LLMCallError(RuntimeError):
    pass


class ReplayMiss(RuntimeError):
    """Raised when LME_REPLAY=1 and the cache has no entry. Never hits the network."""


@dataclass
class LLMResult:
    text: str
    model: str
    real: bool
    finish_reason: str = "stop"
    cached: bool = False
    max_tokens: int = 0
    role: str = ""
    tokens_in: int | None = None
    tokens_out: int | None = None
    latency_ms: float | None = None
    # s14 V4: fields below are additive; old call sites ignore them.
    reasoning_tokens: int | None = None
    raw_usage: dict | None = None
    provider: str | None = None
    attempts: int = 1
    text_source: str = "content"
    reasoning_body_dropped: bool = False
    reasoning_requested: str = "off"
    flags: tuple = ()


@dataclass
class CallRecord:
    role: str
    model: str
    max_tokens: int
    finish_reason: str
    text: str
    cached: bool
    real: bool
    seed: int | None = None
    tokens_in: int | None = None
    tokens_out: int | None = None
    latency_ms: float | None = None
    reasoning_tokens: int | None = None
    raw_usage: dict | None = None
    provider: str | None = None
    attempts: int = 1
    text_source: str = "content"
    reasoning_body_dropped: bool = False
    reasoning_requested: str = "off"
    flags: tuple = ()


# s14: roles that spend quota. extract/agent/chain/topic are new (s14 methods).
ROLES = ("write", "query", "read", "judge", "extract", "agent", "chain", "topic")
# Roles served from cache only under LME_REPLAY=1 (the "gate stays live" rule). write/query
# keep the older rule of always reading from cache.
_GATED_ROLES = frozenset({"read", "judge", "extract", "agent", "chain", "topic"})


def _zero_by_role() -> dict:
    return {role: 0 for role in ROLES}


class Budget:
    def __init__(self, cap: int) -> None:
        self.cap = cap
        self.real_calls = 0
        self.real_calls_by_role = _zero_by_role()
        # s14 O6: every HTTP request sent (usable or not) vs. usable calls above.
        self.attempts = 0
        self.attempts_429 = 0

    def before_call(self) -> None:
        if self.real_calls >= self.cap:
            raise BudgetExhausted(f"real call cap {self.cap} reached")

    def after_call(self, role: str = "") -> None:
        self.real_calls += 1
        if role in self.real_calls_by_role:
            self.real_calls_by_role[role] += 1


def _message_text(message: object) -> str:
    content = getattr(message, "content", None) or ""
    if content:
        return str(content)
    reasoning = getattr(message, "reasoning", None)
    return str(reasoning or "")


def _text_source(message: object) -> str:
    """'content' normally; 'reasoning_fallback' when the answer text is the reasoning field."""
    if getattr(message, "content", None):
        return "content"
    return "reasoning_fallback" if getattr(message, "reasoning", None) else "content"


def _usage_fields(usage: object) -> tuple[int | None, int | None, int | None, dict | None]:
    """(prompt, completion, reasoning, raw). reasoning is None (not 0) when the provider omits it."""
    if usage is None:
        return None, None, None, None
    if hasattr(usage, "model_dump"):
        raw = usage.model_dump()
    elif isinstance(usage, dict):
        raw = dict(usage)
    else:
        raw = {k: getattr(usage, k) for k in ("prompt_tokens", "completion_tokens") if hasattr(usage, k)}
    details = raw.get("completion_tokens_details") or {}
    reasoning = details.get("reasoning_tokens") if isinstance(details, dict) else None
    if reasoning is None:
        reasoning = raw.get("reasoning_tokens")
    tin, tout = raw.get("prompt_tokens"), raw.get("completion_tokens")
    return (
        None if tin is None else int(tin),
        None if tout is None else int(tout),
        None if reasoning is None else int(reasoning),
        raw,
    )


def _provider_of(response: object) -> str | None:
    provider = getattr(response, "provider", None)
    if provider is None:
        extra = getattr(response, "model_extra", None) or {}
        provider = extra.get("provider")
    return None if provider is None else str(provider)


def _parse_json_loose(text: str):
    text = (text or "").strip()
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        match = re.search(r"\{.*\}", text, re.DOTALL) or re.search(r"\[.*\]", text, re.DOTALL)
        if not match:
            return None
        try:
            return json.loads(match.group(0))
        except json.JSONDecodeError:
            return None


def cache_writable(*, role: str, text: str, finish_reason: str) -> bool:
    if finish_reason == "length":
        return False
    if not (text or "").strip():
        return False
    if role == "write" and _parse_json_loose(text) is None:
        return False
    return True


def _reasoning_label(enable_reasoning: bool, omit_body: bool) -> str:
    if omit_body:
        return "omitted"
    return "on" if enable_reasoning else "off"


def attempt_event(
    tag: dict,
    *,
    role: str,
    model_requested: str,
    model_served: str | None,
    ok: bool,
    http_status: int | None,
    attempt: int,
    real_call: bool,
    cached: bool,
    finish_reason: str | None = None,
    latency_ms: float | None = None,
    tokens_in: int | None = None,
    tokens_out: int | None = None,
    reasoning_tokens: int | None = None,
    raw_usage: dict | None = None,
    provider: str | None = None,
    reasoning_requested: str = "off",
    reasoning_body_dropped: bool = False,
    text_source: str = "content",
    flags: tuple = (),
) -> dict:
    """One s14 `calls.jsonl` row (schema: spec/stages/s14-closeout/plan.md section 4)."""
    return {
        "arm": tag.get("arm"),
        "qid": tag.get("qid"),
        "role": role,
        "step": tag.get("step", 0),
        "model_requested": model_requested,
        "model_served": model_served,
        "provider": provider,
        "ok": ok,
        "http_status": http_status,
        "attempt": attempt,
        "real_call": real_call,
        "cached": cached,
        "finish_reason": finish_reason,
        "latency_ms": latency_ms,
        "tokens_in": tokens_in,
        "tokens_out": tokens_out,
        "reasoning_tokens": reasoning_tokens,
        "raw_usage": raw_usage,
        "reasoning_requested": reasoning_requested,
        "reasoning_body_dropped": reasoning_body_dropped,
        "text_source": text_source,
        "flags": list(flags),
    }


class FakeLLM:
    """Deterministic stand-in. Counts zero real calls. Schema-valid per role."""

    def __init__(self) -> None:
        self.seen: list[str] = []
        self.call_count = 0
        self.call_log: list[CallRecord] = []
        self.http_calls = 0
        self.cache_hits = _zero_by_role()
        self.real_calls_by_role = _zero_by_role()
        self.last_max_tokens: dict[str, int] = {}
        self.tag: dict = {}
        self.attempt_events: list[dict] = []

    def chat(
        self,
        messages: list[dict],
        *,
        model: str,
        max_tokens: int,
        role: str,
        temperature: float,
        fallbacks: list[str] | None = None,
        seed: int | None = None,
        prompt_version: str = PROMPT_VERSION_DEFAULT,
        setting: str | None = None,
        enable_reasoning: bool = False,
        reasoning_max_tokens: int = 800,
        timeout_s: float | None = None,
        max_attempts: int | None = None,
    ) -> LLMResult:
        del temperature, fallbacks, prompt_version, setting, enable_reasoning, reasoning_max_tokens
        del timeout_s, max_attempts
        self.seen.append(role)
        self.call_count += 1
        self.last_max_tokens[role] = max_tokens
        user = messages[-1]["content"] if messages else ""
        if role == "judge":
            text, used = self._judge_text(user), "fake-judge"
        elif role == "write":
            text, used = self._write_text(user), "fake-writer"
        elif role == "query":
            text, used = self._query_text(user), "fake-query"
        else:
            text, used = "ANSWER: fake\nEVIDENCE: none\nCONFIDENCE: 0.5", "fake-reader"
        result = LLMResult(
            text=text,
            model=used,
            real=False,
            finish_reason="stop",
            cached=False,
            max_tokens=max_tokens,
            role=role,
            tokens_in=0,
            tokens_out=0,
            latency_ms=0.0,
        )
        self.call_log.append(
            CallRecord(
                role=role,
                model=used,
                max_tokens=max_tokens,
                finish_reason="stop",
                text=text,
                cached=False,
                real=False,
                seed=seed,
                tokens_in=0,
                tokens_out=0,
                latency_ms=0.0,
            )
        )
        self.attempt_events.append(
            attempt_event(
                self.tag,
                role=role,
                model_requested=model,
                model_served=used,
                ok=True,
                http_status=200,
                attempt=1,
                real_call=False,
                cached=False,
                finish_reason="stop",
                latency_ms=0.0,
                tokens_in=0,
                tokens_out=0,
                raw_usage={"prompt_tokens": 0, "completion_tokens": 0},
            )
        )
        return result

    def _judge_text(self, user: str) -> str:
        # Batched judge: one yes/no line per "Item <id>" block.
        ids = re.findall(r"(?m)^Item (\S+)\s*$", user or "")
        if ids:
            lines = []
            for i in ids:
                if i == "guard-no":
                    lines.append(f"{i} no")
                else:
                    lines.append(f"{i} yes")
            return "\n".join(lines)
        return "yes"

    def _write_text(self, user: str) -> str:
        if "Consolidate the facts" in user or "higher-level notes" in user:
            return '{"notes":[{"text":"User has several recorded preferences and events."}]}'
        if "Summarize each period" in user or "<period id=" in user:
            # Keep child snippets so fake period nodes remain somewhat discriminable.
            ids = re.findall(r'<period id="([^"]+)"', user)
            out = {}
            for pid in ids:
                block = user.split(f'<period id="{pid}">', 1)[-1].split("</period>", 1)[0]
                snippet = " ".join(block.split())[:240]
                out[pid] = f"Fake period {pid}: {snippet}" if snippet else f"Fake period summary for {pid}."
            return json.dumps({"periods": out})
        if "Summarize the session" in user or "Summarize each session" in user:
            if "<session id=" in user:
                ids = re.findall(r'<session id="([^"]+)"', user)
                return json.dumps({"sessions": {sid: f"Fake summary for {sid}." for sid in ids}})
            return "2023-01-01: Fake summary of the session."
        if "ADD / UPDATE / DELETE" in user or "manage a memory of facts" in user:
            return '{"ops":[{"new":0,"op":"ADD","id":null,"text":null}]}'
        if "<session id=" in user:
            ids = re.findall(r'<session id="([^"]+)"', user)
            sessions = {
                sid: {
                    "facts": [
                        {
                            "text": f"Fake fact for {sid}.",
                            "turns": [0],
                            "event_date": None,
                            "entities": ["user"],
                            "subject": "user",
                            "attribute": "detail",
                        }
                    ]
                }
                for sid in ids
            }
            return json.dumps({"sessions": sessions})
        return (
            '{"facts":[{"text":"User mentioned a fake detail.","turns":[0],'
            '"event_date":null,"entities":["user"],"subject":"user","attribute":"detail"}]}'
        )

    def _query_text(self, user: str) -> str:
        if "Classify the user question" in user:
            return "single-session-user"
        if "JSON list of 3 strings" in user:
            return '["q1","q2","q3"]'
        if "JSON list of strings" in user:
            return '["subquery a","subquery b"]'
        if "start" in user and "end" in user:
            # Temporal plans: invent a wide window so D-TIME can change retrieval in tests.
            return '{"start":"2020-01-01","end":"2030-12-31"}'
        if "Copy only the records" in user:
            return user.split("<memory>")[-1].split("</memory>")[0].strip() or "none"
        if "2-3 sentences" in user:
            return "I once said a plausible fake answer in chat."
        if "step-back" in user.lower() or "more abstract" in user.lower():
            return "what general facts has the user mentioned?"
        return "fake search query"


class OpenRouterLLM:
    def __init__(
        self,
        *,
        api_key: str,
        budget: Budget,
        temperature: float,
        cache_dir: Path | None = None,
        setting: str | None = None,
        prompt_version: str = PROMPT_VERSION_DEFAULT,
        default_fallbacks: list[str] | None = None,
    ) -> None:
        if not api_key:
            raise LLMCallError("OPENROUTER_API_KEY is not set")
        self.budget = budget
        self.temperature = temperature
        self.setting = setting
        self.prompt_version = prompt_version
        self.cache_dir = cache_dir
        if cache_dir is not None:
            cache_dir.mkdir(parents=True, exist_ok=True)
        self.cache_hits = _zero_by_role()
        self.real_calls_by_role = budget.real_calls_by_role
        self.http_calls = 0
        self.call_log: list[CallRecord] = []
        # s14: set by arm runners ({"arm", "qid", "step"}); copied into every attempt event.
        self.tag: dict = {}
        self.attempt_events: list[dict] = []
        # Applied when chat(..., fallbacks=None) — covers write/query which omit the kwarg.
        self.default_fallbacks = list(default_fallbacks or [])
        # Paid models are opt-in (LME_ALLOW_PAID=1). Default stays on :free routes only.
        self.allow_paid = os.environ.get("LME_ALLOW_PAID", "").strip() in {"1", "true", "yes"}
        if self.allow_paid and os.environ.get("LME_S14") == "1":
            raise LLMCallError("LME_ALLOW_PAID is refused in s14 mode (LME_S14=1): paid calls are never allowed")
        self.client = OpenAI(
            base_url="https://openrouter.ai/api/v1",
            api_key=api_key,
            timeout=120.0,
            max_retries=0,
        )

    def _cache_path(
        self,
        *,
        model: str,
        role: str,
        messages: list[dict],
        max_tokens: int,
        temperature: float,
        prompt_version: str,
        setting: str | None,
        enable_reasoning: bool = False,
        reasoning_max_tokens: int = 0,
    ) -> Path | None:
        if self.cache_dir is None:
            return None
        blob = json.dumps(
            {
                "cache_schema": CACHE_SCHEMA,
                "setting": setting,
                "prompt_version": prompt_version,
                "model": model,
                "role": role,
                "messages": messages,
                "max_tokens": max_tokens,
                "temperature": temperature,
                # s12: reasoning on/off must not share a cache entry with the default off path.
                "enable_reasoning": bool(enable_reasoning),
                "reasoning_max_tokens": int(reasoning_max_tokens) if enable_reasoning else 0,
            },
            sort_keys=True,
        )
        digest = hashlib.sha256(blob.encode("utf-8")).hexdigest()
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
        seed: int | None = None,
        prompt_version: str | None = None,
        setting: str | None = None,
        enable_reasoning: bool = False,
        reasoning_max_tokens: int = 800,
        timeout_s: float | None = None,
        max_attempts: int | None = None,
    ) -> LLMResult:
        temp = self.temperature if temperature is None else temperature
        pver = prompt_version or self.prompt_version
        set_name = setting if setting is not None else self.setting
        replay = os.environ.get("LME_REPLAY") == "1"
        # Gate stays live for read/judge. Replay serves all roles from cache only.
        read_from_cache = role in {"write", "query"} or (replay and role in ROLES)
        # Write all roles so a later replay can hit; gate still does not read gated roles.
        write_to_cache = role in ROLES
        # Explicit fallbacks=... wins; None → client default (writer/query path).
        fb = self.default_fallbacks if fallbacks is None else list(fallbacks)
        models = _filter_models([model, *fb], allow_paid=self.allow_paid)
        if not models:
            raise LLMCallError(
                f"no allowed models for {model!r} (set LME_ALLOW_PAID=1 to use paid fallbacks)"
            )
        last_error: Exception | None = None
        for index, candidate in enumerate(models):
            has_more = index + 1 < len(models)
            cache_path = self._cache_path(
                model=candidate,
                role=role,
                messages=messages,
                max_tokens=max_tokens,
                temperature=temp,
                prompt_version=pver,
                setting=set_name,
                enable_reasoning=enable_reasoning,
                reasoning_max_tokens=reasoning_max_tokens if enable_reasoning else 0,
            )
            if read_from_cache and cache_path is not None and cache_path.exists():
                data = json.loads(cache_path.read_text(encoding="utf-8"))
                self.cache_hits[role] = self.cache_hits.get(role, 0) + 1
                usage = data.get("usage") or {}
                tokens_in = usage.get("prompt_tokens")
                tokens_out = usage.get("completion_tokens")
                extras = data.get("s14") or {}
                result = LLMResult(
                    text=data["text"],
                    model=data.get("model") or candidate,
                    real=False,
                    finish_reason=str(data.get("finish_reason") or "stop"),
                    cached=True,
                    max_tokens=max_tokens,
                    role=role,
                    tokens_in=tokens_in if tokens_in is None else int(tokens_in),
                    tokens_out=tokens_out if tokens_out is None else int(tokens_out),
                    latency_ms=0.0,
                    reasoning_tokens=extras.get("reasoning_tokens"),
                    raw_usage=extras.get("raw_usage"),
                    provider=extras.get("provider"),
                    text_source=extras.get("text_source", "content"),
                    reasoning_body_dropped=bool(extras.get("reasoning_body_dropped", False)),
                    reasoning_requested=extras.get("reasoning_requested", "off"),
                )
                self._log(result, role=role, seed=seed, max_tokens=max_tokens, requested=candidate, http_status=None)
                return result
            if replay and read_from_cache:
                raise ReplayMiss(f"cache miss role={role} model={candidate}")
            try:
                # When a free backup remains, bail after 1–2 timeouts so VL hangs
                # do not burn minutes before ultra:free (global primary/backup rule).
                result = self._call(
                    candidate,
                    messages,
                    max_tokens,
                    temp,
                    seed=seed,
                    role=role,
                    has_more_models=has_more,
                    enable_reasoning=enable_reasoning,
                    reasoning_max_tokens=reasoning_max_tokens,
                    timeout_s=timeout_s,
                    max_attempts=max_attempts,
                )
                result.role = role
                result.max_tokens = max_tokens
                if (
                    write_to_cache
                    and cache_path is not None
                    and cache_writable(role=role, text=result.text, finish_reason=result.finish_reason)
                ):
                    usage_blob = None
                    if result.tokens_in is not None or result.tokens_out is not None:
                        usage_blob = {
                            "prompt_tokens": result.tokens_in,
                            "completion_tokens": result.tokens_out,
                        }
                    cache_path.parent.mkdir(parents=True, exist_ok=True)
                    cache_path.write_text(
                        json.dumps(
                            {
                                "text": result.text,
                                "model": result.model,
                                "finish_reason": result.finish_reason,
                                "prompt_version": pver,
                                "max_tokens": max_tokens,
                                "cache_schema": CACHE_SCHEMA,
                                "setting": set_name,
                                "usage": usage_blob,
                                "s14": {
                                    "reasoning_tokens": result.reasoning_tokens,
                                    "raw_usage": result.raw_usage,
                                    "provider": result.provider,
                                    "text_source": result.text_source,
                                    "reasoning_body_dropped": result.reasoning_body_dropped,
                                    "reasoning_requested": result.reasoning_requested,
                                },
                                "created_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                            }
                        ),
                        encoding="utf-8",
                    )
                self._log(result, role=role, seed=seed, max_tokens=max_tokens, requested=candidate, http_status=200)
                return result
            except LLMCallError as exc:
                last_error = exc
                if not _fallbackable(exc):
                    raise
                if has_more:
                    print(f"llm {candidate} fallbackable: {exc}; try next model", flush=True)
        raise LLMCallError(f"all models failed: {last_error}")

    def _log(
        self,
        result: LLMResult,
        *,
        role: str,
        seed: int | None,
        max_tokens: int,
        requested: str,
        http_status: int | None,
    ) -> None:
        self.call_log.append(
            CallRecord(
                role=role,
                model=result.model,
                max_tokens=max_tokens,
                finish_reason=result.finish_reason,
                text=result.text,
                cached=result.cached,
                real=result.real,
                seed=seed,
                tokens_in=result.tokens_in,
                tokens_out=result.tokens_out,
                latency_ms=result.latency_ms,
                reasoning_tokens=result.reasoning_tokens,
                raw_usage=result.raw_usage,
                provider=result.provider,
                attempts=result.attempts,
                text_source=result.text_source,
                reasoning_body_dropped=result.reasoning_body_dropped,
                reasoning_requested=result.reasoning_requested,
                flags=result.flags,
            )
        )
        self.attempt_events.append(
            attempt_event(
                self.tag,
                role=role,
                model_requested=requested,
                model_served=result.model,
                ok=True,
                http_status=http_status,
                attempt=result.attempts,
                real_call=result.real,
                cached=result.cached,
                finish_reason=result.finish_reason,
                latency_ms=result.latency_ms,
                tokens_in=result.tokens_in,
                tokens_out=result.tokens_out,
                reasoning_tokens=result.reasoning_tokens,
                raw_usage=result.raw_usage,
                provider=result.provider,
                reasoning_requested=result.reasoning_requested,
                reasoning_body_dropped=result.reasoning_body_dropped,
                text_source=result.text_source,
                flags=result.flags,
            )
        )

    def _failed_attempt(
        self, *, role: str, model: str, attempt: int, http_status: int | None, reason: str, enable_reasoning: bool,
        model_served: str | None = None, finish_reason: str | None = None, latency_ms: float | None = None,
        tokens_in: int | None = None, tokens_out: int | None = None, reasoning_tokens: int | None = None,
        raw_usage: dict | None = None, text_source: str = "content", detail: str | None = None,
    ) -> None:
        """Log one HTTP attempt that produced no usable result (transport/status error, or a discarded body).

        s14 audit r1 #2: a discarded body (empty choices, empty/refusal text, reasoning-only/length) still cost a
        request and tokens, so it is logged with its usage and `finish_reason`, never silently retried.
        """
        self.attempt_events.append(
            attempt_event(
                self.tag,
                role=role,
                model_requested=model,
                model_served=model_served,
                ok=False,
                http_status=http_status,
                attempt=attempt,
                real_call=False,
                cached=False,
                finish_reason=finish_reason,
                latency_ms=latency_ms,
                tokens_in=tokens_in,
                tokens_out=tokens_out,
                reasoning_tokens=reasoning_tokens,
                raw_usage=raw_usage,
                reasoning_requested=_reasoning_label(enable_reasoning, False),
                text_source=text_source,
                # detail = truncated provider error text, so 429 bursts vs. daily limits can be told apart later.
                flags=(reason,) + ((f"detail:{detail[:200]}",) if detail else ()),
            )
        )

    def _call(
        self,
        model: str,
        messages: list[dict],
        max_tokens: int,
        temperature: float,
        *,
        seed: int | None,
        role: str = "",
        has_more_models: bool = False,
        enable_reasoning: bool = False,
        reasoning_max_tokens: int = 800,
        timeout_s: float | None = None,
        max_attempts: int | None = None,
    ) -> LLMResult:
        delay = 1.0
        last: Exception | None = None
        body_dropped = False
        # Free routes: stay on the same id and wait out per-min 429s (do not jump to paid).
        # Transport failures with a backup available: short retry then fall through.
        attempts = 10 if ":free" in model else 4
        if max_attempts is not None:
            attempts = max(1, int(max_attempts))
        transport_attempts = 2 if has_more_models else attempts
        # T18: stay on the same free id through per-min 429s (never jump to paid).
        # When another *free* backup remains, bail after a few waits and try it.
        rate_limit_attempts = 3 if (has_more_models and ":free" in model) else attempts
        for _attempt in range(attempts):
            _pace_free_route(model)
            self.budget.before_call()
            started = time.perf_counter()
            self.budget.attempts += 1
            try:
                response = self._create(
                    model,
                    messages,
                    max_tokens,
                    temperature,
                    enable_reasoning=enable_reasoning,
                    reasoning_max_tokens=reasoning_max_tokens,
                    seed=seed,
                    timeout_s=timeout_s,
                )
            except (APITimeoutError, APIConnectionError) as exc:
                last = exc
                self._failed_attempt(
                    role=role, model=model, attempt=_attempt + 1, http_status=None,
                    reason=type(exc).__name__, enable_reasoning=enable_reasoning,
                )
                print(
                    f"llm {model} {type(exc).__name__} attempt={_attempt+1}/{attempts}; sleep {delay:.0f}s",
                    flush=True,
                )
                if _attempt + 1 >= transport_attempts:
                    raise LLMCallError(str(exc)) from exc
                time.sleep(delay)
                delay = min(delay * 2, 30.0)
                continue
            except APIStatusError as exc:
                if exc.status_code == 429:
                    self.budget.attempts_429 += 1
                self._failed_attempt(
                    role=role, model=model, attempt=_attempt + 1, http_status=exc.status_code,
                    reason=f"http_{exc.status_code}", enable_reasoning=enable_reasoning, detail=str(exc),
                )
                if _daily_limit(exc):
                    raise BudgetExhausted(str(exc)) from exc
                if exc.status_code in {401, 402, 403, 404}:
                    raise LLMCallError(str(exc)) from exc
                if exc.status_code == 400 and "reasoning" in str(exc).lower():
                    # Model rejects the reasoning payload — omit extra_body entirely.
                    # s14 O4: this used to be silent; the result now carries reasoning_body_dropped.
                    body_dropped = True
                    self.budget.attempts += 1
                    try:
                        response = self._create(
                            model,
                            messages,
                            max_tokens,
                            temperature,
                            enable_reasoning=False,
                            reasoning_max_tokens=0,
                            seed=seed,
                            omit_reasoning_body=True,
                            timeout_s=timeout_s,
                        )
                    except APIStatusError as again:
                        if again.status_code == 429:
                            self.budget.attempts_429 += 1
                        self._failed_attempt(
                            role=role, model=model, attempt=_attempt + 1, http_status=again.status_code,
                            reason=f"http_{again.status_code}_after_reasoning_drop", enable_reasoning=False,
                        )
                        raise LLMCallError(str(again)) from again
                elif exc.status_code == 429 or exc.status_code >= 500:
                    last = exc
                    # T18: per-minute free 429 → wait on the same model, never switch to paid.
                    text = str(exc).lower()
                    if (
                        "free-models-per-min" in text
                        or "per-min" in text
                        or "per minute" in text
                        or (":free" in model and "429" in text)
                        or (":free" in model and "rate" in text)
                    ):
                        wait = 65.0 if ":free" in model else max(delay, 8.0)
                    elif ":free" in model:
                        wait = max(delay, 20.0)  # generic free-route 429 / provider blip
                    else:
                        wait = max(delay, 8.0)
                    print(f"llm {model} HTTP {exc.status_code}; wait {wait:.0f}s (attempt {_attempt+1}/{attempts})", flush=True)
                    if _attempt + 1 >= rate_limit_attempts:
                        raise LLMCallError(
                            f"free-route-exhausted on {model} after {_attempt+1} rate-limited attempts"
                        ) from exc
                    time.sleep(wait)
                    delay = min(delay * 2, 60.0)
                    continue
                else:
                    raise LLMCallError(str(exc)) from exc
            latency_ms = (time.perf_counter() - started) * 1000.0
            choices = getattr(response, "choices", None) or []
            if not choices:
                self._failed_attempt(role=role, model=model, attempt=_attempt + 1, http_status=200, reason="discarded:empty_choices",
                                     enable_reasoning=enable_reasoning, latency_ms=latency_ms)
                last = LLMCallError(f"empty choices from {model}")
                if _attempt + 1 >= transport_attempts:
                    raise last
                time.sleep(delay)
                delay = min(delay * 2, 30.0)
                continue
            choice = choices[0]
            message = choice.message
            used = getattr(response, "model", None) or model
            finish = getattr(choice, "finish_reason", None) or "stop"
            usage = getattr(response, "usage", None)
            tokens_in, tokens_out, reasoning_tokens, raw_usage = _usage_fields(usage)
            text = _message_text(message)
            text_source = _text_source(message)
            # Empty / refusal body: short retry, then fall through to ultra when available.
            if not (text or "").strip() or _looks_like_refusal(text):
                self._failed_attempt(role=role, model=model, attempt=_attempt + 1, http_status=200, reason="discarded:empty_or_refusal",
                                     enable_reasoning=enable_reasoning, model_served=str(used), finish_reason=str(finish),
                                     latency_ms=latency_ms, tokens_in=tokens_in, tokens_out=tokens_out,
                                     reasoning_tokens=reasoning_tokens, raw_usage=raw_usage, text_source=text_source)
                last = LLMCallError(f"empty/refused response from {model}")
                print(
                    f"llm {model} empty/refused attempt={_attempt+1}/{attempts}; "
                    f"{'fallback next' if has_more_models and _attempt + 1 >= transport_attempts else 'retry'}",
                    flush=True,
                )
                if _attempt + 1 >= transport_attempts:
                    raise last
                time.sleep(delay)
                delay = min(delay * 2, 30.0)
                continue
            # Reader: truncated reasoning-only body — retry; with a free backup, fall through sooner.
            # Count the call only after a usable body (else retries inflate the day budget).
            if (
                role == "read"
                and finish == "length"
                and "ANSWER:" not in (text or "")
            ):
                self._failed_attempt(role=role, model=model, attempt=_attempt + 1, http_status=200, reason="discarded:reasoning_only_length",
                                     enable_reasoning=enable_reasoning, model_served=str(used), finish_reason=str(finish),
                                     latency_ms=latency_ms, tokens_in=tokens_in, tokens_out=tokens_out,
                                     reasoning_tokens=reasoning_tokens, raw_usage=raw_usage, text_source=text_source)
                last = LLMCallError(f"reasoning-only/length from {model}")
                print(
                    f"llm {model} reasoning-only/length attempt={_attempt+1}/{attempts}; retry",
                    flush=True,
                )
                length_cap = transport_attempts if has_more_models else attempts
                if _attempt + 1 >= length_cap:
                    raise last
                time.sleep(delay)
                delay = min(delay * 2, 30.0)
                continue
            self.budget.after_call(role)
            self.http_calls += 1
            _mark_free_route(model)
            flags = tuple(
                f for f, on in (("reasoning_fallback", text_source == "reasoning_fallback"),
                                ("reasoning_body_dropped", body_dropped)) if on
            )
            return LLMResult(
                text=text,
                model=str(used),
                real=True,
                finish_reason=str(finish),
                tokens_in=tokens_in,
                tokens_out=tokens_out,
                latency_ms=latency_ms,
                reasoning_tokens=reasoning_tokens,
                raw_usage=raw_usage,
                provider=_provider_of(response),
                attempts=_attempt + 1,
                text_source=text_source,
                reasoning_body_dropped=body_dropped,
                reasoning_requested=_reasoning_label(enable_reasoning, body_dropped),
                flags=flags,
            )
        raise LLMCallError(str(last))

    def _create(
        self,
        model: str,
        messages: list[dict],
        max_tokens: int,
        temperature: float,
        *,
        enable_reasoning: bool,
        reasoning_max_tokens: int,
        seed: int | None,
        omit_reasoning_body: bool = False,
        timeout_s: float | None = None,
    ):
        """Build the OpenRouter chat call.

        Default (enable_reasoning=False): send ``reasoning.enabled=false`` so
        models that think by default stay short (existing harness behaviour).
        s12 S12-REASON: enable_reasoning=True → ``enabled=true`` + max_tokens
        budget. Never send ``reasoning_effort`` (unsupported on this reader).
        """
        kwargs: dict = {
            "model": model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
            "seed": 0 if seed is None else seed,
        }
        if omit_reasoning_body:
            pass
        elif enable_reasoning:
            kwargs["extra_body"] = {
                "reasoning": {
                    "enabled": True,
                    "max_tokens": int(reasoning_max_tokens),
                }
            }
        else:
            kwargs["extra_body"] = {"reasoning": {"enabled": False}}
        client = self.client if timeout_s is None else self.client.with_options(timeout=float(timeout_s))
        return client.chat.completions.create(**kwargs)


def _daily_limit(exc: APIStatusError) -> bool:
    if exc.status_code != 429:
        return False
    text = str(exc).lower()
    if "free-models-per-min" in text or "per-min" in text or "per minute" in text:
        return False
    return "daily" in text or "quota" in text or "credits" in text


def _is_free_model(model: str) -> bool:
    return str(model).endswith(":free")


def _filter_models(models: list[str], *, allow_paid: bool) -> list[str]:
    """Default: only :free ids. Paid fallbacks require LME_ALLOW_PAID=1."""
    out: list[str] = []
    for mid in models:
        if not mid:
            continue
        if allow_paid or _is_free_model(mid):
            if mid not in out:
                out.append(mid)
    return out


def _pace_free_route(model: str) -> None:
    """Keep free-route traffic under OpenRouter's ~20 req/min shared limit."""
    global _FREE_LAST_CALL_AT
    if not _is_free_model(model):
        return
    now = time.monotonic()
    wait = _FREE_MIN_INTERVAL_S - (now - _FREE_LAST_CALL_AT)
    if wait > 0:
        time.sleep(wait)


def _mark_free_route(model: str) -> None:
    global _FREE_LAST_CALL_AT
    if _is_free_model(model):
        _FREE_LAST_CALL_AT = time.monotonic()


def _looks_like_refusal(text: str) -> bool:
    """Provider/model declined to answer (not a wrong answer)."""
    low = (text or "").strip().lower()
    if not low:
        return True
    needles = (
        "i cannot assist",
        "i can't assist",
        "i'm not able to",
        "i am not able to",
        "cannot fulfill",
        "can't fulfill",
        "as an ai",
        "i must refuse",
        "i have to refuse",
        "content policy",
        "will not answer",
        "won't answer",
    )
    return any(n in low for n in needles) and "answer:" not in low


def _fallbackable(exc: LLMCallError) -> bool:
    """Transport / empty / refusal only. Per-minute 429 must wait, not switch to paid (T18).

    After ``free-route-exhausted``, a *free* backup may be tried. Paid still
    requires ``LME_ALLOW_PAID``.
    """
    text = str(exc).lower()
    if "free-route-exhausted" in text:
        return True
    # Mid-wait free per-min 429 must not skip to the next model.
    if "free-models-per-min" in text or "per-min" in text or "per minute" in text:
        return False
    return any(
        token in text
        for token in (
            "401",
            "402",
            "403",
            "404",
            "timeout",
            "timed out",
            "connection",
            "empty choices",
            "empty/refused",
            "reasoning-only/length",
        )
    )
