"""Offline token estimates from stored prompts. Always tagged ESTIMATED."""

from __future__ import annotations

import re
from pathlib import Path

_ENC = None
_SECTION = re.compile(r"^##\s+(\S+)\s*$", re.M)


def _encoder():
    global _ENC
    if _ENC is None:
        import tiktoken

        _ENC = tiktoken.get_encoding("cl100k_base")
    return _ENC


def count_tokens(text: str) -> int:
    return len(_encoder().encode(text or ""))


def estimate_from_prompts_md(path: Path) -> dict:
    """Parse prompts.md reader sections → per-qid estimated prompt tokens.

    prompts.md format (runner): system preamble, then ``## <qid>`` blocks.
    Returns {question_id: tokens_in_est, ...} and totals.
    """
    if not path.exists():
        return {"per_question": {}, "tokens_in_total": None, "tokens_source": "none"}
    text = path.read_text(encoding="utf-8")
    parts = _SECTION.split(text)
    # parts[0]=preamble, then qid, body, qid, body, ...
    per: dict[str, int] = {}
    preamble = parts[0] if parts else ""
    preamble_tokens = count_tokens(preamble)
    i = 1
    while i + 1 < len(parts):
        qid = parts[i].strip()
        body = parts[i + 1]
        per[qid] = preamble_tokens + count_tokens(body)
        i += 2
    total = sum(per.values()) if per else None
    return {
        "per_question": per,
        "tokens_in_total": total,
        "mean_tokens_in": (total / len(per)) if per else None,
        "tokens_source": "estimated" if per else "none",
        "tokenizer": "tiktoken:cl100k_base",
    }
