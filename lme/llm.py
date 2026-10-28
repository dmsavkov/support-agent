"""OpenRouter client, fake client, and the real-call cap."""

from __future__ import annotations

import time
from dataclasses import dataclass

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
    """Deterministic stand-in. Counts zero real calls."""

    def __init__(self) -> None:
        self.seen: list[str] = []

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
        del messages, model, max_tokens, temperature, fallbacks
        self.seen.append(role)
        if role == "judge":
            return LLMResult(text="yes", model="fake-judge", real=False)
        return LLMResult(text="ANSWER: fake\nEVIDENCE: none", model="fake-reader", real=False)


class OpenRouterLLM:
    def __init__(self, *, api_key: str, budget: Budget, temperature: float) -> None:
        if not api_key:
            raise LLMCallError("OPENROUTER_API_KEY is not set")
        self.budget = budget
        self.temperature = temperature
        self.client = OpenAI(
            base_url="https://openrouter.ai/api/v1",
            api_key=api_key,
            timeout=180.0,
            max_retries=0,
        )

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
        del role
        models = [model, *(fallbacks or [])]
        last_error: Exception | None = None
        for candidate in models:
            try:
                return self._call(candidate, messages, max_tokens, self.temperature if temperature is None else temperature)
            except LLMCallError as exc:
                last_error = exc
                if not _fallbackable(exc):
                    raise
        raise LLMCallError(f"all models failed: {last_error}")

    def _call(self, model: str, messages: list[dict], max_tokens: int, temperature: float) -> LLMResult:
        delay = 1.0
        last: Exception | None = None
        for _attempt in range(5):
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
                    time.sleep(delay)
                    delay *= 2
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
    return "daily" in text or "quota" in text or "limit exceeded" in text


def _fallbackable(exc: LLMCallError) -> bool:
    text = str(exc).lower()
    return any(token in text for token in ("401", "402", "403", "404", "timeout", "connection", "429"))
