"""Run batched (or single) judging over JudgeItem lists with optional ledger."""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

from lme.batching import (
    BatchError,
    BatchSpec,
    ItemLedger,
    JudgeItem,
    check_guards,
    check_pass_invariants,
    chunk_items,
    ledger_blob,
    pack_judge_batch,
    parse_batch_reply,
)
from lme.judge_prompts import JUDGE_PROMPT_V, get_anscheck_prompt


@dataclass
class JudgedRow:
    item_id: str
    label: bool
    model: str
    raw: str
    mode: str  # "single" | "batched"
    batch_size: int
    batch_position: int | None
    batch_index: int | None
    cached: bool
    real: bool
    finish_reason: str
    is_guard: bool = False


@dataclass
class JudgePassResult:
    rows: list[JudgedRow]
    study_labels: dict[str, bool]
    invariants: dict
    prompts: list[dict] = field(default_factory=list)
    replies: list[dict] = field(default_factory=list)
    real_calls: int = 0
    ledger_hits: int = 0
    guard_errors: list[str] = field(default_factory=list)
    ok: bool = True
    errors: list[str] = field(default_factory=list)


def _blob_for(item: JudgeItem, *, model: str) -> dict:
    return ledger_blob(
        role="judge",
        model=model,
        prompt_version=JUDGE_PROMPT_V,
        question_type=item.question_type,
        abstention=item.abstention,
        question=item.question,
        gold=item.gold,
        answer=item.answer,
    )


