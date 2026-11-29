# plan — s13-reader-robustness

**Frozen at:** see fix_plan OP-FREEZE (S0/S1 green; Phase A gated on quota).  
**Does not change the brief.** Post-freeze edits → `fix_plan.md` SPEC-CHANGE.

## Ops audit (pre-freeze)

| Item | State | Action |
|---|---|---|
| s12 replay / prompts / `_abs` rule | on branch (s12 closed) | reuse; extend |
| A72 val40 pin `20261101_163235` | present, prompts.md | Phase A context |
| A72-M union61 `20261121_204850` | present | Phase B1 |
| A75-M `20261121_224720`, A82-M `20261122_000607` | present (latest) | B2–B4 |
| Day 2026-11-25 budget | **771/1000** (s12 Day-2) | Phase A deferred to next UTC day |
| Approvals | need 2026-11-26 (+ later) | S0 |
| Call model | ~1.8/qid | use in all estimates |

## Architecture

```
spec/stages/s13-reader-robustness/
  brief.md / orchestration.md / plan.md / fix_plan.md
  method-cards.md
  artifacts/   # fresh40.json, selection-corrected-pool120.json, …
  checks/      # summaries, status-note, budget-s13.jsonl
  audits/

lme/prompts.py          # + INSTR_SCRATCH_SOFT_V1 (+ later E2/D2/H1/S4)
scripts/s13_replay.py   # extends s12_replay arms/sets; tag s13
scripts/s13_zero_call.py
scripts/s13_build_plants.py
analysis/s13/           # S4 table compute (no eval); D2 merge helpers later
tests/test_s13_*.py
```

Reuse `scripts/s12_replay.py` patterns: saved context only, `calls.jsonl` read|judge, abstention rule before judge, `LME_ALLOW_PAID=0`.

## Pins

| Set | Context run | Set file |
|---|---|---|
| smoke3 / debug8 / val40 | `results/lme/A72/20261101_163235` | `sets/smoke3.json`, `debug8.json`, `val40.json` |
| pool120 (0-call only) | `results/lme/A72/20261105_131455` | `sets/s08_pool120.json` |
| m_union61 A72 | `results/lme/A72__m_union61/20261121_204850` | `sets/m_union61.json` (or s11 pin) |
| m_union61 A75 | `results/lme/A75__m_union61/20261121_224720` | same ids |
| m_union61 A82 | `results/lme/A82__m_union61/20261122_000607` | same ids |

## Arms — Phase A

| Arm | Mode | Prompt / instr | Reasoning |
|---|---|---|---|
| CUR-RERUN | instr | `INSTR_DIRECT_V1` | off |
| TEMP | instr | `INSTR_TEMPORAL_NOABS_V1` | off |
| SCRATCH-SOFT | instr | `INSTR_SCRATCH_SOFT_V1` (new) | off |
| REASON-CUE | instr | `INSTR_ABS_SOFT_V1` | on (max_tokens 800) |
| CON | instr | `INSTR_CON_NOABS_V1` | off |
| COMB | instr | `INSTR_COMB_V1` | off |

**SCRATCH-SOFT text (frozen):** soft abstention (answer if anything relevant; never abstain on preference) **plus** generic scratchpad: list relevant records with dates, keep scanning the whole context, then answer — **no** temporal/ISO/arithmetic wording unique to TEMP.

## Winner rule (FROZEN before Phase A scored calls) — A1

On val40 **ALL-gold** rows, compute paired (arm − CUR-RERUN) per qid.

