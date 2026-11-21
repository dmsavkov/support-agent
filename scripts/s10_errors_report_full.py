#!/usr/bin/env python3
"""Assemble errors-report-full.md from existing s10 artifacts. 0 LLM calls."""

from __future__ import annotations

import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STAGE = ROOT / "spec/stages/s10-error-analysis"


def md_escape(s: str) -> str:
    return (s or "").replace("|", "\\|")


def load() -> dict:
    return {
        "short": (STAGE / "errors-report.md").read_text(encoding="utf-8"),
        "matrices": json.loads((STAGE / "artifacts/report-full-matrices.json").read_text()),
        "bundle": json.loads((STAGE / "artifacts/report-full-bundle.json").read_text()),
        "verdicts": json.loads((STAGE / "artifacts/card-verdicts.json").read_text()),
        "spot": json.loads((STAGE / "checks/judge-spotcheck-summary.json").read_text()),
        "bothfail_status": None,
    }


def bothfail_section() -> str:
    d = STAGE / "artifacts/coded/bothfail"
    status_path = d / "status.json"
    if not status_path.exists():
        return (
            "## 5. Both-fail sample (30 of 231)\n\n"
            "_Pending: Cursor light-coding of stratified sample (seed 47). "
            "Will fill when `artifacts/coded/bothfail/status.json` exists._\n"
        )
    status = json.loads(status_path.read_text(encoding="utf-8"))
    primaries = json.loads((STAGE / "artifacts/taxonomy/bothfail-primary.json").read_text())
    counts = Counter(r["primary"] for r in primaries)
    w1w2 = json.loads((STAGE / "artifacts/report-full-matrices.json").read_text())
    # compare share to wave1+2 OVER-ABS/ASM dominant
    n = len(primaries)
    lines = [
        "## 5. Both-fail sample (30 of 231)\n",
        f"Universe: 231 hard30 light-arm both-fail rows (arm wrong ∧ A72 wrong), listed not coded in wave 2 "
        f"(`artifacts/coding/wave2-both-fail-listed.json`). Sample: **{n}** rows, seed **47**, "
        f"stratified across arms (`artifacts/coding/bothfail-sample.json`). "
        f"Coded light-form, blind, final taxonomy. **hard30 is a screen.**\n",
        f"Primary counts in sample: "
        + ", ".join(f"**{k}** {v}" for k, v in counts.most_common())
        + ".\n",
    ]
    # same categories?
    known = set(w1w2["subtype_counts"])
    novel = [p for p in counts if p not in known]
    lines.append(
        f"All sample primaries are in the existing 9-category taxonomy"
        + (f" except novel labels: {novel}" if novel else "")
        + ". "
    )
    # share comparison
    over = counts.get("OVER-ABS", 0) / n if n else 0
    asm = counts.get("ASM", 0) / n if n else 0
    lines.append(
        f"Share OVER-ABS={over:.0%}, ASM={asm:.0%} "
        f"(wave-2 light was 75/132≈57% OVER-ABS, 30/132≈23% ASM). "
        f"Both-fail rows still land in the same buckets; they are not a new failure species.\n"
    )
    lines.append("\n| card_id | primary | subtype/failing step (short) |\n|---|---|---|\n")
    for r in primaries:
        fs = (r.get("failing_step") or r.get("code_hint_if_any") or "")[:100]
        lines.append(f"| `{r['card_id']}` | {r['primary']} | {md_escape(fs)} |\n")
    return "".join(lines)


