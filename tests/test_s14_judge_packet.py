"""s14 V11 judge packet: deterministic draw, blinding, stratification and scoring math on a synthetic results tree."""

from __future__ import annotations

import json
import re
from pathlib import Path

import pytest

from scripts import s14_judge_packet as jp

TYPES = jp.QUESTION_TYPES
ARCHS = [
    ("S13-CUR-RERUN", "val40"),
    ("S13-TEMP", "val40"),
    ("A72", "fresh_v1"),
    ("S13-E2", "m_union61_a75"),
    ("S13-CUR-RERUN", "m_union61_a82"),
    ("S12-COMB", "pool120"),
]
HELDOUT_QID = "heldout_q"


@pytest.fixture()
def tree(tmp_path: Path) -> tuple[Path, Path]:
    ledger_rows, n = [], 0
    for ai, (arch, set_name) in enumerate(ARCHS):
        run = f"{arch}/2026112{ai}_101010"
        rows = []
        for ti, qtype in enumerate(TYPES):
            for j in range(10):
                n += 1
                is_abs = j == 0
                qid = f"q{n:04d}" + ("_abs" if is_abs else "")
                rows.append(
                    {
                        "question_id": qid,
                        "question_type": qtype,
                        "question": f"question {qid}",
                        "gold": f"gold {qid}",
                        "answer": f"answer {qid}",
                        "judge_label": (ai + ti + j) % 2 == 0,
                        "judge_model": "ultra",
                    }
                )
        rows.append(
            {"question_id": HELDOUT_QID, "question_type": TYPES[0], "question": "h", "gold": "h", "answer": "h", "judge_label": True}
        )
        d = tmp_path / "results" / run
        d.mkdir(parents=True)
        (d / "predictions.jsonl").write_text("\n".join(json.dumps(r) for r in rows) + "\n", encoding="utf-8")
        ledger_rows.append(
            {"arch": arch, "run": run, "set": set_name, "validity": "VALID", "judge_rule": "abs_only", "mode": "real"}
        )
    for validity, rule in (("INVALID_ACCURACY", "abs_only"), ("VALID", "old")):
        run = f"BAD-{validity}/20261129_000000"
        d = tmp_path / "results" / run
        d.mkdir(parents=True)
        (d / "predictions.jsonl").write_text(
            json.dumps({"question_id": "bad1", "question_type": TYPES[0], "question": "b", "gold": "b", "answer": "b", "judge_label": True}) + "\n",
            encoding="utf-8",
        )
        ledger_rows.append({"arch": "BAD", "run": run, "set": "x", "validity": validity, "judge_rule": rule})
    ledger = tmp_path / "ledger.json"
    ledger.write_text(json.dumps({"rows": ledger_rows}), encoding="utf-8")
    return ledger, tmp_path / "results"


def _build(tree, out: Path, seed: int = jp.SEED):
    ledger, results = tree
    return jp.build(
        ledger_path=ledger,
        results_root=results,
        banned_bases={HELDOUT_QID},
        packet_path=out / "packet.json",
        key_path=out / "key.json",
        prompt_path=out / "prompt.md",
        bundle=out / "bundle",
        seed=seed,
    )


def test_draw_is_deterministic_and_seed_sensitive(tree, tmp_path):
    _build(tree, tmp_path / "a")
    _build(tree, tmp_path / "b")
    _build(tree, tmp_path / "c", seed=jp.SEED + 1)
    for name in ("packet.json", "key.json", "prompt.md"):
        assert (tmp_path / "a" / name).read_bytes() == (tmp_path / "b" / name).read_bytes()
    assert (tmp_path / "a" / "key.json").read_bytes() != (tmp_path / "c" / "key.json").read_bytes()


def test_excluded_rows_never_drawn(tree, tmp_path):
    _, key = _build(tree, tmp_path)
    qids = [k["qid"] for k in key.values()]
    assert len(qids) == len(set(qids)) == jp.N_ITEMS
    assert HELDOUT_QID not in qids and "bad1" not in qids
    assert all(k["judge_rule"] == "abs_only" for k in key.values())


