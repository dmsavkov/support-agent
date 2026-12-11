# plan — s15 confirmation checks

**Status:** COMPLETE (NEM-only; ERN halted). Branch `cursor/s15-confirmation-checks-9e75`, base `master`. Report: `s15-report.md`. Brief wins on conflict.
**Owns:** layout, sets, commands, decision rules, report schema. Label changes are **proposed only** (never silent edits to s14 `closeout-report.md`).

## 1. Hard rules (from brief)

- Held-out 110: never run, never read answers, never select on.
- Readers: NEM (`nvidia/nemotron-3.5-super-vl:free`), ERN (`baidu/ernie-5.5-flash-preview:free`). ERN unavailable → halt ERN arms, no substitute.
- Logging: every call records tokens_in/out, reasoning_tokens, latency, retries; silent drop of reasoning body fails the arm.
- Noise: ≤3/35 or ≤5/61 = noise. Default **2 replicates**; report both + mean.
- Dev = selection / B arms. Fresh = confirmation only.
- Reuse `scripts/s14_replay.py`, `scripts/s14_pack_builder.py`, Ultra free judge, `_abs`-only rule. **CUR / TEMP prompt text unchanged.**
- Soft day: approvals 1000, reserve 100 → ~900 usable (UTC day).

## 2. Sets and packs

| Set | Status | Use |
|-----|--------|-----|
| `fresh_v1` (s13 artifact, 40 S) | contaminated / retired | Phase A compare only (existing runs) |
| `fresh_v2` (70 = 35 S + 35 M) | clean | Phase A compare (existing runs) |
| `union61` / `m_union61` | selected (dev) | B1, B2, B3 |
| `fresh_v3` (~70) | clean (if built) | Phase C only |

Packs:

| Pack | Builder | Notes |
|------|---------|-------|
| A72-S / A72-M method | existing | B3 packs |
| A75-M method | existing | gold-only baseline already scored |
| `gold_fill` | **new** `gold_plus_random_fillers` | gold + random non-gold from same haystack; session count = method A72 pack; gold positions shuffled with seed `hash(qid) ^ 20261211` |

## 3. Phase A — fresh_v1 vs fresh_v2 (0 calls)

**Question:** why TEMP−CUR ≈ +1 on v1 but +23 on v2 (qid-boot pool)?

Compare: type mix + `_abs` count; packs/k; haystack length; gold-session count; gold coverage in A72 packs; question date range; prompt / model / reasoning / judge setup.

Re-score existing TEMP vs CUR pairs **per type**. Ask: does v2's TEMP gain sit in types v1 barely has?

**Verdict rule (pre-registered):**  
- **"explained"** if composition or setup differences account for the gap (e.g. M packs / MS+TR share drive most of the net, and v1 has no M).  
- **"not explained"** otherwise → unlock Phase C.

Output: `checks/phase-a-v1-vs-v2.md` + `.json`.

## 4. Phase B1 — no-context baseline

- Set: union61 (61 M qids). Pack: empty memory / question + question_date only.
- Arms: `{NEM, ERN} × CUR`, **1 rep**.
- Metrics: accuracy overall; per type; `_abs` separate (correct abstention ≠ knowledge).
- **Verdict:** non-`_abs` accuracy near 0 → contamination ruled out. Name any non-`_abs` correct without context.

Estimate: 2 × 61 × ~1.8 ≈ **220** calls.

## 5. Phase B2 — gold + random fillers (F1 ceiling)

- Set: union61. Pack: `gold_fill` — gold sessions + random non-gold from same haystack to match **A72 method session count** (state in report). Gold positions randomized (fixed seed per qid).
- Arms: `gold_fill × {CUR, TEMP} × {NEM, ERN} × 2 reps` = **16 arms**.
- Compare vs existing gold-only (A75 CUR) and A72 CUR/TEMP where available.
- Report overall + per type (esp. multi-session, temporal).
- **Verdict:** share of gold-only gain that survives fillers = real “perfect retrieval” ceiling for F1.

Estimate: 16 × 61 × ~1.8 ≈ **1760** calls (may span days; cut reps to 1 if budget forces — record).

## 6. Phase B3 — TEMP ablation

- Set: union61. Packs: S A72 and M A72 **if S rows exist in union61**; else **M A72 only** (union61 is M). Clarification: union61 is M-only → use **M A72** packs for all B3 cells. (S A72 on union61 is N/A.)
- Arms: `{TEMP, SCRATCH-ONLY, WORDS-ONLY, CUR} × {NEM, ERN} × 2 reps` on M A72.
  - TEMP / CUR = existing prompts (unchanged).
  - SCRATCH-ONLY = `INSTR_SCRATCH_ONLY_V1` (list facts; no temporal wording).
  - WORDS-ONLY = `INSTR_TEMP_WORDS_ONLY_V1` (temporal/abstention wording; no listing step).
- Report per type + `_abs` OVER-ANS per arm.
- **Verdict:** gain mostly scratchpad / mostly wording / both (same attribution rule as s13 F1: component ≥70% of TEMP net and ≥+1).

Estimate: 4 × 2 × 2 × 61 × 1.8 ≈ **1760** calls if both reps; may reuse existing CUR/TEMP M A72 or A75 union61 runs where pack+prompt match.

## 7. Phase C — fresh_v3 (conditional)

**Gate:** run **only if** Phase A verdict = `not explained`. If A = `explained`, skip and state why.

If run:

1. Build ~70 qids from non-held-out pool; 0 overlap with dev (pool120, hard30, mini, val40, union61), fresh_v1, fresh_v2, heldout110. Leak-guard report committed **before** any scored call.
2. Type mix ≈ LongMemEval natural; include `_abs`. Freeze set before runs.
3. Arms: `{CUR, TEMP} × {NEM, ERN} × {S A72, M A72, M A75} × 2 reps`.
4. **Pre-registered F2 rule (written before any C call):** TEMP−CUR per cell + pooled paired **qid-clustered** CI on v3. F2 proposed **"supported"** if v3 CI excludes 0; **"not supported"** otherwise.

## 8. Report (`s15-report.md`)

Conclusion first, simple English:

1. One-line verdict per phase  
2. Proposed F1–F4 / limitations changes as a **diff-style list** (do **not** edit closeout-report.md)  
3. Results tables: reps, means, tokens  
4. Still open  
5. Appendix: file paths only  

## 9. Layout

```
spec/stages/s15-confirmation/
  brief.md
  plan.md
  s15-report.md
  checks/phase-a-*.{md,json}
  checks/b1-*.{md,json}
  checks/b2-*.{md,json}
  checks/b3-*.{md,json}
  artifacts/   # fresh_v3 if built
lme/s14_packs.py          # + gold_plus_random_fillers
scripts/s14_pack_builder.py  # --mode gold_fill
scripts/s14_replay.py     # + SCRATCH / WORDS arms; + empty-pack / no-context path
scripts/s15_phase_a.py    # 0-call compare
```

## 10. Execution order

1. Phase A → write verdict  
2. Wire gold_fill + SCRATCH/WORDS + no-context  
3. B1 → B2 packs → B2 arms → B3 (reuse CUR/TEMP where valid)  
4. Phase C iff A unlocked  
5. `s15-report.md` + PR (no merge)