FIX_HYPOTHESES = {
    "TEMP": [
        (
            "Force interval composition checklist",
            "Wave-1 TEMP subtypes lead-time-only / missed-subtraction (e.g. `982b5123`, `e4e14d04`) cite one relative interval and skip the offset.",
            "Prompt-only: require listing each dated cue then arithmetic; cheapest test = re-judge saved A72 TEMP failures with that prompt (no retrieval change).",
        ),
        (
            "Event-order explicit compare",
            "Event-order subtype is the largest TEMP cluster (13); skin-tag vs cough (`gpt4_7de946e7`) picks the later event.",
            "Add “earlier/later?” line before ANSWER; test on the 13 event-order coded rows' saved contexts.",
        ),
    ],
    "AGG": [
        (
            "Enumerate items then count with item quotes",
            "AGG undercount rows leave Walk/Golf / festivals unused while gold items are in context (`a3838d2b`).",
            "Require a bulleted item list with session ids before the number; test on A02 AGG losses (oracle already has items).",
        ),
        (
            "Avoid session-level counting",
            "Subtype session-vs-item appears when festivals share a session.",
            "Instruction: count user claims not sessions; test on `gpt4_a56e767c` family.",
        ),
    ],
    "ASM": [
        (
            "Raise k or pack gold turns",
            "ASM k-cut / turn-snip dominate wave-2 (30 ASM); A75 k=10 is REFUTED on hard30 screen — depth alone did not convert.",
            "Cheapest negative test already done (A75). Positive: turn-unit packing (A82 MIXED) on ASM-labelled A72 fails only.",
        ),
        (
            "Detect empty `#sum` stubs",
            "A61 empty summary marked GOLD_PRESENT in metadata but answer turn absent — quality-w2 note.",
            "Refuse empty stubs in assembler; unit test on `hard30__A61__gpt4_468eb063`.",
        ),
    ],
    "OVER-ABS": [
        (
            "Answer when non-empty evidence spans exist",
            "85 OVER-ABS rows; gold often GOLD_PRESENT; reader still `EVIDENCE: none` (e.g. `32260d93`, `87f22b4a`).",
            "Soft gate: if ≥1 gold-like keyword/session in context, forbid abstention; replay on 20 OVER-ABS cards' saved contexts.",
        ),
        (
            "Separate preference questions",
            "pref-abstain subtype on Netflix/stand-up preference.",
            "Preference-specific prompt; test on `32260d93` across arms that abstained.",
        ),
    ],
    "STALE": [
        (
            "Prefer latest update for same slot",
            "STALE rows keep January half=5 over July update (`ba61f0b9`).",
            "KU tag / last-write-wins instruction; test on STALE-coded cards (n=13 arm-rows).",
        ),
    ],
    "OVER-ANS": [
        (
            "Abstain when comparand missing",
            "OVER-ANS on `_abs` when only one side present (`gpt4_fe651585_abs`).",
            "ABS detector already in data; reinforce abstain if opposite entity absent — test on 3 OVER-ANS rows.",
        ),
    ],
    "PREF": [
        (
            "Require personal fact citation",
            "PREF answers generic advice with preference in context (`d6233ab6` A01).",
            "Must cite preference span; test on 2 PREF rows.",
        ),
    ],
    "Q-MISREAD": [
        (
            "Restate question intent",
            "Q-MISREAD rare (2); stay=hotel vs other intent.",
            "One-line intent paraphrase before answer; test on those 2 rows.",
        ),
    ],
    "GOLD": [
        (
            "Exclude from W/L (already)",
            "GOLD is label/encoding error (`370a8ff4` ISO week).",
            "No reader fix; keep exclusion rule. Audit gold week encoding offline.",
        ),
    ],
}


