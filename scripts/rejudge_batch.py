#!/usr/bin/env python3
"""s06 validation driver: re-judge saved answers (spot → batch sizes → shuffle → ledger replay)."""

from __future__ import annotations

import argparse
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
    spot_pass,
)
from lme.budget_day import day_file, ensure_room  # noqa: E402
from lme.config import load_run_config  # noqa: E402
from lme.judge_batch import dump_jsonl, run_judge_pass  # noqa: E402
from lme.llm import Budget, FakeLLM, OpenRouterLLM  # noqa: E402
from lme.metrics import wilson_interval  # noqa: E402
from lme.rule_judge import rule_match  # noqa: E402

STAGE = ROOT / "spec" / "stages" / "s06-performance"
CHECKS = STAGE / "checks"
VALIDATION = CHECKS / "validation"
PRIMARY_JUDGE = "google/gemma-4-31b-it:free"


def _load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def _load_rows(sample: dict) -> dict[str, dict]:
    """item_id → prediction row (from pinned run folders)."""
    out: dict[str, dict] = {}
    for arch_meta in sample["arches"]:
        arch = arch_meta["arch"]
        run = arch_meta["run"]
        path = ROOT / "results" / "lme" / arch / run / "predictions.jsonl"
        rows = {
            json.loads(line)["question_id"]: json.loads(line)
            for line in path.read_text(encoding="utf-8").splitlines()
            if line.strip()
        }
        for item in sample["items"]:
            if item["arch"] != arch or item["run"] != run:
                continue
            row = rows[item["qid"]]
            out[item["id"]] = row
    return out


def _items_for(sample: dict, rows: dict[str, dict], *, spot_only: bool = False):
    selected = [it for it in sample["items"] if (it["spot"] if spot_only else True)]
    return [judge_item_from_prediction(item_id=it["id"], row=rows[it["id"]]) for it in selected], {
        it["id"]: bool(it["laguna_label"]) for it in selected
    }


def _wilson_str(k: int, n: int) -> str:
    wi = wilson_interval(k, n)
    if wi is None:
        return "n/a"
    return f"[{wi[0]:.3f}, {wi[1]:.3f}]"


