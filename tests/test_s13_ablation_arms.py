"""fresh-v1 ablation prompts (SC8): each differs from TEMP only in the component it removes."""

import importlib.util
import json
import sys
from pathlib import Path

from lme.prompts import (
    ABSTAIN_TEXT,
    INSTR_DIRECT_V1,
    INSTR_SCRATCH_ONLY_V1,
    INSTR_TEMP_WORDS_ONLY_V1,
    INSTR_TEMPORAL_NOABS_V1,
)

ROOT = Path(__file__).resolve().parents[1]
TEMPORAL_PHRASES = ("date", "time", "dated", "ISO", "relative", "restated")
ABSTAIN_CLAUSE = "Abstain only if the memory contains nothing relevant; never abstain on preference. "
EVIDENCE = "EVIDENCE: <comma-separated record ids or none>"


def _replay():
    spec = importlib.util.spec_from_file_location("s13_replay_t", ROOT / "scripts/s13_replay.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules["s13_replay_t"] = mod
    spec.loader.exec_module(mod)
    return mod


def test_scratch_only_has_scratchpad_and_no_temporal_wording():
    assert "REASONING: <relevant facts>" in INSTR_SCRATCH_ONLY_V1
    assert "REASONING, then write ANSWER" in INSTR_SCRATCH_ONLY_V1
    lowered = INSTR_SCRATCH_ONLY_V1.lower()
    for word in ("date", "time", "iso", "relative", "restated"):
        assert word not in lowered, word


def test_words_only_has_temporal_wording_and_no_scratchpad():
    assert "REASONING" not in INSTR_TEMP_WORDS_ONLY_V1
    assert "ISO date headers and in-text relative phrases. The current question date is restated at the end." in INSTR_TEMP_WORDS_ONLY_V1
    assert "compute any time differences" in INSTR_TEMP_WORDS_ONLY_V1


def test_shared_clauses_identical_across_temp_family():
    for text in (INSTR_TEMPORAL_NOABS_V1, INSTR_SCRATCH_ONLY_V1, INSTR_TEMP_WORDS_ONLY_V1):
        assert ABSTAIN_CLAUSE in text and ABSTAIN_TEXT in text and EVIDENCE in text
        assert "ANSWER: <short answer>" in text
        assert "most recent" not in text
    assert "most recent" in INSTR_DIRECT_V1  # the recency line only CUR keeps (documented bundle component)


def test_arms_registered_and_replicates_share_spec():
    arms = _replay().ARMS
    for name in ("CUR-RERUN-2", "TEMP-2", "SCRATCH-ONLY", "TEMP-WORDS-ONLY"):
        assert arms[name]["mode"] == "instr" and arms[name]["reasoning"] is False
    assert arms["CUR-RERUN-2"]["instr"] == arms["CUR-RERUN"]["instr"]
    assert arms["TEMP-2"]["instr"] == arms["TEMP"]["instr"]
    assert arms["SCRATCH-ONLY"]["instr"] != arms["TEMP"]["instr"] != arms["TEMP-WORDS-ONLY"]["instr"]


def test_fresh_v1_qids_are_frozen_clean_and_retired():
    import hashlib

    from lme.leak_guard import assert_disjoint, ban_sets, overlaps

    path = ROOT / "spec/stages/s13-reader-robustness/artifacts/fresh_v1_qids.json"
    assert hashlib.sha256(path.read_bytes()).hexdigest() == "5000a5ee1c107f799fb8408c634b103bada74425c495cb42e4472a314a446cd3"
    qids = json.loads(path.read_text())
    assert len(qids) == 40
    dev = {k: v for k, v in ban_sets().items() if k != "fresh_v1"}
    assert_disjoint(qids, "fresh_v1", dev)
    # Retired: any later set that reuses a fresh_v1 qid must be refused.
    assert overlaps(qids[:3], ban_sets())["exact"]["fresh_v1"] == qids[:3]
