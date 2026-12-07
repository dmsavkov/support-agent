"""s14 logging schemas (plan.md section 4) and the s14 run mode.

`calls.jsonl` holds one row per HTTP attempt (usable or failed) plus cached reads. Every field is
required (value may be None) so a producer that forgets one fails validation in
`tests/test_s14_logging.py` instead of producing a silently thin log.
"""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any, Iterable

from loguru import logger
from pydantic import BaseModel, ConfigDict


class CallLog(BaseModel):
    model_config = ConfigDict(extra="forbid")

    run_id: str | None
    arm: str | None
    qid: str | None
    role: str
    step: int
    model_requested: str
    model_served: str | None
    provider: str | None
    ok: bool
    http_status: int | None
    attempt: int
    real_call: bool
    cached: bool
    finish_reason: str | None
    latency_ms: float | None
    tokens_in: int | None
    tokens_out: int | None
    # None means "provider did not report"; it is never silently 0.
    reasoning_tokens: int | None
    raw_usage: dict[str, Any] | None
    reasoning_requested: str
    reasoning_body_dropped: bool
    text_source: str
    flags: list[str]


class QueryPlanLog(BaseModel):
    model_config = ConfigDict(extra="forbid")

    qid: str
    method: str
    predicted_type: str
    plan: Any
    parse_ok: bool
    fallback: bool
    fallback_reason: str | None
    queries: list[str]
    date_range: list[str] | None
    window_days: int | None
    empty_range: bool = False


class ExtractLog(BaseModel):
    model_config = ConfigDict(extra="forbid")

    qid: str
    session_id: str
    batch_id: str
    input_chars: int
    prompt_sha: str
    output: str
    rows: list[dict[str, Any]]
    quote_valid: list[bool]
    n_none: int
    finish_reason: str | None


class AgentStepLog(BaseModel):
    model_config = ConfigDict(extra="forbid")

    qid: str
    step: int
    tool: str
    args: dict[str, Any]
    result_tokens: int
    refused: bool
    refusal_reason: str | None


def enter_s14_mode() -> None:
    """Mark the process as an s14 run: paid calls are refused by `OpenRouterLLM`."""
    if os.environ.get("LME_ALLOW_PAID", "").strip() in {"1", "true", "yes"}:
        raise SystemExit("s14 refuses LME_ALLOW_PAID: unset it (paid calls are never allowed in s14)")
    os.environ["LME_S14"] = "1"
    os.environ.setdefault("LME_ALLOW_PAID", "0")


def calls_to_rows(events: Iterable[dict], run_id: str) -> list[CallLog]:
    rows = []
    for ev in events:
        rows.append(CallLog(run_id=run_id, **ev))
    return rows


def write_calls_jsonl(events: Iterable[dict], path: Path, run_id: str) -> int:
    rows = calls_to_rows(events, run_id)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as fh:
        for row in rows:
            fh.write(row.model_dump_json() + "\n")
    logger.info("calls.jsonl: wrote {} rows to {}", len(rows), path)
    return len(rows)


def read_calls_jsonl(path: Path) -> list[CallLog]:
    return [CallLog(**json.loads(line)) for line in Path(path).read_text(encoding="utf-8").splitlines() if line]
