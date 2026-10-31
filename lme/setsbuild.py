"""Build the nested question-id sets once.

The shuffle order matches METHODS.md §5.5. confirm150 extends val40 with the
next items in those shuffled lists, in proportion to ability size, ABS capped
so the 150-set holds 9 abstention ids (8 already sit in val40).
"""

from __future__ import annotations

import json
import random
from pathlib import Path

TYPE_TO_ABILITY = {
    "single-session-user": "IE",
    "single-session-assistant": "IE",
    "single-session-preference": "IE",
    "multi-session": "MS",
    "knowledge-update": "KU",
    "temporal-reasoning": "TR",
    # LoCoMo adapter (official eval-code names).
    "single-hop": "IE",
    "multi-hop": "MS",
    "temporal": "TR",
    "open-domain": "MS",
    "adversarial": "ABS",
}

IE_TYPES = (
    "single-session-user",
    "single-session-assistant",
    "single-session-preference",
)


def ability_of(question_id: str, question_type: str) -> str:
    if question_id.endswith("_abs"):
        return "ABS"
    return TYPE_TO_ABILITY[question_type]


def build_sets(insts: list[dict], seed: int = 42) -> dict[str, list[str]]:
    by: dict[str, list[str]] = {}
    for row in insts:
        by.setdefault(ability_of(row["question_id"], row["question_type"]), []).append(row["question_id"])
    rng = random.Random(seed)
    for name in by:
        by[name].sort()
        rng.shuffle(by[name])

    ie = {
        task: [
            row["question_id"]
            for row in insts
            if row["question_type"] == task and not row["question_id"].endswith("_abs")
        ]
        for task in IE_TYPES
    }
    for task in ie:
        ie[task].sort()
        rng.shuffle(ie[task])

    val40 = (
        ie["single-session-user"][:3]
        + ie["single-session-assistant"][:3]
        + ie["single-session-preference"][:2]
    )
    for name in ("MS", "KU", "TR", "ABS"):
        val40 += by[name][:8]

    debug8 = [val40[0], val40[3], val40[6]] + [by[name][0] for name in ("MS", "KU", "TR", "ABS")] + [by["MS"][1]]

    # Totals inside 150: IE 45 (19/17/9), MS 36, KU 22, TR 38, ABS 9.
    extra = (
        ie["single-session-user"][3:19]
        + ie["single-session-assistant"][3:17]
        + ie["single-session-preference"][2:9]
        + by["MS"][8:36]
        + by["KU"][8:22]
        + by["TR"][8:38]
        + by["ABS"][8:9]
    )
    confirm150 = val40 + extra
    full500 = [row["question_id"] for row in insts]
    sets = {
        "debug8": debug8,
        "val40": val40,
        "confirm150": confirm150,
        "full500": full500,
    }
    _assert_shape(sets)
    return sets


def _assert_shape(sets: dict[str, list[str]]) -> None:
    debug8, val40, confirm150, full500 = (
        sets["debug8"],
        sets["val40"],
        sets["confirm150"],
        sets["full500"],
    )
    if not (set(debug8) <= set(val40) <= set(confirm150) <= set(full500)):
        raise RuntimeError("question sets are not nested")
    if len(debug8) != 8 or len(set(debug8)) != 8:
        raise RuntimeError("debug8 must contain 8 unique ids")
    if len(val40) != 40 or len(set(val40)) != 40:
        raise RuntimeError("val40 must contain 40 unique ids")
    if len(confirm150) != 150 or len(set(confirm150)) != 150:
        raise RuntimeError("confirm150 must contain 150 unique ids")
    if len(full500) != len(set(full500)):
        raise RuntimeError("full500 has duplicate ids")


def write_sets(sets: dict[str, list[str]], directory: Path, *, overwrite: bool = False) -> None:
    directory.mkdir(parents=True, exist_ok=True)
    for name, ids in sets.items():
        path = directory / f"{name}.json"
        if path.exists() and not overwrite:
            raise FileExistsError(f"refusing to overwrite {path}")
        path.write_text(json.dumps(ids, indent=2) + "\n", encoding="utf-8")


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    oracle = json.loads((root / "data" / "longmemeval_oracle.json").read_text(encoding="utf-8"))
    written = build_sets(oracle)
    write_sets(written, root / "sets", overwrite=False)
    print({name: len(ids) for name, ids in written.items()})


if __name__ == "__main__":
    main()
