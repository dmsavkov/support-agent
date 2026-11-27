#!/usr/bin/env python3
"""Zero-call extras for Phase B close-out (audit-experiment-results r2 #3, #4).

1. Paired E2 vs TEMP on A75-M (same compose instruction; isolates extract-then-compose).
2. Noise floor: fresh CUR-RERUN vs saved A75/A82 answers on the same packs (rule-rescored labels), so
   the size of reader+judge drift can be compared with the TEMP effect on the same questions.
Output: checks/s5-b-extras.json and printed table. Uses the frozen summariser functions unchanged.
"""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("s13_summarize", ROOT / "scripts/s13_summarize.py")
summ = importlib.util.module_from_spec(spec)
spec.loader.exec_module(summ)

OUT = ROOT / "spec/stages/s13-reader-robustness/checks/s5-b-extras.json"


def main() -> None:
    res: dict = {}
    for set_name in ("m_union61_a75", "m_union61_a82"):
        qids = summ.set_qids(set_name)
        cur, cur_dir = summ.latest_rows("CUR-RERUN", set_name, qids)
        common = [q for q in qids if q in cur]
        saved, saved_dir = summ.saved_baseline(set_name)
        noise = summ.paired(
            {q: {"correct": saved[q]["correct"]} for q in common}, cur, [q for q in common if not q.endswith("_abs")]
        )
        noise_flips = sum(1 for q in common if bool(saved[q]["correct"]) != bool(cur[q]["correct"]))
        noise_text = sum(1 for q in common if (saved[q]["answer"] or "").strip().lower() != (cur[q]["answer"] or "").strip().lower())
        entry = {"cur_dir": cur_dir, "saved_dir": saved_dir, "fresh_vs_saved_flips": noise_flips,
                 "fresh_vs_saved_text_diffs": noise_text, "n": len(common),
                 "fresh_vs_saved_allgold_net": noise["net"], "fresh_vs_saved_allgold_wl": [noise["wins"], noise["losses"]]}
        if set_name == "m_union61_a75":
            temp, _ = summ.latest_rows("TEMP", set_name, qids)
            e2, e2_dir = summ.latest_rows("E2", set_name, qids)
            pack = summ.load_pack(set_name)
            allgold = [q for q in common if pack[q] == "ALL" and not q.endswith("_abs")]
            p = summ.paired(e2, temp, allgold)
            entry["e2_vs_temp_allgold"] = {"e2_dir": e2_dir, "wins": p["wins"], "losses": p["losses"], "net": p["net"], "sign_p": p["sign_p"], "n": len(allgold)}
        res[set_name] = entry
    OUT.write_text(json.dumps(res, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(res, indent=2))


if __name__ == "__main__":
    main()
