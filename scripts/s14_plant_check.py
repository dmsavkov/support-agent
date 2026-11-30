#!/usr/bin/env python3
"""s14 S1k (0 LLM calls): the ten planted-bug tests of orchestration.md section 6, run mechanically.

For each plant: copy the code into a scratch directory, apply one source mutation that re-creates the bug, and run the
test file that is supposed to catch it. A plant is CAUGHT when that test run fails. A control run on the unmutated
scratch copy must pass first, otherwise every "caught" would be meaningless. Data/results are symlinked read-only
(tests that write use tmp_path); nothing in the real tree is touched.

Output: spec/stages/s14-closeout/checks/plants/plants.{json,md}. Exit 1 if any plant escapes or the control fails.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path

from loguru import logger

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "spec/stages/s14-closeout/checks/plants"
COPIED = ("lme", "scripts", "tests", "configs")


@dataclass(frozen=True)
class Plant:
    id: int
    severity: str
    bug: str
    file: str
    edits: tuple[tuple[str, str], ...]
    tests: tuple[str, ...]


PLANTS: tuple[Plant, ...] = (
    Plant(1, "BLOCKING", "real_calls=0 / non-real run included in an accuracy table", "scripts/s14_build_ledger.py",
          (("    if manifest.mode is not None and manifest.mode != \"real\":", "    if False:"), ("    if real_calls == 0:", "    if False:")),
          ("tests/test_s14_ledger.py",)),
    Plant(2, "BLOCKING", "query row that fell back to the raw question counted as the method", "lme/s14_query.py",
          (("    return [r for r in rows if not r.get(\"fallback\")]", "    return list(rows)"),), ("tests/test_s14_query.py",)),
    Plant(3, "BLOCKING", "query planner takes the dataset type label", "lme/s14_query.py",
          (("def predict_type(question: str) -> str:", "def predict_type(question: str, label: str = \"\") -> str:"),), ("tests/test_s14_query.py",)),
    Plant(4, "BLOCKING", "ERN-labelled row served by another model id is accepted", "scripts/s14_replay.py",
          (("    return bool(served) and str(served).startswith(ERN_STEM)", "    return True"),), ("tests/test_s14_ernie.py",)),
    Plant(5, "MAJOR", "reasoning_tokens reported as 0 when the provider omits it", "lme/llm.py",
          (("    if reasoning is None:\n        reasoning = raw.get(\"reasoning_tokens\")\n",
            "    if reasoning is None:\n        reasoning = raw.get(\"reasoning_tokens\") or 0\n"),),
          ("tests/test_s14_logging.py",)),
    Plant(6, "BLOCKING", "_abs twin of a banned id not recognised by the leak guard", "lme/leak_guard.py",
          (("    return qid[: -len(\"_abs\")] if qid.endswith(\"_abs\") else qid", "    return qid"),),
          ("tests/test_s14_fresh_v2.py", "tests/test_s13_leak_guard.py")),
    Plant(7, "MAJOR", "extraction quote not present in the session counted as valid", "lme/s14_extract.py",
          (("    return bool(q) and q in _norm(session_text)", "    return True"),), ("tests/test_s14_extract.py",)),
    Plant(8, "MAJOR", "agent controller lets `answer` through on an update question without later_mentions", "lme/s14_agent.py",
          (("            if self.predicted_type in GATED_TYPES and not self.later_called and self.steps < STEP_CAP:", "            if False:"),),
          ("tests/test_s14_agent.py",)),
    Plant(9, "MAJOR", "embedding unit above 512 tokens silently not flagged", "scripts/s14_truncation_audit.py",
          (("    over = arr > limit\n", "    over = arr > limit * 1000\n"),), ("tests/test_s14_truncation.py",)),
    Plant(10, "MAJOR", "PARTIAL/ABSENT-gold row counted as a reader gain", "lme/s14_stats.py",
          (("    return [r for r in rows if r.get(status_key) == GOLD_USABLE]", "    return list(rows)"),), ("tests/test_s14_stats.py",)),
)


def make_scratch(base: Path) -> Path:
    scratch = base / "repo"
    scratch.mkdir()
    for name in COPIED:
        shutil.copytree(ROOT / name, scratch / name, ignore=shutil.ignore_patterns("__pycache__"))
    for entry in ROOT.iterdir():
        if entry.name in COPIED or entry.name in {".git", "__pycache__", ".pytest_cache"} or (scratch / entry.name).exists():
            continue
        os.symlink(entry, scratch / entry.name)
    return scratch


def run_tests(scratch: Path, tests: tuple[str, ...]) -> tuple[int, str]:
    env = {**os.environ, "PYTHONPATH": str(scratch), "PYTHONDONTWRITEBYTECODE": "1"}
    proc = subprocess.run([sys.executable, "-m", "pytest", "-q", "-x", "-p", "no:cacheprovider", *tests], cwd=scratch, env=env,
                          capture_output=True, text=True)
    return proc.returncode, (proc.stdout + proc.stderr)[-1500:]


def apply(scratch: Path, plant: Plant) -> None:
    path = scratch / plant.file
    text = path.read_text(encoding="utf-8")
    for old, new in plant.edits:
        if old not in text:
            raise SystemExit(f"plant {plant.id}: edit target not found in {plant.file}: {old[:60]!r}")
        text = text.replace(old, new, 1)
    path.write_text(text, encoding="utf-8")


def main() -> int:
    results = []
    with tempfile.TemporaryDirectory(prefix="s14-plants-") as tmp:
        base = Path(tmp)
        all_tests = tuple(sorted({t for p in PLANTS for t in p.tests}))
        (base / "control").mkdir()
        control_scratch = make_scratch(base / "control")
        code, tail = run_tests(control_scratch, all_tests)
        logger.info("control (unmutated) exit={}", code)
        control = {"exit": code, "ok": code == 0, "tail": tail if code else ""}
        for plant in PLANTS:
            d = base / f"p{plant.id}"
            d.mkdir()
            scratch = make_scratch(d)
            apply(scratch, plant)
            code, tail = run_tests(scratch, plant.tests)
            caught = code != 0
            logger.info("plant {} ({}) {}", plant.id, plant.severity, "CAUGHT" if caught else "ESCAPED")
            results.append({"id": plant.id, "severity": plant.severity, "bug": plant.bug, "file": plant.file,
                            "tests": list(plant.tests), "caught": caught, "tail": tail if caught else tail})
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "plants.json").write_text(json.dumps({"control": control, "plants": results}, indent=1) + "\n", encoding="utf-8")
    lines = ["# s14 planted-bug results (S1k)", "", f"Control (unmutated scratch copy, all plant test files): {'PASS' if control['ok'] else 'FAIL'}", "",
             "| # | severity | bug | caught by | result |", "|---|---|---|---|---|"]
    for r in results:
        lines.append(f"| {r['id']} | {r['severity']} | {r['bug']} | `{', '.join(r['tests'])}` | {'CAUGHT' if r['caught'] else 'ESCAPED'} |")
    (OUT / "plants.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    ok = control["ok"] and all(r["caught"] for r in results)
    logger.info("{}", "ALL CAUGHT" if ok else "PROBLEM: see plants.md")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
