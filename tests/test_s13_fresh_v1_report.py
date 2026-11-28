import importlib.util
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _mod():
    sys.path.insert(0, str(ROOT / "scripts"))
    spec = importlib.util.spec_from_file_location("s13_fresh_v1_report_t", ROOT / "scripts/s13_fresh_v1_report.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def test_flips_counts_label_changes_only():
    m = _mod()
    a = {"q1": {"correct": True}, "q2": {"correct": False}, "q3": {"correct": True}}
    b = {"q1": {"correct": True}, "q2": {"correct": True}, "q3": {"correct": False}}
    assert m.flips(a, b, ["q1", "q2", "q3"]) == 2


def test_agreement_disagrees_when_same_text_has_split_judge_labels(tmp_path, monkeypatch):
    m = _mod()
    monkeypatch.setattr(m, "CHECKS", tmp_path)
    key = [{"id": "F001", "qid": "q1", "arms": ["A", "B"], "judge": {"A": True, "B": False}},
           {"id": "F002", "qid": "q2", "arms": ["A"], "judge": {"A": True}}]
    (tmp_path / "fresh-v1-blind-key.json").write_text(json.dumps(key))
    (tmp_path / "fresh-v1-blind-verdicts.json").write_text(json.dumps([{"id": "F001", "correct": True}, {"id": "F002", "correct": True}]))
    m.agreement()
    out = json.loads((tmp_path / "fresh-v1-blind-agreement.json").read_text())
    assert out["n_answers"] == 2 and out["agree"] == 1
    assert out["disagreements"][0]["id"] == "F001"
    assert out["per_arm_on_discordant_qids"]["B"] == {"blind_correct": 1, "judge_correct": 0, "n": 1}
