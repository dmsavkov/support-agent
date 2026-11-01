"""Every scored arm changes one factor."""

from legal.arms import ARMS, validate_arms


def test_arms_are_one_factor():
    validate_arms()


def test_wave_2_is_ready_when_classes_remain():
    held = [name for name, arm in ARMS.items() if arm["status"] == "held"]
    assert "D6-doc1" in held
    for name in (
        "D5-minilm",
        "E2-template",
        "F1-xref",
        "G3-mmr",
        "B4-sent",
        "B5-parent",
        "B6-semantic",
        "G2-budget",
        "G4-trim",
    ):
        assert ARMS[name]["status"] == "ready", name
    assert ARMS["reference"]["status"] == "ready"
    assert ARMS["B3-2000"]["chunk"]["kind"] == "clause"
    assert ARMS["reference"]["chunk"] == {"kind": "fixed", "size": 500, "overlap": 0}
    assert ARMS["D6-route"]["route"] == "doc1"
    assert ARMS["D6-route"]["query"] == "raw"
    assert ARMS["D6-short"]["parent"] == "D6-route"
    assert ARMS["D6-short"]["query"] == "short"
    assert ARMS["D6-short"]["route"] == "doc1"
