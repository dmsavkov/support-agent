"""Field-guide tokenizer: lowercase ``\\w+``, optional Snowball or pymorphy3.

Latin tokens in Russian text are kept as-is. Stopwords are not removed.
"""

from __future__ import annotations

import re

_WORD = re.compile(r"\w+", re.UNICODE)


def raw_tokens(text: str) -> list[str]:
    return [tok.lower() for tok in _WORD.findall(text or "")]


class Stemmer:
    def __init__(self, kind: str, lang: str) -> None:
        if kind not in {"raw", "snowball", "lemma"}:
            raise ValueError(f"unknown stem kind {kind!r}")
        if lang not in {"en", "ru"}:
            raise ValueError(f"unknown lang {lang!r}")
        self.kind = kind
        self.lang = lang
        self._snow = None
        self._morph = None

    def tokens(self, text: str) -> list[str]:
        raw = raw_tokens(text)
        if self.kind == "raw" or not raw:
            return raw
        if self.kind == "snowball":
            return self._snowball(raw)
        return self._lemma(raw)

    def _engine(self):
        if self._snow is None:
            import snowballstemmer

            name = "russian" if self.lang == "ru" else "english"
            self._snow = snowballstemmer.stemmer(name)
        return self._snow

    def _snowball(self, raw: list[str]) -> list[str]:
        engine = self._engine()
        if self.lang != "ru":
            return list(engine.stemWords(raw))
        cyr = [tok for tok in raw if not tok.isascii()]
        stemmed = iter(engine.stemWords(cyr) if cyr else [])
        return [tok if tok.isascii() else next(stemmed) for tok in raw]

    def _lemma(self, raw: list[str]) -> list[str]:
        if self.lang != "ru":
            return list(raw)
        if self._morph is None:
            import pymorphy3

            self._morph = pymorphy3.MorphAnalyzer()
        out = []
        for tok in raw:
            if tok.isascii():
                out.append(tok)
            else:
                out.append(self._morph.parse(tok)[0].normal_form)
        return out
