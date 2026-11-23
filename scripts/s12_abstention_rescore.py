#!/usr/bin/env python3
"""Re-score saved S predictions with the s12 deterministic abstention rule (0 API).

Old accuracy uses stored ``judge_label``. New accuracy applies
``abstention_rule_label`` before falling back to the stored label.
Also reports accuracy with noisy qids excluded.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from analysis.s10.pins import HARD30, POOL120, VAL40, Pin  # noqa: E402
from lme.parse import abstention_rule_label  # noqa: E402

STAGE = ROOT / "spec/stages/s12-reader-abs"
OUT = STAGE / "checks" / "abstention-rescore.json"
NOISY_OUT = STAGE / "artifacts" / "noisy-qids.json"
INSTABILITY = ROOT / "spec/stages/s10-error-analysis/checks/a72-instability.json"

EXTRA_NOISY = ("gpt4_1e4a8aeb",)


def _load_preds(pin: Pin) -> list[dict]:
    path = ROOT / "results" / "lme" / pin.arch / pin.ts / "predictions.jsonl"
    rows = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            rows.append(json.loads(line))
    return rows


def _acc(labels: list[bool | None]) -> dict:
    scored = [x for x in labels if x is not None]
    n = len(scored)
    c = sum(1 for x in scored if x)
    return {"n": n, "correct": c, "accuracy": (c / n) if n else None}


def _noisy_qids() -> dict:
    inst = json.loads(INSTABILITY.read_text(encoding="utf-8"))
    unstable = sorted(inst.get("unstable_by_qid") or {})
    noisy = sorted(set(unstable) | set(EXTRA_NOISY))
    return {
        "a72_unstable": unstable,
        "extra": list(EXTRA_NOISY),
        "noisy_qids": noisy,
        "source_instability": str(INSTABILITY.relative_to(ROOT)),
    }


def rescore_pin(pin: Pin, noisy: set[str]) -> dict:
    rows = _load_preds(pin)
    old_labels: list[bool | None] = []
    new_labels: list[bool | None] = []
    old_clean: list[bool | None] = []
    new_clean: list[bool | None] = []
    flips: list[dict] = []
    for row in rows:
        qid = row["question_id"]
        old = row.get("judge_label")
        rule = abstention_rule_label(qid, row.get("answer") or "")
        new = rule if rule is not None else old
        old_labels.append(old if isinstance(old, bool) else None)
        new_labels.append(new if isinstance(new, bool) else None)
        if qid not in noisy:
            old_clean.append(old if isinstance(old, bool) else None)
            new_clean.append(new if isinstance(new, bool) else None)
        if old != new:
            flips.append(
                {
                    "qid": qid,
                    "old": old,
                    "new": new,
                    "abstained": bool(row.get("abstained")),
                    "answer": (row.get("answer") or "")[:120],
                }
            )
    return {
        "arch": pin.arch,
        "ts": pin.ts,
        "set": pin.set_name,
        "role": pin.role,
        "run": f"results/lme/{pin.arch}/{pin.ts}",
        "old": _acc(old_labels),
        "new": _acc(new_labels),
        "old_excl_noisy": _acc(old_clean),
        "new_excl_noisy": _acc(new_clean),
        "n_flips": len(flips),
        "flips": flips,
    }


def main() -> None:
    noisy_meta = _noisy_qids()
    noisy = set(noisy_meta["noisy_qids"])
    NOISY_OUT.parent.mkdir(parents=True, exist_ok=True)
    NOISY_OUT.write_text(json.dumps(noisy_meta, indent=2) + "\n", encoding="utf-8")

    pins = list(HARD30) + list(VAL40) + list(POOL120)
    arms = [rescore_pin(p, noisy) for p in pins]
    summary = {
        "noisy_qids": noisy_meta["noisy_qids"],
        "n_arms": len(arms),
        "arms_with_flips": sum(1 for a in arms if a["n_flips"]),
        "total_flips": sum(a["n_flips"] for a in arms),
        "arms": arms,
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")

    # Human-readable table
    lines = [
        "# Abstention re-score (s12 A1)",
        "",
        f"Noisy qids excluded in `*_excl_noisy`: {', '.join(noisy_meta['noisy_qids'])}",
        "",
        "| arm | set | role | old acc | new acc | Δ | old excl noisy | new excl noisy | flips |",
        "|---|---|---|---:|---:|---:|---:|---:|---:|",
    ]
    for a in arms:
        old_a = a["old"]["accuracy"]
        new_a = a["new"]["accuracy"]
        delta = (new_a - old_a) if old_a is not None and new_a is not None else None
        lines.append(
            "| {arch} | {set} | {role} | {old:.3f} | {new:.3f} | {delta} | {oe:.3f} | {ne:.3f} | {flips} |".format(
                arch=a["arch"],
                set=a["set"],
                role=a["role"],
                old=old_a if old_a is not None else float("nan"),
                new=new_a if new_a is not None else float("nan"),
                delta=f"{delta:+.3f}" if delta is not None else "—",
                oe=a["old_excl_noisy"]["accuracy"] if a["old_excl_noisy"]["accuracy"] is not None else float("nan"),
                ne=a["new_excl_noisy"]["accuracy"] if a["new_excl_noisy"]["accuracy"] is not None else float("nan"),
                flips=a["n_flips"],
            )
        )
    md = STAGE / "checks" / "abstention-rescore.md"
    md.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"wrote {OUT.relative_to(ROOT)} ({summary['total_flips']} flips)")
    print(f"wrote {md.relative_to(ROOT)}")
    print(f"wrote {NOISY_OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
