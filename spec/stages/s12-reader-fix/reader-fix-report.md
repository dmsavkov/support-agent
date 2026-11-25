# reader-fix-report — s12

**Stage:** `spec/stages/s12-reader-fix/`  
**Branch:** `cursor/s12-reader-fix-plan-exec-6f28`  
**Models:** reader `nvidia/nemotron-3.5-super-vl:free`; judge `nvidia/nemotron-3-ultra-550b-a55b:free`  
**Spend (ledger):** Day-1 UTC 2026-11-24 **833 / 1000** (plan ~512–546); Day-2 UTC 2026-11-25 **771 / 1000** (plan ~405; harness ~1.8 calls/qid, not batched). No paid models. Held-out 110 hits: **0**.

Validity: **TRUSTWORTHY WITH CAVEATS** (`audits/2026-11-25-audit-experiment-results-validity-r1.md`). Blind combined agreement **33/34 (2.9% disagree)** after rating all 9 regressions. Mechanics earlier: TRUSTWORTHY WITH CAVEATS.

---

## Vision answers (read these first)

### 1. What did A72 (and s10 arms) really score once abstention is correct only on official `_abs`?

| Set | Old judge | New rule (abstention-rescore) | Notes |
|---|---:|---:|---|
| A72 hard30 | **16/30** | **11/30** | Five previously accepted abstentions flip to wrong: `10e09553`, `87f22b4a`, `gpt4_21adecb5`, `32260d93`, `5d3d2817`. Strict (drop 8 noisy): old/new both **10/22**. |
| A72 val40 | 31/40 or 30/40 (pin variants) | 30/40 or 29/40 | Small drop; not a pool120 claim. |
| A72 pool120 | **71/120** | **71/120** (rule-only) | CUR Day-2 re-judge of saved answers: **69/120** (Ultra re-score on non-abstentions). **Use CUR 69 as the arm baseline.** |

hard30 is a **screen**. ±1–2 nets are not production claims.

### 2. Does a stricter reader rule turn illegal abstentions into *correct* answers, or only into different wrong answers?

**Often into correct answers — falsifier did not fire on the wave-1 mid prompt.**

Mini (23 ALL-gold OVER-ABS + 6 `_abs` guards):

| Arm | OVER-ABS correct / wrong / abstained | Guard over-answers |
|---|---|---|
| CUR (saved) | 7 / 1 / 15 | 1/6 |
| **CUE** (mid) | **12 / 6 / 5** | 1/6 |
| HARD | 7 / 5 / 11 | 1/6 |
| REASON-CUE | 19 / 2 / 2 | 0/6 |

- **CUE** won OPEN5 (more OVER-ABS correct than HARD; OVER-ANS not up by >1 vs CUR). Conversions were mixed: **5 correct / 5 wrong** of 10; net OVER-ABS correct still rose 7→12. “Falsifier did not fire” ≠ “mostly fixed.”
- **HARD** falsifier **fired** (1 correct / 3 wrong among conversions). Not used as wave-1 no-illegal winner.
- Reasoning arms were strong on mini but were leftover for the prompt-family pick (wave 1 required a no-illegal *prompt*, not reasoning-on).

### 3. Does structuring the packed context lift reading on the same saved memories?

**Yes on hard30 screen and on pool120 check — especially the temporal / no-illegal family.**

**Primary reader-only board = ALL-gold** (drops PARTIAL/ABSENT). Strict board drops A72-unstable + `gpt4_1e4a8aeb`. n=120 = all scored qids (includes packing misses) — secondary.

#### hard30 screen (vs re-scored A72 11/30, strict 10/22)

| Arm | All | Strict | Δ strict | Fate |
|---|---:|---:|---:|---|
| **TEMP** | 21/30 | 16/22 | **+6** | → pool120 |
| **CON** | 19/30 | 14/22 | **+4** | → pool120 |
| **COMB** | 16/30 | 13/22 | **+3** | → pool120 |
| CUE | 14/30 | 11/22 | +1 | below +2 cut |
| A71 **ORACLE** | 15/30 | 12/22 | +2 | bound only |
| A53 (rules) | 15/30 | 12/22 | +2 | not in ≤3 survivors |
| ENUM | 10/30 | 8/22 | −2 | **dead** |
| JSON-CALC | 6/30 | 5/22 | −5 | **dead** (parse OK on hard30; accuracy not) |

