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
ULTRA_JUDGE = "nvidia/nemotron-3-ultra-550b-a55b:free"
VL_JUDGE = "nvidia/nemotron-3.5-super-vl:free"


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
    parser.add_argument("--max-calls", type=int, default=120)
    parser.add_argument(
        "--model",
        default=PRIMARY_JUDGE,
        help=f"Judge model id. SC7: {ULTRA_JUDGE} then {VL_JUDGE}.",
    )
    parser.add_argument(
        "--out",
        default="",
        help="Artifact directory. Default checks/validation/. SC7 uses checks/validation/ultra and .../vl.",
    )
    parser.add_argument(
        "--min-agreement",
        type=float,
        default=None,
        help="Pass floor vs saved Laguna. Default: pass-rules batch.min_agreement. SC7 uses 0.90.",
    )
    parser.add_argument(
        "--prefer-agreement",
        type=float,
        default=None,
        help="If any passing size is at least this, pick the largest such size. SC7 uses 0.95.",
    )
    parser.add_argument(
        "--lenient-max",
        type=int,
        default=None,
        help="Max lenient flips. Default: pass-rules. SC7 90%% bar uses 12 so agreement binds.",
    )
    parser.add_argument("--call-stop", type=int, default=None)
    parser.add_argument("--spot-max-tokens", type=int, default=None)
    args = parser.parse_args()

    sample = _load_json(CHECKS / "sample-ids.json")
    rules = _load_json(CHECKS / "pass-rules.json")
    guards = load_guards(CHECKS / "reference-guards.json")
    rows = _load_rows(sample)
    out_dir = Path(args.out) if args.out else VALIDATION
    if not out_dir.is_absolute():
        out_dir = ROOT / out_dir
    out_dir.mkdir(parents=True, exist_ok=True)
    judge_model = args.model
    min_agreement = (
        float(args.min_agreement)
        if args.min_agreement is not None
        else float(rules["batch"]["min_agreement"])
    )
    prefer_agreement = (
        float(args.prefer_agreement) if args.prefer_agreement is not None else min_agreement
    )
    lenient_max = (
        int(args.lenient_max)
        if args.lenient_max is not None
        else int(rules["batch"]["lenient_flips_max"])
    )
    call_stop = int(args.call_stop) if args.call_stop is not None else int(rules["validation_call_stop"])
    spot_max_tokens = (
        int(args.spot_max_tokens)
        if args.spot_max_tokens is not None
        else int(rules["spot"]["max_tokens"])
    )

    study_all, laguna_all = _items_for(sample, rows, spot_only=False)
    llm, mode = _make_llm(fake=args.fake, max_calls=args.max_calls, labels=laguna_all)
    if hasattr(llm, "last_item_id"):
        llm.last_item_id = None
    ledger = ItemLedger(ROOT, setting="s")
    inputs = []
    for it in sample["items"]:
        row = rows[it["id"]]
        inputs.append(
            {
                "id": it["id"],
                "arch": it["arch"],
                "run": it["run"],
                "qid": it["qid"],
                "spot": bool(it["spot"]),
                "laguna_label": bool(it["laguna_label"]),
                "question_type": row.get("question_type"),
                "question": row.get("question"),
                "gold": row.get("gold"),
                "answer": row.get("answer"),
                "saved_judge_label": row.get("judge_label"),
                "saved_judge_model": row.get("judge_model"),
            }
        )
    (out_dir / "inputs.json").write_text(json.dumps(inputs, indent=2) + "\n", encoding="utf-8")
    report: list[str] = [
        "# s06 validation report",
        f"Written: {datetime.now(timezone.utc).isoformat()}",
        f"Mode: {mode}",
        f"Judge model: `{judge_model}`",
        f"Artifacts: `{out_dir}`",
        f"Inputs: `inputs.json` ({len(inputs)} saved answers, no new reader calls)",
        f"Pass floor: {min_agreement:.2f} vs saved Laguna; prefer ≥ {prefer_agreement:.2f} when choosing the larger size",
        f"Lenient flips max: {lenient_max}",
        f"Call stop: {call_stop}",
        f"Spot max_tokens: {spot_max_tokens}",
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
            model=judge_model,
            batch_size=0,
            max_tokens=spot_max_tokens,
            setting="s",
            ledger=ledger,
            read_item_cache=False,
            guards=[],
            fallbacks=[],
            seed=42,
        )
        call_counts["spot"] = spot.real_calls
        total_real += spot.real_calls
        dump_jsonl(out_dir / "spot.prompts.jsonl", spot.prompts)
        dump_jsonl(out_dir / "spot.replies.jsonl", spot.replies)
        non_primary = [r for r in spot.rows if r.model != judge_model and mode == "real"]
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
            f"## Spot check ({judge_model} single vs Laguna)",
            f"Agreement: {k}/{n} ({(k / n if n else 0):.3f}) Wilson {_wilson_str(k, n)}",
            f"Non-primary rows: {len(non_primary)}",
            f"Pass: {ok}",
            "",
        ]
        (out_dir / "spot.summary.json").write_text(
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
            report.append(
                "Spot check is under the pass line. Continuing the batch sweep so drift and batching stay separable."
            )
            (out_dir / "report.md").write_text("\n".join(report) + "\n", encoding="utf-8")
        if args.spot_only:
            (out_dir / "report.md").write_text("\n".join(report) + "\n", encoding="utf-8")
            print("\n".join(report))
            return 0

    # --- Batch sizes ---
    study_items, laguna80 = _items_for(sample, rows, spot_only=False)
    order = list(rules["batch"]["order"])
    if rules["batch"].get("size_4_only_if_8_fails"):
        pass  # 4 appended later if needed
    passing: list[int] = []
    for size in order:
        if total_real > call_stop:
            report.append(f"STOP: validation calls {total_real} > {call_stop}")
            break
        res = run_judge_pass(
            llm,
            study_items,
            model=judge_model,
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
        dump_jsonl(out_dir / f"batch{size}.prompts.jsonl", res.prompts)
        dump_jsonl(out_dir / f"batch{size}.replies.jsonl", res.replies)
        labels = dict(res.study_labels)
        non_primary_ids = [
            r.item_id
            for r in res.rows
            if (not r.is_guard) and r.model != judge_model and mode == "real"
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
            min_agreement=min_agreement,
            lenient_max=lenient_max,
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
            # Mutate the same list the for-loop is iterating (reassignment would skip 4).
            if 4 not in order:
                order.append(4)

    if 16 in size_results and 8 in size_results:
        if size_results[16].get("ok") and not size_results[8].get("ok"):
            report.append(
                "Note: size 16 passed and size 8 did not. Keeping 16 if it stays the chosen size."
            )

    if not passing:
        if 4 in size_results and not size_results[4]["ok"]:
            report.append("STOP: batch 4 failed")
        else:
            report.append("STOP: no batch size passed")
        (out_dir / "report.md").write_text("\n".join(report) + "\n", encoding="utf-8")
        print("\n".join(report))
        return 3

    def _rate(size: int) -> float:
        rec = size_results[size]
        n = rec.get("n") or 0
        return (rec.get("k") or 0) / n if n else 0.0

    preferred = [s for s in passing if _rate(s) + 1e-12 >= prefer_agreement]
    pool = preferred or passing
    chosen_size = max(pool)
    band = "preferred band" if preferred else "pass floor only"
    report.append(
        f"Chosen size (pre-shuffle): {chosen_size} ({band}; "
        f"passing {passing}, preferred {preferred})"
    )

    # --- Shuffle of winner (retry on next-smaller size if the larger fails) ---
    shuffle_candidates = [chosen_size] + [s for s in sorted(passing, reverse=True) if s < chosen_size]
    shuffle_ok = False
    for try_size in shuffle_candidates:
        rng = random.Random(int(rules["batch"]["shuffle_seed"]))
        ids = [it.item_id for it in study_items]
        shuffled = list(ids)
        rng.shuffle(shuffled)
        sh = run_judge_pass(
            llm,
            study_items,
            model=judge_model,
            batch_size=try_size,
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
        call_counts[f"shuffle_{try_size}"] = sh.real_calls
        total_real += sh.real_calls
        dump_jsonl(out_dir / f"shuffle{try_size}.prompts.jsonl", sh.prompts)
        dump_jsonl(out_dir / f"shuffle{try_size}.replies.jsonl", sh.replies)
        first_labels = size_results[try_size]["labels"]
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
            f"## Shuffle (size {try_size}, seed {rules['batch']['shuffle_seed']})",
            f"Disagree-set A: {sorted(d1)}",
            f"Disagree-set B: {sorted(d2)}",
            f"Symmetric diff: {sorted(d1.symmetric_difference(d2))}",
            f"Position pass: {pos_ok} {pos_errs}",
            "",
        ]
        if pos_ok:
            chosen_size = try_size
            shuffle_ok = True
            break
        report.append(f"Shuffle failed at size {try_size}; trying next smaller passing size if any.")
    if not shuffle_ok:
        report.append("STOP: shuffle position failed for every passing size")
        (out_dir / "report.md").write_text("\n".join(report) + "\n", encoding="utf-8")
        print("\n".join(report))
        return 4

    # --- Ledger replay (must be 0 new real calls) ---
    replay = run_judge_pass(
        llm,
        study_items,
        model=judge_model,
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
        (out_dir / "report.md").write_text("\n".join(report) + "\n", encoding="utf-8")
        print("\n".join(report))
        return 5

    # --- Separation table for the 16 ---
    if spot_labels:
        report.append("## Separation table (spot 16)")
        report.append("| item | Laguna | single | batched | drift | batching |")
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

    chosen_labels = size_results[chosen_size]["labels"]
    report.append(f"## Study labels (size {chosen_size})")
    report.append("| item | Laguna | batched | match |")
    report.append("|---|---|---|---|")
    study_rows = []
    for it in sample["items"]:
        iid = it["id"]
        lag = bool(it["laguna_label"])
        if iid not in chosen_labels:
            continue
        bat = bool(chosen_labels[iid])
        report.append(f"| `{iid}` | {lag} | {bat} | {bat == lag} |")
        study_rows.append({"id": iid, "laguna": lag, "batched": bat, "match": bat == lag})
    report.append("")
    (out_dir / "labels.json").write_text(
        json.dumps(
            {
                "model": judge_model,
                "chosen_size": chosen_size,
                "spot": spot_labels,
                "sizes": {str(k): v.get("labels") for k, v in size_results.items()},
                "chosen": study_rows,
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )

    # --- Rule judge vs chosen batched ---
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
        f"## Chosen batch size: **{chosen_size}**",
        f"Floor {min_agreement:.2f}; prefer {prefer_agreement:.2f} for the larger size. Prompts and replies are the jsonl files in this directory.",
    ]
    (out_dir / "report.md").write_text("\n".join(report) + "\n", encoding="utf-8")
    (out_dir / "summary.json").write_text(
        json.dumps(
            {
                "model": judge_model,
                "min_agreement": min_agreement,
                "prefer_agreement": prefer_agreement,
                "lenient_max": lenient_max,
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
