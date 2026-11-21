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
from lme.parse import abstention_rule_label, judge_label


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
            rule = abstention_rule_label(it.item_id, it.answer)
            if rule is not None:
                row = JudgedRow(
                    item_id=it.item_id,
                    label=rule,
                    model="rule:abstention",
                    raw=f"rule:abstention:{'yes' if rule else 'no'}",
                    mode="single",
                    batch_size=0,
                    batch_position=None,
                    batch_index=None,
                    cached=False,
                    real=False,
                    finish_reason="rule",
                )
                result.rows.append(row)
                result.study_labels[it.item_id] = rule
                ids_out.append(it.item_id)
                continue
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

    # Batched mode. Resolve abstention rule first (0 LLM), then ledger, then LLM.
    pending = list(ordered)
    still_rule: list[JudgeItem] = []
    for it in pending:
        rule = abstention_rule_label(it.item_id, it.answer)
        if rule is None:
            still_rule.append(it)
            continue
        row = JudgedRow(
            item_id=it.item_id,
            label=rule,
            model="rule:abstention",
            raw=f"rule:abstention:{'yes' if rule else 'no'}",
            mode="batched",
            batch_size=size,
            batch_position=None,
            batch_index=None,
            cached=False,
            real=False,
            finish_reason="rule",
        )
        result.rows.append(row)
        result.study_labels[it.item_id] = rule
        ids_out.append(it.item_id)
    pending = still_rule

    if ledger is not None and read_item_cache:
        still: list[JudgeItem] = []
        for it in pending:
            hit = ledger.get(_blob_for(it, model=model))
            if hit is None:
                still.append(it)
                continue
            result.ledger_hits += 1
            row = JudgedRow(
                item_id=it.item_id,
                label=bool(hit["label"]),
                model=str(hit.get("model") or model),
                raw=str(hit.get("raw") or ""),
                mode="batched",
                batch_size=size,
                batch_position=None,
                batch_index=None,
                cached=True,
                real=False,
                finish_reason="stop",
            )
            result.rows.append(row)
            result.study_labels[it.item_id] = row.label
            ids_out.append(it.item_id)
        pending = still

    chunks = chunk_items(pending, size) if pending else []
    for batch_index, chunk in enumerate(chunks):
        attempt = 0
        tokens = max_tokens
        while True:
            spec = pack_judge_batch(chunk, batch_index=batch_index, guards=guards)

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

            expected_ids = [it.item_id for it in spec.items]
            try:
                parsed = parse_batch_reply(judged.text, expected_ids)
            except BatchError as exc:
                # One repair pass: ask the model to reformat with required ids.
                if attempt < 1:
                    attempt += 1
                    repair = (
                        spec.prompt
                        + "\n\nYour previous reply was invalid.\n"
                        + f"Previous reply:\n{judged.text}\n\n"
                        + "Resend ONLY lines of the form `<item-id> yes` or `<item-id> no` "
                        + f"for these ids in any order: {', '.join(expected_ids)}.\n"
                    )
                    judged = llm.chat(
                        [{"role": "user", "content": repair}],
                        model=model,
                        max_tokens=tokens,
                        role="judge",
                        temperature=0,
                        fallbacks=fb,
                        seed=seed + batch_index + 17,
                        prompt_version=JUDGE_PROMPT_V,
                        setting=setting,
                    )
                    if getattr(judged, "real", False):
                        result.real_calls += 1
                    result.replies.append(
                        {
                            "batch_index": batch_index,
                            "mode": "batched-repair",
                            "raw": judged.text,
                            "model": judged.model,
                            "finish_reason": getattr(judged, "finish_reason", "stop"),
                            "prior_error": str(exc),
                        }
                    )
                    try:
                        parsed = parse_batch_reply(judged.text, expected_ids)
                    except BatchError as exc2:
                        # Single study item, no guards: fall back to official single judge.
                        if len(chunk) == 1 and not guards:
                            only = chunk[0]
                            prompt = get_anscheck_prompt(
                                only.question_type,
                                only.question,
                                only.gold,
                                only.answer,
                                abstention=only.abstention,
                            )
                            judged = llm.chat(
                                [{"role": "user", "content": prompt}],
                                model=model,
                                max_tokens=max(10, int(max_tokens)),
                                role="judge",
                                temperature=0,
                                fallbacks=fb,
                                seed=seed + batch_index + 31,
                                prompt_version=JUDGE_PROMPT_V,
                                setting=setting,
                            )
                            if getattr(judged, "real", False):
                                result.real_calls += 1
                            label = judge_label(judged.text)
                            if label is None:
                                result.ok = False
                                result.errors.append(
                                    f"batch {batch_index} parse: {exc2}; single fallback unparseable"
                                )
                                result.invariants = check_pass_invariants(
                                    ids_in=ids_in, ids_out=ids_out
                                ).to_dict()
                                return result
                            row = JudgedRow(
                                item_id=only.item_id,
                                label=bool(label),
                                model=judged.model,
                                raw=judged.text,
                                mode="single-fallback",
                                batch_size=size,
                                batch_position=0,
                                batch_index=batch_index,
                                cached=bool(getattr(judged, "cached", False)),
                                real=bool(getattr(judged, "real", False)),
                                finish_reason=str(getattr(judged, "finish_reason", "stop")),
                            )
                            result.rows.append(row)
                            result.study_labels[only.item_id] = row.label
                            ids_out.append(only.item_id)
                            result.replies.append(
                                {
                                    "batch_index": batch_index,
                                    "mode": "single-fallback",
                                    "raw": judged.text,
                                    "model": judged.model,
                                    "label": label,
                                }
                            )
                            if ledger is not None:
                                ledger.put(
                                    _blob_for(only, model=model),
                                    label=bool(label),
                                    model=judged.model,
                                    raw=judged.text,
                                )
                            break
                        result.ok = False
                        result.errors.append(f"batch {batch_index} parse: {exc2}")
                        result.invariants = check_pass_invariants(
                            ids_in=ids_in, ids_out=ids_out
                        ).to_dict()
                        return result
                else:
                    result.ok = False
                    result.errors.append(f"batch {batch_index} parse: {exc}")
                    result.invariants = check_pass_invariants(
                        ids_in=ids_in, ids_out=ids_out
                    ).to_dict()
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
