#!/usr/bin/env python3
"""Deterministic M sets + benches for s11 (0 OpenRouter calls).

Builds:
  sets/m_hard30.json   — same ids/order as sets/lme-hard30.json
  sets/m_union61.json  — val40 order, then hard30-minus-overlap
  data/bench/m_{smoke3,debug8,val40,hard30,union61}.json — M rows in set order

Streams the 2.7GB M source so only needed question rows are retained (full
``json.load`` of M OOMs). Refuses held-out 110 ids. Run twice; outputs must be
byte-identical.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path
from typing import Iterator

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from lme.data import load_id_list  # noqa: E402

EXPECTED_M_SHA256 = "9d79e5524794a2e6900a3aa9cb7d9152c5a3e8319c9a87c25494ba1eacee495f"

try:
    import ijson  # type: ignore
except ImportError as exc:  # pragma: no cover
    raise SystemExit(
        "s11_build_m_sets_benches requires ijson to stream the 2.7GB M file "
        "(pip install ijson). Full json.load OOMs on this box."
    ) from exc


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _write_json(path: Path, payload: object) -> str:
    path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(payload, ensure_ascii=False, indent=2) + "\n"
    path.write_text(text, encoding="utf-8")
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def iter_json_array_objects(path: Path) -> Iterator[dict]:
    """Yield each object from a top-level JSON array without loading the file."""
    with path.open("rb") as handle:
        for obj in ijson.items(handle, "item"):
            if not isinstance(obj, dict):
                raise SystemExit(f"{path}: array element is not an object")
            yield obj


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=ROOT)
    args = parser.parse_args()
    root = args.root

    m_path = root / "data" / "longmemeval_m_cleaned.json"
    if not m_path.is_file():
        raise SystemExit(f"missing {m_path}")
    print("hashing M source…", flush=True)
    m_sha = _sha256(m_path)
    if m_sha != EXPECTED_M_SHA256:
        raise SystemExit(f"M sha mismatch: got {m_sha}, expected {EXPECTED_M_SHA256}")
    print(f"M sha ok {m_sha[:16]}…", flush=True)

    val40 = load_id_list(root / "sets" / "val40.json")
    hard30 = load_id_list(root / "sets" / "lme-hard30.json")
    confirm150 = load_id_list(root / "sets" / "confirm150.json")
    held_out = set(confirm150) - set(val40)
    if len(held_out) != 110:
        raise SystemExit(f"held-out size {len(held_out)} != 110")

    overlap = [qid for qid in hard30 if qid in set(val40)]
    if len(overlap) != 9:
        raise SystemExit(f"expected 9 overlap ids, got {len(overlap)}: {overlap}")
    hard_only = [qid for qid in hard30 if qid not in set(val40)]
    union61 = list(val40) + hard_only
    if len(union61) != 61 or len(set(union61)) != 61:
        raise SystemExit(f"union61 bad length/unique: {len(union61)} / {len(set(union61))}")
    if set(union61) & held_out:
        raise SystemExit("held-out ids leaked into union61")

    for name, twin in (
        ("m_smoke3.json", "smoke3.json"),
        ("m_debug8.json", "debug8.json"),
        ("m_val40.json", "val40.json"),
    ):
        if (root / "sets" / name).read_bytes() != (root / "sets" / twin).read_bytes():
            raise SystemExit(f"sets/{name} is not byte-identical to sets/{twin}")

    hard_sha = _write_json(root / "sets" / "m_hard30.json", hard30)
    union_sha = _write_json(root / "sets" / "m_union61.json", union61)

    set_map = {
        "smoke3": load_id_list(root / "sets" / "m_smoke3.json"),
        "debug8": load_id_list(root / "sets" / "m_debug8.json"),
        "val40": load_id_list(root / "sets" / "m_val40.json"),
        "hard30": hard30,
        "union61": union61,
    }
    needed = set().union(*[set(ids) for ids in set_map.values()])
    if needed & held_out:
        raise SystemExit(f"held-out leak in needed ids: {sorted(needed & held_out)[:5]}")
    print(f"streaming M for {len(needed)} needed ids…", flush=True)

    found: dict[str, dict] = {}
    for index, row in enumerate(iter_json_array_objects(m_path)):
        qid = row.get("question_id")
        if qid in needed and qid not in found:
            found[qid] = row
            if len(found) == len(needed):
                print(f"  collected all needed by source index {index}", flush=True)
                break
        if index % 50 == 0:
            print(f"  scanned {index}, have {len(found)}/{len(needed)}", flush=True)
    missing = sorted(needed - set(found))
    if missing:
        raise SystemExit(f"ids missing from M source: {missing[:5]} (+{len(missing) - 5})")

    bench = root / "data" / "bench"
    bench.mkdir(parents=True, exist_ok=True)
    bench_shas: dict[str, str] = {}
    for name, ids in set_map.items():
        rows = [found[qid] for qid in ids]
        text = json.dumps(rows, ensure_ascii=False, indent=2) + "\n"
        out = bench / f"m_{name}.json"
        out.write_text(text, encoding="utf-8")
        bench_shas[f"m_{name}.json"] = hashlib.sha256(text.encode("utf-8")).hexdigest()
        print(f"wrote {out} n={len(rows)} sha256_16={bench_shas[f'm_{name}.json'][:16]}")

    summary = {
        "m_source_sha256": m_sha,
        "overlap9": overlap,
        "n_union61": 61,
        "n_hard30": 30,
        "n_held_out": 110,
        "held_out_leaks": 0,
        "sets": {"m_hard30.json": hard_sha, "m_union61.json": union_sha},
        "benches": bench_shas,
    }
    checks = root / "spec" / "stages" / "s11-m-eval" / "checks"
    checks.mkdir(parents=True, exist_ok=True)
    (checks / "m-sets-benches.json").write_text(
        json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    (checks / "data-sha.txt").write_text(
        f"{m_sha}  data/longmemeval_m_cleaned.json\nexpected {EXPECTED_M_SHA256}\n",
        encoding="utf-8",
    )
    print(json.dumps({"ok": True, "overlap9": overlap, "union61": 61}, indent=2))


if __name__ == "__main__":
    main()
