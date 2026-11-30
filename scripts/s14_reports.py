#!/usr/bin/env python3
"""s14 Phase 0 S1f: V9 per-type / `_abs` tables and S1 recall curves. Zero LLM and zero network calls.

V9 re-reads `predictions.jsonl` of every VALID / LEGACY_REAL accuracy run listed in `findings-ledger.json` for
the main arms on dev sets and tabulates correct / n per question type, `_abs` correct, OVER-ABS and OVER-ANS under
the `_abs`-only judge rule. A run tagged `judge_rule=old` whose `abs_credit_rows` > 0 is rescored with
`lme.parse.abstention_rule_label` (the rule the s12/s13 scripts apply) and flagged `rescored`.

S1 recall curves rank the sessions of each dev question with the production retrieval (hybrid BM25 + bge-small,
RRF k=60, session units, pool 50: the A72 / A75 ranking; the two arms differ only in k) and report, for k = 1..50:
all-evidence recall, any-evidence recall and evidence-turn recall (`has_answer` turns whose session is in the top k).
The ranking is checked against the `retrieved_session_ids` that saved A72 runs stored.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, Collection, Iterable, Mapping, Sequence

from loguru import logger
from pydantic import BaseModel, ConfigDict

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from lme.parse import abstention_rule_label  # noqa: E402
from scripts.s14_build_ledger import NUMBERED, LedgerRow  # noqa: E402

STAGE_REL = "spec/stages/s14-closeout"
LEDGER_JSON = "findings-ledger.json"
CHECKS = "checks"
V9_MD, V9_JSON = "per-type-abs-report.md", "per-type-abs-report.json"
RC_MD, RC_JSON, RC_PNG = "recall-curves.md", "recall-curves.json", "recall-curves.png"

TYPES = (
    "single-session-user",
    "single-session-assistant",
    "single-session-preference",
    "multi-session",
    "knowledge-update",
    "temporal-reasoning",
)
TYPE_SHORT = {
    "single-session-user": "SSU",
    "single-session-assistant": "SSA",
    "single-session-preference": "SSP",
    "multi-session": "MS",
    "knowledge-update": "KU",
    "temporal-reasoning": "TR",
}
ABS_GROUP, ALL_GROUP = "_abs", "ALL"

DEV_SETS = ("pool120", "hard30", "mini", "val40", "m_union61", "m_union61_a75", "m_union61_a82")
MIN_N = 29
ARM_RE = re.compile(
    r"^(?P<arm>A72|A75|A82)(__m_union61)?$"
    r"|^S1[23]-(?P<reader>CUR|CUR-RERUN|TEMP|CON|COMB|SCRATCH-ONLY|TEMP-WORDS-ONLY)(?P<rep>-2)?$"
)
ARM_ORDER = ("A72", "A75", "A82", "CUR", "TEMP", "CON", "COMB", "SCRATCH-ONLY", "TEMP-WORDS-ONLY")

KS = tuple(range(1, 51))
TABLE_KS = (1, 3, 5, 10, 20, 30, 50)
NOISE_FLOOR_RATE = 0.082  # plan.md section 6: floor(n) = 0.082 * n

SET_FILES = {
    "S": {"set": "sets/s08_pool120.json", "history": "data/longmemeval_s_cleaned.json", "arch": "A72"},
    "M": {"set": "sets/m_union61.json", "history": "data/bench/m_union61.json", "arch": "A72__m_union61"},
}
SAVED_RUN_FOR_CHECK = {
    "S": "results/lme/A72/20261105_131455/predictions.jsonl",
    "M": "results/lme/A72__m_union61/20261121_204850/predictions.jsonl",
}


class PredRow(BaseModel):
    model_config = ConfigDict(extra="ignore")

    question_id: str
    question_type: str | None = None
    answer: str | None = None
    abstained: bool | None = None
    judge_label: bool | None = None
    correct: bool | None = None


def is_abs(qid: str) -> bool:
    return str(qid).endswith("_abs")


# ----------------------------------------------------------------------------- V9


def arm_family(arch: str) -> tuple[str, bool] | None:
    """Return (arm family, is_replicate) for the main arms, None for every other arch."""
    m = ARM_RE.match(arch)
    if not m:
        return None
    return (m.group("arm") or m.group("reader").replace("-RERUN", "")), bool(m.group("rep"))


def row_correct(row: PredRow, *, rescore: bool) -> bool:
    """Final correctness of one row. `rescore` applies the `_abs`-only abstention rule before the judge label."""
    if rescore:
        rule = abstention_rule_label(row.question_id, row.answer or "")
        if rule is not None:
            return rule
    if row.correct is not None:
        return row.correct
    return row.judge_label is True


def summarize_rows(rows: Sequence[PredRow], *, rescore: bool) -> dict[str, Any]:
    """Per-type and `_abs` counts. Types count non-`_abs` rows only; `_abs` rows form their own column."""
    by_type: dict[str, dict[str, int]] = {t: {"n": 0, "correct": 0} for t in TYPES}
    abs_n = abs_ok = over_ans = over_abs = correct = 0
    abstained_mismatch = 0
    for r in rows:
        ok = row_correct(r, rescore=rescore)
        correct += ok
        detected = abstention_rule_label(r.question_id, r.answer or "") is not None
        if r.abstained is not None and bool(r.abstained) != detected:
            abstained_mismatch += 1
        if is_abs(r.question_id):
            abs_n += 1
            abs_ok += ok
            over_ans += not r.abstained
        else:
            t = r.question_type or "?"
            cell = by_type.setdefault(t, {"n": 0, "correct": 0})
            cell["n"] += 1
            cell["correct"] += ok
            over_abs += bool(r.abstained)
    return {
        "n": len(rows),
        "correct": correct,
        "by_type": by_type,
        "abs_n": abs_n,
        "abs_correct": abs_ok,
        "over_ans": over_ans,
        "over_abs": over_abs,
        "abstained_flag_mismatch": abstained_mismatch,
    }


def needs_rescore(judge_rule: str, abs_credit_rows: int | None) -> bool:
    return judge_rule == "old" and (abs_credit_rows or 0) > 0


def load_preds(path: Path) -> list[PredRow]:
    out = []
    with path.open(encoding="utf-8") as fh:
        for line in fh:
            if line.strip():
                out.append(PredRow.model_validate_json(line))
    return out


def load_ledger_rows(path: Path) -> list[LedgerRow]:
    data = json.loads(path.read_text(encoding="utf-8"))
    return [LedgerRow.model_validate(r) for r in data["rows"]]


def select_v9_runs(rows: Iterable[LedgerRow]) -> list[tuple[LedgerRow, str, bool]]:
    """Main-arm accuracy runs on dev sets: (ledger row, arm family, is_replicate), sorted by set, arm, time."""
    picked = []
    for r in rows:
        fam = arm_family(r.arch)
        if (
            fam is None
            or r.validity not in NUMBERED
            or r.status not in (None, "success")
            or r.set not in DEV_SETS
            or (r.n or 0) < MIN_N
        ):
            continue
        picked.append((r, fam[0], fam[1]))
    picked.sort(key=lambda t: (DEV_SETS.index(t[0].set), ARM_ORDER.index(t[1]), t[0].created or "", t[0].run))
    return picked


def build_v9(root: Path, ledger_path: Path) -> dict[str, Any]:
    ledger = load_ledger_rows(ledger_path)
    selected = select_v9_runs(ledger)
    logger.info("V9: {} of {} ledger rows selected (main arms, dev sets, n>={})", len(selected), len(ledger), MIN_N)
    runs = []
    for r, fam, replicate in selected:
        preds = load_preds(root / "results" / "lme" / r.run / "predictions.jsonl")
        rescore = needs_rescore(r.judge_rule, r.abs_credit_rows)
        s = summarize_rows(preds, rescore=rescore)
        as_logged = summarize_rows(preds, rescore=False)
        if as_logged["correct"] != r.correct:
            logger.warning("{}: logged correct {} != ledger {}", r.run, as_logged["correct"], r.correct)
        logger.info(
            "{} {} rule={} abs_credit={} -> {}/{} (as logged {}){}",
            r.set, r.run, r.judge_rule, r.abs_credit_rows, s["correct"], s["n"], as_logged["correct"],
            " RESCORED" if rescore else "",
        )
        runs.append(
            {
                "set": r.set,
                "set_status": r.set_status,
                "arm": fam,
                "arch": r.arch,
                "run": r.run,
                "ts": r.run.rsplit("/", 1)[-1],
                "replicate": replicate,
                "judge_rule": r.judge_rule,
                "abs_credit_rows": r.abs_credit_rows,
                "status": "rescored" if rescore else "as-logged",
                "correct_as_logged": as_logged["correct"],
                "ledger_correct": r.correct,
                **s,
            }
        )
    return {
        "meta": {
            "rule": "_abs-only: abstention is correct only on *_abs ids (lme.parse.abstention_rule_label)",
            "dev_sets": list(DEV_SETS),
            "min_n": MIN_N,
            "arms": list(ARM_ORDER),
            "excluded_sets": "fresh40 / fresh_v1 / debug8 / deep_gold_a75 (not dev sets or n < 29)",
            "type_columns_count_non_abs_rows_only": True,
            "over_abs": "abstained answer on a non-_abs id",
            "over_ans": "non-abstaining answer on an _abs id",
            "n_runs": len(runs),
        },
        "runs": runs,
    }


def _cell(c: Mapping[str, int]) -> str:
    return f"{c['correct']}/{c['n']}" if c["n"] else "-"


def render_v9_md(report: Mapping[str, Any]) -> str:
    runs = report["runs"]
    lines = [
        "# V9 per-type and `_abs` report (s14 S1f)",
        "",
        "Generated by `scripts/s14_reports.py` (0 model calls) from `findings-ledger.json` and each run's `predictions.jsonl`.",
        "",
        "- Rule: `_abs`-only (abstention is correct only on `*_abs` ids). Runs tagged `judge_rule=old` with `abs_credit_rows` > 0 are "
        "rescored with `lme.parse.abstention_rule_label` and marked **rescored**; every other run is shown as logged "
        "(`old` runs with 0 credited abstentions score identically under both rules).",
        f"- Scope: arms {', '.join(ARM_ORDER)} (s12/s13 readers: CUR includes `CUR-RERUN`), VALID / LEGACY_REAL, n >= {MIN_N}, "
        f"dev sets {', '.join(DEV_SETS)}. Fresh sets (fresh40, fresh_v1), debug8 and deep_gold_a75 are left out.",
        "- Columns: type cells count **non-`_abs`** rows only (`correct/n`); `_abs ok` = `_abs` correct/n; OVER-ABS = abstained on a "
        "non-`_abs` id; OVER-ANS = answered (did not abstain) on an `_abs` id. `total` = all rows.",
        "- Dev sets are selected sets (see `set_status`): these are descriptive baselines, not headlines. Rows on one set differ in "
        "reader, pack and judge mode; do not rank them across `set_status`.",
        "",
    ]
    for set_name in DEV_SETS:
        sub = [r for r in runs if r["set"] == set_name]
        if not sub:
            continue
        lines += [f"## {set_name}", ""]
        lines.append(
            "| arm | run ts | rule | status | set status | total | " + " | ".join(TYPE_SHORT[t] for t in TYPES)
            + " | `_abs` ok | OVER-ABS | OVER-ANS |"
        )
        lines.append("|---|---|---|---|---|---:|" + "---:|" * len(TYPES) + "---:|---:|---:|")
        for r in sub:
            total = f"{r['correct']}/{r['n']}"
            if r["status"] == "rescored":
                total += f" (logged {r['correct_as_logged']})"
            name = r["arch"] + ("" if not r["replicate"] else " (rep)")
            lines.append(
                f"| {name} | {r['ts']} | {r['judge_rule']} | {r['status']} | {r['set_status']} | {total} | "
                + " | ".join(_cell(r["by_type"].get(t, {"n": 0, "correct": 0})) for t in TYPES)
                + f" | {r['abs_correct']}/{r['abs_n']} | {r['over_abs']} | {r['over_ans']} |"
            )
        lines.append("")
    resc = [r for r in runs if r["status"] == "rescored"]
    lines += [
        "## Notes",
        "",
        f"- Rescored runs: {len(resc)}; total correct removed: {sum(r['correct_as_logged'] - r['correct'] for r in resc)}.",
        "- M-setting rows on `m_union61` come from the retrieval arms `A72/A75/A82__m_union61` (A72 session units k=5, A75 session units k=10, "
        "A82 turn units k=10) and from s13 replays on saved packs (`m_union61`, `m_union61_a75`, `m_union61_a82`); the replay packs are different "
        "contexts of the same questions.",
        "- `contaminated` = TEMP-family arm on val40 / m_union61 (TEMP was selected there); `selected` = any other arm on a dev set.",
        "- OVER-ABS / OVER-ANS use the logged `abstained` flag (as `scripts/s13_summarize.py` does). The flag disagrees with "
        f"`lme.parse.abstained` on the answer text in {sum(r['abstained_flag_mismatch'] for r in runs)} row(s) across all runs "
        "(`abstained_flag_mismatch` in the json); rescored correctness uses the answer text.",
        "",
    ]
    return "\n".join(lines)


# ----------------------------------------------------------------------------- S1 recall


def group_of(qid: str, qtype: str) -> str:
    return ABS_GROUP if is_abs(qid) else qtype


def recall_row(
    ranked: Sequence[str],
    gold: Collection[str],
    turn_counts: Mapping[str, int],
    ks: Sequence[int] = KS,
) -> dict[str, dict[int, float | bool | None]]:
    """Recall of one question at each k. `ranked` = original session ids in rank order (top of the pool).

    all / any: gold sessions all / at least one in the top k. turn: share of `has_answer` turns whose session is
    in the top k (None when the question has no labelled turn).
    """
    gold_set = set(gold)
    total_turns = sum(turn_counts.values())
    out: dict[str, dict[int, Any]] = {"all": {}, "any": {}, "turn": {}}
    for k in ks:
        top = set(ranked[:k])
        out["all"][k] = bool(gold_set) and gold_set <= top
        out["any"][k] = bool(gold_set & top)
        out["turn"][k] = (sum(c for s, c in turn_counts.items() if s in top) / total_turns) if total_turns else None
    return out


def aggregate_recall(
    rows: Sequence[tuple[str, str, dict[str, dict[int, Any]]]],
    ks: Sequence[int] = KS,
) -> dict[str, Any]:
    """rows: (qid, question_type, recall_row). Groups: each type (non-`_abs`), `_abs`, ALL (every question)."""
    buckets: dict[str, list[dict]] = defaultdict(list)
    for qid, qtype, rr in rows:
        buckets[group_of(qid, qtype)].append(rr)
        buckets[ALL_GROUP].append(rr)
    out: dict[str, Any] = {}
    for group, items in buckets.items():
        n = len(items)
        turn_items = [it for it in items if it["turn"][ks[0]] is not None]
        out[group] = {
            "n": n,
            "n_turn": len(turn_items),
            "all_hits": {str(k): sum(it["all"][k] for it in items) for k in ks},
            "all": {str(k): sum(it["all"][k] for it in items) / n for k in ks},
            "any": {str(k): sum(it["any"][k] for it in items) / n for k in ks},
            "turn": {
                str(k): (sum(it["turn"][k] for it in turn_items) / len(turn_items)) if turn_items else None for k in ks
            },
        }
    return out


def group_order(groups: Iterable[str]) -> list[str]:
    present = set(groups)
    return [g for g in (*TYPES, ABS_GROUP, ALL_GROUP) if g in present] + sorted(present - set(TYPES) - {ABS_GROUP, ALL_GROUP})


def matters_at(agg: Mapping[str, Any], k: int) -> dict[str, dict[str, Any]]:
    """Heuristic: is all-evidence recall at k short of 1.0 by more questions than the plan's noise floor 0.082 * n?"""
    out = {}
    for g, a in agg.items():
        missing = a["n"] - a["all_hits"][str(k)]
        floor = NOISE_FLOOR_RATE * a["n"]
        out[g] = {"n": a["n"], "missing": missing, "floor": round(floor, 2), "matters": missing > floor}
    return out