def test_no_arm_judge_or_run_leakage_in_blinded_files(tree, tmp_path):
    packet, key = _build(tree, tmp_path)
    blind_text = (tmp_path / "packet.json").read_text(encoding="utf-8")
    blind_text += (tmp_path / "bundle" / "items.jsonl").read_text(encoding="utf-8")
    blind_text += (tmp_path / "prompt.md").read_text(encoding="utf-8")
    for item in packet["items"]:
        assert set(item) == {"id", "question_type", "abstention_question", "question", "gold", "answer"}
        assert re.fullmatch(r"V11-\d{3}", item["id"])
    for k in key.values():
        for secret in (k["arm"], k["run"], k["set"], k["judge_rule"]):
            assert secret not in blind_text
    assert not re.search(r"\d{8}_\d{6}", blind_text)
    for word in ("judge_verdict", "judge_label", '"reasoning"', "run_id", "arm_family"):
        assert word not in blind_text
    assert [i["id"] for i in packet["items"]] == sorted(i["id"] for i in packet["items"])
    assert [k["qid"] for k in key.values()] != sorted(k["qid"] for k in key.values())


def test_stratification_counts(tree, tmp_path):
    _, key = _build(tree, tmp_path)
    s = jp.strata_counts(key)
    assert s["judge_verdict"] == {"correct": 25, "incorrect": 25}
    assert s["abstention_question"]["abs"] >= jp.MIN_ABS
    assert set(s["question_type"]) == set(TYPES)
    assert all(8 <= v <= 9 for v in s["question_type"].values())
    assert set(s["arm_family"]) == set(jp.ARM_FAMILIES)
    assert all(7 <= v <= 10 for v in s["arm_family"].values())


@pytest.mark.parametrize(
    "arch,set_name,family",
    [
        ("S13-CUR-RERUN", "val40", "CUR"),
        ("S12-REASON-CUR", "mini", "CUR"),
        ("S13-TEMP-2", "fresh_v1", "TEMP"),
        ("A72", "fresh_v1", "A5x-A7x"),
        ("S13-CUR-RERUN", "m_union61_a82", "A82"),
        ("S13-E2", "deep_gold_a75", "A75"),
        ("S12-CUE", "mini", "OTHER"),
    ],
)
def test_arm_family(arch, set_name, family):
    assert jp.arm_family(arch, set_name) == family


def _toy_key() -> dict[str, dict]:
    spec = [
        ("a", "temporal-reasoning", "CUR", True, False),
        ("b", "temporal-reasoning", "CUR", True, False),
        ("c", "multi-session", "TEMP", False, False),
        ("d", "multi-session", "TEMP", False, True),
        ("e", "knowledge-update", "CUR", True, False),
        ("f", "knowledge-update", "TEMP", False, False),
        ("g", "knowledge-update", "TEMP", True, False),
        ("h", "knowledge-update", "CUR", False, True),
    ]
    return {
        i: {"qid": i, "arm": "x", "question_type": t, "arm_family": f, "judge_verdict": v, "abstention_question": a}
        for i, t, f, v, a in spec
    }


def _lines(verdicts: dict[str, str]) -> str:
    return "\n".join(json.dumps({"id": i, "verdict": v, "note": "n"}) for i, v in verdicts.items())


def test_score_math_on_toy_rater_file():
    key = _toy_key()
    rater = {"a": "correct", "b": "incorrect", "c": "incorrect", "d": "incorrect", "e": "correct", "f": "correct", "g": "correct", "h": "incorrect"}
    r = jp.score(_lines(rater), key)
    assert (r["n"], r["agree"], r["disagree"]) == (8, 6, 2)
    assert r["disagreement_rate"] == pytest.approx(0.25)
    assert r["verdict"] == "JUDGE_PRIMARY_THREAT"
    # judge and rater each call 4 of 8 correct: po=.75, pe=.5 -> kappa .5
    assert r["cohen_kappa"] == pytest.approx(0.5)
    assert r["disagreement_ids"] == ["b", "f"]
    ps = r["per_stratum"]
    assert ps["question_type"]["temporal-reasoning"] == {"n": 2, "disagree": 1, "disagreement_rate": 0.5}
    assert ps["arm_family"]["TEMP"]["disagree"] == 1
    assert ps["judge_verdict"]["judge_correct"]["n"] == 4
    assert ps["abstention_question"]["abs"] == {"n": 2, "disagree": 0, "disagreement_rate": 0.0}