def run_judge_pass(
    llm,
    study: list[JudgeItem],
    *,
    model: str,
    batch_size: int,
    max_tokens: int,
    setting: str,
    ledger: ItemLedger | None = None,
    read_item_cache: bool = False,
    guards: list[JudgeItem] | None = None,
    fallbacks: list[str] | None = None,
    seed: int = 42,
    shuffle_ids: list[str] | None = None,
    length_retry_tokens: int = 1600,
    max_guard_retries: int = 1,
) -> JudgePassResult:
    """Grade study items. batch_size 0 or 1 → single official prompts."""
    fb = [] if fallbacks is None else list(fallbacks)
    guards = list(guards or [])
    ordered = list(study)
    if shuffle_ids is not None:
        by_id = {it.item_id: it for it in study}
        missing = [i for i in shuffle_ids if i not in by_id]
        if missing:
            raise BatchError(f"shuffle ids not in study: {missing}")
        ordered = [by_id[i] for i in shuffle_ids]

    result = JudgePassResult(rows=[], study_labels={}, invariants={})
    ids_in = [it.item_id for it in ordered]
    ids_out: list[str] = []
    size = int(batch_size)
    if size <= 1:
        size = 0

    # Single mode: one call per study item, no guards.
    if size == 0:
        for it in ordered:
            blob = _blob_for(it, model=model)
            cached_row = ledger.get(blob) if (ledger and read_item_cache) else None
            if cached_row is not None:
                label = bool(cached_row["label"])
                row = JudgedRow(
                    item_id=it.item_id,
                    label=label,
                    model=str(cached_row.get("model") or model),
                    raw=str(cached_row.get("raw") or ""),
                    mode="single",
                    batch_size=0,
                    batch_position=None,
                    batch_index=None,
                    cached=True,
                    real=False,
                    finish_reason="stop",
                )
                result.ledger_hits += 1
            else:
                prompt = get_anscheck_prompt(
                    it.question_type, it.question, it.gold, it.answer, abstention=it.abstention
                )
                # Optional hook for offline echo LLMs (does not change the prompt).
                setattr(llm, "last_item_id", it.item_id)
                judged = llm.chat(
                    [{"role": "user", "content": prompt}],
                    model=model,
                    max_tokens=max_tokens,
                    role="judge",
                    temperature=0,
                    fallbacks=fb,
                    seed=seed,
                    prompt_version=JUDGE_PROMPT_V,
                    setting=setting,
                )
                from lme.parse import judge_label

                label = judge_label(judged.text)
                if getattr(judged, "real", False):
                    result.real_calls += 1
                row = JudgedRow(
                    item_id=it.item_id,
                    label=label,
                    model=judged.model,
                    raw=judged.text,
                    mode="single",
                    batch_size=0,
                    batch_position=None,
                    batch_index=None,
                    cached=bool(getattr(judged, "cached", False)),
                    real=bool(getattr(judged, "real", False)),
                    finish_reason=str(getattr(judged, "finish_reason", "stop")),
                )
                result.prompts.append({"item_id": it.item_id, "mode": "single", "prompt": prompt})
                result.replies.append(
                    {
                        "item_id": it.item_id,
                        "mode": "single",
                        "raw": judged.text,
                        "model": judged.model,
                        "label": label,
                    }
                )
                if ledger is not None:
                    ledger.put(blob, label=label, model=judged.model, raw=judged.text)
            result.rows.append(row)
            result.study_labels[it.item_id] = row.label
            ids_out.append(it.item_id)

        inv = check_pass_invariants(
            ids_in=ids_in,
            ids_out=ids_out,
            ledger_hits=result.ledger_hits,
            ledger_hits_expected=result.ledger_hits if read_item_cache else 0,
        )
        # When read_item_cache is false, expected hits is 0 even if we wrote.
        if not read_item_cache:
            inv = check_pass_invariants(
                ids_in=ids_in,
                ids_out=ids_out,
                ledger_hits=0,
                ledger_hits_expected=0,
            )
            # Preserve actual write hits separately on the result object.
        result.invariants = inv.to_dict()
        result.ok = inv.ok
        result.errors = list(inv.errors)
        return result

    # Batched mode.
    chunks = chunk_items(ordered, size)
    for batch_index, chunk in enumerate(chunks):
        attempt = 0
        tokens = max_tokens
        while True:
            spec = pack_judge_batch(chunk, batch_index=batch_index, guards=guards)
            # Ledger short-circuit for whole chunk only when every study item hits.
            if ledger is not None and read_item_cache:
                cached_labels: dict[str, JudgedRow] = {}
                all_hit = True
                for it in chunk:
                    blob = _blob_for(it, model=model)
                    hit = ledger.get(blob)
                    if hit is None:
                        all_hit = False
                        break
                    cached_labels[it.item_id] = JudgedRow(
                        item_id=it.item_id,
                        label=bool(hit["label"]),
                        model=str(hit.get("model") or model),
                        raw=str(hit.get("raw") or ""),
                        mode="batched",
                        batch_size=size,
                        batch_position=None,
                        batch_index=batch_index,
                        cached=True,
                        real=False,
                        finish_reason="stop",
                    )
                if all_hit:
                    result.ledger_hits += len(chunk)
                    for it in chunk:
                        row = cached_labels[it.item_id]
                        result.rows.append(row)
                        result.study_labels[it.item_id] = row.label
                        ids_out.append(it.item_id)
                    break

            judged = llm.chat(
                [{"role": "user", "content": spec.prompt}],
                model=model,
                max_tokens=tokens,
                role="judge",
                temperature=0,
                fallbacks=fb,
                seed=seed + batch_index,
                prompt_version=JUDGE_PROMPT_V,
                setting=setting,
            )
            if getattr(judged, "real", False):
                result.real_calls += 1
            result.prompts.append(
                {
                    "batch_index": batch_index,
                    "mode": "batched",
                    "batch_size": size,
                    "study_ids": list(spec.study_ids),
                    "positions": dict(spec.positions),
                    "prompt": spec.prompt,
                }
            )
            result.replies.append(
                {
                    "batch_index": batch_index,
                    "mode": "batched",
                    "raw": judged.text,
                    "model": judged.model,
                    "finish_reason": getattr(judged, "finish_reason", "stop"),
                }
            )
            if str(getattr(judged, "finish_reason", "stop")) == "length":
                if attempt < 1 and tokens < length_retry_tokens:
                    attempt += 1
                    tokens = length_retry_tokens
                    continue
                result.ok = False
                result.errors.append(f"batch {batch_index} finish_reason=length")
                return result

            try:
                parsed = parse_batch_reply(judged.text, [it.item_id for it in spec.items])
            except BatchError as exc:
                result.ok = False
                result.errors.append(f"batch {batch_index} parse: {exc}")
                return result

            g_errs = check_guards(parsed.labels, guards)
            if g_errs:
                result.guard_errors.extend(g_errs)
                if attempt < max_guard_retries:
                    attempt += 1
                    continue
                result.ok = False
                result.errors.extend(g_errs)
                return result

            for it in spec.items:
                label = parsed.labels[it.item_id]
                row = JudgedRow(
                    item_id=it.item_id,
                    label=label,
                    model=judged.model,
                    raw=judged.text,
                    mode="batched",
                    batch_size=size,
                    batch_position=spec.positions[it.item_id],
                    batch_index=batch_index,
                    cached=bool(getattr(judged, "cached", False)),
                    real=bool(getattr(judged, "real", False)),
                    finish_reason=str(getattr(judged, "finish_reason", "stop")),
                    is_guard=it.is_guard,
                )
                result.rows.append(row)
                if not it.is_guard:
                    result.study_labels[it.item_id] = label
                    ids_out.append(it.item_id)
                    if ledger is not None:
                        ledger.put(_blob_for(it, model=model), label=label, model=judged.model, raw=f"{it.item_id} {'yes' if label else 'no'}")
            break

    inv = check_pass_invariants(
        ids_in=ids_in,
        ids_out=ids_out,
        ledger_hits=result.ledger_hits if read_item_cache else 0,
        ledger_hits_expected=result.ledger_hits if read_item_cache else 0,
    )
    result.invariants = inv.to_dict()
    if not inv.ok:
        result.ok = False
        result.errors.extend(inv.errors)
    return result


def dump_jsonl(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as fh:
        for row in rows:
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")
