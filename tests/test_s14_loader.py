"""Pack loader: a distractor session heading must not cut a question's <memory> (audit-base S3 #1)."""

from pathlib import Path

import pytest

from analysis.s10.prompts_extract import load_memories, split_prompt_sections

TEXT = "# run\n\n## q1\n\n<memory>\nline\n## Introduction\nmore\n</memory>\n\n## q2\n\n<memory>\nb\n</memory>\n"


def test_unknown_heading_drops_row_without_qids():
    assert set(load_memories_from_text(TEXT)) == {"q2"}


def test_known_qids_keep_inner_headings():
    mems = load_memories_from_text(TEXT, {"q1", "q2"})
    assert set(mems) == {"q1", "q2"}
    assert "## Introduction" in mems["q1"]


def load_memories_from_text(text, qids=None):
    from analysis.s10.prompts_extract import extract_memory

    out = {}
    for qid, sec in split_prompt_sections(text, qids).items():
        body = extract_memory(sec)
        if body is not None:
            out[qid] = body
    return out


@pytest.mark.parametrize("name", ["S14-PACK-A72-S__fresh_v2_noise40_s-noise100k", "S14-PACK-A75-M__union61"])
def test_real_packs_load_every_qid(name):
    import json

    root = Path(__file__).resolve().parents[1] / "results/lme" / name
    runs = sorted(root.glob("*/")) if root.exists() else []
    if not runs:
        pytest.skip("pack not built")
    run = runs[-1]
    qids = {json.loads(x)["question_id"] for x in (run / "predictions.jsonl").read_text().splitlines() if x.strip()}
    assert set(load_memories(run, qids)) == qids
