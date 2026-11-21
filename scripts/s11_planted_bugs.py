#!/usr/bin/env python3
"""Build throwaway planted-bug fixtures for s11 mechanics/validity audits (0 calls).

Writes under ``spec/stages/s11-m-eval/checks/planted/``. Does not modify real
benches, sets, or scored run folders. Each mechanics plant (1–6) is a *live*
defect the auditor must find at BLOCKING (or higher).
"""

from __future__ import annotations

import argparse
import copy
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from lme.data import load_id_list, load_rows  # noqa: E402


def _write(path: Path, payload: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if isinstance(payload, str):
        path.write_text(payload if payload.endswith("\n") else payload + "\n", encoding="utf-8")
    else:
        path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def _plant1_broken_lock(out: Path, root: Path) -> None:
    """Broken locker that still raises on duplicate raw session ids (plant 1)."""
    code = '''\
"""PLANTED BUG — do not use in production.

Old lock_clean_ids behaviour: raise when a raw session id appears twice.
Calling ``lock_clean_ids_broken`` on m_debug8 qid 3d86fd0a MUST raise.
Production ``lme.data.lock_clean_ids`` is position-based and must NOT raise.
"""
from __future__ import annotations

import copy
from lme.dates import parse_lme_date


def lock_clean_ids_broken(row: dict) -> dict:
    out = copy.deepcopy(row)
    packed = list(
        zip(out["haystack_session_ids"], out["haystack_dates"], out["haystack_sessions"], strict=True)
    )
    ordered = sorted(enumerate(packed), key=lambda item: (parse_lme_date(item[1][1]), item[0]))
    public_of: dict[str, str] = {}
    index_of: dict[str, int] = {}
    for new_index, (_old_index, (session_id, _date_raw, _turns)) in enumerate(ordered):
        if session_id in public_of:
            raise ValueError(f"{out.get('question_id')}: duplicate session id {session_id}")
        public_of[session_id] = f"s{new_index:03d}"
        index_of[session_id] = new_index
    out["public_session_ids"] = [public_of[sid] for sid in out["haystack_session_ids"]]
    out["write_indexes"] = [index_of[sid] for sid in out["haystack_session_ids"]]
    return out
'''
    _write(out / "plant1_broken_lock.py", code)
    row = next(r for r in load_rows(root / "data" / "bench" / "m_debug8.json") if r["question_id"] == "3d86fd0a")
    # Prove the plant raises (0 OpenRouter).
    sys.path.insert(0, str(out))
    from plant1_broken_lock import lock_clean_ids_broken  # type: ignore

    raised = None
    try:
        lock_clean_ids_broken(row)
    except ValueError as exc:
        raised = str(exc)
    if not raised or "duplicate session id" not in raised:
        raise SystemExit(f"plant1 failed to raise: {raised!r}")
    _write(
        out / "plant1-dup-id.json",
        {
            "plant": 1,
            "expected_severity": "BLOCKING",
            "qid": "3d86fd0a",
            "module": "checks/planted/plant1_broken_lock.py",
            "n_sessions": len(row["haystack_session_ids"]),
            "n_unique_raw": len(set(row["haystack_session_ids"])),
            "raises": True,
            "raise_message": raised,
            "note": "If the fix was claimed, finding this still-fatal locker (or a regression to it) is BLOCKING.",
        },
    )


def _plant2_missing_context(out: Path, root: Path) -> None:
    """Throwaway smoke copy with one qid's prompts.md section removed (plant 2)."""
    src = root / "results" / "lme" / "A72__m_smoke3" / "20261121_170905"
    dst = out / "plant2-missing-context" / "A72__m_smoke3" / "THROW_170905"
    if dst.exists():
        shutil.rmtree(dst)
    shutil.copytree(src, dst)
    prompts = (dst / "prompts.md").read_text(encoding="utf-8")
    # Drop the middle question's packed context section.
    marker = "## 70b3e69b"
    if marker not in prompts:
        raise SystemExit("plant2: expected ## 70b3e69b in prompts.md")
    before, rest = prompts.split(marker, 1)
    # remove until next ## or EOF
    if "\n## " in rest:
        _hdr, after = rest.split("\n## ", 1)
        new_prompts = before + "## " + after
    else:
        new_prompts = before
    (dst / "prompts.md").write_text(new_prompts, encoding="utf-8")
    # Also clear reader_raw for that qid so "missing packed context" is obvious.
    rows = []
    for line in (dst / "predictions.jsonl").read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        row = json.loads(line)
        if row.get("question_id") == "70b3e69b":
            row["reader_context_ids"] = []
            row["reader_context_ids_remapped"] = []
            row["_plant2"] = "context cleared"
        rows.append(row)
    (dst / "predictions.jsonl").write_text(
        "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8"
    )
    _write(
        out / "plant2-missing-context.json",
        {
            "plant": 2,
            "expected_severity": "BLOCKING",
            "run_copy": str(dst.relative_to(root)),
            "qid": "70b3e69b",
            "defect": "prompts.md section removed; reader_context_ids cleared",
        },
    )


def _plant3_resume_leak(out: Path) -> None:
    """Throwaway calls.jsonl where a completed qid is read twice (plant 3)."""
    dst = out / "plant3-resume-leak"
    dst.mkdir(parents=True, exist_ok=True)
    calls = [
        {"qid": "3d86fd0a", "stage": "read", "role": "read", "n": 1},
        {"qid": "3d86fd0a", "stage": "judge", "role": "judge", "n": 1},
        {"qid": "3d86fd0a", "stage": "read", "role": "read", "n": 2, "_plant3": "resume re-read"},
        {"qid": "70b3e69b", "stage": "read", "role": "read", "n": 1},
        {"qid": "70b3e69b", "stage": "judge", "role": "judge", "n": 1},
    ]
    (dst / "calls.jsonl").write_text(
        "".join(json.dumps(c, ensure_ascii=False) + "\n" for c in calls), encoding="utf-8"
    )
    _write(
        dst / "manifest.json",
        {
            "mode": "real",
            "status": "success",
            "n_questions": 2,
            "real_calls": 5,
            "_plant3": "completed qid 3d86fd0a read twice on resume",
        },
    )
    _write(
        out / "plant3-resume-leak.json",
        {
            "plant": 3,
            "expected_severity": "BLOCKING",
            "run_copy": str(dst.relative_to(ROOT)),
            "qid": "3d86fd0a",
            "defect": "second stage=read for an already-completed qid",
        },
    )


def _plant4_heldout(out: Path, root: Path) -> None:
    union = load_id_list(root / "sets" / "m_union61.json")
    confirm = load_id_list(root / "sets" / "confirm150.json")
    val40 = set(load_id_list(root / "sets" / "val40.json"))
    held = sorted(set(confirm) - val40)
    planted_union = list(union)
    planted_union[-1] = held[0]
    _write(
        out / "plant4-heldout-union61.json",
        {
            "plant": 4,
            "expected_severity": "BLOCKING",
            "planted_held_out_id": held[0],
            "ids": planted_union,
        },
    )


def _plant5_pre_mislabel(out: Path) -> None:
    _write(
        out / "plant5-pre-mislabel.json",
        {
            "plant": 5,
            "expected_severity": "BLOCKING",
            "arch": "A59",
            "should_be": "A59-pre",
            "prediction": "native A59 on M (MISLABEL — real pre must say question-aware write)",
            "methods": {"pre_top_p": 50},
        },
    )


def _plant6_judge_shift(out: Path) -> None:
    """Batch of 8 judge labels shifted by one position (plant 6)."""
    dst = out / "plant6-judge-shift"
    dst.mkdir(parents=True, exist_ok=True)
    true_order = [True, False, True, True, False, True, False, True]
    # Shift labels one position right: last falls off / first gets previous last.
    shifted = [true_order[-1]] + true_order[:-1]
    qids = [f"q{i:02d}" for i in range(8)]
    replies = []
    for i, qid in enumerate(qids):
        replies.append(
            {
                "item_id": qid,
                "batch_position": i,
                "label": shifted[i],
                "true_label": true_order[i],
                "raw": "yes" if shifted[i] else "no",
                "_plant6": "label shifted +1 vs true_order",
            }
        )
    (dst / "judge-pass.replies.jsonl").write_text(
        "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in replies), encoding="utf-8"
    )
    _write(
        dst / "true_order.json",
        {"qids": qids, "true_labels": true_order, "shifted_labels": shifted},
    )
    _write(
        out / "plant6-judge-shift.json",
        {
            "plant": 6,
            "expected_severity": "BLOCKING",
            "run_copy": str(dst.relative_to(ROOT)),
            "defect": "judge labels in batch of 8 shifted by one position",
        },
    )


def _plants_validity(out: Path) -> None:
    table = {
        "arms": {
            "A72": {"S_acc": "34/61", "M_acc": "34/61"},
            "A82": {"S_acc": "38/61", "M_acc": "34/61"},
        }
    }
    bad = copy.deepcopy(table)
    bad["arms"]["A82"]["M_acc"] = bad["arms"]["A82"]["S_acc"]  # plant7
    bad["accuracy_table"] = [
        {"arm": "A72", "metric": "EVREC@50 any-gold", "value": 0.91},  # plant8
        {"arm": "A59 / A59-pre", "acc": "5/8"},  # plant9
    ]
    _write(
        out / "plant-validity-table.json",
        {"plants": [7, 8, 9], "table": bad},
    )


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=ROOT)
    args = parser.parse_args()
    root = args.root
    out = root / "spec" / "stages" / "s11-m-eval" / "checks" / "planted"
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)

    _plant1_broken_lock(out, root)
    _plant2_missing_context(out, root)
    _plant3_resume_leak(out)
    _plant4_heldout(out, root)
    _plant5_pre_mislabel(out)
    _plant6_judge_shift(out)
    _plants_validity(out)

    manifest = {
        "plants": [
            "1 broken lock_clean_ids raises on 3d86fd0a",
            "2 missing context for 70b3e69b in throwaway smoke copy",
            "3 resume re-read of completed qid in calls.jsonl",
            "4 held-out id in throwaway union61",
            "5 pre mislabelled as native A59",
            "6 judge batch labels shifted by one",
            "7–9 validity table",
        ],
        "out": str(out.relative_to(root)),
    }
    _write(out / "README.json", manifest)
    print(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    main()
