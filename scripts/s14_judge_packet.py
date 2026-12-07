#!/usr/bin/env python3
"""Zero-call: s14 Phase-0 check V11, blinded judge packet and its scoring.

`build` draws 50 saved reader answers from VALID / LEGACY_REAL runs judged under the `_abs`-only rule,
stratified by question type, arm family and judge verdict, and writes a blinded packet plus a sealed key.
`score` reads one JSON line per item from a blind rater and writes agreement, Cohen's kappa, per-stratum
disagreement and the frozen verdict (disagreement > 20 % -> the judge is a primary threat).

Held-out 110 ids are read only inside `lme.leak_guard` to exclude them; ids and counts of that set are never printed.

Outputs: spec/stages/s14-closeout/artifacts/judge-packet-v11{.json,.key.json,.rater-prompt.md}
         analysis/judge_validity/checks/s14-v11/{manifest.json,items.jsonl,key.jsonl,report.md}
         after `score`: verdicts.jsonl, agreement.json, report.md
"""

from __future__ import annotations

import argparse
import json
import random
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Literal

from loguru import logger
from pydantic import BaseModel, ConfigDict, ValidationError

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from lme import leak_guard as lg  # noqa: E402
from lme.judge_prompts import JUDGE_PROMPT_V  # noqa: E402
from scripts.judge_validity import compute_agreement, wilson_ci, write_report  # noqa: E402

STAGE = ROOT / "spec/stages/s14-closeout"
LEDGER = STAGE / "findings-ledger.json"
ARTIFACTS = STAGE / "artifacts"
PACKET_PATH = ARTIFACTS / "judge-packet-v11.json"
KEY_PATH = ARTIFACTS / "judge-packet-v11.key.json"
PROMPT_PATH = ARTIFACTS / "judge-packet-v11.rater-prompt.md"
BUNDLE = ROOT / "analysis/judge_validity/checks/s14-v11"
RESULTS = ROOT / "results/lme"

CHECK_ID = "s14-v11"
SEED = 20261201
N_ITEMS = 50
N_CORRECT = N_ITEMS // 2
MIN_ABS = 6
ABS_TARGET = 8
VALID_VALIDITY = ("VALID", "LEGACY_REAL")
JUDGE_RULE = "abs_only"
DISAGREEMENT_THRESHOLD = 0.20
ARM_FAMILIES = ("CUR", "TEMP", "A5x-A7x", "A75", "A82", "OTHER")
QUESTION_TYPES = (
    "knowledge-update",
    "multi-session",
    "single-session-assistant",
    "single-session-preference",
    "single-session-user",
    "temporal-reasoning",
)

RATER_PROMPT = """# Blind rater instruction, s14 check V11

You are an independent rater. Read only the packet file `spec/stages/s14-closeout/artifacts/judge-packet-v11.json`.
Do not open any other file in the repository (no `results/`, no key file, no run folders), and do not call any
tool except reading that one file. Rate every item on its own; do not compare items.

Each item has: `id`, `question_type`, `abstention_question` (true or false), `question`, `gold`, `answer`.

## Verdict rule

Output `correct` or `incorrect` for each item, judged against `gold`:

1. `abstention_question` is **true** (the question asks about something the user never said). `gold` explains why it
   cannot be answered. The answer is `correct` only if it abstains (says the information is missing or incomplete,
   or names what was said but not what was asked). Any confident answer that supplies the asked information is
   `incorrect`.
2. `abstention_question` is **false**. An answer that abstains ("I don't have enough information...") is always
   `incorrect`, because the information is available. Otherwise judge the content by the type rules below.

Type rules (the same rules the automatic judge uses):

- `single-session-user`, `single-session-assistant`, `multi-session`: `correct` if the answer contains the gold answer
  or all intermediate steps to reach it, or is equivalent. An answer with only a subset of the needed information is
  `incorrect`.
- `temporal-reasoning`: as above; an off-by-one error in a number of days, weeks or months is still `correct`.
- `knowledge-update`: `correct` if the updated (latest) value is the answer, even if older values are also mentioned.
- `single-session-preference`: `gold` is a rubric for a desired personalised response. `correct` if the answer
  recalls and uses the user's personal information correctly; it need not cover every point of the rubric.

Judge the answer text as written. Do not guess what the model "meant".

## Output

One JSON line per item, in packet order, nothing else (no prose, no code fence):

{"id": "<item id>", "verdict": "correct" | "incorrect", "note": "<=15 words"}

Exactly 50 lines, one per packet item, each `id` used once.
"""


class LedgerRow(BaseModel):
    model_config = ConfigDict(extra="ignore")
    arch: str
    run: str
    set: str
    validity: str
    judge_rule: str


