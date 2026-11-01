"""Resolve corpus paths and read documents the way the official offsets expect.

Text mode, UTF-8, BOM kept (not ``utf-8-sig``). ``\\r\\n`` becomes ``\\n``.
Lookups accept the official spelling, URL-decoded names, NFC and NFD, and the
one Russian file whose ``%2F`` separators were stored as underscores.
"""

from __future__ import annotations

import hashlib
import re
import unicodedata
from pathlib import Path
from urllib.parse import unquote

_SHA = re.compile(r"^([0-9a-f]{64})\s+\*?(.*)$")


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def _keys(rel: str) -> list[str]:
    raws = [rel, unicodedata.normalize("NFC", rel), unicodedata.normalize("NFD", rel)]
    keys: list[str] = []
    for item in raws:
        decoded = unquote(item)
        forms = [
            item,
            decoded,
            unicodedata.normalize("NFC", decoded),
            unicodedata.normalize("NFD", decoded),
        ]
        parts = decoded.split("/")
        if len(parts) > 2:
            joined = parts[0] + "/" + "_".join(parts[1:])
            forms.append(joined)
            forms.append(unicodedata.normalize("NFC", joined))
            forms.append(unicodedata.normalize("NFD", joined))
        keys.extend(forms)
    return list(dict.fromkeys(keys))


class Corpus:
    def __init__(self, root: Path) -> None:
        self.root = root
        self._index: dict[str, Path] = {}
        for path in root.rglob("*.txt"):
            rel = path.relative_to(root).as_posix()
            for key in _keys(rel):
                self._index.setdefault(key, path)

    def resolve(self, rel: str) -> Path:
        for key in _keys(rel):
            found = self._index.get(key)
            if found is not None:
                return found
        raise FileNotFoundError(rel)

    def read(self, rel: str) -> str:
        return read_text(self.resolve(rel))


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def verify_sha256sums(root: Path) -> list[str]:
    """Return mismatch descriptions. Empty means every listed file matches."""
    listing = root / "SHA256SUMS"
    bad: list[str] = []
    for line in listing.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        match = _SHA.match(line.strip())
        if match is None:
            bad.append(f"unparsed: {line[:80]}")
            continue
        expect, rel = match.group(1), match.group(2)
        path = root / rel
        if not path.is_file():
            bad.append(f"missing: {rel}")
            continue
        got = sha256_file(path)
        if got != expect:
            bad.append(f"mismatch: {rel}")
    return bad
