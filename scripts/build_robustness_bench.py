#!/usr/bin/env python3
"""Generate s05 stability-bench variants. Never edits the original dataset files."""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from lme.data import load_rows  # noqa: E402
from lme.locomo import build_locomo_ladders, convert_locomo  # noqa: E402
from lme.mutate import (  # noqa: E402
    TRIAL_SEED,
    apply_date_shift,
    apply_deletion,
    apply_distractors,
    apply_noise,
    apply_paraphrases,
)


def _sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _load_subset(history: Path, ids: list[str]) -> list[dict]:
    rows = {row["question_id"]: row for row in load_rows(history)}
    missing = [qid for qid in ids if qid not in rows]
    if missing:
        raise SystemExit(f"ids missing from {history}: {missing[:5]} (+{len(missing)})")
    return [rows[qid] for qid in ids]


def _write_result(out_dir: Path, name: str, split: str, result) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    data_path = out_dir / f"{name}_{split}.json"
    log_path = out_dir / f"{name}_{split}.log.json"
    data_path.write_text(result.dumps(), encoding="utf-8")
    payload = {
        "name": result.name,
        "seed": result.seed,
        "split": split,
        "expectations": result.expectations,
        "n_in": len(result.log),
        "n_kept": len(result.rows),
        "n_dropped": sum(1 for entry in result.log if not entry.get("kept")),
        "log": result.log,
        "sha256": _sha(data_path),
    }
    log_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"wrote {data_path} kept={payload['n_kept']} dropped={payload['n_dropped']}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--seed", type=int, default=TRIAL_SEED)
    args = parser.parse_args()
    root = args.root
    s_path = root / "data" / "longmemeval_s_cleaned.json"
    checks = root / "spec" / "stages" / "s05-robustness" / "checks"
    bench = root / "data" / "bench"
    checks.mkdir(parents=True, exist_ok=True)
    bench.mkdir(parents=True, exist_ok=True)

    # A1: record original hashes before any generation.
    hashes = {
        "longmemeval_s_cleaned.json": _sha(s_path),
        "longmemeval_oracle.json": _sha(root / "data" / "longmemeval_oracle.json"),
        "longmemeval_m_cleaned.json": _sha(root / "data" / "longmemeval_m_cleaned.json"),
        "locomo10.json": _sha(root / "data" / "locomo" / "locomo10.json"),
    }
    (checks / "original-hashes.json").write_text(json.dumps(hashes, indent=2) + "\n", encoding="utf-8")
    print("original hashes", hashes)

    full_s = load_rows(s_path)
    paraphrases_doc = json.loads((checks / "d12-paraphrases.json").read_text(encoding="utf-8"))
    primary = {
        qid: item["paraphrases"][int(item["primary"])]
        for qid, item in paraphrases_doc["items"].items()
    }

    expectations_before = {
        "seed": args.seed,
        "deletion": {"evrec": 0.0, "no_abs_suffix": True, "drop_if_answer_remains": True},
        "distractors": {"n_insert": 1, "candidate_pool": "full S"},
        "date_shift": {"days": 400, "evrec_stop": "mean drop > ~0.15 on debug8"},
        "noise": {"levels": "L1+L2", "evidence_frozen": True},
        "d12": {"source": "checks/d12-paraphrases.json", "openrouter": 0},
    }
    (checks / "expectations-before-generation.json").write_text(
        json.dumps(expectations_before, indent=2) + "\n", encoding="utf-8"
    )

    for split in ("smoke3", "debug8"):
        ids = json.loads((root / "sets" / f"{split}.json").read_text(encoding="utf-8"))
        rows = _load_subset(s_path, ids)
        # clean locked copy for the split (optional convenience)
        from lme.data import lock_clean_ids

        clean = [lock_clean_ids(row) for row in rows]
        (bench / f"clean_{split}.json").write_text(
            json.dumps(clean, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8"
        )

        deletion = apply_deletion(rows, seed=args.seed)
        _write_result(bench, "deletion", split, deletion)
        # also save log under checks (git-tracked)
        (checks / f"deletion_{split}.log.json").write_text(
            (bench / f"deletion_{split}.log.json").read_text(encoding="utf-8"), encoding="utf-8"
        )

        distractors = apply_distractors(rows, seed=args.seed, n_insert=1, candidate_pool=full_s)
        _write_result(bench, "distractors", split, distractors)
        (checks / f"distractors_{split}.log.json").write_text(
            (bench / f"distractors_{split}.log.json").read_text(encoding="utf-8"), encoding="utf-8"
        )

        date_shift = apply_date_shift(rows, seed=args.seed)
        _write_result(bench, "date_shift", split, date_shift)
        (checks / f"date_shift_{split}.log.json").write_text(
            (bench / f"date_shift_{split}.log.json").read_text(encoding="utf-8"), encoding="utf-8"
        )

        noise = apply_noise(rows, seed=args.seed)
        _write_result(bench, "noise", split, noise)
        (checks / f"noise_{split}.log.json").write_text(
            (bench / f"noise_{split}.log.json").read_text(encoding="utf-8"), encoding="utf-8"
        )

        d12 = apply_paraphrases(rows, primary, seed=args.seed)
        _write_result(bench, "d12", split, d12)
        (checks / f"d12_{split}.log.json").write_text(
            (bench / f"d12_{split}.log.json").read_text(encoding="utf-8"), encoding="utf-8"
        )

    # A2 regenerate check on smoke3 deletion
    again = apply_deletion(_load_subset(s_path, json.loads((root / "sets" / "smoke3.json").read_text())), seed=args.seed)
    first = (bench / "deletion_smoke3.json").read_text(encoding="utf-8")
    if again.dumps() != first:
        raise SystemExit("A2 fail: deletion_smoke3 not byte-identical on regenerate")
    print("A2 ok: deletion_smoke3 regenerates identically")

    # LongMemEval-M ladders: copy S ID lists; subset M source in set order.
    m_path = root / "data" / "longmemeval_m_cleaned.json"
    m_by_id = {row["question_id"]: row for row in load_rows(m_path)}
    for split in ("smoke3", "debug8", "val40"):
        s_ids = json.loads((root / "sets" / f"{split}.json").read_text(encoding="utf-8"))
        missing = [qid for qid in s_ids if qid not in m_by_id]
        if missing:
            raise SystemExit(f"M missing S {split} ids: {missing[:5]}")
        (root / "sets" / f"m_{split}.json").write_text(json.dumps(s_ids, indent=2) + "\n", encoding="utf-8")
        if split in {"smoke3", "debug8"}:
            m_rows = [m_by_id[qid] for qid in s_ids]
            (bench / f"m_{split}.json").write_text(
                json.dumps(m_rows, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8"
            )
        gold_ok = all(
            set(m_by_id[qid]["answer_session_ids"]).issubset(set(m_by_id[qid]["haystack_session_ids"]))
            for qid in s_ids
        )
        if not gold_ok:
            raise SystemExit(f"M gold sessions missing for some {split} ids")
    print("M ladders ok: smoke3/debug8/val40 IDs ⊆ M; gold present")

    # LoCoMo
    locomo_rows, locomo_meta = convert_locomo(root / "data" / "locomo" / "locomo10.json")
    locomo_path = bench / "locomo.json"
    locomo_path.write_text(json.dumps(locomo_rows, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    ladders = build_locomo_ladders(locomo_rows, seed=args.seed)
    empty_od = {
        row["question_id"]
        for row in locomo_rows
        if not row.get("answer_session_ids") and not row.get("expect_abstain")
    }
    for name, ids in ladders.items():
        filtered = [qid for qid in ids if qid not in empty_od]
        (root / "sets" / f"locomo_{name}.json").write_text(json.dumps(filtered, indent=2) + "\n", encoding="utf-8")
        ladders[name] = filtered
    full_ids = [row["question_id"] for row in locomo_rows if row["question_id"] not in empty_od]
    (root / "sets" / "locomo_full.json").write_text(json.dumps(full_ids, indent=2) + "\n", encoding="utf-8")
    (checks / "locomo_meta.json").write_text(
        json.dumps(
            {
                **locomo_meta,
                "ladders": {k: len(v) for k, v in ladders.items()},
                "sha256": _sha(locomo_path),
                "empty_evidence_excluded": sorted(empty_od),
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    print(
        "LoCoMo",
        locomo_meta["n_questions"],
        "cats",
        locomo_meta["by_category"],
        "ladders",
        {k: len(v) for k, v in ladders.items()},
        "full",
        len(full_ids),
    )

    # Post-hash originals (must match)
    after = {
        "longmemeval_s_cleaned.json": _sha(s_path),
        "longmemeval_oracle.json": _sha(root / "data" / "longmemeval_oracle.json"),
        "longmemeval_m_cleaned.json": _sha(root / "data" / "longmemeval_m_cleaned.json"),
        "locomo10.json": _sha(root / "data" / "locomo" / "locomo10.json"),
    }
    if after != hashes:
        raise SystemExit(f"A1 fail: original hashes changed {after}")
    (checks / "original-hashes-after.json").write_text(json.dumps(after, indent=2) + "\n", encoding="utf-8")
    print("A1 ok: originals unchanged")


if __name__ == "__main__":
    main()
