#!/usr/bin/env python3
"""s13 0-call: selection-corrected s12 pool120 + freeze fresh40."""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

STAGE = ROOT / "spec/stages/s13-reader-robustness"
ART = STAGE / "artifacts"
S12 = ROOT / "spec/stages/s12-reader-fix"


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def selection_corrected() -> dict:
    mini = json.loads((S12 / "artifacts/mini-set.json").read_text(encoding="utf-8"))
    mini_ids = {x["qid"] if isinstance(x, dict) else x for x in (mini.get("items") or mini)}
    hard = set(json.loads((ROOT / "sets/lme-hard30.json").read_text(encoding="utf-8")))
    sel = hard | mini_ids
    pack: dict[str, str] = {}
    for line in (ROOT / "spec/stages/s12-reader-abs/artifacts/gold-pack-status.jsonl").read_text(
        encoding="utf-8"
    ).splitlines():
        if not line.strip():
            continue
        r = json.loads(line)
        if r.get("set") == "pool120" and r.get("arch") == "A72":
            pack[r["qid"]] = r["gold_pack_status"]

    def load(arm: str) -> dict[str, dict]:
        runs = sorted((ROOT / "results/lme").glob(f"S12-{arm}__pool120/*/predictions.jsonl"))
        for run in reversed(runs):
            rows = [json.loads(l) for l in run.read_text(encoding="utf-8").splitlines() if l.strip()]
            if len(rows) >= 100:
                return {r["question_id"]: r for r in rows}
        return {}

    cur = load("CUR")
    out: dict = {
        "definition": "pool120 qids not in hard30 ∪ mini; primary board ALL-gold",
        "n_pool120": 120,
        "n_selected_overlap": len(set(cur) & sel),
        "n_fresh": len([q for q in cur if q not in sel]),
        "arms": {},
    }
    for arm in ["CUR", "TEMP", "CON", "COMB"]:
        rows = load(arm) if arm != "CUR" else cur
        fresh = [q for q in cur if q not in sel and q in rows]
        fresh_all = [q for q in fresh if pack.get(q) == "ALL"]
        def board(qids: list[str]) -> dict:
            xs = [rows[q] for q in qids]
            c = sum(1 for r in xs if r.get("correct") is True)
            return {"n": len(xs), "correct": c, "acc": (c / len(xs) if xs else None)}

        b_any = board(fresh)
        b_all = board(fresh_all)
        base_any = board([q for q in fresh])  # CUR on same qids
        # recompute CUR on same lists
        cur_any = sum(1 for q in fresh if cur[q].get("correct") is True)
        cur_all = sum(1 for q in fresh_all if cur[q].get("correct") is True)
        out["arms"][arm] = {
            "fresh": b_any,
            "fresh_allgold": b_all,
            "delta_fresh": b_any["correct"] - cur_any if arm != "CUR" else 0,
            "delta_fresh_allgold": b_all["correct"] - cur_all if arm != "CUR" else 0,
            "cur_fresh": {"n": len(fresh), "correct": cur_any},
            "cur_fresh_allgold": {"n": len(fresh_all), "correct": cur_all},
        }
    return out


def build_fresh40() -> dict:
    """40 S qids ∉ hard30 ∪ mini ∪ val40 ∪ held-out 110."""
    mini = json.loads((S12 / "artifacts/mini-set.json").read_text(encoding="utf-8"))
    mini_ids = {x["qid"] if isinstance(x, dict) else x for x in (mini.get("items") or mini)}
    hard = set(json.loads((ROOT / "sets/lme-hard30.json").read_text(encoding="utf-8")))
    val = set(json.loads((ROOT / "sets/val40.json").read_text(encoding="utf-8")))
    held = set(json.loads((ROOT / "sets/confirm150.json").read_text(encoding="utf-8"))) - val
    ban = hard | mini_ids | val | held
    pool = json.loads((ROOT / "sets/s08_pool120.json").read_text(encoding="utf-8"))
    fresh_pool = [q for q in pool if q not in ban]
    # Prefer ALL-gold when pack known
    pack: dict[str, str] = {}
    for line in (ROOT / "spec/stages/s12-reader-abs/artifacts/gold-pack-status.jsonl").read_text(
        encoding="utf-8"
    ).splitlines():
        if not line.strip():
            continue
        r = json.loads(line)
        if r.get("set") == "pool120" and r.get("arch") == "A72":
            pack[r["qid"]] = r["gold_pack_status"]
    allgold = [q for q in fresh_pool if pack.get(q) == "ALL"]
    other = [q for q in fresh_pool if q not in allgold]
    # deterministic order
    allgold = sorted(allgold)
    other = sorted(other)
    picked = (allgold + other)[:40]
    assert len(picked) == 40, f"only {len(picked)} fresh qids available"
    assert not (set(picked) & ban)
    assert not (set(picked) & held)
    ctx = "results/lme/A72/20261105_131455"
    items = [{"qid": q, "context_run": ctx, "gold_pack_status": pack.get(q)} for q in picked]
    return {
        "n": 40,
        "ban_sets": ["hard30", "mini", "val40", "heldout110"],
        "source_preference": "pool120 fresh ALL-gold then other",
        "context_run": ctx,
        "items": items,
    }


def main() -> None:
    ART.mkdir(parents=True, exist_ok=True)
    sel = selection_corrected()
    sel_path = ART / "selection-corrected-pool120.json"
    sel_path.write_text(json.dumps(sel, indent=2) + "\n", encoding="utf-8")
    fresh = build_fresh40()
    fresh_path = ART / "fresh40.json"
    fresh_path.write_text(json.dumps(fresh, indent=2) + "\n", encoding="utf-8")
    meta = {
        "selection_corrected_sha256": _sha(sel_path),
        "fresh40_sha256": _sha(fresh_path),
        "fresh40_qids": [x["qid"] for x in fresh["items"]],
        "selection_headline": {
            arm: {
                "delta_fresh_allgold": v["delta_fresh_allgold"],
                "fresh_allgold": v["fresh_allgold"],
            }
            for arm, v in sel["arms"].items()
        },
    }
    (ART / "zero-call-meta.json").write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(meta, indent=2))


if __name__ == "__main__":
    main()
