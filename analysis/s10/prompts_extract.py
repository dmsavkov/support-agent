"""Extract per-question <memory> blocks from a run's prompts.md."""

from __future__ import annotations

import re
from pathlib import Path

_SECTION = re.compile(r"^## (?P<qid>\S+)\s*$", re.MULTILINE)
_MEMORY = re.compile(r"<memory>\n(?P<body>.*?)\n</memory>", re.DOTALL)


def split_prompt_sections(text: str, qids: set[str] | None = None) -> dict[str, str]:
    """Map question_id → full section text (from ## qid to next ## or EOF).

    `qids`: when given, only `## <qid>` lines naming a known question start a section. Needed for large packs (s14 noise100k,
    A75 union61): distractor sessions contain markdown headings such as `## Introduction`, which would otherwise cut a
    question's `<memory>` block before its closing tag and silently drop the row.
    """
    matches = [m for m in _SECTION.finditer(text) if qids is None or m.group("qid") in qids]
    out: dict[str, str] = {}
    for i, m in enumerate(matches):
        start = m.end()
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        out[m.group("qid")] = text[start:end]
    return out


def extract_memory(section: str) -> str | None:
    m = _MEMORY.search(section)
    if not m:
        return None
    return m.group("body")


def load_memories(run_dir: Path, qids: set[str] | None = None) -> dict[str, str]:
    path = run_dir / "prompts.md"
    if not path.exists():
        return {}
    sections = split_prompt_sections(path.read_text(encoding="utf-8"), qids)
    out: dict[str, str] = {}
    for qid, section in sections.items():
        body = extract_memory(section)
        if body is not None:
            out[qid] = body
    return out