def rank_session_ids(pair, embedder, root: Path, *, k: int = max(KS), pool: int = 50, rrf_k: int = 60) -> list[str]:
    """Production A72 / A75 ranking (session units, hybrid BM25 + dense, RRF) as original session ids."""
    from lme.retrieve import ItemIndex, retrieve
    from lme.types import QueryPlan
    from lme.units import sessions_to_items

    public, gold = pair
    items = sessions_to_items(public, tuple(gold.context_session_ids))
    index = ItemIndex(items, embedder=embedder)
    ranked = retrieve(
        index,
        QueryPlan(queries=(public.question,)),
        store="C-HYBRID",
        rank="E-RRF",
        k=k,
        pool=pool,
        rrf_k=rrf_k,
        root=root,
    )
    by_id = {it.item_id: it for it in items}
    return [by_id[item_id].original_session_id for item_id, _ in ranked]


def turn_counts_of(row: Mapping[str, Any]) -> Counter:
    """`has_answer` turns per original session id, from the raw dataset row."""
    counts: Counter = Counter()
    for sid, turns in zip(row["haystack_session_ids"], row["haystack_sessions"], strict=True):
        n = sum(1 for t in turns if t.get("has_answer"))
        if n:
            counts[sid] += n
    return counts


def check_against_saved(ranked_by_qid: Mapping[str, Sequence[str]], saved_path: Path, k: int = 5) -> dict[str, Any]:
    """Share of questions whose top-k here equals the top-k stored in a saved A72 run (order included)."""
    same = compared = 0
    differing: list[str] = []
    with saved_path.open(encoding="utf-8") as fh:
        for line in fh:
            row = json.loads(line)
            qid = row["question_id"]
            saved = row.get("retrieved_session_ids") or row.get("reader_context_ids")
            if qid not in ranked_by_qid or not saved:
                continue
            compared += 1
            if list(saved[:k]) == list(ranked_by_qid[qid][:k]):
                same += 1
            else:
                differing.append(qid)
    return {"saved_run": str(saved_path), "k": k, "compared": compared, "identical_top_k": same, "n_differing": len(differing)}


