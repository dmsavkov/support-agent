#!/usr/bin/env python3
"""s14 A10 check (0 LLM calls): fix_plan.md section F must cover every methods.md id.

Ids are the `### <ID> —` headings of methods.md. Section F may list an id alone (`X8`, `G1a`) or as a range with the
same prefix (`V1–V12`, `Q1–Q8`). Exit 1 and print the missing ids otherwise.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

from loguru import logger

STAGE = Path(__file__).resolve().parents[1] / "spec/stages/s14-closeout"
ID = r"[A-Z]+\d+[a-z]?"


def methods_ids(text: str) -> list[str]:
    return re.findall(rf"^### ({ID}) ", text, flags=re.M)


def section_f(text: str) -> str:
    m = re.search(r"^## F\. .*?(?=^## |\Z)", text, flags=re.M | re.S)
    if not m:
        raise SystemExit("fix_plan.md has no section F")
    return m.group(0)


def covered(section: str) -> set[str]:
    out: set[str] = set(re.findall(ID, section))
    for pre, a, b in re.findall(r"\b([A-Z]+)(\d+)\s*[–-]\s*(?:[A-Z]+)?(\d+)\b", section):
        out |= {f"{pre}{i}" for i in range(int(a), int(b) + 1)}
    return out


def missing(methods_md: str, fix_plan_md: str) -> list[str]:
    have = covered(section_f(fix_plan_md))
    return [i for i in methods_ids(methods_md) if i not in have]


def main() -> int:
    miss = missing((STAGE / "methods.md").read_text(encoding="utf-8"), (STAGE / "fix_plan.md").read_text(encoding="utf-8"))
    if miss:
        logger.error("fix_plan section F is missing: {}", miss)
        return 1
    logger.info("fix_plan section F covers every methods.md id")
    return 0


if __name__ == "__main__":
    sys.exit(main())
