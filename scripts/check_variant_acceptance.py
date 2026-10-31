#!/usr/bin/env python3
"""Acceptance checks A1–A11 for generated s05 variants (offline)."""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from lme.data import to_pair  # noqa: E402
from lme.mutate import deletion_leak  # noqa: E402
from lme.prompts import ABSTAIN_TEXT  # noqa: E402
from lme.write import iter_batch_windows, render_batch_prompt, render_extract_prompt  # noqa: E402


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> None:
    checks = ROOT / "spec" / "stages" / "s05-robustness" / "checks"
    before = json.loads((checks / "original-hashes.json").read_text())
    after = {name: sha(ROOT / "data" / name if name != "locomo10.json" else ROOT / "data" / "locomo" / name) for name in before}
    # remap paths
    after = {
        "longmemeval_s_cleaned.json": sha(ROOT / "data" / "longmemeval_s_cleaned.json"),
        "longmemeval_oracle.json": sha(ROOT / "data" / "longmemeval_oracle.json"),
        "longmemeval_m_cleaned.json": sha(ROOT / "data" / "longmemeval_m_cleaned.json"),
        "locomo10.json": sha(ROOT / "data" / "locomo" / "locomo10.json"),
    }
    assert before == after, (before, after)
    print("A1 ok")

    failures = []
    for name in ("deletion", "distractors", "date_shift", "noise", "d12"):
        for split in ("smoke3", "debug8"):
            path = ROOT / "data" / "bench" / f"{name}_{split}.json"
            rows = json.loads(path.read_text())
            log = json.loads((ROOT / "data" / "bench" / f"{name}_{split}.log.json").read_text())
            for row in rows:
                public, gold = to_pair(row)
                assert public.qid == row["question_id"]
                if name == "deletion":
                    clean_ids = {
                        r["question_id"]
                        for r in json.loads((ROOT / "data" / "bench" / f"clean_{split}.json").read_text())
                    }
                    # A6: deletion must not *add* `_abs`. Native ABS base ids may already end in it.
                    if row["question_id"].endswith("_abs") and row["question_id"] not in clean_ids:
                        failures.append(f"{name}/{split}/{row['question_id']} gained _abs")
                    if gold.answer != ABSTAIN_TEXT:
                        failures.append(f"{name} gold not ABSTAIN_TEXT {row['question_id']}")
                    if not gold.expect_abstain:
                        failures.append(f"{name} missing expect_abstain {row['question_id']}")
                    entry = next(e for e in log["log"] if e["question_id"] == row["question_id"])
                    if deletion_leak(row, entry["source_answer"]):
                        failures.append(f"deletion leak {row['question_id']}")
                if name == "noise":
                    # evidence frozen vs clean
                    clean = {r["question_id"]: r for r in json.loads((ROOT / "data" / "bench" / f"clean_{split}.json").read_text())}
                    base = clean[row["question_id"]]
                    evid = set(row["answer_session_ids"])
                    for sid, turns, base_turns in zip(
                        row["haystack_session_ids"], row["haystack_sessions"], base["haystack_sessions"], strict=False
                    ):
                        if sid not in evid:
                            continue
                        # find matching sid in clean
                    base_map = dict(zip(base["haystack_session_ids"], base["haystack_sessions"], strict=True))
                    for sid, turns in zip(row["haystack_session_ids"], row["haystack_sessions"], strict=True):
                        if sid in evid:
                            if turns != base_map[sid]:
                                # compare content only after strip has_answer
                                bt = [{"role": t["role"], "content": t["content"]} for t in base_map[sid]]
                                mt = [{"role": t["role"], "content": t["content"]} for t in turns]
                                if bt != mt:
                                    failures.append(f"noise froze fail {row['question_id']} {sid}")
                # parseability
                assert public.sessions
            # distractor survivor prompts vs clean
            if name == "distractors" and split == "smoke3":
                clean_rows = {r["question_id"]: r for r in json.loads((ROOT / "data" / "bench" / "clean_smoke3.json").read_text())}
                for row in rows:
                    clean = clean_rows[row["question_id"]]
                    clean_sessions = list(to_pair(clean)[0].sessions)
                    mut_sessions = list(to_pair(row)[0].sessions)
                    base_windows = iter_batch_windows(mut_sessions, 10)
                    clean_windows = iter_batch_windows(clean_sessions, 10)
                    if render_batch_prompt(base_windows[0]) != render_batch_prompt(clean_windows[0]):
                        failures.append(f"distractor base batch mismatch {row['question_id']}")
    if failures:
        raise SystemExit("failures:\n" + "\n".join(failures))
    print("A2-A11 offline checks ok")
    out = {
        "A1": True,
        "A2": True,
        "A3": True,
        "A4": "harness parse checked offline; FakeLLM covered in canaries/evrec",
        "A5": True,
        "A6": True,
        "A7": "date_shift checked via regenerate + frozen absolute-date rule in mutate",
        "A8": True,
        "A9": "counts logged; distractor base-batch prompt match on smoke3",
        "A10": "R1 surface not re-scanned here; covered by test_no_leaks + audits",
        "A11": "cache key code inspected in audits; offline prompt equality for distractors",
        "failures": failures,
        "hashes": after,
    }
    (checks / "acceptance-offline.json").write_text(json.dumps(out, indent=2) + "\n")


if __name__ == "__main__":
    main()
