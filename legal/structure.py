"""Rule-based heading stack. Enough for clause chunks and section paths."""

from __future__ import annotations

import re
from dataclasses import dataclass

_RULES: list[tuple[int, re.Pattern[str]]] = [
    (1, re.compile(r"^(?:ARTICLE|Article|СТАТЬЯ|Статья)\s+[\dIVXLCivxlc]+\b")),
    (2, re.compile(r"^(?:Section|SECTION|Раздел|Пункт)\s+\d+(?:\.\d+)*\b")),
    (2, re.compile(r"^\d+\.\d+(?:\.\d+)*\.?\s+\S")),
    (3, re.compile(r"^\([a-z0-9]{1,4}\)\s+\S")),
    (3, re.compile(r"^[а-яё]\)\s+\S", re.IGNORECASE)),
]


@dataclass(frozen=True)
class Heading:
    start: int
    level: int
    title: str


def headings_of(text: str) -> list[Heading]:
    found: list[Heading] = []
    for match in re.finditer(r"(?m)^.*$", text):
        line = match.group(0).strip()
        if not line or len(line) > 200:
            continue
        for level, pattern in _RULES:
            if pattern.match(line):
                found.append(Heading(match.start(), level, line))
                break
    return found


def path_at(headings: list[Heading], offset: int) -> list[str]:
    stack: list[Heading] = []
    for heading in headings:
        if heading.start > offset:
            break
        while stack and stack[-1].level >= heading.level:
            stack.pop()
        stack.append(heading)
    return [heading.title for heading in stack]
