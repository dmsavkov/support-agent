import json

from lme import s14_extract as x

TEXT = "user: I bought 40 dozen eggs for $60 on Monday.\nassistant: Nice."


def reply(facts, none=False):
    return json.dumps({"facts": facts, "no_quote_possible": none})


def fact(quote, sid="s1", item="eggs", value="40 dozen", date="2023-05-01"):
    return dict(item=item, value=value, date=date, session_id=sid, quote=quote)


def test_invented_quote_dropped_and_counted():
    out = x.process_session(qid="q", session_id="s1", session_text=TEXT, entity="eggs", reask=lambda p: "",
                            first_output=reply([fact("I bought 40 dozen eggs for $60"), fact("I bought 90 geese")]))
    assert len(out.facts) == 1 and out.dropped_quotes == 1
    assert out.log.quote_valid == [True, False]


def test_quote_from_other_session_dropped():
    out = x.process_session(qid="q", session_id="s1", session_text=TEXT, entity="eggs", reask=lambda p: "",
                            first_output=reply([fact("I bought 40 dozen eggs", sid="s2")]))
    assert out.facts == [] and out.dropped_quotes == 1


def test_none_without_flag_triggers_one_reask_counted():
    calls = []

    def reask(p):
        calls.append(p)
        return reply([fact("I bought 40 dozen eggs")])

    out = x.process_session(qid="q", session_id="s1", session_text=TEXT, entity="eggs", reask=reask, first_output=reply([]))
    assert len(calls) == 1 and out.reasks == 1 and out.extra_calls == 1 and len(out.facts) == 1


def test_none_with_flag_accepted_without_reask():
    out = x.process_session(qid="q", session_id="s1", session_text=TEXT, entity="eggs",
                            reask=lambda p: 1 / 0, first_output=reply([], none=True))
    assert out.accepted_none and out.reasks == 0 and out.log.n_none == 1


def test_unparseable_is_flagged_not_empty():
    out = x.process_session(qid="q", session_id="s1", session_text=TEXT, entity="e", reask=lambda p: "", first_output="no json")
    assert out.parse_failed


def test_latest_value_by_date_in_code():
    fs = [x.Fact(item="Shoes", value="closet", date="2023/01/05", session_id="a", quote="q"),
          x.Fact(item="shoes", value="garage", date="2023/04/01 (Sat)", session_id="b", quote="q"),
          x.Fact(item="shoes", value="undated", date="", session_id="c", quote="q")]
    assert x.latest_value(fs, "shoes") == "garage"
    rows = x.mark_latest(fs)
    assert sum(r["latest"] for r in rows) == 1 and sum(r["superseded"] for r in rows) == 2
