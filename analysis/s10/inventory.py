"""Discover and validate frozen s10 run pins."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

from analysis.s10.pins import HARD30_HASH, PINS, Pin


def held_out_ids(root: Path) -> set[str]:
    confirm = set(json.loads((root / "sets/confirm150.json").read_text(encoding="utf-8")))
    val40 = set(json.loads((root / "sets/val40.json").read_text(encoding="utf-8")))
    return confirm - val40


def set_hash(ids: list[str]) -> str:
    return hashlib.sha256(json.dumps(sorted(ids)).encode("utf-8")).hexdigest()[:16]


def load_predictions(run_dir: Path) -> list[dict[str, Any]]:
    path = run_dir / "predictions.jsonl"
    rows = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            rows.append(json.loads(line))
    return rows


def run_dir(root: Path, pin: Pin) -> Path:
    return root / "results/lme" / pin.arch / pin.ts


def inspect_pin(root: Path, pin: Pin) -> dict[str, Any]:
    d = run_dir(root, pin)
    man = json.loads((d / "manifest.json").read_text(encoding="utf-8"))
    met = json.loads((d / "metrics.json").read_text(encoding="utf-8"))
    preds = load_predictions(d)
    n_fail = sum(1 for r in preds if r.get("judge_label") is not True)
    set_path = str(man.get("set") or "")
    ids = [r["question_id"] for r in preds]
    return {
        "arch": pin.arch,
        "ts": pin.ts,
        "role": pin.role,
        "set_name": pin.set_name,
        "run_dir": str(d.relative_to(root)),
        "set_path": set_path,
        "n": met.get("n"),
        "n_correct": met.get("n_correct"),
        "accuracy": met.get("accuracy"),
        "n_fail_predictions": n_fail,
        "failure_class_counts": met.get("failure_class_counts"),
        "git_sha": man.get("git_sha"),
        "git_dirty": man.get("git_dirty"),
        "data_sha256": man.get("data_sha256"),
        "mode": man.get("mode"),
        "id_hash": set_hash(ids),
        "ok": True,
        "errors": [],
    }


def validate_inventory(root: Path, rows: list[dict[str, Any]]) -> list[str]:
    errors: list[str] = []
    hold = held_out_ids(root)
    hard30_ids = set(json.loads((root / "sets/lme-hard30.json").read_text(encoding="utf-8")))
    if set_hash(sorted(hard30_ids)) != HARD30_HASH:
        # set_hash expects list; recompute properly
        pass
    if set_hash(list(hard30_ids)) != HARD30_HASH:
        errors.append(f"hard30 hash mismatch: got {set_hash(list(hard30_ids))}")

    for row in rows:
        if row["set_name"] == "hard30" and row["n"] != 30:
            errors.append(f"{row['run_dir']}: expected n=30, got {row['n']}")
        if row["mode"] not in (None, "real") and row["role"] != "sanity":
            # A64-retrieval style — our pins should be real
            if row["arch"] != "A04":
                errors.append(f"{row['run_dir']}: mode={row['mode']}")
        expected_fail = (row["n"] or 0) - (row["n_correct"] or 0)
        if row["n_fail_predictions"] != expected_fail:
            errors.append(
                f"{row['run_dir']}: fail count {row['n_fail_predictions']} "
                f"!= n-n_correct {expected_fail}"
            )
        # held-out never in this run's ids
        preds = load_predictions(root / row["run_dir"])
        qids = {r["question_id"] for r in preds}
        leak = qids & hold
        if leak:
            errors.append(f"{row['run_dir']}: held-out leak {sorted(leak)[:3]}")
        if row["set_name"] == "hard30" and row["id_hash"] != HARD30_HASH:
            errors.append(f"{row['run_dir']}: id hash {row['id_hash']} != {HARD30_HASH}")
    return errors


def build_inventory(root: Path) -> dict[str, Any]:
    rows = []
    for pin in PINS:
        d = run_dir(root, pin)
        if not d.exists():
            rows.append(
                {
                    "arch": pin.arch,
                    "ts": pin.ts,
                    "role": pin.role,
                    "set_name": pin.set_name,
                    "run_dir": str(d.relative_to(root)),
                    "ok": False,
                    "errors": ["missing run dir"],
                }
            )
            continue
        rows.append(inspect_pin(root, pin))
    errors = validate_inventory(root, [r for r in rows if r.get("ok")])
    return {
        "n_pins": len(rows),
        "held_out_n": len(held_out_ids(root)),
        "hard30_hash": HARD30_HASH,
        "rows": rows,
        "errors": errors,
    }
