"""Parse reader and judge text. The judge sees only the parsed answer."""

import re

from lme.prompts import ABSTAIN_TEXT

_ANSWER = re.compile(r"ANSWER:\s*(.*?)(?:\n\s*EVIDENCE:|$)", re.DOTALL)
_EVIDENCE = re.compile(r"EVIDENCE:\s*(.*)", re.DOTALL)
_THINK = re.compile(r"<think>.*?</think>", re.DOTALL | re.IGNORECASE)


def parse_reader(text: str) -> tuple[str, str, bool]:
    """Return answer, evidence citation, and whether the ANSWER label was missing.

    The answer may span lines until the EVIDENCE label. A single-line match would
    drop the rest of a multi-line answer before the judge sees it.
    """
    cleaned = _THINK.sub("", text or "").strip()
    match = _ANSWER.search(cleaned)
    evidence = _EVIDENCE.search(cleaned)
    cited = evidence.group(1).strip() if evidence else ""
    if match is None:
        lines = [line.strip() for line in cleaned.splitlines() if line.strip()]
        answer = lines[-1] if lines else ""
        # Canonical abstention sentence alone is a valid reply, not a parse miss.
        if ABSTAIN_TEXT.lower() in (cleaned or "").lower():
            return ABSTAIN_TEXT, cited, False
        return answer, cited, True
    answer = match.group(1).strip()
    return answer, cited, False


def judge_label(raw: str) -> bool:
    """Official rule: the label is true when the judge text contains 'yes'."""
    return "yes" in (raw or "").lower()


# Paraphrases that must still hit the `_abs`-only rule (s13 brief: normalise phrasings).
_ABSTAIN_PARAPHRASE = re.compile(
    r"(don'?t|do not)\s+have\s+enough\s+information"
    r"|not\s+enough\s+information\s+in\s+our\s+past"
    r"|insufficient\s+information\s+in\s+our\s+past"
    r"|i\s+cannot\s+answer\s+this\s+from\s+(the\s+)?(records|memory|conversations)",
    re.IGNORECASE,
)


def abstained(answer: str) -> bool:
    # Curly apostrophes (U+2019) from model output would dodge the "don't" patterns.
    text = (answer or "").replace("\u2019", "'")
    if ABSTAIN_TEXT.lower() in text.lower():
        return True
    return bool(_ABSTAIN_PARAPHRASE.search(text))


def abstention_rule_label(question_id: str, answer: str) -> bool | None:
    """Deterministic pre-LLM judge for abstention answers (s12/s13).

    An abstention is correct **only** on official ``*_abs`` question ids.
    On any other question, abstention is wrong. Returns ``None`` when the
    answer is not an abstention so the LLM judge (or other rules) applies.
    Recognises canonical ABSTAIN_TEXT and common paraphrases (s13).
    """
    if not abstained(answer):
        return None
    return str(question_id or "").endswith("_abs")