def build_recall_for_setting(setting: str, root: Path, embedder) -> dict[str, Any]:
    from lme.data import load_id_list, load_rows, to_pair

    spec = SET_FILES[setting]
    t0 = time.time()
    ids = load_id_list(root / spec["set"])
    logger.info("S1 {}: loading {} ({} qids from {})", setting, spec["history"], len(ids), spec["set"])
    raw = {r["question_id"]: r for r in load_rows(root / spec["history"]) if r["question_id"] in set(ids)}
    missing = [q for q in ids if q not in raw]
    if missing:
        raise KeyError(f"{len(missing)} qids missing from {spec['history']}")
    ranked_by_qid: dict[str, list[str]] = {}
    rows = []
    n_no_gold = 0
    for i, qid in enumerate(ids):
        row = raw[qid]
        if not row["answer_session_ids"]:
            n_no_gold += 1
            continue
        ranked = rank_session_ids(to_pair(row), embedder, root)
        ranked_by_qid[qid] = ranked
        rows.append((qid, row["question_type"], recall_row(ranked, row["answer_session_ids"], turn_counts_of(row))))
        if (i + 1) % 20 == 0:
            logger.info("S1 {}: ranked {}/{} ({:.0f}s)", setting, i + 1, len(ids), time.time() - t0)
    check = check_against_saved(ranked_by_qid, root / SAVED_RUN_FOR_CHECK[setting])
    logger.info("S1 {}: top-5 identical to saved run for {}/{}", setting, check["identical_top_k"], check["compared"])
    agg = aggregate_recall(rows)
    n_turn_labels = sum(1 for r in raw.values() for s in r["haystack_sessions"] for t in s if t.get("has_answer"))
    haystack_sizes = [len(r["haystack_session_ids"]) for r in raw.values()]
    return {
        "setting": setting,
        "set_file": spec["set"],
        "history_file": spec["history"],
        "n_questions": len(ids),
        "n_without_gold_ids": n_no_gold,
        "haystack_sessions_per_question": {"min": min(haystack_sizes), "max": max(haystack_sizes)},
        "n_has_answer_turns_in_set": n_turn_labels,
        "groups": agg,
        "recall_at_10_matters": matters_at(agg, 10),
        "ranking_check_vs_saved_A72": check,
        "seconds": round(time.time() - t0, 1),
    }


