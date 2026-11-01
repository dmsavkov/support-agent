"""C3 defined-term table. Rule extraction only; 0 LLM calls."""

from __future__ import annotations

import re
from dataclasses import dataclass

_EN = re.compile(
    r'["“]([^"”]{1,80})["”]\s+(?:means|shall mean|shall have the meaning)\s+([^\n]{10,400})',
    re.IGNORECASE,
)
_RU = re.compile(
    r'["«]([^"»]{1,80})["»]\s+(?:означает|означают)\s+([^\n]{10,400})',
    re.IGNORECASE,
)
_RU2 = re.compile(
    r"под\s+[«\"]([^»\"]{1,80})[»\"]\s+понимается\s+([^\n]{10,400})",
    re.IGNORECASE,
)


@dataclass(frozen=True)
class Definition:
    term: str
    file_path: str
    start: int
    end: int
    text: str


def definitions_in(file_path: str, text: str) -> list[Definition]:
    out: list[Definition] = []
    for pattern in (_EN, _RU, _RU2):
        for match in pattern.finditer(text):
            out.append(
                Definition(
                    term=match.group(1).strip(),
                    file_path=file_path,
                    start=match.start(),
                    end=match.end(),
                    text=match.group(0),
                )
            )
    return out


def definitions_for(documents: dict[str, str]) -> list[Definition]:
    rows: list[Definition] = []
    for path, text in documents.items():
        rows.extend(definitions_in(path, text))
    return rows


def terms_in_query(query: str, definitions: list[Definition]) -> list[Definition]:
    lowered = query.lower()
    hits = []
    for definition in definitions:
        term = definition.term.lower()
        if len(term) >= 3 and term in lowered:
            hits.append(definition)
    return hits