#### pool120 check (vs CUR re-score)

| Arm | ALL-gold (n=100) | Δ ALL-gold | 95% bootstrap CI | Strict (n=114) | All scored (n=120) |
|---|---:|---:|---|---:|---:|
| CUR | 66/100 (66%) | — | — | 69/114 | 69/120 |
| **TEMP** | **87/100 (87%)** | **+21** | **[+13, +29]** | 88/114 (+19) | 92/120 (+23) |
| CON | 82/100 (82%) | +16 | [+7, +25] | 82/114 (+13) | 86/120 (+17) |
| COMB | 80/100 (80%) | +14 | [+6, +23] | 84/114 (+15) | 85/120 (+16) |

CI from 2000 paired bootstrap resamples of per-qid `(arm−CUR)` on ALL-gold ids (`checks/s6-pool120-bootstrap-ci.json`). All three intervals exclude 0.

Flips vs CUR: 74 total (65 gains / 9 losses). TEMP: **23 gains / 0 losses**.

### 4. What is worth taking to val40 later, and what is dead?

| Carry | Why |
|---|---|
| **TEMP** (temporal / no-illegal tail) | Clearest lift; hard30 +6 strict; pool120 ALL-gold +21 [13,29]. First val40 candidate. |
| **CON** (short-context CoN-style) | Solid second; +16 ALL-gold [7,25]. |
| **COMB** | Third; +14 ALL-gold [6,23]; overlaps TEMP somewhat. |
| A53 (rules routing) | Hard30 matched A71 ORACLE (+2 strict) but below TEMP/CON/COMB; optional later if routing budget allows. **A71 is ORACLE only — not deployable.** |
| CUE mid-strictness | Useful as the no-illegal *component*; alone not enough on hard30. |
| REASON-on | Strong on mini; not scored on pool120 this stage (leftover / cost). Worth a later controlled test. |

| Dead / do not carry | Why |
|---|---|
| **ENUM** | hard30 −2 strict. |
| **JSON-CALC** | hard30 −5; parse gate passed on debug8/hard30 but accuracy collapsed. |
| **HARD** strictness | Mini falsifier fired. |
| ERNIE / Grok | Out of stage (deferred). |

---

## Method notes (one line each)

- **Replay:** saved A72 packed contexts only; missing context → skip (never retrieve). Pins: hard30 `20261106_100918`, pool120 `20261105_131455`, smoke/debug `20261101_163235`.
- **Abstention:** deterministic `_abs`-only rule before LLM judge.
- **TEMP / CON / COMB:** instruction variants on the same memory string (`temp_noabs`, `con_noabs`, `comb`).
- **0-call analysis:** A63 list / A62 timeline parses + synthetic routing scores in `checks/zero-call-analysis.json` (prep for routing arms; not a substitute for scored replay).

## Blind rater (validity)

- Frozen 25 gain flips: rater **25/25 correct**; LLM agree **25/25**.
- All 9 regressions rated after validity #1: rater 1 correct / 8 wrong; LLM agree **8/9** (one case judge stricter than rater).
- Combined disagreement **2.9% < 20%** → accuracy claims may proceed (with sampling disclosure).

## Costs vs plan

| UTC day | Plan | Ledger | Cap |
|---|---:|---:|---:|
| 2026-11-24 (S2–S5) | ~512–546 | **833** | 1000 |
| 2026-11-25 (S6) | ~405 | **771** | 1000 |

Day-2 overshoot vs plan: harness judges 1:1 (~1.8 calls/qid), not ceil(n/8). Still under hard cap with reserve ≥150 after S6 (remaining **229**).

## What this report is not

- Not a val40 winner. hard30 nets of +1–2 were never treated as settled (CUE).
- Not a model swap. Same free Nemotron reader throughout.
- Not a claim that A71 is shippable.

## Audits

| Audit | Verdict | Path |
|---|---|---|
| Planted-bug | passed | `audits/2026-11-24-planted-bug-test.md` |
| Mechanics | TRUSTWORTHY WITH CAVEATS | `audits/2026-11-24-audit-base-mechanics-r1.md` |
| Validity (+ blind) | TRUSTWORTHY WITH CAVEATS | `audits/2026-11-25-audit-experiment-results-validity-r1.md` |
| Trajectory | (close) | `audits/2026-11-25-audit-trajectory-close.md` |