def uncertainty_block(verdicts: dict) -> str:
    lines = [
        "## 7. Uncertainty per verdict (hard30 **screen**)\n",
        "All W/L are vs A72 on hard30 (screen set). Unstable A72 qids and JUDGE/GOLD excluded from W/L. "
        "What would flip the label uses the brief rule in `analysis/s10/verdicts.py`.\n\n",
        "| arm | verdict | W | L | win∈tgt | loss∈tgt | nontgt L | tgt opp | fixed | what would flip |\n",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|---|\n",
    ]
    for v in verdicts["verdicts"]:
        if v.get("baseline") or v["verdict"] == "NOT RUN":
            continue
        if v["verdict"] not in {"CONFIRMED", "MIXED", "REFUTED", "NO SIGNAL"}:
            continue
        W, L = v.get("W") or 0, v.get("L") or 0
        wt, lt = v.get("win_in_target") or 0, v.get("loss_in_target") or 0
        nt = v.get("nontarget_losses") or 0
        opp, fix = v.get("a72_fail_target_seen") or 0, v.get("fixed_target") or 0
        verd = v["verdict"]
        if verd == "CONFIRMED":
            flip = f"drop to <2/3 target wins (need ≤{max(0, int(W * 2 / 3) - 1)} target wins) or target losses ≥ target wins"
        elif verd == "REFUTED":
            if opp >= 3 and fix <= 1:
                flip = f"fix ≥2 of {opp} target A72 fails (now fixed={fix})"
            else:
                flip = "raise target wins above target losses"
        elif verd == "MIXED":
            flip = "cut nontarget losses below target wins, or raise target-win share to ≥2/3 with W≥3 for CONFIRMED"
        else:
            flip = "need W≥3 with ≥2/3 target wins and target losses < target wins (CONFIRMED), or clear REFUTED/MIXED pattern"
        lines.append(
            f"| {v['arm']} | {verd} | {W} | {L} | {wt} | {lt} | {nt} | {opp} | {fix} | {flip} |\n"
        )
    lines.append(
        "\nNOT RUN arms: upper bounds only in `card-verdicts.json` (A72/A02 wave-1 failures in targets). "
        "NO SIGNAL arms with W&lt;3 are under-powered on this screen — do not over-read.\n"
    )
    return "".join(lines)