def build_recall(root: Path, settings: Sequence[str]) -> dict[str, Any]:
    from lme.emb import make_embedder

    embedder = make_embedder("fastembed", root=root)
    out = {s: build_recall_for_setting(s, root, embedder) for s in settings}
    encoder_started = getattr(embedder, "_enc", None) is not None
    logger.info("fastembed encoder started (embedding cache miss): {}", encoder_started)
    return {
        "meta": {
            "retrieval": "hybrid BM25 (in-repo Okapi) + fastembed bge-small, RRF k=60, pool 50, session units "
            "(configs/archs/A72.yaml; A75 differs only in k)",
            "ks": [KS[0], KS[-1]],
            "sets": "dev (selected), not headlines: S = sets/s08_pool120.json, M = sets/m_union61.json",
            "groups": "six question types (non-_abs rows), _abs, ALL (every question with gold ids)",
            "all": "fraction of questions whose gold sessions are all in the top k",
            "any": "fraction of questions with at least one gold session in the top k",
            "turn": "mean per-question share of has_answer turns whose session is in the top k "
            "(questions with no has_answer turn are left out; n_turn gives the count)",
        },
        "settings": out,
    }


def _pct(x: float | None) -> str:
    return "n/a" if x is None else f"{100 * x:.1f}"


def render_recall_md(report: Mapping[str, Any]) -> str:
    lines = [
        "# S1 recall curves (s14 S1f)",
        "",
        "Generated by `scripts/s14_reports.py` (0 model calls). Retrieval = production hybrid (in-repo Okapi BM25 + bge-small via "
        "fastembed, RRF k=60, pool 50, session units); this is the A72 / A75 ranking, which differ only in k (5 vs 10). "
        "Full k = 1..50 curves are in `recall-curves.json` and `recall-curves.png`.",
        "",
        "- **These are dev sets (selected), not headlines.** S = `sets/s08_pool120.json` (n=120), M = `sets/m_union61.json` (n=61). "
        "The fresh_v2 curve is added after the fresh_v2 packs exist (S1h).",
        "- Groups: the six question types (non-`_abs` rows), `_abs` (own group), ALL (everything). Cells are percentages; `n` is the "
        "number of questions in the group. Small groups (n < 15) move by 7+ points per question.",
        "- all-evidence: every gold session in the top k. any-evidence: at least one. evidence-turn: share of `has_answer` turns whose "
        "session is in the top k (retrieval units are sessions, so a turn counts as found when its session is). Turn labels exist in "
        "the data; groups without any labelled turn (`n_turn` = 0) show n/a. `_abs` gold sessions carry no `has_answer` turns.",
        "- Not computed here: gold-in-final-pack after the token budget (needs the built packs; it follows with S1h).",
        "",
    ]
    for setting, block in report["settings"].items():
        label = {"S": "S (pool120)", "M": "M (m_union61)"}[setting]
        chk = block["ranking_check_vs_saved_A72"]
        lines += [
            f"## {label}",
            "",
            f"Ranking check: top-5 identical to the saved A72 run for {chk['identical_top_k']}/{chk['compared']} questions. "
            f"Haystack sessions per question: {block['haystack_sessions_per_question']['min']}-{block['haystack_sessions_per_question']['max']}.",
            "",
        ]
        groups = block["groups"]
        for key, title in (("all", "All-evidence recall (%)"), ("any", "Any-evidence recall (%)"), ("turn", "Evidence-turn recall (%)")):
            lines += [f"### {title}", ""]
            lines.append("| group | n | " + " | ".join(f"k={k}" for k in TABLE_KS) + " |")
            lines.append("|---|---:|" + "---:|" * len(TABLE_KS))
            for g in group_order(groups):
                a = groups[g]
                n_cell = f"{a['n']}" if key != "turn" else f"{a['n']} ({a['n_turn']} lab.)"
                lines.append(f"| {g} | {n_cell} | " + " | ".join(_pct(a[key][str(k)]) for k in TABLE_KS) + " |")
            lines.append("")
        lines += [
            "### Is all-evidence recall@10 below 1.0 enough to matter?",
            "",
            "Heuristic: questions missed at k=10 against the plan's noise floor `0.082 * n` (plan.md section 6, defined for paired differences; "
            "used here only as a size yardstick). \"matters\" = missed > floor.",
            "",
            "| group | n | all@10 (%) | missed | floor | matters |",
            "|---|---:|---:|---:|---:|---|",
        ]
        for g in group_order(groups):
            m = block["recall_at_10_matters"][g]
            lines.append(
                f"| {g} | {m['n']} | {_pct(groups[g]['all']['10'])} | {m['missing']} | {m['floor']} | {'yes' if m['matters'] else 'no'} |"
            )
        lines.append("")
    lines += [
        "## Reading guide",
        "",
        "- A curve that is flat from k to 2k for a type is a candidate for saturation (methods.md S1); S2 (oracle at the same k) is the test.",
        "- Session-level recall cannot see packing loss: A75 k=10 can have gold in the top 10 and still lose it to the token budget.",
        "",
    ]
    return "\n".join(lines)