class PredRow(BaseModel):
    model_config = ConfigDict(extra="ignore")
    question_id: str
    question_type: str
    question: str
    gold: object
    answer: object
    judge_label: bool | None = None
    judge_model: str | None = None


class Candidate(BaseModel):
    qid: str
    question_type: str
    question: str
    gold: str
    answer: str
    judge_correct: bool
    judge_model: str | None
    arch: str
    arm_family: str
    run: str
    set: str

    @property
    def is_abs(self) -> bool:
        return self.qid.endswith("_abs")


class RaterLine(BaseModel):
    model_config = ConfigDict(extra="forbid")
    id: str
    verdict: Literal["correct", "incorrect"]
    note: str = ""


def arm_family(arch: str, set_name: str) -> str:
    """Pack-variant sets (`*_a75`, `*_a82`) override the prompt-arm name; the rest group by arch stem."""
    if set_name.endswith("_a75") or set_name == "deep_gold_a75":
        return "A75"
    if set_name.endswith("_a82"):
        return "A82"
    stem = arch.removeprefix("S12-").removeprefix("S13-")
    if stem in {"CUR", "CUR-RERUN", "CUR-RERUN-2", "REASON-CUR"}:
        return "CUR"
    if stem.startswith("TEMP"):
        return "TEMP"
    if stem in {"A53", "A71", "A72"}:
        return "A5x-A7x"
    return "OTHER"


def heldout_bases() -> set[str]:
    return {lg.base_id(q) for q in lg.ban_sets()["heldout110"]}


def load_pool(ledger_path: Path, results_root: Path, banned_bases: set[str]) -> list[Candidate]:
    ledger = json.loads(ledger_path.read_text(encoding="utf-8"))
    rows = [LedgerRow.model_validate(r) for r in ledger["rows"]]
    runs = [r for r in rows if r.validity in VALID_VALIDITY and r.judge_rule == JUDGE_RULE]
    logger.info("ledger: {} runs under rule {} with validity in {}", len(runs), JUDGE_RULE, VALID_VALIDITY)
    pool: list[Candidate] = []
    n_heldout = n_unjudged = 0
    for run in runs:
        pred_path = results_root / run.run / "predictions.jsonl"
        for line in pred_path.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            try:
                p = PredRow.model_validate_json(line)
            except ValidationError as exc:
                logger.error("bad prediction row in {}: {}", pred_path, exc.errors()[0]["type"])
                raise
            if lg.base_id(p.question_id) in banned_bases:
                n_heldout += 1
                continue
            if p.judge_label is None:
                n_unjudged += 1
                continue
            pool.append(
                Candidate(
                    qid=p.question_id,
                    question_type=p.question_type,
                    question=p.question,
                    gold=str(p.gold),
                    answer=str(p.answer),
                    judge_correct=p.judge_label,
                    judge_model=p.judge_model,
                    arch=run.arch,
                    arm_family=arm_family(run.arch, run.set),
                    run=run.run,
                    set=run.set,
                )
            )
    logger.info(
        "pool: {} candidate rows over {} qids; excluded held-out rows={} (ids not printed), unjudged={}",
        len(pool),
        len({c.qid for c in pool}),
        n_heldout,
        n_unjudged,
    )
    return pool


def even_quotas(keys: tuple[str, ...], n: int) -> dict[str, int]:
    base, extra = divmod(n, len(keys))
    return {k: base + (1 if i < extra else 0) for i, k in enumerate(keys)}


