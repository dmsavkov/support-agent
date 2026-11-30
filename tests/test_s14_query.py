import inspect
from pathlib import Path

from lme import s14_query as q


def test_predict_type_uses_question_text_only():
    assert "label" not in inspect.signature(q.predict_type).parameters
    assert q.predict_type("What is my current job title?") == "update"
    assert q.predict_type("How many days ago did I buy the laptop?") == "temporal"
    assert q.predict_type("How many books did I read in total?") == "multi_session"
    assert q.predict_type("Can you recommend a restaurant?") == "preference"
    assert q.predict_type("Hmm?") == q.UNKNOWN


def test_module_never_names_dataset_type_field():
    src = Path(q.__file__).read_text()
    assert "question_type" not in src


def test_q1_templates_by_predicted_type():
    out = q.q1_queries("How many plants did I buy?", "multi_session")
    assert out[0] == "How many plants did I buy?" and any(x.startswith("every time I") for x in out)
    assert q.q1_queries("hi", "unknown") == ["hi"]


def test_fallback_rows_are_not_the_method():
    log = q.plan_log("q1", "Q1", "unknown", ["x"], parse_ok=False, fallback_reason="no rule matched")
    assert log.fallback is True
    rows = [log.model_dump(), q.plan_log("q2", "Q1", "update", ["y"], parse_ok=True).model_dump()]
    assert [r["qid"] for r in q.method_rows(rows)] == ["q2"]
    assert q.fallback_rate(rows) == 0.5


def test_window_comes_from_question_not_fixed_28_days():
    w = q.parse_window("What did I do in March 2023?", "2023/06/10 (Sat) 10:00")
    assert (w.start.isoformat(), w.end.isoformat()) == ("2023-03-01", "2023-03-31")
    w2 = q.parse_window("What did I buy two weeks ago?", "2023/06/10 (Sat) 10:00")
    assert w2.days != 28 and w2.start.isoformat() < "2023-06-10" and w2.end.isoformat() <= "2023-06-10"
    assert q.parse_window("Tell me about my cat.", "2023/06/10 (Sat) 10:00") is None


def test_empty_window_falls_through():
    w = q.parse_window("What happened in March 2023?", "2023/06/10 (Sat) 10:00")
    dates = {"s1": q.parse_qdate("2023/05/01")}
    kept, empty = q.filter_by_window(dates, w)
    assert kept is None and empty is True
    kept, empty = q.filter_by_window({"s1": q.parse_qdate("2023/03/05")}, w)
    assert kept == ["s1"] and not empty
