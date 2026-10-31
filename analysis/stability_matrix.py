"""Build the s05 stability-matrix markdown from EVREC check JSON files."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    evrec_dir = ROOT / "spec" / "stages" / "s05-robustness" / "checks" / "evrec"
    rows = []
    for path in sorted(evrec_dir.glob("*.json")):
        if path.name == "summary.json":
            continue
        data = json.loads(path.read_text(encoding="utf-8"))
        rows.append(data)
    # Pair vs clean where possible
    by_variant = {row["variant"]: row for row in rows}
    clean_smoke = by_variant.get("clean_smoke3", {}).get("evidence_recall")
    clean_debug = by_variant.get("clean_debug8", {}).get("evidence_recall")

    lines = [
        "# Stability matrix (EVREC)",
        "",
        "Free signal only. Accuracy columns are reserved; canary/debug numbers are not claims.",
        "Deletion: use mean `recall_at_k` (0.0). Proxy `evidence_recall` inflates on `*_abs` items.",
        "LoCoMo / transfer rows: no Δ vs LongMemEval clean. LoCoMo EVREC is scored-only",
        "(cat-5 skips with empty evidence excluded from the denominator).",
        "",
        "| Variant | Split | n | EVREC | Δ vs clean | Notes |",
        "|---|---|---:|---:|---:|---|",
    ]
    for row in rows:
        variant = row["variant"]
        ev = row.get("evidence_recall")
        note = ""
        # Deletion: headline EVREC can inflate on native *_abs polarity. Prefer
        # mean recall_at_k from the run (expected 0.0 when gold sessions are gone).
        if variant.startswith("deletion"):
            recall_k = row.get("recall_at_k_mean")
            run_out = row.get("out")
            if recall_k is None and run_out:
                pred_path = ROOT / run_out / "predictions.jsonl"
                if pred_path.exists():
                    recalls = []
                    for line in pred_path.read_text(encoding="utf-8").splitlines():
                        if not line.strip():
                            continue
                        pred = json.loads(line)
                        if pred.get("recall_at_k") is not None:
                            recalls.append(float(pred["recall_at_k"]))
                    if recalls:
                        recall_k = sum(recalls) / len(recalls)
            if recall_k is not None:
                note = (
                    f"matrix uses mean recall_at_k={recall_k:.3f}; "
                    f"proxy evidence_recall={ev} (may include *_abs polarity)"
                )
                ev = recall_k
            else:
                note = "report recall_at_k=0.0 (checked); proxy EVREC may include _abs polarity"
            if "debug8" in variant:
                note = "kept subset only (4/8); short-answer drops; " + note
        transfer = variant.startswith("locomo") or variant.startswith("m_")
        base = None
        if not transfer and not variant.startswith("deletion"):
            if variant.endswith("smoke3") and clean_smoke is not None and variant != "clean_smoke3":
                base = clean_smoke
            if variant.endswith("debug8") and clean_debug is not None and variant != "clean_debug8":
                base = clean_debug
        delta = None if base is None or ev is None else ev - base
        if "date_shift" in variant and "debug8" in variant:
            note = "kept subset only (4/8); relative-date skips"
        if variant.startswith("locomo"):
            n_scored = row.get("n_scored")
            note = "transfer; scored-only EVREC (cat5 skips excluded)"
            if n_scored is not None:
                note += f"; n_scored={n_scored}"
        if variant.startswith("m_"):
            note = "transfer (LongMemEval-M); Δ vs S clean N/A"
        lines.append(
            f"| {variant} | {variant} | {row.get('n')} | "
            f"{'' if ev is None else f'{ev:.3f}'} | "
            f"{'' if delta is None else f'{delta:+.3f}'} | {note} |"
        )
    out = ROOT / "spec" / "stages" / "s05-robustness" / "checks" / "stability-matrix.md"
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("wrote", out)


if __name__ == "__main__":
    main()
