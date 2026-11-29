"""s13 prep: SCRATCH-SOFT prompt + abstention paraphrase normalisation."""

from __future__ import annotations

from lme.parse import abstained, abstention_rule_label
from lme.prompts import ABSTAIN_TEXT, INSTR_SCRATCH_SOFT_V1, INSTR_TEMPORAL_NOABS_V1


def test_scratch_soft_has_generic_scratchpad_not_temporal_arithmetic():
    assert "keep scanning the whole context" in INSTR_SCRATCH_SOFT_V1
    assert "list the relevant records with their dates" in INSTR_SCRATCH_SOFT_V1
    # Must not copy TEMP's temporal/arithmetic framing
    assert "compute any time differences" not in INSTR_SCRATCH_SOFT_V1
    assert "ISO date headers" not in INSTR_SCRATCH_SOFT_V1
    assert INSTR_SCRATCH_SOFT_V1 != INSTR_TEMPORAL_NOABS_V1


def test_abstention_paraphrase_hits_rule():
    para = "I do not have enough information in our past conversations to answer this."
    assert abstained(para)
    assert abstention_rule_label("abc123", para) is False
    assert abstention_rule_label("abc123_abs", para) is True
    assert abstention_rule_label("x", ABSTAIN_TEXT) is False
    assert abstention_rule_label("x_abs", ABSTAIN_TEXT) is True
    assert abstention_rule_label("x", "42") is None
