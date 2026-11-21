"""Extract per-question <memory> blocks from a run's prompts.md."""

from __future__ import annotations

import re
from pathlib import Path

_SECTION = re.compile(r"^## (?P<qid>\S+)\s*$", re.MULTILINE)
_MEMORY = re.compile(r"<memory>\n(?P<body>.*?)\n</memory>", re.DOTALL)


def split_prompt_sections(text: str) -> dict[str, str]:
    """Map question_id → full section text (from ## qid to next ## or EOF)."""
    matches = list(_SECTION.finditer(text))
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


def load_memories(run_dir: Path) -> dict[str, str]:
    path = run_dir / "prompts.md"
    if not path.exists():
        return {}
    sections = split_prompt_sections(path.read_text(encoding="utf-8"))
    out: dict[str, str] = {}
    for qid, section in sections.items():
        body = extract_memory(section)
        if body is not None:
            out[qid] = body
    return out
