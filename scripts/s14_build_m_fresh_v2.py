#!/usr/bin/env python3
"""s14 S1h (0 LLM calls): stream the 2.7 GB M file for the fresh_v2 M qids into data/bench/m_fresh_v2.json.

`json.load` of the full M file is killed by the 14.6 GB limit, so rows are streamed with ijson (same approach as
scripts/s11_build_m_sets_benches.py). The qid list goes through the leak guard first; the output is written in the
order of `fresh_v2_m.json` and must be byte-identical across runs (`--check` re-streams and compares).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

from loguru import logger

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from lme import leak_guard as lg  # noqa: E402

try:
    import ijson  # type: ignore
except ImportError as exc:  # pragma: no cover
    raise SystemExit("s14_build_m_fresh_v2 needs ijson (uv pip install ijson)") from exc

M_PATH = ROOT / "data/longmemeval_m_cleaned.json"
IDS = ROOT / "spec/stages/s14-closeout/artifacts/fresh_v2_m.json"
OUT = ROOT / "data/bench/m_fresh_v2.json"
EXPECTED_M_SHA256 = "9d79e5524794a2e6900a3aa9cb7d9152c5a3e8319c9a87c25494ba1eacee495f"


def render(ids: list[str]) -> str:
    needed = set(ids)
    found: dict[str, dict] = {}
    with M_PATH.open("rb") as handle:
        for index, row in enumerate(ijson.items(handle, "item")):
            qid = row.get("question_id")
            if qid in needed and qid not in found:
                found[qid] = row
                if len(found) == len(needed):
                    logger.info("collected all {} rows by source index {}", len(needed), index)
                    break
    missing = sorted(needed - set(found))
    if missing:
        raise SystemExit(f"{len(missing)} fresh_v2 M ids missing from the M source: {missing[:5]}")
    return json.dumps([found[q] for q in ids], ensure_ascii=False, indent=2, default=float) + "\n"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    ids = json.loads(IDS.read_text(encoding="utf-8"))
    lg.require_guard("fresh_v2", ids)
    h = hashlib.sha256()
    with M_PATH.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            h.update(chunk)
    if h.hexdigest() != EXPECTED_M_SHA256:
        raise SystemExit(f"M source sha mismatch: {h.hexdigest()}")
    text = render(ids)
    sha = hashlib.sha256(text.encode("utf-8")).hexdigest()
    if args.check:
        same = OUT.read_bytes() == text.encode("utf-8")
        logger.info("check: {} (sha {})", "IDENTICAL" if same else "DIFFERENT", sha[:16])
        raise SystemExit(0 if same else 1)
    OUT.write_text(text, encoding="utf-8")
    logger.info("wrote {} ({} rows, sha256 {})", OUT, len(ids), sha)


if __name__ == "__main__":
    main()
