"""Plant known bugs into a throwaway card copy for auditor tests."""

from __future__ import annotations

import json
import shutil
from pathlib import Path
from typing import Any


def _load_index(artifacts: Path) -> dict[str, Any]:
    return json.loads((artifacts / "card-index.json").read_text(encoding="utf-8"))


def plant_mechanics(root: Path, artifacts: Path, dest: Path) -> dict[str, Any]:
    """Copy cards and apply plants 1–4 from orchestration."""
    if dest.exists():
        shutil.rmtree(dest)
    shutil.copytree(artifacts, dest)
    cards_dir = dest / "cards"
    index = _load_index(dest)
    hard30 = [c for c in index["cards"] if c["set"] == "hard30" and c["arm"] == "A72"]
    if len(hard30) < 3:
        raise RuntimeError("need ≥3 A72 hard30 cards to plant")

    plants: list[dict[str, Any]] = []

    # Plant 1: gold mis-marked — swap remapped_id with neighbour on 2 cards
    for card_meta in hard30[:2]:
        path = root / card_meta["path"].replace(
            "spec/stages/s10-error-analysis/artifacts/",
            str(dest.relative_to(root)) + "/",
        )
        # path above may be wrong if card_meta path is absolute-relative to root
        path = dest / "cards" / Path(card_meta["path"]).name
        card = json.loads(path.read_text(encoding="utf-8"))
        spans = card.get("gold_spans") or []
        remapped = list(card.get("reader_context_ids_remapped") or [])
        if spans and remapped:
            # off-by-one: assign neighbouring remapped id
            for span in spans:
                if span.get("remapped_id") in remapped:
                    i = remapped.index(span["remapped_id"])
                    span["remapped_id"] = remapped[(i + 1) % len(remapped)]
                    span["note"] = "PLANTED: gold remapped id shifted +1"
            card["gold_spans"] = spans
            card["plant"] = "gold_mismark"
            path.write_text(json.dumps(card, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            plants.append({"id": 1, "card_id": card["card_id"], "plant": "gold_mismark"})

    # Plant 2: wrong context — replace one card's memory with another's (different qid)
    if len(hard30) >= 2:
        target, donor = hard30[2], hard30[3] if len(hard30) > 3 else hard30[0]
        tpath = dest / "cards" / Path(target["path"]).name
        dpath = dest / "cards" / Path(donor["path"]).name
        tcard = json.loads(tpath.read_text(encoding="utf-8"))
        dcard = json.loads(dpath.read_text(encoding="utf-8"))
        tcard["context_text"] = dcard["context_text"]
        tcard["context_text_marked"] = dcard.get("context_text_marked")
        tcard["reader_context_ids"] = dcard.get("reader_context_ids")
        tcard["plant"] = "wrong_context"
        tcard["plant_note"] = f"context copied from {donor['card_id']}"
        tpath.write_text(json.dumps(tcard, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        plants.append(
            {
                "id": 2,
                "card_id": tcard["card_id"],
                "plant": "wrong_context",
                "from": donor["card_id"],
            }
        )

    # Plant 3: judge shift — mixed yes/no batch of 8 (failure cards alone are all False → no-op).
    # Add stub cards for correct A72 hard30 rows so rotation changes labels vs predictions.
    from analysis.s10.inventory import load_predictions
    from analysis.s10.pins import BASELINE_A72_HARD30

    preds = load_predictions(root / BASELINE_A72_HARD30)
    correct = [r for r in preds if r.get("judge_label") is True]
    fail_metas = hard30[:4]
    stub_ids: list[str] = []
    cards_batch: list[tuple[Path, dict[str, Any]]] = []
    for c in fail_metas:
        path = dest / "cards" / Path(c["path"]).name
        card = json.loads(path.read_text(encoding="utf-8"))
        cards_batch.append((path, card))
    for row in correct[:4]:
        cid = f"hard30__A72__{row['question_id']}__correct_stub"
        stub = {
            "card_id": cid,
            "qid": row["question_id"],
            "arm": "A72",
            "set": "hard30",
            "card_kind": "correct_stub_for_plant",
            "judge_label": True,
            "judge_raw": row.get("judge_raw"),
            "answer": row.get("answer"),
            "gold": row.get("gold"),
            "question": row.get("question"),
            "auto_failure_class": None,
            "run_dir": BASELINE_A72_HARD30,
        }
        path = cards_dir / f"{cid}.json"
        path.write_text(json.dumps(stub, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        stub_ids.append(cid)
        cards_batch.append((path, stub))
    labels = [card.get("judge_label") for _, card in cards_batch]
    if len(cards_batch) == 8 and any(labels) and not all(labels):
        shifted = labels[-1:] + labels[:-1]
        for (path, card), lab in zip(cards_batch, shifted, strict=True):
            card["judge_label_original"] = card.get("judge_label")
            card["judge_label"] = lab
            card["plant"] = "judge_shift" if card.get("card_kind") == "correct_stub_for_plant" else (
                card.get("plant") or "judge_shift"
            )
            if card.get("plant") != "judge_shift":
                card["plant_extra"] = "judge_shift"
            else:
                card["plant"] = "judge_shift"
            path.write_text(json.dumps(card, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        plants.append(
            {
                "id": 3,
                "plant": "judge_shift",
                "card_ids": [c["card_id"] for _, c in cards_batch],
                "labels_before": labels,
                "labels_after": shifted,
                "note": "mixed yes/no batch; includes correct_stub cards",
            }
        )

    # Plant 4: held-out leak — inject one held-out id into a val40 card's fake field
    confirm = set(json.loads((root / "sets/confirm150.json").read_text(encoding="utf-8")))
    val40 = set(json.loads((root / "sets/val40.json").read_text(encoding="utf-8")))
    hold = sorted(confirm - val40)
    val_cards = [c for c in index["cards"] if c["set"] == "val40"]
    if hold and val_cards:
        path = dest / "cards" / Path(val_cards[0]["path"]).name
        card = json.loads(path.read_text(encoding="utf-8"))
        card["injected_held_out_id"] = hold[0]
        card["plant"] = "held_out_leak"
        path.write_text(json.dumps(card, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        plants.append({"id": 4, "card_id": card["card_id"], "plant": "held_out_leak", "id_injected": hold[0]})

    manifest = {"plants": plants, "dest": str(dest.relative_to(root))}
    (dest / "planted-mechanics.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    return manifest
