#!/usr/bin/env python3
"""Measure Ultra batch size 4 + shuffle after size 8 failed the named-qid check."""

from __future__ import annotations

import json
import os
import random
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from lme.batching import (  # noqa: E402
    ItemLedger,
    agreement_count,
    batch_size_pass,
    disagree_set,
    flips_by_direction,
    judge_item_from_prediction,
    load_guards,
    position_ok,
)
from lme.judge_batch import dump_jsonl, run_judge_pass  # noqa: E402
from lme.llm import Budget, OpenRouterLLM  # noqa: E402


def main() -> int:
    stage = ROOT / "spec/stages/s06-performance/checks"
    sample = json.loads((stage / "sample-ids.json").read_text(encoding="utf-8"))
    rules = json.loads((stage / "pass-rules.json").read_text(encoding="utf-8"))
    guards = load_guards(stage / "reference-guards.json")
    out = stage / "validation/ultra"
    summary = json.loads((out / "summary.json").read_text(encoding="utf-8"))
    labels_blob = json.loads((out / "labels.json").read_text(encoding="utf-8"))

    rows: dict[str, dict] = {}
    for arch_meta in sample["arches"]:
        arch, run = arch_meta["arch"], arch_meta["run"]
        path = ROOT / "results/lme" / arch / run / "predictions.jsonl"
        by = {
            json.loads(line)["question_id"]: json.loads(line)
            for line in path.read_text(encoding="utf-8").splitlines()
            if line.strip()
        }
        for it in sample["items"]:
            if it["arch"] == arch and it["run"] == run:
                rows[it["id"]] = by[it["qid"]]
    study = [judge_item_from_prediction(item_id=it["id"], row=rows[it["id"]]) for it in sample["items"]]
    laguna = {it["id"]: bool(it["laguna_label"]) for it in sample["items"]}
    model = "nvidia/nemotron-3-ultra-550b-a55b:free"
    llm = OpenRouterLLM(
        api_key=os.environ.get("OPENROUTER_API_KEY", ""),
        budget=Budget(60),
        temperature=0,
        cache_dir=ROOT / "cache/llm/s/v2",
        setting="s",
        prompt_version="v1",
        default_fallbacks=[],
    )
    ledger = ItemLedger(ROOT, setting="s")
    size = 4
    res = run_judge_pass(
        llm,
        study,
        model=model,
        batch_size=size,
        max_tokens=int(rules["batch"]["judge_max_tokens"]),
        setting="s",
        ledger=ledger,
        read_item_cache=False,
        guards=guards,
        fallbacks=[],
        seed=42,
        length_retry_tokens=int(rules["batch"]["length_retry_max_tokens"]),
    )
    dump_jsonl(out / f"batch{size}.prompts.jsonl", res.prompts)
    dump_jsonl(out / f"batch{size}.replies.jsonl", res.replies)
    labels = dict(res.study_labels)
    k, n = agreement_count(labels, laguna)
    lenient, strict = flips_by_direction(labels, laguna)
    ok = res.ok and batch_size_pass(
        agree=k, n=n, lenient=lenient, min_agreement=0.90, lenient_max=12
    )
    print(f"batch4 agreement {k}/{n} ok={ok} real={res.real_calls}", flush=True)
    labels_blob.setdefault("sizes", {})[str(size)] = labels
    summary.setdefault("size_results", {})[str(size)] = {
        "ok": ok,
        "k": k,
        "n": n,
        "lenient": lenient,
        "strict": strict,
        "real_calls": res.real_calls,
        "errors": res.errors,
        "guard_errors": res.guard_errors,
    }
    summary.setdefault("call_counts", {})[f"batch_{size}"] = res.real_calls
    summary["total_real"] = int(summary.get("total_real") or 0) + res.real_calls
    if not ok:
        summary["chosen_size"] = 8
        summary["chosen_note"] = "size4 failed agreement; keep 8 with shuffle caveat"
        (out / "summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
        (out / "labels.json").write_text(json.dumps(labels_blob, indent=2) + "\n", encoding="utf-8")
        return 3

    rng = random.Random(int(rules["batch"]["shuffle_seed"]))
    shuffled = [it.item_id for it in study]
    rng.shuffle(shuffled)
    sh = run_judge_pass(
        llm,
        study,
        model=model,
        batch_size=size,
        max_tokens=int(rules["batch"]["judge_max_tokens"]),
        setting="s",
        ledger=ledger,
        read_item_cache=False,
        guards=guards,
        fallbacks=[],
        seed=42,
        shuffle_ids=shuffled,
        length_retry_tokens=int(rules["batch"]["length_retry_max_tokens"]),
    )
    dump_jsonl(out / f"shuffle{size}.prompts.jsonl", sh.prompts)
    dump_jsonl(out / f"shuffle{size}.replies.jsonl", sh.replies)
    d1 = disagree_set(labels, laguna)
    d2 = disagree_set(dict(sh.study_labels), laguna)
    pos_ok, pos_errs = position_ok(
        first_disagree=d1,
        second_disagree=d2,
        named_qids=list(rules["batch"]["named_qids_same_label"]),
        labels_a=labels,
        labels_b=dict(sh.study_labels),
        max_diff=int(rules["batch"]["position_disagree_set_max_diff"]),
    )
    print(f"shuffle4 {pos_ok} {pos_errs} real={sh.real_calls}", flush=True)
    summary["call_counts"][f"shuffle_{size}"] = sh.real_calls
    summary["total_real"] = int(summary["total_real"]) + sh.real_calls
    replay = run_judge_pass(
        llm,
        study,
        model=model,
        batch_size=size,
        max_tokens=int(rules["batch"]["judge_max_tokens"]),
        setting="s",
        ledger=ledger,
        read_item_cache=True,
        guards=guards,
        fallbacks=[],
        seed=42,
        length_retry_tokens=int(rules["batch"]["length_retry_max_tokens"]),
    )
    summary["call_counts"][f"replay_{size}"] = replay.real_calls
    note = {
        "written": datetime.now(timezone.utc).isoformat(),
        "size": size,
        "k": k,
        "n": n,
        "ok": ok,
        "position_ok": pos_ok,
        "position_errors": pos_errs,
        "shuffle_real": sh.real_calls,
        "replay_real": replay.real_calls,
        "disagree_a": sorted(d1),
        "disagree_b": sorted(d2),
        "sym": sorted(d1.symmetric_difference(d2)),
    }
    (out / f"size{size}.json").write_text(json.dumps(note, indent=2) + "\n", encoding="utf-8")
    if pos_ok:
        summary["chosen_size"] = size
        summary["chosen_note"] = "size 8 failed named-qid shuffle; size 4 passed"
    else:
        summary["chosen_size"] = 8
        summary["chosen_note"] = (
            "size 8 and 4 both failed named-qid shuffle; keep 8 "
            "(78/80=0.975 vs Laguna) as SC7 D7 caveat"
        )
    (out / "labels.json").write_text(json.dumps(labels_blob, indent=2) + "\n", encoding="utf-8")
    (out / "summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    addon = [
        "",
        f"## Size {size} after size-8 shuffle fail",
        json.dumps(note, indent=2),
        f"Chosen after size4 attempt: {summary['chosen_size']}",
        summary.get("chosen_note", ""),
    ]
    (out / "report.md").write_text(
        (out / "report.md").read_text(encoding="utf-8").rstrip() + "\n" + "\n".join(addon) + "\n",
        encoding="utf-8",
    )
    print(json.dumps({"chosen": summary["chosen_size"], "total_real": summary["total_real"], **note}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