def plot_recall(report: Mapping[str, Any], path: Path) -> bool:
    try:
        import matplotlib

        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        logger.warning("matplotlib not installed: no PNG written")
        return False
    settings = list(report["settings"])
    measures = (("all", "all-evidence"), ("any", "any-evidence"), ("turn", "evidence-turn"))
    fig, axes = plt.subplots(len(measures), len(settings), figsize=(6.2 * len(settings), 3.6 * len(measures)), squeeze=False, sharey=True)
    palette = dict(zip(group_order(set(TYPES) | {ABS_GROUP, ALL_GROUP}), plt.cm.tab10.colors))
    ks = list(KS)
    for col, setting in enumerate(settings):
        groups = report["settings"][setting]["groups"]
        for row, (key, title) in enumerate(measures):
            ax = axes[row][col]
            for g in group_order(groups):
                a = groups[g]
                ys = [a[key][str(k)] for k in ks]
                if ys[0] is None:
                    continue
                ax.plot(
                    ks,
                    ys,
                    label=f"{'abs rows' if g == ABS_GROUP else g} (n={a['n'] if key != 'turn' else a['n_turn']})",
                    color="black" if g == ALL_GROUP else palette[g],
                    lw=2.6 if g == ALL_GROUP else 1.3,
                    ls="--" if g == ABS_GROUP else "-",
                )
            ax.axvline(5, color="grey", lw=0.6, ls=":")
            ax.axvline(10, color="grey", lw=0.6, ls=":")
            ax.set_ylim(0, 1.02)
            ax.set_title(f"{setting}: {title}", fontsize=10)
            ax.set_xlabel("k (sessions)")
            if col == 0:
                ax.set_ylabel("recall")
            ax.grid(alpha=0.25)
            if row == 0:
                ax.legend(fontsize=6.5, loc="lower right")
    fig.suptitle("S1 recall curves, production hybrid retrieval, dev sets (selected, not headlines)", fontsize=11)
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)
    return True