def test_score_threshold_is_strictly_greater_than_20_percent():
    key = {f"i{n}": {"qid": f"i{n}", "arm": "x", "question_type": "t", "arm_family": "CUR", "judge_verdict": True, "abstention_question": False} for n in range(10)}
    two_off = {f"i{n}": ("incorrect" if n < 2 else "correct") for n in range(10)}
    three_off = {f"i{n}": ("incorrect" if n < 3 else "correct") for n in range(10)}
    assert jp.score(_lines(two_off), key)["verdict"] == "JUDGE_NOT_PRIMARY_THREAT"
    assert jp.score(_lines(three_off), key)["verdict"] == "JUDGE_PRIMARY_THREAT"


def test_kappa_perfect_and_chance():
    assert jp.cohen_kappa([True, False, True, False], [True, False, True, False]) == 1.0
    assert jp.cohen_kappa([True, True, False, False], [True, False, True, False]) == pytest.approx(0.0)


def test_rater_file_must_cover_each_id_once():
    key = _toy_key()
    full = {i: "correct" for i in key}
    with pytest.raises(ValueError, match="misses"):
        jp.score(_lines({i: "correct" for i in list(key)[:-1]}), key)
    with pytest.raises(ValueError, match="unknown id"):
        jp.score(_lines({**full, "zzz": "correct"}), key)
    with pytest.raises(ValueError, match="duplicate"):
        jp.score(_lines(full) + "\n" + _lines({"a": "correct"}), key)
    with pytest.raises(Exception):
        jp.score(_lines(full).replace('"correct"', '"maybe"', 1), key)


def test_write_score_fills_bundle(tree, tmp_path):
    packet, key = _build(tree, tmp_path)
    lines = _lines({i: ("correct" if key[i]["judge_verdict"] else "incorrect") for i in key})
    res = jp.write_score(lines, key, bundle=tmp_path / "bundle")
    assert res["disagreement_rate"] == 0.0 and res["verdict"] == "JUDGE_NOT_PRIMARY_THREAT"
    agreement = json.loads((tmp_path / "bundle" / "agreement.json").read_text(encoding="utf-8"))
    assert agreement["n_scored"] == jp.N_ITEMS and agreement["cohen_kappa"] == 1.0
    assert agreement["verdict"] == "JUDGE_NOT_PRIMARY_THREAT"
    assert (tmp_path / "bundle" / "verdicts.jsonl").exists()
    assert "V11 decision" in (tmp_path / "bundle" / "report.md").read_text(encoding="utf-8")


@pytest.mark.skipif(not jp.PACKET_PATH.exists(), reason="V11 packet not built")
def test_committed_artifacts_are_consistent_and_clean():
    packet = json.loads(jp.PACKET_PATH.read_text(encoding="utf-8"))
    key = json.loads(jp.KEY_PATH.read_text(encoding="utf-8"))
    assert packet["n_items"] == jp.N_ITEMS == len(key) and set(i["id"] for i in packet["items"]) == set(key)
    s = jp.strata_counts(key)
    assert s["judge_verdict"] == {"correct": 25, "incorrect": 25} and s["abstention_question"]["abs"] >= jp.MIN_ABS
    hits = jp.lg.overlaps([k["qid"] for k in key.values()], {"heldout110": jp.lg.ban_sets()["heldout110"]})
    assert len(hits["exact"]) == 0 and len(hits["twin"]) == 0
    text = jp.PACKET_PATH.read_text(encoding="utf-8")
    assert not re.search(r"\d{8}_\d{6}|S1[23]-|results/lme", text)