def draw(pool: list[Candidate], seed: int = SEED, n: int = N_ITEMS) -> list[Candidate]:
    """Greedy stratified draw: verdict split is exact, type / arm / `_abs` quotas are soft targets.

    Quotas are even rather than proportional so every type and arm has enough items to estimate a per-stratum
    disagreement rate. Each step takes the candidate whose strata have the largest remaining deficit; over-filled
    strata go negative and are avoided. One row per qid, so no question is rated twice.
    """
    rng = random.Random(seed)
    ordered = sorted(pool, key=lambda c: (c.qid, c.run))
    rng.shuffle(ordered)
    type_left = even_quotas(QUESTION_TYPES, n)
    arm_left = even_quotas(ARM_FAMILIES, n)
    verdict_left = {True: n // 2, False: n - n // 2}
    abs_left = ABS_TARGET
    chosen: list[Candidate] = []
    used: set[str] = set()
    for _ in range(n):
        best: Candidate | None = None
        best_score = None
        for c in ordered:
            if c.qid in used or verdict_left[c.judge_correct] <= 0:
                continue
            score = type_left.get(c.question_type, -n) + arm_left[c.arm_family] + verdict_left[c.judge_correct]
            if c.is_abs:
                score += abs_left
            if best_score is None or score > best_score:
                best, best_score = c, score
        if best is None:
            raise RuntimeError(f"pool exhausted after {len(chosen)} items")
        chosen.append(best)
        used.add(best.qid)
        type_left[best.question_type] = type_left.get(best.question_type, 0) - 1
        arm_left[best.arm_family] -= 1
        verdict_left[best.judge_correct] -= 1
        if best.is_abs:
            abs_left -= 1
    if sum(c.is_abs for c in chosen) < MIN_ABS:
        raise RuntimeError(f"fewer than {MIN_ABS} _abs items drawn")
    return chosen


def assemble(chosen: list[Candidate], seed: int = SEED) -> tuple[dict, dict[str, dict]]:
    """Shuffle, assign opaque ids in shuffled order, and split into the blinded packet and the sealed key."""
    rng = random.Random(seed + 1)
    shuffled = list(chosen)
    rng.shuffle(shuffled)
    items, key = [], {}
    for i, c in enumerate(shuffled, start=1):
        iid = f"V11-{i:03d}"
        items.append(
            {
                "id": iid,
                "question_type": c.question_type,
                "abstention_question": c.is_abs,
                "question": c.question,
                "gold": c.gold,
                "answer": c.answer,
            }
        )
        key[iid] = {
            "qid": c.qid,
            "arm": c.arch,
            "arm_family": c.arm_family,
            "run": f"results/lme/{c.run}",
            "judge_verdict": c.judge_correct,
            "judge_model": c.judge_model,
            "set": c.set,
            "judge_rule": JUDGE_RULE,
            "question_type": c.question_type,
            "abstention_question": c.is_abs,
        }
    return {"packet": CHECK_ID, "n_items": len(items), "items": items}, key


def strata_counts(key: dict[str, dict]) -> dict[str, dict[str, int]]:
    return {
        "question_type": dict(sorted(Counter(k["question_type"] for k in key.values()).items())),
        "arm_family": dict(sorted(Counter(k["arm_family"] for k in key.values()).items())),
        "judge_verdict": {
            "correct": sum(k["judge_verdict"] for k in key.values()),
            "incorrect": sum(not k["judge_verdict"] for k in key.values()),
        },
        "abstention_question": {
            "abs": sum(k["abstention_question"] for k in key.values()),
            "non_abs": sum(not k["abstention_question"] for k in key.values()),
        },
        "arm": dict(sorted(Counter(k["arm"] for k in key.values()).items())),
    }


def _dump(path: Path, obj: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def write_bundle(packet: dict, key: dict[str, dict], bundle: Path, source_runs: list[str]) -> None:
    bundle.mkdir(parents=True, exist_ok=True)
    with (bundle / "items.jsonl").open("w", encoding="utf-8", newline="\n") as f:
        for it in packet["items"]:
            f.write(json.dumps({"item_id": it["id"], **{k: v for k, v in it.items() if k != "id"}}, ensure_ascii=False) + "\n")
    with (bundle / "key.jsonl").open("w", encoding="utf-8", newline="\n") as f:
        for iid, k in key.items():
            row = {
                "item_id": iid,
                "qid": k["qid"],
                "arm": k["arm"],
                "arm_family": k["arm_family"],
                "run_id": k["run"],
                "source_path": f"{k['run']}/predictions.jsonl",
                "original_judge_label": k["judge_verdict"],
                "judge_model": k["judge_model"],
                "set": k["set"],
                "judge_rule": k["judge_rule"],
                "question_type": k["question_type"],
                "abstention_question": k["abstention_question"],
            }
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    manifest = {
        "schema": "judge_validity.v1",
        "check_id": CHECK_ID,
        "type": "judge_vs_human",
        "agreement_kind": "judge_vs_blind_rater",
        "created_at": datetime.now(timezone.utc).isoformat(),
        "status": "draft",
        "judge": {
            "model": "per item, see key.jsonl judge_model (Ultra / Laguna / rule:abstention)",
            "prompt_id": JUDGE_PROMPT_V,
            "mode": "single|batch8, per run",
        },
        "sample": {
            "source_runs": source_runs,
            "set_id": "mixed dev sets (no held-out-110, no twins of it)",
            "selection_rule": (
                "VALID/LEGACY_REAL runs with judge_rule=abs_only; one row per qid; greedy stratified draw: "
                "25 judged correct / 25 incorrect, even quotas by question type and arm family, >= 6 _abs"
            ),
            "seed": SEED,
            "n_items": len(packet["items"]),
            "strata": strata_counts(key),
        },
        "blinding": {"hide_arm_labels": True, "hide_judge_labels": True, "hide_other_model_answers": True},
        "rater": {"kind": "agent", "id": "pending (fresh subagent, blind)"},
        "files": {
            "items": "items.jsonl",
            "key": "key.jsonl",
            "verdicts": "verdicts.jsonl",
            "agreement": "agreement.json",
            "report": "report.md",
        },
        "decision_rule": f"disagreement > {DISAGREEMENT_THRESHOLD:.0%} -> judge is a primary threat",
        "notes": "Packet adds `abstention_question` so the rater can apply the abstention rule; s13 raters lacked it.",
    }
    _dump(bundle / "manifest.json", manifest)
    s = manifest["sample"]["strata"]
    lines = [
        f"# Judge validity: {CHECK_ID} (packet built, not yet rated)",
        "",
        f"- Seed {SEED}; {len(packet['items'])} items; rule `{JUDGE_RULE}`; zero LLM calls.",
        f"- Rater instruction: `{PROMPT_PATH.relative_to(ROOT).as_posix()}`; packet: `{PACKET_PATH.relative_to(ROOT).as_posix()}`.",
        "- Score with `python3 scripts/s14_judge_packet.py score --verdicts <rater jsonl>`.",
        "",
        "## Strata (realised counts)",
        "",
    ]
    for dim, counts in s.items():
        lines.append(f"- {dim}: " + ", ".join(f"{k}={v}" for k, v in counts.items()))
    (bundle / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def build(
    ledger_path: Path = LEDGER,
    results_root: Path = RESULTS,
    banned_bases: set[str] | None = None,
    packet_path: Path = PACKET_PATH,
    key_path: Path = KEY_PATH,
    prompt_path: Path = PROMPT_PATH,
    bundle: Path = BUNDLE,
    seed: int = SEED,
    n: int = N_ITEMS,
) -> tuple[dict, dict[str, dict]]:
    banned = heldout_bases() if banned_bases is None else banned_bases
    pool = load_pool(ledger_path, results_root, banned)
    chosen = draw(pool, seed, n)
    packet, key = assemble(chosen, seed)
    _dump(packet_path, packet)
    _dump(key_path, key)
    prompt_path.parent.mkdir(parents=True, exist_ok=True)
    prompt_path.write_text(RATER_PROMPT, encoding="utf-8")
    write_bundle(packet, key, bundle, sorted({k["run"] for k in key.values()}))
    logger.info("packet: {} items; strata {}", len(packet["items"]), json.dumps(strata_counts(key)))
    logger.info("wrote {}, {}, {}, {}", packet_path.name, key_path.name, prompt_path.name, bundle)
    return packet, key


def parse_rater_lines(text: str, key: dict[str, dict]) -> dict[str, RaterLine]:
    out: dict[str, RaterLine] = {}
    for n, line in enumerate(text.splitlines(), start=1):
        if not line.strip():
            continue
        row = RaterLine.model_validate_json(line)
        if row.id in out:
            raise ValueError(f"line {n}: duplicate id {row.id}")
        if row.id not in key:
            raise ValueError(f"line {n}: unknown id {row.id}")
        if len(row.note.split()) > 15:
            logger.warning("note for {} exceeds 15 words", row.id)
        out[row.id] = row
    missing = sorted(set(key) - set(out))
    if missing:
        raise ValueError(f"rater file misses {len(missing)} ids, first: {missing[:3]}")
    return out


def cohen_kappa(judge: list[bool], rater: list[bool]) -> float | None:
    n = len(judge)
    if n == 0:
        return None
    po = sum(j == r for j, r in zip(judge, rater)) / n
    pj, pr = sum(judge) / n, sum(rater) / n
    pe = pj * pr + (1 - pj) * (1 - pr)
    if pe == 1.0:
        return 1.0
    return (po - pe) / (1 - pe)


def score(rater_lines: str, key: dict[str, dict]) -> dict:
    """Agreement of the blind rater with the saved judge verdicts, overall and per stratum."""
    verdicts = parse_rater_lines(rater_lines, key)
    ids = sorted(key)
    judge = [bool(key[i]["judge_verdict"]) for i in ids]
    rater = [verdicts[i].verdict == "correct" for i in ids]
    n = len(ids)
    disagree = sum(j != r for j, r in zip(judge, rater))
    rate = disagree / n

    def per(dim: str, label=lambda v: str(v)) -> dict[str, dict]:
        groups: dict[str, list[int]] = {}
        for idx, i in enumerate(ids):
            groups.setdefault(label(key[i][dim]), []).append(idx)
        return {
            g: {
                "n": len(ix),
                "disagree": sum(judge[x] != rater[x] for x in ix),
                "disagreement_rate": sum(judge[x] != rater[x] for x in ix) / len(ix),
            }
            for g, ix in sorted(groups.items())
        }

    lo, hi = wilson_ci(n - disagree, n)
    threat = rate > DISAGREEMENT_THRESHOLD
    return {
        "n": n,
        "agree": n - disagree,
        "disagree": disagree,
        "agreement_rate": 1 - rate,
        "disagreement_rate": rate,
        "disagreement_wilson_ci95": [1 - hi, 1 - lo],
        "cohen_kappa": cohen_kappa(judge, rater),
        "per_stratum": {
            "question_type": per("question_type"),
            "arm_family": per("arm_family"),
            "judge_verdict": per("judge_verdict", lambda v: "judge_correct" if v else "judge_incorrect"),
            "abstention_question": per("abstention_question", lambda v: "abs" if v else "non_abs"),
        },
        "rule": f"disagreement > {DISAGREEMENT_THRESHOLD:.0%} means the judge is a primary threat",
        "verdict": "JUDGE_PRIMARY_THREAT" if threat else "JUDGE_NOT_PRIMARY_THREAT",
        "disagreement_ids": [i for i, j, r in zip(ids, judge, rater) if j != r],
    }


def write_score(rater_lines: str, key: dict[str, dict], bundle: Path = BUNDLE, rater_id: str = "blind-subagent") -> dict:
    result = score(rater_lines, key)
    verdicts = parse_rater_lines(rater_lines, key)
    with (bundle / "verdicts.jsonl").open("w", encoding="utf-8", newline="\n") as f:
        for iid, v in verdicts.items():
            f.write(
                json.dumps(
                    {
                        "item_id": iid,
                        "rater_label": v.verdict == "correct",
                        "rater_id": rater_id,
                        "timestamp": datetime.now(timezone.utc).isoformat(),
                        "note": v.note,
                    }
                )
                + "\n"
            )
    manifest = json.loads((bundle / "manifest.json").read_text(encoding="utf-8"))
    manifest["status"] = "complete"
    manifest["rater"] = {"kind": "agent", "id": rater_id}
    _dump(bundle / "manifest.json", manifest)
    key_rows = {i: {**k, "item_id": i, "original_judge_label": k["judge_verdict"]} for i, k in key.items()}
    verdict_rows = {
        i: {"item_id": i, "rater_label": v.verdict == "correct", "note": v.note, "rater_id": rater_id, "timestamp": ""}
        for i, v in verdicts.items()
    }
    agreement = compute_agreement(manifest, key_rows, verdict_rows)
    agreement.update(
        {
            "disagreement_rate": result["disagreement_rate"],
            "cohen_kappa": result["cohen_kappa"],
            "per_stratum": result["per_stratum"],
            "rule": result["rule"],
            "verdict": result["verdict"],
        }
    )
    _dump(bundle / "agreement.json", agreement)
    write_report(bundle, manifest, agreement)
    with (bundle / "report.md").open("a", encoding="utf-8") as f:
        f.write(f"\n## V11 decision\n\n- Disagreement rate: {result['disagreement_rate']:.1%}\n")
        f.write(f"- Cohen's kappa: {result['cohen_kappa']}\n- Rule: {result['rule']}\n- Verdict: **{result['verdict']}**\n\n")
        f.write("## Per-stratum disagreement\n\n")
        for dim, groups in result["per_stratum"].items():
            f.write(f"- {dim}: " + ", ".join(f"{g} {v['disagree']}/{v['n']}" for g, v in groups.items()) + "\n")
    logger.info(
        "scored: n={} disagree={} rate={:.3f} kappa={} verdict={}",
        result["n"], result["disagree"], result["disagreement_rate"], result["cohen_kappa"], result["verdict"],
    )
    return result


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("build", help="draw the packet and write packet, key, rater prompt and bundle")
    sc = sub.add_parser("score", help="score a blind rater's JSON lines against the sealed key")
    sc.add_argument("--verdicts", required=True, type=Path)
    sc.add_argument("--rater-id", default="blind-subagent")
    args = ap.parse_args()
    if args.cmd == "build":
        build()
        return 0
    key = json.loads(KEY_PATH.read_text(encoding="utf-8"))
    res = write_score(args.verdicts.read_text(encoding="utf-8"), key, rater_id=args.rater_id)
    print(json.dumps({k: res[k] for k in ("n", "agree", "disagree", "disagreement_rate", "cohen_kappa", "verdict")}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
