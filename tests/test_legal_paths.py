"""Corpus path spelling: URL escapes, NFC/NFD, and the underscore rename."""

import unicodedata
from pathlib import Path

from legal.corpus import Corpus


def test_resolver_accepts_the_three_spellings(tmp_path: Path):
    root = tmp_path / "corpus"
    nfd = unicodedata.normalize("NFD", "cuad/LECLANCHÉ S.A..txt")
    (root / nfd).parent.mkdir(parents=True)
    (root / nfd).write_text("nfd", encoding="utf-8")
    spaced = root / "contractnli" / "Standard NDA.txt"
    spaced.parent.mkdir()
    spaced.write_text("space", encoding="utf-8")
    renamed = root / "contractnli" / "helpjuice_production_uploads_file.txt"
    renamed.write_text("renamed", encoding="utf-8")
    corpus = Corpus(root)
    nfc = unicodedata.normalize("NFC", "cuad/LECLANCHÉ S.A..txt")
    assert corpus.read(nfc) == "nfd"
    assert corpus.read("contractnli/Standard%20NDA.txt") == "space"
    encoded = "contractnli/helpjuice_production%2Fuploads%2Ffile.txt"
    assert corpus.read(encoded) == "renamed"
