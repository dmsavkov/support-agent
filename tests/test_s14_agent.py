from datetime import date

from lme import s14_agent as a


def store():
    return a.Store([a.Session("s1", date(2023, 1, 1), "I live in Paris"), a.Session("s2", date(2023, 3, 1), "I moved to Berlin"),
                    a.Session("s3", date(2023, 5, 1), "I adopted a cat")])


def test_gated_answer_refused_until_later_mentions():
    c = a.Controller("q", "update", store())
    assert c.call("answer", text="Paris", evidence_session_ids=["s1"])["ok"] is False
    assert c.log[-1].refused
    assert c.call("later_mentions", entity="live Paris Berlin")["ok"]
    assert c.call("answer", text="Berlin", evidence_session_ids=["s2"])["ok"]
    assert c.answer_text == "Berlin" and not c.gate_waived


def test_ungated_type_answers_directly():
    c = a.Controller("q", "other", store())
    assert c.call("answer", text="cat", evidence_session_ids=[])["ok"]


def test_g0_update_answers_without_later_mentions():
    """G0 omits later_mentions; update/temporal rows answer without the G3 gate (methods.md)."""
    c = a.Controller("q", "update", store(), allowed_tools=frozenset({"open_session", "answer"}))
    assert c.call("search", keywords="x")["ok"] is False
    assert c.call("answer", text="Berlin", evidence_session_ids=["s2"])["ok"]
    assert not c.gate_waived


def test_step_cap_forces_answer():
    c = a.Controller("q", "other", store())
    for _ in range(a.STEP_CAP - 1):
        assert c.call("open_session", id="s1")["ok"]
    r = c.call("open_session", id="s2")
    assert not r["ok"] and "step cap" in r["refused"]
    assert c.call("answer", text="x", evidence_session_ids=["s1"])["ok"]


def test_gate_waived_at_cap_and_recorded():
    c = a.Controller("q", "temporal", store())
    for _ in range(a.STEP_CAP - 1):
        c.call("neighbors", id="s1")
    assert c.call("answer", text="x", evidence_session_ids=[])["ok"] and c.gate_waived


def test_tools_and_buckets():
    c = a.Controller("q", "other", store())
    assert c.store.later_mentions("Berlin") == ["s2"]
    assert c.store.neighbors("s2") == ["s1", "s3"]
    assert c.store.search("cat adopted") == ["s3"]
    c.call("open_session", id="s1"); c.call("open_session", id="s1")
    assert a.classify(c, {"s2"}, False) == "looped_same_sessions"
    c2 = a.Controller("q", "other", store())
    c2.call("open_session", id="s2")
    assert a.classify(c2, {"s2"}, False) == "found_but_wrong"
    assert a.classify(c2, {"s2"}, True) == "correct"
    c3 = a.Controller("q", "other", store())
    assert a.classify(c3, {"s2"}, False) == "stopped_too_early"


def test_g0_tool_json_allows_nested_args():
    from scripts.s14_agent_run import _parse_tool

    assert _parse_tool('{"tool":"open_session","args":{"id":"s121"}}') == ("open_session", {"id": "s121"})


def test_search_accepts_iso_date_strings():
    """G3 lim15 crashed when the model passed start/end as ISO strings (date vs str compare)."""
    c = a.Controller("q", "other", store())
    r = c.call("search", keywords="cat", start="2023-04-01", end="2023-12-31")
    assert r["ok"] and r["result"] == ["s3"]
    r2 = c.call("search", keywords=["moved", "Berlin"], start="2023-02-01")
    assert r2["ok"] and "s2" in r2["result"]
    assert a._as_date("not-a-date") is None