class LagunaEchoLLM:
    """Offline stand-in: returns saved Laguna labels so the driver can be tested without API."""

    def __init__(self, labels: dict[str, bool]) -> None:
        self.labels = dict(labels)
        self.last_item_id: str | None = None
        self.http_calls = 0
        self.cache_hits = {"write": 0, "query": 0, "read": 0, "judge": 0}
        self.real_calls_by_role = {"write": 0, "query": 0, "read": 0, "judge": 0}
        self.call_log = []

    def chat(self, messages, *, model, max_tokens, role, temperature, fallbacks=None, seed=None, prompt_version=None, setting=None):
        from lme.llm import CallRecord, LLMResult
        import re

        user = messages[-1]["content"] if messages else ""
        ids = re.findall(r"(?m)^Item (\S+)\s*$", user or "")
        if ids:
            lines = []
            for i in ids:
                if i == "guard-yes":
                    lines.append(f"{i} yes")
                elif i == "guard-no":
                    lines.append(f"{i} no")
                else:
                    lines.append(f"{i} {'yes' if self.labels.get(i, True) else 'no'}")
            text = "\n".join(lines)
        else:
            # Single-mode official prompt: recover item by matching question text is fragile;
            # the driver always batches for size>0. For spot, match gold/answer block.
            # Fall back: scan labels keys appearing nowhere — spot uses one call per item
            # and we key off a side channel set by the driver via last_item_id.
            item_id = getattr(self, "last_item_id", None)
            if item_id is None:
                # Heuristic: first study id whose question appears in the prompt.
                text = "yes"
                for iid, lab in self.labels.items():
                    # item ids look like arch/run/qid — use qid fragment from gold lines.
                    qid = iid.rsplit("/", 1)[-1]
                    if qid in user or iid in user:
                        text = "yes" if lab else "no"
                        break
            else:
                text = "yes" if self.labels.get(item_id, True) else "no"
        result = LLMResult(
            text=text,
            model="fake-judge",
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
                model=result.model,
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
        return result


def _make_llm(*, fake: bool, max_calls: int, labels: dict[str, bool] | None = None):
    if fake:
        return LagunaEchoLLM(labels or {}), "fake"
    cfg = load_run_config(ROOT, "A72")
    budget = Budget(max_calls)
    llm = OpenRouterLLM(
        api_key=os.environ.get("OPENROUTER_API_KEY", ""),
        budget=budget,
        temperature=0,
        cache_dir=ROOT / "cache" / "llm" / "s" / "v2",
        setting="s",
        prompt_version="v1",
        default_fallbacks=[],
    )
    return llm, "real"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fake", action="store_true", help="FakeLLM only (no OpenRouter)")
    parser.add_argument("--spot-only", action="store_true")
    parser.add_argument("--skip-spot", action="store_true")
    parser.add_argument("--max-calls", type=int, default=80)
    args = parser.parse_args()

    sample = _load_json(CHECKS / "sample-ids.json")
    rules = _load_json(CHECKS / "pass-rules.json")
    guards = load_guards(CHECKS / "reference-guards.json")
    rows = _load_rows(sample)
    VALIDATION.mkdir(parents=True, exist_ok=True)

    study_all, laguna_all = _items_for(sample, rows, spot_only=False)
    llm, mode = _make_llm(fake=args.fake, max_calls=args.max_calls, labels=laguna_all)
    if hasattr(llm, "last_item_id"):
        llm.last_item_id = None
    ledger = ItemLedger(ROOT, setting="s")
    report: list[str] = [
        "# s06 validation report",
        f"Written: {datetime.now(timezone.utc).isoformat()}",
        f"Mode: {mode}",
        "",
    ]
    call_counts: dict[str, int] = {}
    total_real = 0
    spot_labels: dict[str, bool] = {}
    chosen_size: int | None = None
    size_results: dict[int, dict] = {}

    # --- Spot check ---
    if not args.skip_spot:
        spot_items, laguna_spot = _items_for(sample, rows, spot_only=True)
        spot = run_judge_pass(
            llm,
            spot_items,
            model=PRIMARY_JUDGE,
            batch_size=0,
            max_tokens=int(rules["spot"]["max_tokens"]),
            setting="s",
            ledger=ledger,
            read_item_cache=False,
            guards=[],
            fallbacks=[],
            seed=42,
        )
        call_counts["spot"] = spot.real_calls
        total_real += spot.real_calls
        dump_jsonl(VALIDATION / "spot.prompts.jsonl", spot.prompts)
        dump_jsonl(VALIDATION / "spot.replies.jsonl", spot.replies)
        non_primary = [r for r in spot.rows if r.model != PRIMARY_JUDGE and mode == "real"]
        labels = {r.item_id: r.label for r in spot.rows}
        spot_labels = labels
        # Exclude non-primary from denominator.
        for r in non_primary:
            labels.pop(r.item_id, None)
            laguna_spot.pop(r.item_id, None)
        k, n = agreement_count(labels, laguna_spot)
        ok = spot_pass(k, n, min_agree=int(rules["spot"]["pass_min_agree"])) and len(non_primary) < int(
            rules["spot"]["non_primary_rows_stop_at"]
        )
        report += [
            "## Spot check (Gemma single vs Laguna)",
            f"Agreement: {k}/{n} ({(k / n if n else 0):.3f}) Wilson {_wilson_str(k, n)}",
            f"Non-primary rows: {len(non_primary)}",
            f"Pass: {ok}",
            "",
        ]
        (VALIDATION / "spot.summary.json").write_text(
            json.dumps(
                {
                    "k": k,
                    "n": n,
                    "ok": ok,
                    "labels": labels,
                    "laguna": laguna_spot,
                    "non_primary": [r.item_id for r in non_primary],
                    "real_calls": spot.real_calls,
                },
                indent=2,
            )
            + "\n",
            encoding="utf-8",
        )
        if not ok:
            report.append("STOP: spot check failed (judge-model drift). Do not start batch sweep.")
            (VALIDATION / "report.md").write_text("\n".join(report) + "\n", encoding="utf-8")
            print("\n".join(report))
            return 2
        if args.spot_only:
            (VALIDATION / "report.md").write_text("\n".join(report) + "\n", encoding="utf-8")
            print("\n".join(report))
            return 0

    # --- Batch sizes ---
    study_items, laguna80 = _items_for(sample, rows, spot_only=False)
    order = list(rules["batch"]["order"])
    if rules["batch"].get("size_4_only_if_8_fails"):
        pass  # 4 appended later if needed
    passing: list[int] = []
    for size in order:
        if total_real > int(rules["validation_call_stop"]):
            report.append(f"STOP: validation calls {total_real} > {rules['validation_call_stop']}")
            break
        res = run_judge_pass(
            llm,
            study_items,
            model=PRIMARY_JUDGE,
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
        call_counts[f"batch_{size}"] = res.real_calls
        total_real += res.real_calls
        dump_jsonl(VALIDATION / f"batch{size}.prompts.jsonl", res.prompts)
        dump_jsonl(VALIDATION / f"batch{size}.replies.jsonl", res.replies)
        labels = dict(res.study_labels)
        non_primary_ids = [
            r.item_id
            for r in res.rows
            if (not r.is_guard) and r.model != PRIMARY_JUDGE and mode == "real"
        ]
        for i in non_primary_ids:
            labels.pop(i, None)
        base = {i: laguna80[i] for i in labels}
        if len(non_primary_ids) >= 5:
            size_results[size] = {"ok": False, "reason": "too many fallback rows", "labels": labels}
            report += [f"## Batch {size}", f"STOP size: {len(non_primary_ids)} non-primary rows", ""]
            continue
        k, n = agreement_count(labels, base)
        lenient, strict = flips_by_direction(labels, base)
        ok = res.ok and batch_size_pass(
            agree=k,
            n=n,
            lenient=lenient,
            min_agreement=float(rules["batch"]["min_agreement"]),
            lenient_max=int(rules["batch"]["lenient_flips_max"]),
        )
        # Named qids unchanged or stricter vs Laguna.
        named_ok = True
        for qid in rules["batch"]["named_qids_same_label"]:
            for iid, lab in labels.items():
                if iid.endswith("/" + qid) or iid.split("/")[-1] == qid:
                    if lab and not base[iid]:
                        named_ok = False  # lenient on a named canary/gold
        ok = ok and named_ok
        size_results[size] = {
            "ok": ok,
            "k": k,
            "n": n,
            "lenient": lenient,
            "strict": strict,
            "labels": labels,
            "real_calls": res.real_calls,
            "errors": res.errors,
            "guard_errors": res.guard_errors,
        }
        report += [
            f"## Batch {size}",
            f"Agreement: {k}/{n} ({(k / n if n else 0):.3f}) Wilson {_wilson_str(k, n)}",
            f"Lenient ({len(lenient)}): {lenient}",
            f"Strict ({len(strict)}): {strict}",
            f"Pass: {ok}",
            "",
        ]
        if ok:
            passing.append(size)
        if size == 8 and not ok and rules["batch"].get("size_4_only_if_8_fails"):
            order = list(order) + [4]

    # Monotonic: larger may not pass if a smaller already-run size failed.
    if 16 in size_results and 8 in size_results:
        if size_results[16]["ok"] and not size_results[8]["ok"]:
            report.append("STOP: non-monotonic (16 pass, 8 fail)")
            (VALIDATION / "report.md").write_text("\n".join(report) + "\n", encoding="utf-8")
            print("\n".join(report))
            return 3

    if not passing:
        if 4 in size_results and not size_results[4]["ok"]:
            report.append("STOP: batch 4 failed")
        else:
            report.append("STOP: no batch size passed")
        (VALIDATION / "report.md").write_text("\n".join(report) + "\n", encoding="utf-8")
        print("\n".join(report))
        return 3

    chosen_size = max(passing)
    report.append(f"Chosen size (pre-shuffle): {chosen_size} (largest passing)")

    # --- Shuffle of winner ---
    rng = random.Random(int(rules["batch"]["shuffle_seed"]))
    ids = [it.item_id for it in study_items]
    shuffled = list(ids)
    rng.shuffle(shuffled)
    sh = run_judge_pass(
        llm,
        study_items,
        model=PRIMARY_JUDGE,
        batch_size=chosen_size,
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
    call_counts[f"shuffle_{chosen_size}"] = sh.real_calls
    total_real += sh.real_calls
    dump_jsonl(VALIDATION / f"shuffle{chosen_size}.prompts.jsonl", sh.prompts)
    dump_jsonl(VALIDATION / f"shuffle{chosen_size}.replies.jsonl", sh.replies)
    first_labels = size_results[chosen_size]["labels"]
    second_labels = dict(sh.study_labels)
    base = {i: laguna80[i] for i in first_labels if i in laguna80}
    d1 = disagree_set(first_labels, base)
    d2 = disagree_set(second_labels, {i: laguna80[i] for i in second_labels if i in laguna80})
    pos_ok, pos_errs = position_ok(
        first_disagree=d1,
        second_disagree=d2,
        named_qids=list(rules["batch"]["named_qids_same_label"]),
        labels_a=first_labels,
        labels_b=second_labels,
        max_diff=int(rules["batch"]["position_disagree_set_max_diff"]),
    )
    report += [
        f"## Shuffle (size {chosen_size}, seed {rules['batch']['shuffle_seed']})",
        f"Disagree-set A: {sorted(d1)}",
        f"Disagree-set B: {sorted(d2)}",
        f"Symmetric diff: {sorted(d1.symmetric_difference(d2))}",
        f"Position pass: {pos_ok} {pos_errs}",
        "",
    ]
    if not pos_ok:
        # Fall back to next smaller passing size if any.
        smaller = [s for s in passing if s < chosen_size]
        if not smaller:
            report.append("STOP: shuffle position failed and no smaller size passed")
            (VALIDATION / "report.md").write_text("\n".join(report) + "\n", encoding="utf-8")
            print("\n".join(report))
            return 4
        chosen_size = max(smaller)
        report.append(f"Chosen size after shuffle fail: {chosen_size}")

    # --- Ledger replay (must be 0 new real calls) ---
    replay = run_judge_pass(
        llm,
        study_items,
        model=PRIMARY_JUDGE,
        batch_size=chosen_size,
        max_tokens=int(rules["batch"]["judge_max_tokens"]),
        setting="s",
        ledger=ledger,
        read_item_cache=True,
        guards=guards,
        fallbacks=[],
        seed=42,
        length_retry_tokens=int(rules["batch"]["length_retry_max_tokens"]),
    )
    call_counts[f"replay_{chosen_size}"] = replay.real_calls
    report += [
        f"## Ledger replay (size {chosen_size})",
        f"Real calls: {replay.real_calls} (expect 0)",
        f"Ledger hits: {replay.ledger_hits}",
        "",
    ]
    if replay.real_calls != 0 and mode == "real":
        report.append("STOP: ledger replay paid real calls")
        (VALIDATION / "report.md").write_text("\n".join(report) + "\n", encoding="utf-8")
        print("\n".join(report))
        return 5

    # --- Separation table for the 16 ---
    if spot_labels:
        report.append("## Separation table (spot 16)")
        report.append("| item | Laguna | Gemma-single | batched | drift | batching |")
        report.append("|---|---|---|---|---|---|")
        batched16 = size_results.get(chosen_size, {}).get("labels") or size_results.get(16, {}).get("labels") or {}
        for it in sample["items"]:
            if not it["spot"]:
                continue
            iid = it["id"]
            lag = bool(it["laguna_label"])
            gem = bool(spot_labels.get(iid))
            bat = bool(batched16.get(iid)) if iid in batched16 else ""
            drift = gem != lag
            batching = (bat != gem) if bat != "" else ""
            report.append(f"| `{iid}` | {lag} | {gem} | {bat} | {drift} | {batching} |")
        report.append("")

    # --- Rule judge vs chosen batched ---
    chosen_labels = size_results[chosen_size]["labels"]
    disagreements = []
    for it in sample["items"]:
        row = rows[it["id"]]
        rm = rule_match(
            question_id=it["qid"],
            question_type=str(row.get("question_type") or ""),
            gold=str(row.get("gold") or ""),
            answer=str(row.get("answer") or ""),
        )
        if rm is None:
            continue
        lab = chosen_labels.get(it["id"])
        if lab is None:
            continue
        if bool(rm) != bool(lab):
            disagreements.append({"id": it["id"], "rule": rm, "batched": lab})
    report += [
        "## Rule judge (A12)",
        "none" if not disagreements else json.dumps(disagreements, indent=2),
        "",
        "## Call counts",
        json.dumps(call_counts, indent=2),
        f"Total real (this process): {total_real}",
        "",
        f"## Chosen batch size: **{chosen_size}** (largest size that passed A8 including shuffle)",
    ]
    (VALIDATION / "report.md").write_text("\n".join(report) + "\n", encoding="utf-8")
    (VALIDATION / "summary.json").write_text(
        json.dumps(
            {
                "chosen_size": chosen_size,
                "call_counts": call_counts,
                "total_real": total_real,
                "size_results": {
                    str(k): {kk: vv for kk, vv in v.items() if kk != "labels"}
                    for k, v in size_results.items()
                },
                "rule_disagreements": disagreements,
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    print("\n".join(report))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
