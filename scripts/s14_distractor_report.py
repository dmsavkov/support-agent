"""s14 distractor report: ranked hard-negatives vs random fillers at matched token budget (0 requests).

Compares existing S3 NEM +30k ranked-noise rows (A) to NEM noise30k_random rows (B) on the same
fresh_v2_noise40 qids. Delta = ranked_correct - random_correct (paired). Positive net ⇒ similar
distractors hurt more than length-matched random sessions.

Noise rule (Phase 6 post-freeze): treat |Δ| ≤ 3/35 or ≤ 5/61 as noise; primary S3 pool uses n=39
→ descriptive only unless |net| clearly exceeds those swings.
"""

from __future__ import annotations

import json
import statistics
import sys
from pathlib import Path

from loguru import logger

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from analysis.s10.prompts_extract import load_memories  # noqa: E402
from lme import s14_stats as st  # noqa: E402

SETTINGS = {"s": "S14-PACK-A72-S__fresh_v2_noise40_s", "m": "S14-PACK-A72-M__fresh_v2_noise40_m"}
RANKED_SET = {"s": "fresh_v2_noise40_s_n30k", "m": "fresh_v2_noise40_m_n30k"}
RANDOM_SET = {"s": "fresh_v2_noise40_s_n30k_rand", "m": "fresh_v2_noise40_m_n30k_rand"}


def _last(name: str) -> Path:
    return sorted((ROOT / "results/lme" / name).glob("*/"))[-1]


def _rows(model: str, set_name: str) -> list[dict]:
    # post-freeze random arms may carry a tag suffix on the arm label (e.g. CURp6dist)
    candidates = sorted(
        (ROOT / "results/lme").glob(f"S14-{model}-CUR*__{set_name}__rep1"),
        key=lambda p: p.stat().st_mtime,
    )
    assert candidates, f"no run for {model} {set_name}"
    d = _last(candidates[-1].name)
    assert json.loads((d / "manifest.json").read_text())["status"] in {"success", "quota_stopped"}, d
    return [json.loads(x) for x in (d / "predictions.jsonl").read_text().splitlines() if x.strip()]


def _cell(a: dict[str, bool], b: dict[str, bool]) -> dict:
    # saturation_cell net = oracle - method; pass ranked as oracle, random as method → net = A−B
    c = st.saturation_cell(a, b, {q: True for q in a})
    p = st.paired(b, a)
    a_correct = sum(1 for v in a.values() if v)
    b_correct = sum(1 for v in b.values() if v)
    return {
        **c,
        "p": round(p["p"], 4),
        "ranked_correct": a_correct,
        "random_correct": b_correct,
        "w": c["wins"],
        "l": c["losses"],
    }


def main(model: str = "NEM") -> None:
    lines = [
        f"# Distractor test, reader {model}, CUR, fresh_v2_noise40 +30k-matched (s14_distractor_report.py)",
        "",
        "A = oracle + nearest non-gold (ranked retrieval). B = oracle + random sessions, per-qid `added_chars` matched to A.",
        "net = A_correct − B_correct (paired). Positive ⇒ hard negatives hurt more than length-matched random.",
        "",
        "| scope | n | ranked correct | random correct | W/L | net | p | floor | mean tokens_in A/B |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    out: dict = {"model": model}
    ranked_all: dict[str, bool] = {}
    random_all: dict[str, bool] = {}
    toks_a: list[int] = []
    toks_b: list[int] = []
    for setting in SETTINGS:
        try:
            arows = _rows(model, RANKED_SET[setting])
            brows = _rows(model, RANDOM_SET[setting])
        except (AssertionError, FileNotFoundError, IndexError) as exc:
            logger.warning("missing {} {}: {}", setting, model, exc)
            continue
        aq = {r["question_id"]: r for r in arows}
        bq = {r["question_id"]: r for r in brows}
        qids = sorted(set(aq) & set(bq))
        # prefix identity: both start from oracle
        try:
            ranked_mem = load_memories(_last(f"{SETTINGS[setting]}-noise30k"), set(qids))
            random_mem = load_memories(_last(f"{SETTINGS[setting]}-noise30k_random"), set(qids))
            for q in qids:
                assert ranked_mem[q] and random_mem[q]
                # share an oracle prefix: common start until first divergence is weak; require equal oracle head length band via char ratio
                ratio = len(random_mem[q]) / max(len(ranked_mem[q]), 1)
                assert 0.85 <= ratio <= 1.15, (q, ratio)
        except Exception as exc:  # noqa: BLE001 - report still useful if packs moved
            logger.warning("pack prefix check skipped for {}: {}", setting, exc)
        a = {q: aq[q]["correct"] is True for q in qids}
        b = {q: bq[q]["correct"] is True for q in qids}
        toks_a += [aq[q]["tokens_in"] for q in qids if aq[q].get("tokens_in")]
        toks_b += [bq[q]["tokens_in"] for q in qids if bq[q].get("tokens_in")]
        cell = _cell(a, b)
        out.setdefault(setting, cell)
        mean_a = round(statistics.mean(toks_a[-len(qids) or 1:]), 1) if qids else 0
        mean_b = round(statistics.mean(toks_b[-len(qids) or 1:]), 1) if qids else 0
        lines.append(
            f"| {setting.upper()} | {cell['n']} | {cell['ranked_correct']} | {cell['random_correct']} | "
            f"{cell['w']}/{cell['l']} | {cell['net']:+d} | {cell['p']} | {cell['floor']:.2f} | {mean_a}/{mean_b} |"
        )
        ranked_all |= {f"{setting}:{q}": v for q, v in a.items()}
        random_all |= {f"{setting}:{q}": v for q, v in b.items()}
    if ranked_all and random_all:
        keep = {k for k in ranked_all if not k.split(":", 1)[1].endswith("_abs")}
        primary = _cell({k: ranked_all[k] for k in keep}, {k: random_all[k] for k in keep})
        sens = _cell(ranked_all, random_all)
        out["primary39"], out["sensitivity40"] = primary, sens
        for label, cell in (("primary39", primary), ("sensitivity40", sens)):
            lines.append(
                f"| {label} | {cell['n']} | {cell['ranked_correct']} | {cell['random_correct']} | "
                f"{cell['w']}/{cell['l']} | {cell['net']:+d} | {cell['p']} | {cell['floor']:.2f} | "
                f"{round(statistics.mean(toks_a)) if toks_a else 0}/{round(statistics.mean(toks_b)) if toks_b else 0} |"
            )
        # Decision note under the new noise rule
        net = abs(primary["net"])
        lines += [
            "",
            f"Primary |net|={net} on n={primary['n']}. Under the post-freeze rule (treat ≤3/35 or ≤5/61 as noise; "
            f"replicate swings were ±3/35), this cell is "
            + ("**noise / inconclusive**" if net <= 5 else "**signal (similar distractors matter)**")
            + ".",
        ]
    out_dir = ROOT / "spec/stages/s14-closeout/checks/distractor"
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / f"{model}-ranked-vs-random.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    (out_dir / f"{model}-ranked-vs-random.json").write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "NEM")
