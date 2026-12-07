import json
from argparse import Namespace
from pathlib import Path

import pytest

from analysis.s10.prompts_extract import load_memories
from lme.llm import LLMResult
from lme.s14_extract import Fact
from scripts import s14_extract_run as er

ROOT = Path(__file__).resolve().parents[1]
MEM = "[id=s1 | 2023-05-01 (Mon)]\nUser: I bought 40 dozen eggs for $60.\nAssistant: ok\n\n[id=s2 | 2023-05-02 (Tue)]\nUser: hello\n"


def test_split_sessions_in_pack_order():
    got = er.split_sessions(MEM)
    assert [g[0] for g in got] == ["s1", "s2"] and got[0][1] == "2023-05-01 (Mon)"
    assert "40 dozen eggs" in got[0][2] and "hello" not in got[0][2]


def test_turn_covered_needs_long_enough_quote():
    turn = "I bought 40 dozen eggs for $60."
    assert er.turn_covered(turn, ["I bought 40 dozen eggs"])
    assert not er.turn_covered(turn, ["eggs"])  # 4 chars: a fragment never counts
    assert not er.turn_covered(turn, ["something else entirely here"])


def test_gold_turns_split_packed_and_missing():
    row = {"haystack_session_ids": ["a", "b"], "haystack_sessions": [[{"content": "x", "has_answer": True}], [{"content": "y", "has_answer": True}]]}
    assert er.gold_turns(row, {"a"}) == (["x"], 1)


def test_render_notes_skips_empty_sessions_and_marks_empty_memory():
    f = Fact(item="eggs", value="40 dozen", date="2023-05-01", session_id="s1", quote="40 dozen eggs")
    text = er.render_notes([("s1", "d1", [f]), ("s2", "d2", [])])
    assert "[id=s1 | d1]" in text and "s2" not in text and '"40 dozen eggs"' in text
    assert er.render_notes([("s2", "d2", [])]) == "(no facts extracted)"


class StubLLM:
    """Replies with a verbatim quote from the session text, except for sessions whose id is in `invent`."""

    def __init__(self, invent=()):
        self.budget = type("B", (), {"real_calls": 0, "attempts": 0, "attempts_429": 0})()
        self.attempt_events, self.tag, self.invent = [], {}, set(invent)

    def chat(self, messages, **kw):
        user = messages[-1]["content"]
        head, text = user.split("):\n", 1) if "):\n" in user else (user, "")
        sid = head.rsplit("Session ", 1)[-1].split(" ")[0]
        quote = "an invented sentence that is not there" if sid in self.invent else text[:40]
        fact = {"item": "i", "value": "v", "date": "2023-01-01", "session_id": sid, "quote": quote}
        return LLMResult(text=json.dumps({"facts": [fact]}), model="baidu/ernie-5.5-flash-preview", real=False,
                         finish_reason="stop", cached=False, max_tokens=1, role="extract")


@pytest.mark.skipif(not list((ROOT / "results/lme").glob("S14-PACK-A75-M__union61/*/prompts.md")), reason="pack not built")
def test_end_to_end_with_stub_writes_loadable_notes_pack(tmp_path, monkeypatch):
    pack = sorted((ROOT / "results/lme").glob("S14-PACK-A75-M__union61/*/prompts.md"))[-1].parent
    monkeypatch.setattr(er.rp, "_make_llm", lambda *a, **k: StubLLM())
    monkeypatch.setattr(er, "ROOT", tmp_path)
    (tmp_path / "results/lme").mkdir(parents=True)
    args = Namespace(variant="X1", pack_run=str(pack), history=str(ROOT / "data/bench/m_union61.json"), set_name="t", set_status="diagnostic",
                     qids_file=None, limit=1, replicate=1, resume=None, fake=True)
    res = er.run(args)
    out = Path(res["out"])
    m = res["metrics"]
    assert m["status"] == "success" and m["n"] == 1 and m["n_facts"] == m["n_sessions"] and m["dropped_quotes"] == 0
    mems = load_memories(out)
    assert len(mems) == 1 and "quote:" in next(iter(mems.values()))