# ----------------------------------------------------------------------------- CLI


def write_json(path: Path, payload: Any) -> None:
    path.write_text(json.dumps(payload, indent=2, sort_keys=False) + "\n", encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--only", choices=["v9", "recall", "all"], default="all")
    ap.add_argument("--settings", nargs="+", choices=["S", "M"], default=["S", "M"])
    ap.add_argument("--root", type=Path, default=ROOT)
    args = ap.parse_args(argv)
    stage = args.root / STAGE_REL
    out_dir = stage / CHECKS
    out_dir.mkdir(parents=True, exist_ok=True)

    if args.only in ("v9", "all"):
        report = build_v9(args.root, stage / LEDGER_JSON)
        write_json(out_dir / V9_JSON, report)
        (out_dir / V9_MD).write_text(render_v9_md(report), encoding="utf-8")
        logger.info("wrote {} and {}", out_dir / V9_MD, out_dir / V9_JSON)
    if args.only in ("recall", "all"):
        report = build_recall(args.root, args.settings)
        write_json(out_dir / RC_JSON, report)
        (out_dir / RC_MD).write_text(render_recall_md(report), encoding="utf-8")
        png = plot_recall(report, out_dir / RC_PNG)
        logger.info("wrote {} / {} (png={})", out_dir / RC_MD, out_dir / RC_JSON, png)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