1. **Primary:** maximize paired net = (#wins − #losses) vs CUR-RERUN.  
2. **Guard:** `_abs` OVER-ANS count must not exceed CUR-RERUN's by more than **1**. Fail → ineligible.  
3. **Tie-break (±1 net):** prefer lower median(|answer| / |gold|) length ratio (shorter).  
4. **Exact tie** after tie-break → record **TIE**; do not force a single winner; Phase B runs both only if reserve allows, else prefer the shorter.  
5. Report both ALL-gold and all-40 boards; **primary claims use ALL-gold**.

## Steps

### S0 — prep (0 req)
1. Add `INSTR_SCRATCH_SOFT_V1` + unit test.
2. `scripts/s13_replay.py` (arms above; sets smoke3/debug8/val40/m_union61; tag s13; CUR-RERUN ≠ reuse).
3. Plants for mechanics; `tests/test_s13_*.py` green.
4. Approvals for next UTC days used (start `2026-11-26`).
5. Freeze this plan (fix_plan freeze line).

### S1 — 0-call (0 req)
1. Selection-corrected s12 pool120: qids ∉ hard30 ∪ mini; ALL-gold primary → `artifacts/selection-corrected-pool120.json`.
2. Build `artifacts/fresh40.json`: 40 S qids from remaining pool (∉ hard30 ∪ mini ∪ val40 ∪ held-out 110), prefer pool120-fresh then fill from dataset; freeze list + sha256 in plan/fix_plan.
   - **Frozen sha256:** `b34667554a0d7b7592ce36fdc26b181ab3a2329553e9c7d16fe914387408cb69`
3. Locate `m_union61` id list; confirm A72/A75/A82 packs cover it.

### S2–S4 — Phase A (Day A, ~510)
1. Real smoke3: CUR-RERUN, SCRATCH-SOFT, TEMP (identity vs s12 TEMP prompt), one REASON-CUE. Mechanics audit.
2. debug8 all six Phase A arms.
3. Scored val40 all six. Summary JSON + winner. Validity + blind winner gains.

**Stop today (2026-11-25):** remaining 229 < 510+100. Status note + timer for UTC 2026-11-26.

### S5 — Phase B (Day B)
B1 CUR vs winner on A72-M; B2 winner on A75-M + A82-M; B3 E2 on A75-M; B4 D2 on ~20 deep-gold A75 qids (cap calls/qid). Implement E2/D2 in S5 prep if not earlier. Validity.

### S6 — Phase C (Day C+)
Screen queue on frozen fresh40: H1 → S4 → R5 → R6; optional V1/SC/A53. M confirm only if clearly positive. Deferred list stays deferred.

### S7 — Phase D
Estimate cost → ask chat → only then run.

### S8 — report + trajectory
`reader-robustness-report.md`; EXPERIMENTS rows; trajectory close.

## Metrics (every scored arm)

- ALL-gold and all-n: correct, wrong, OVER-ABS, ASM, `_abs` correct, OVER-ANS.
- Paired wins/losses vs baseline + exact binomial sign test (two-sided).
- Per `question_type` deltas.
- Median answer-length / gold-length; flag >3×.
- Phase B: conversion rate (gold-in-pack → correct); ASM should stay flat.

## Budget ledger plan

| UTC day | Steps | Planned | Note |
|---|---|---:|---|
| 2026-11-25 | S0–S1 only | 0 | leftover 229 unused for Phase A |
| 2026-11-26 | Phase A S2–S4 | ~510 | approvals 1000 |
| 2026-11-27 | Phase B | ~650 | |
| 2026-11-28+ | Phase C / D | by budget | D needs chat OK |

## Success criteria (plan-level)
- [x] Prep gate green; plan frozen; winner rule frozen
- [x] Selection-corrected pool120 artifact
- [ ] Phase A tables + winner/tie
- [ ] Phase B (or deferred with note)
- [ ] Report + audits closed; no open BLOCKING/MAJOR
- [ ] No paid without approval; 0 held-out; day ≤1000

## Frozen code hashes (before val40 scored runs, 2026-11-26)
Summariser implements the winner rule above; changes after this line need SPEC-CHANGE.

```
aae5537161738be8f79675f308e7ae8f2a43e005b0f6844a3c08eed67c59b364  scripts/s13_summarize.py
059b7e514a11e095b5ecc53f9b14548052bfe6c3980c0f752e9ad3c24280f4d4  scripts/s13_replay.py
069eaf4df78b38596d44605d437dc1260f2915bfbe57c47954494306ccfff118  lme/parse.py
440282bfbcdee2bf198e6624f8e1934c2e62b2640614e93e4fc793300ff67093  lme/prompts.py
```

## Re-frozen code hashes (after audit r2, SC1; before val40 scored runs)

```
702853e6cd845acb2e93e190d44ac1f22625feebaa4438908fb9b53cdf96acdd  scripts/s13_summarize.py
07d72a6a5aad474e490bfa5797c357dfa1e988190bcf1f0ba87cbbf694b8a943  scripts/s13_replay.py
069eaf4df78b38596d44605d437dc1260f2915bfbe57c47954494306ccfff118  lme/parse.py
440282bfbcdee2bf198e6624f8e1934c2e62b2640614e93e4fc793300ff67093  lme/prompts.py
```

## Re-frozen code hashes (SC2, before Phase B scored runs)

```
c26c2e14450bda6ebf8ce41559fdc1bffa32aea88f5f14dfe761707214e91abb  scripts/s13_summarize.py
28ff03cfe24d678e5544eb1a9e74b121e701dbb9f9b340243ce2203754a932fb  scripts/s13_replay.py
58f91e906173d053a65bf5f11112b292b7500bbc87bdd4406d72d81f8daa0619  scripts/s13_m_gold_status.py
069eaf4df78b38596d44605d437dc1260f2915bfbe57c47954494306ccfff118  lme/parse.py
440282bfbcdee2bf198e6624f8e1934c2e62b2640614e93e4fc793300ff67093  lme/prompts.py
```

## Re-frozen code hashes (SC3/SC4, before B2-B4 scored runs; TEMP arm in B1 ran on this replay code)

```
674c4c3d3ffa0c001820aa8566245c7c4f47300135689869416ddb30a71ac0fd  scripts/s13_summarize.py
233839b16613ba79e1837d50314c0bafcec228816fafc998336b5a763ae0aaf6  scripts/s13_replay.py
58f91e906173d053a65bf5f11112b292b7500bbc87bdd4406d72d81f8daa0619  scripts/s13_m_gold_status.py
563da2d23bac8c6bfb00e3dcc687a96191c8a753ba72d84f4cc162bdabc92146  scripts/s13_deep_gold.py
c4c312d32477125de55125bfa64f4e2eb30a9f67a465a048f08cfb8a30505f31  lme/s13_methods.py
069eaf4df78b38596d44605d437dc1260f2915bfbe57c47954494306ccfff118  lme/parse.py
440282bfbcdee2bf198e6624f8e1934c2e62b2640614e93e4fc793300ff67093  lme/prompts.py
```

## Re-frozen code hashes (SC5, after E2/D2 smoke, before B2-B4 scored runs)

```
674c4c3d3ffa0c001820aa8566245c7c4f47300135689869416ddb30a71ac0fd  scripts/s13_summarize.py
233839b16613ba79e1837d50314c0bafcec228816fafc998336b5a763ae0aaf6  scripts/s13_replay.py
58f91e906173d053a65bf5f11112b292b7500bbc87bdd4406d72d81f8daa0619  scripts/s13_m_gold_status.py
563da2d23bac8c6bfb00e3dcc687a96191c8a753ba72d84f4cc162bdabc92146  scripts/s13_deep_gold.py
2d652fdd1b40dc805e25df7dbcb79e40d90c3d02e08772e6e50caf3befe57368  lme/s13_methods.py
069eaf4df78b38596d44605d437dc1260f2915bfbe57c47954494306ccfff118  lme/parse.py
440282bfbcdee2bf198e6624f8e1934c2e62b2640614e93e4fc793300ff67093  lme/prompts.py
```

## Re-frozen code hashes (audit r3 fixes + SC6, before B2-B4 scored runs)

```
eb61b5cd819576269ed8c15ef66afd5f08080007ce1ef1aa73ac72c4865af6fe  scripts/s13_summarize.py
c0779035664aa90efd515f92e3564575e9cb5ce41b25c8f2403007eb8800eb5d  scripts/s13_replay.py
58f91e906173d053a65bf5f11112b292b7500bbc87bdd4406d72d81f8daa0619  scripts/s13_m_gold_status.py
563da2d23bac8c6bfb00e3dcc687a96191c8a753ba72d84f4cc162bdabc92146  scripts/s13_deep_gold.py
2d652fdd1b40dc805e25df7dbcb79e40d90c3d02e08772e6e50caf3befe57368  lme/s13_methods.py
069eaf4df78b38596d44605d437dc1260f2915bfbe57c47954494306ccfff118  lme/parse.py
440282bfbcdee2bf198e6624f8e1934c2e62b2640614e93e4fc793300ff67093  lme/prompts.py
3c9a7f5fd32e0bcca2ed10bab9baf6293947b26eb0f350d3bed821d0d8f6543e  tests/test_s13_methods.py
```
