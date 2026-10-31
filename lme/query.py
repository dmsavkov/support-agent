"""Query planning: rewrite, time, hyde, decomp, multi."""

from __future__ import annotations

import json
import re
from typing import Any

from lme.prompts import DECOMP_V1, HYDE_V1, MULTI_V1, REWRITE_V1, STEPBACK_V1, TIME_V1
from lme.types import PublicInstance, QueryPlan

_JSON = re.compile(r"(\{.*\}|\[.*\])", re.DOTALL)


def _parse(text: str) -> Any:
    text = (text or "").strip()
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        match = _JSON.search(text)
        if not match:
            return None
        try:
            return json.loads(match.group(1))
        except json.JSONDecodeError:
            return None


# Max inclusive D-TIME window length. Wider windows left A07's debug8 top-5
# inside the filter (A28≡A07). Named harness change before next cold A28.
_DTIME_MAX_DAYS = 28


def _clamp_dtime_window(date_range: tuple[str | None, str | None] | None, instance: PublicInstance):
    """D-TIME always gets a window ≤ _DTIME_MAX_DAYS ending at the question date.

    Keyword gating was too weak (e.g. 26bdc477 has no when/week/… so LLM nulls
    left date_range empty and retrieval stayed = parent). For D-TIME the method
    under test *is* the time filter — null LLM output must not disable it.
    """
    from datetime import datetime, timedelta

    end = (instance.question_date_label or "")[:10]
    try:
        end_dt = datetime.strptime(end, "%Y-%m-%d")
    except ValueError:
        return date_range

    start_s, end_s = (None, None) if not date_range else (date_range[0], date_range[1])
    if start_s is None and end_s is None:
        start_dt = end_dt - timedelta(days=_DTIME_MAX_DAYS)
        return (start_dt.strftime("%Y-%m-%d"), end)

    try:
        start_dt = datetime.strptime(str(start_s)[:10], "%Y-%m-%d") if start_s else end_dt - timedelta(days=_DTIME_MAX_DAYS)
        end_use = datetime.strptime(str(end_s)[:10], "%Y-%m-%d") if end_s else end_dt
    except ValueError:
        start_dt = end_dt - timedelta(days=_DTIME_MAX_DAYS)
        end_use = end_dt

    if end_use > end_dt:
        end_use = end_dt
    if (end_use - start_dt).days > _DTIME_MAX_DAYS:
        start_dt = end_use - timedelta(days=_DTIME_MAX_DAYS)
    return (start_dt.strftime("%Y-%m-%d"), end_use.strftime("%Y-%m-%d"))


def plan_query(
    llm,
    instance: PublicInstance,
    methods: dict,
    *,
    model: str,
    max_tokens: int,
    temperature: float,
) -> QueryPlan:
    query_method = methods.get("query") or "D-RAW"
    question = instance.question
    queries = [question]
    date_range = None
    hyde: tuple[str, ...] = ()

    if query_method == "D-REWRITE":
        prompt = REWRITE_V1.format(question=question)
        result = llm.chat(
            [{"role": "user", "content": prompt}],
            model=model,
            max_tokens=max_tokens,
            role="query",
            temperature=temperature,
        )
        rewritten = result.text.strip().splitlines()[0].strip() if result.text.strip() else question
        queries = [rewritten, question]
    elif query_method == "D-TIME":
        prompt = TIME_V1.format(current_date=instance.question_date_label, question=question)
        result = llm.chat(
            [{"role": "user", "content": prompt}],
            model=model,
            max_tokens=max_tokens,
            role="query",
            temperature=temperature,
        )
        data = _parse(result.text) or {}
        if isinstance(data, dict):
            date_range = (data.get("start"), data.get("end"))
        # Null / missing window on temporal-looking questions: short recent
        # window ending at the question date (T09). 120d was a no-op vs A07
        # top-5 on debug8 (A28 pin); clamp keeps D-TIME attributable.
        date_range = _clamp_dtime_window(date_range, instance)

    elif query_method == "D-HYDE":
        prompt = HYDE_V1.format(question=question)
        result = llm.chat(
            [{"role": "user", "content": prompt}],
            model=model,
            max_tokens=max_tokens,
            role="query",
            temperature=temperature,
        )
        hyde = (result.text.strip(),) if result.text.strip() else ()
    elif query_method == "D-DECOMP":
        prompt = DECOMP_V1.format(question=question)
        result = llm.chat(
            [{"role": "user", "content": prompt}],
            model=model,
            max_tokens=max_tokens,
            role="query",
            temperature=temperature,
        )
        data = _parse(result.text)
        if isinstance(data, list) and data:
            queries = [str(x) for x in data[:4]] + [question]
    elif query_method == "D-MULTI":
        prompt = MULTI_V1.format(question=question)
        result = llm.chat(
            [{"role": "user", "content": prompt}],
            model=model,
            max_tokens=max_tokens,
            role="query",
            temperature=temperature,
        )
        data = _parse(result.text)
        if isinstance(data, list) and data:
            queries = [question] + [str(x) for x in data[:3]]
    elif query_method == "D-STEPBACK":
        prompt = STEPBACK_V1.format(question=question)
        result = llm.chat(
            [{"role": "user", "content": prompt}],
            model=model,
            max_tokens=max_tokens,
            role="query",
            temperature=temperature,
        )
        step = result.text.strip().splitlines()[0].strip() if result.text.strip() else ""
        # Keep original + abstract step-back for RRF fusion (METHODS A56).
        queries = [question] + ([step] if step and step != question else [])

    return QueryPlan(queries=tuple(queries), date_range=date_range, hyde_texts=hyde)
