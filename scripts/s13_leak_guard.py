#!/usr/bin/env python3
"""CLI for the leak guard (0 API calls).

  python3 scripts/s13_leak_guard.py --file sets/my_set.json     # exit 1 if it overlaps a ban set
  python3 scripts/s13_leak_guard.py --set fresh40               # a known s12-s13 set
  python3 scripts/s13_leak_guard.py --all --out checks/leak-guard-report.json   # report only, exit 0

--all is a report: development sets overlap themselves by design (val40 is val40), so it never fails.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from lme import leak_guard as lg  # noqa: E402


def report_all() -> dict:
    bans = lg.ban_sets()
    out: dict = {"ban_sizes": {k: len(v) for k, v in bans.items()}, "sets": {}}
    for name, path in lg.known_sets().items():
        qids = lg.load_qids(path)
        found = lg.overlaps(qids, bans)
        out["sets"][name] = {
            "n": len(qids),
            "exact": {k: len(v) for k, v in found["exact"].items()},
            "twin": {k: len(v) for k, v in found["twin"].items()},
            "exact_ids": found["exact"],
        }
    return out


def to_markdown(rep: dict) -> str:
    names = list(lg.BAN_NAMES)
    lines = ["| set | n | " + " | ".join(names) + " |", "|---|---:|" + "---:|" * len(names)]
    for name, r in rep["sets"].items():
        cells = []
        for b in names:
            ex, tw = r["exact"].get(b, 0), r["twin"].get(b, 0)
            cell = str(ex) if ex else "0"
            if tw:
                cell += f" (+{tw} twin)"
            if name == b:
                cell += " self"
            cells.append(cell)
        lines.append(f"| {name} | {r['n']} | " + " | ".join(cells) + " |")
    return "\n".join(lines)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--file", type=Path)
    g.add_argument("--set", choices=sorted(lg.known_sets()))
    g.add_argument("--all", action="store_true")
    ap.add_argument("--out", type=Path, default=None, help="write the --all report here (json; .md beside it)")
    args = ap.parse_args()

    if args.all:
        rep = report_all()
        text = to_markdown(rep)
        print(text)
        if args.out:
            args.out.write_text(json.dumps(rep, indent=1) + "\n", encoding="utf-8")
            args.out.with_suffix(".md").write_text(text + "\n", encoding="utf-8")
        return
    path = args.file if args.file else lg.known_sets()[args.set]
    lg.assert_disjoint(lg.load_qids(path), str(path))


if __name__ == "__main__":
    main()
