"""Single-question judge spot-check with rationale (separate prompt id)."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from analysis.s10.inventory import load_predictions
from analysis.s10.pins import BASELINE_A72_HARD30, SPOTCHECK_ARMS
from lme.judge_prompts import get_anscheck_prompt

SPOTCHECK_PROMPT_V = "s10-spotcheck-rationale@1"
_VERDICT = re.compile(r"VERDICT:\s*(yes|no)\b", re.IGNORECASE)


def spotcheck_prompt(task: str, question: str, gold: str, response: str, *, abstention: bool) -> str:
    base = get_anscheck_prompt(task, question, gold, response, abstention=abstention)
    # Keep official yes/no criteria, then require structured rationale (separate prompt id).
    return (
        base.replace(
            "Answer yes or no only.",
            "First answer with a single line `VERDICT: yes` or `VERDICT: no`. "
            "Then a second line `RATIONALE:` with one short sentence. "
            "Do not invent facts beyond the question, correct answer, and model response.",
        )
        + "\n\nRespond in exactly this shape:\nVERDICT: yes|no\nRATIONALE: <one short sentence>"
    )


def parse_spotcheck(raw: str) -> tuple[bool | None, str]:
    text = raw or ""
    m = _VERDICT.search(text)
    if not m:
        # fall back carefully: only accept a lone yes/no first line
        first = text.strip().splitlines()[0].strip().lower() if text.strip() else ""
        if first in {"yes", "no"}:
            return first == "yes", text.strip()
        return None, text.strip()
    label = m.group(1).lower() == "yes"
    rationale = text
    if "RATIONALE:" in text.upper():
        # split on first RATIONALE:
        parts = re.split(r"RATIONALE:\s*", text, maxsplit=1, flags=re.IGNORECASE)
        if len(parts) == 2:
            rationale = parts[1].strip()
    return label, rationale


def collect_targets(root: Path, instability: dict[str, Any]) -> list[dict[str, Any]]:
    """A72 instability rows + discordant rows for spotcheck arms vs baseline."""
    baseline = root / BASELINE_A72_HARD30
    base_rows = {r["question_id"]: r for r in load_predictions(baseline)}
    targets: list[dict[str, Any]] = []
    seen: set[tuple[str, str]] = set()

    def add(arm: str, run_dir: str, row: dict[str, Any], reason: str) -> None:
        key = (arm, row["question_id"])
        if key in seen:
            return
        seen.add(key)
        targets.append(
            {
                "arm": arm,
                "run_dir": run_dir,
                "qid": row["question_id"],
                "reason": reason,
                "question_type": row.get("question_type"),
                "question": row.get("question"),
                "gold": row.get("gold"),
                "answer": row.get("answer"),
                "batched_judge_label": row.get("judge_label"),
                "abstention": str(row.get("question_id") or "").endswith("_abs")
                or bool(row.get("deletion_abstention")),
            }
        )

    # Instability on A72 hard30
    for flip in instability.get("construction_flips") or []:
        qid = flip["qid"]
        if qid in base_rows:
            add("A72", BASELINE_A72_HARD30, base_rows[qid], "construction_flip")
    for flip in instability.get("pool_flips") or []:
        qid = flip["qid"]
        if qid in base_rows:
            add("A72", BASELINE_A72_HARD30, base_rows[qid], "pool_flip")
    for diff in instability.get("twin_answer_diffs") or []:
        qid = diff["qid"]
        if qid in base_rows:
            add("A72", BASELINE_A72_HARD30, base_rows[qid], "twin_answer_diff")

    # Discordant vs A72 for listed arms
    from analysis.s10.pins import HARD30

    pin_by_arch = {p.arch: p for p in HARD30 if p.role not in {"twin", "noise"}}
    for arch in SPOTCHECK_ARMS:
        pin = pin_by_arch.get(arch)
        if not pin:
            continue
        run = f"results/lme/{pin.arch}/{pin.ts}"
        for row in load_predictions(root / run):
            qid = row["question_id"]
            base = base_rows.get(qid)
            if base is None:
                continue
            arm_ok = row.get("judge_label") is True
            base_ok = base.get("judge_label") is True
            if arm_ok != base_ok:
                add(arch, run, row, "discordant_vs_a72")

    return targets