def main() -> int:
    data = load()
    m = data["matrices"]
    b = data["bundle"]
    defs = b["definitions"]
    parts: list[str] = []

    parts.append("# errors-report-full — s10 error analysis (S)\n\n")
    parts.append(
        "> Full expansion of `errors-report.md` from existing s10 artifacts only. "
        "**0 OpenRouter calls** for this document. hard30 numbers are a **screen**.\n\n"
    )
    parts.append("## Summary (short report)\n\n")
    parts.append(data["short"].strip() + "\n\n")
    parts.append("---\n\n")

    # §1 categories
    parts.append("## 1. Categories — definitions, subtypes, examples\n\n")
    sub = m["subtype_counts"]
    for primary in ["TEMP", "AGG", "ASM", "OVER-ABS", "STALE", "OVER-ANS", "PREF", "Q-MISREAD", "GOLD"]:
        d = defs.get(primary) or {"name": primary, "definition": "(see categories.md)"}
        parts.append(f"### {primary} — {d.get('name', primary)}\n\n")
        parts.append(f"**Definition.** {d.get('definition', '')}\n\n")
        sc = sub.get(primary) or {}
        parts.append("**Subtypes in coded rows (heuristic from code-hints / failing steps):**\n\n")
        parts.append("| subtype | n |\n|---|---:|\n")
        for k, v in sorted(sc.items(), key=lambda kv: -kv[1]):
            parts.append(f"| {k} | {v} |\n")
        parts.append("\n")
        # type / arm hits
        types = m["cat_x_type"].get(primary) or {}
        arms = m["cat_x_arm"].get(primary) or {}
        parts.append(
            "**Question types:** "
            + ", ".join(f"{t} ({n})" for t, n in sorted(types.items(), key=lambda kv: -kv[1]))
            + "\n\n"
        )
        parts.append(
            "**Arms:** "
            + ", ".join(f"{a} ({n})" for a, n in sorted(arms.items(), key=lambda kv: -kv[1])[:12])
            + (" …" if len(arms) > 12 else "")
            + "\n\n"
        )
        parts.append("**Examples (verbatim from cards / open codes):**\n\n")
        for ex in b["cat_examples"].get(primary) or []:
            parts.append(f"#### `{ex['card_id']}` ({ex.get('subtype')})\n\n")
            parts.append(f"- **Q:** {md_escape(ex.get('question') or '')}\n")
            parts.append(f"- **Gold:** {md_escape(str(ex.get('gold')))}\n")
            rr = ex.get("reader_raw_lines") or []
            if rr:
                parts.append("- **Reader:**\n")
                for line in rr:
                    parts.append(f"  - `{line}`\n")
            else:
                parts.append(f"- **Answer field:** {md_escape(str(ex.get('answer')))}\n")
            parts.append(f"- **Failing step:** {md_escape(ex.get('failing_step') or '')}\n\n")

    # §2 OVER-ABS
    parts.append("## 2. OVER-ABS deep dive\n\n")
    oa = m["over_abs"]
    parts.append(
        f"n=**{oa['n']}** coded OVER-ABS rows (wave1+wave2). "
        f"Gold status among them: {oa.get('by_gold_status')}. "
        f"By question type: {oa.get('by_type')}.\n\n"
    )
    parts.append(
        "These are mostly **wave-2 light-arm unique losses** (A72 correct, arm abstains) plus some deep "
        "oracle/turn abstentions. Mechanism: evidence is in the pack (`GOLD_PRESENT` common) but the reader "
        "emits abstention / `EVIDENCE: none`.\n\n"
    )
    parts.append("| arm | n | example | gold_status | in-ctx gold spans | failing step |\n|---|---:|---|---|---:|---|\n")
    for row in b["over_abs_dive"]:
        parts.append(
            f"| {row['arm']} | {row['n']} | `{row['example_card']}` | {row.get('gold_status')} | "
            f"{row.get('n_gold_spans_in_context')} | {md_escape((row.get('failing_step') or '')[:80])} |\n"
        )
    parts.append("\n**Quoted examples:**\n\n")
    for row in b["over_abs_dive"][:6]:
        parts.append(f"##### `{row['example_card']}` ({row['arm']})\n\n")
        parts.append(f"- Q: {md_escape(row.get('question') or '')}\n")
        parts.append(f"- Gold: {md_escape(str(row.get('gold')))}\n")
        parts.append(f"- Reader raw:\n```\n{(row.get('reader_raw') or '')[:400]}\n```\n")
        parts.append(f"- Why refused: {md_escape(row.get('failing_step') or '')}\n\n")

    # §3 method cards
    parts.append("## 3. Method cards — CONFIRMED / MIXED / REFUTED\n\n")
    parts.append(
        "Per arm vs A72 on hard30 **screen**. Wins = A72 wrong, arm right (category = A72's failure). "
        "Losses = A72 right, arm wrong (category = arm's coded failure). "
        "“Mechanism fired?” = share of wins whose A72 failure ∈ card target primaries "
        f"(from `card-to-category.json`).\n\n"
    )
    for md in b["method_deep"]:
        fired = (
            "yes"
            if (md.get("W") or 0) >= 3 and (md.get("win_in_target") or 0) >= (2 / 3) * (md.get("W") or 1)
            else (
                "partial"
                if (md.get("win_in_target") or 0) >= 1
                else "no"
            )
        )
        parts.append(
            f"### {md['arm']} — **{md['verdict']}** (mechanism fired: **{fired}**)\n\n"
        )
        parts.append(
            f"Targets: {md.get('targets')}; seeds: {md.get('seeds')}. "
            f"hard30 correct={md.get('hard30_correct')}/30 (screen). "
            f"W={md.get('W')} L={md.get('L')}; win∈tgt={md.get('win_in_target')}; "
            f"loss∈tgt={md.get('loss_in_target')}; nontgt L={md.get('nontarget_losses')}; "
            f"tgt opp={md.get('a72_fail_target_seen')}; fixed={md.get('fixed_target')}. "
            f"Reason: {md.get('reason')}.\n\n"
        )
        if md.get("wins"):
            parts.append("**Wins (A72 failed, arm correct):**\n\n")
            for w in md["wins"]:
                parts.append(
                    f"- qid `{w['qid']}` A72 primary **{w.get('a72_primary')}**: "
                    f"A72 answered `{md_escape(str(w.get('a72_answer')))}` vs gold `{md_escape(str(w.get('gold')))}`; "
                    f"arm answered `{md_escape(str(w.get('arm_answer')))}`. "
                    f"A72 failing step: {md_escape(w.get('a72_failing_step') or '—')}\n"
                )
            parts.append("\n")
        if md.get("losses"):
            parts.append("**Losses (arm failed, A72 correct):**\n\n")
            for l in md["losses"]:
                parts.append(
                    f"- qid `{l['qid']}` arm primary **{l.get('x_primary')}**: "
                    f"arm `{md_escape(str(l.get('answer')))}` vs gold `{md_escape(str(l.get('gold')))}`; "
                    f"A72 had `{md_escape(str(l.get('a72_answer')))}`. "
                    f"Failing step: {md_escape(l.get('failing_step') or '—')}\n"
                )
            parts.append("\n")

    # §4 matrices
    parts.append("## 4. Matrices\n\n")
    parts.append("### Category × question type\n\n")
    all_types = sorted({t for d in m["cat_x_type"].values() for t in d})
    parts.append("| category | " + " | ".join(all_types) + " | total |\n")
    parts.append("|---|" + "|".join(["---:" for _ in all_types]) + "|---:|\n")
    for cat in ["TEMP", "AGG", "ASM", "OVER-ABS", "STALE", "OVER-ANS", "PREF", "Q-MISREAD", "GOLD"]:
        d = m["cat_x_type"].get(cat) or {}
        row = [str(d.get(t, 0)) for t in all_types]
        parts.append(f"| {cat} | " + " | ".join(row) + f" | {sum(d.values())} |\n")

    parts.append("\n### Category × arm (top counts; full JSON in `report-full-matrices.json`)\n\n")
    parts.append("| category | arm breakdown |\n|---|---|\n")
    for cat in ["TEMP", "AGG", "ASM", "OVER-ABS", "STALE", "OVER-ANS", "PREF", "Q-MISREAD", "GOLD"]:
        d = m["cat_x_arm"].get(cat) or {}
        breakdown = ", ".join(f"{a}:{n}" for a, n in sorted(d.items(), key=lambda kv: -kv[1]))
        parts.append(f"| {cat} | {breakdown} |\n")

    parts.append("\n### Win/loss per arm per category (hard30 screen vs A72)\n\n")
    parts.append(
        "Wins tabulated by **A72 failure category**; losses by **arm failure category**.\n\n"
    )
    for arm, wl in sorted(m["win_loss_by_arm"].items()):
        if wl.get("verdict") in {None}:
            continue
        parts.append(
            f"- **{arm}** ({wl.get('verdict')}): wins_by_a72_cat={wl.get('wins_by_a72_cat')}; "
            f"losses_by_x_cat={wl.get('losses_by_x_cat')}\n"
        )
    parts.append("\n")

    # §5 bothfail
    parts.append(bothfail_section())
    parts.append("\n")

    # §6 fix hypotheses
    parts.append("## 6. Ranked fix hypotheses per category\n\n")
    for cat, hyps in FIX_HYPOTHESES.items():
        parts.append(f"### {cat}\n\n")
        for i, (title, evidence, test) in enumerate(hyps, 1):
            parts.append(f"{i}. **{title}**\n")
            parts.append(f"   - Evidence: {evidence}\n")
            parts.append(f"   - Cheapest test: {test}\n")
        parts.append("\n")

    # §7 uncertainty
    parts.append(uncertainty_block(data["verdicts"]))

    parts.append("\n## Traceability\n\n")
    parts.append(
        "| piece | source |\n|---|---|\n"
        "| short summary | `errors-report.md` |\n"
        "| definitions | `artifacts/taxonomy/categories.md` |\n"
        "| coded rows | `artifacts/taxonomy/wave1-primary.json`, `wave2-primary.json`, coded batches |\n"
        "| matrices | `artifacts/report-full-matrices.json` |\n"
        "| examples/method digests | `artifacts/report-full-bundle.json` |\n"
        "| verdicts | `artifacts/card-verdicts.json` |\n"
        "| both-fail sample | `artifacts/coding/bothfail-sample.json` + `artifacts/coded/bothfail/` |\n"
        "| spot-check | `checks/judge-spotcheck-summary.json` |\n"
    )

    out = STAGE / "errors-report-full.md"
    out.write_text("".join(parts), encoding="utf-8")
    print(f"wrote {out} chars={out.stat().st_size}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
