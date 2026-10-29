"""Query planning: rewrite, time, hyde, decomp, multi."""

from __future__ import annotations

import json
import re
from typing import Any

from lme.prompts import DECOMP_V1, HYDE_V1, MULTI_V1, REWRITE_V1, TIME_V1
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
        # If the model returns nulls on a temporal-looking question, apply a
        # recent window ending at the question date so the filter is not a no-op (T09).
        if date_range is None or (date_range[0] is None and date_range[1] is None):
            qlow = question.lower()
            if any(tok in qlow for tok in ("when", "week", "month", "year", "ago", "before", "after", "since", "last")):
                from datetime import datetime, timedelta

                end = instance.question_date_label[:10]
                end_dt = datetime.strptime(end, "%Y-%m-%d")
                start_dt = end_dt - timedelta(days=120)
                date_range = (start_dt.strftime("%Y-%m-%d"), end)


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

    return QueryPlan(queries=tuple(queries), date_range=date_range, hyde_texts=hyde)
