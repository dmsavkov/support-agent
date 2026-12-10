# Phase 0 inventory — V1–V12 + “currently wrong” (0 calls)

Source: `methods.md` §1, `brief.md` “Technically passing but still wrong if…”, existing check artifacts. **No F1–F4 label changes** from this pass.

## V1–V12

| ID | Check | Status | Key number | File | Changes F1–F4? |
|----|-------|--------|------------|------|----------------|
| **V1** | Findings ledger | **done** | 798 manifests; VALID 321 / LEGACY 88 / INVALID_ACCURACY 49 / EXCLUDED_NO_REAL_CALLS **340** | `findings-ledger.md` | **No** (table hygiene) |
| **V2** | Judge-rule ledger | **done** | abs_only **162** / old **244**; unknown **0**; example A72 hard30 **16→11** under `_abs`-only | `findings-ledger.md` §2; `checks/per-type-abs-report.md` | **No** (baselines retagged; headlines use abs_only) |
| **V3** | Invalid + relabel | **done** | INVALID_ACCURACY **49** runs (D-TIME 28 + A59/A61 21); contaminated: fresh40, fresh_v1, TEMP on val40/union61 | `findings-ledger.md` §4 | **No** — F4 already treats write-time accuracy as unusable; cost kept |
| **V4** | Logging upgrade | **done** | Gate for scored calls: `reasoning_tokens`, `text_source`, `reasoning_body_dropped`, query fallback flags | `lme/llm.py`; plants in `checks/plants/` | **No** |
| **V5** | Historical fallback | **done** (D-TIME undetermined) | DECOMP/MULTI exact **0%** fallback (KEEP); DECOMP no-op plan **7/61**; D-TIME upper bound **~100%** undetermined → already INVALID via V3; brief **14/61 not reproduced** | `checks/fallback-count.md` | **No** (old query accuracy not used for F labels) |
| **V6** | Truncation audit | **partial** | A72/A75 session units **>512: 93.7% S / 93.4% M** (token-weighted cut ~78%); A74 ~70%; A82 unit share low but token-weighted cut ~10–12%. **Where gold sits inside truncated units: not measured** | `checks/truncation-audit.md` | **No** to current F1 (gold-only / S2 / P1). Blocks dense-only saturation; **S4 not run** (budget) |
| **V7** | D2 prompt rebuild | **done** | **PASS** — 5/5 all-NONE qids: non-empty prompts, gold sessions present; NONEs are model replies | `checks/d2-rebuild.md` | **No** (D2 stays valid as model failure, not harness) |
| **V8** | D2 rename | **done** | Ran on **A75 retrieved** packs, not oracle (`S13-D2-on-A75-packs`) | `checks/d2-rebuild.md` §V8 | **No** |
| **V9** | Per-type / `_abs` | **done** | Tables for pool120/hard30/val40/union61 under `_abs`-only; e.g. hard30 A72 rescored **11/30** | `checks/per-type-abs-report.md` | **No** |
| **V10** | fresh_v2 build | **done** | **70** qids (35 S+35 M); leak overlaps **0** vs all ban sets; `_abs` in set **5** (brief asked ≥12 — SC-1 caveat) | `checks/leak-guard-report-fresh-v2.md`, `artifacts/fresh_v2_*.json` | **No** (enables clean headlines; already used) |
| **V11** | Judge packet | **partial** | Blind subagent: **48/50 agree (4% disagree)**, κ **0.92**, Wilson 95% [87%, 99%] → judge **not** primary threat (>20% rule). **Dmitry 10-item spot-check: still open** | `analysis/judge_validity/checks/s14-v11/report.md` | **No** |
| **V12** | Context limits | **done** | NEM ctx 1M / ERN 1.024M; usable ~897k / ~918k; **1M noise point does not fit** (margin) | `checks/context-limits.md` | **No** (S3 1M stayed Tier 3) |

### V6 detail (truncation + gold)

| arm | share units >512 (S / M) | S4 before saturation? |
|-----|--------------------------:|----------------------:|
| A72 / A75 (session) | **93.7% / 93.4%** | YES |
| A74 (400-word pieces) | **69.8% / 70.5%** | YES |
| A82 (turn) | 0.7% / 0.6% (token-weighted cut ~12% / 10%) | YES |

**Gold position:** not in the audit. We know session units are mostly truncated for dense embedding, but not whether gold evidence turns fall inside or past the first 512 tokens. Hybrid arms still BM25 the full text.

### V5 detail (fallback by method)

| method | exact rate | rule |
|--------|----------:|------|
| D-DECOMP | **0.0%** (263 rows) | KEEP_WITH_NOTE |
| D-MULTI | **0.0%** | KEEP_WITH_NOTE |
| D-HYDE | **0.0%** | KEEP_WITH_NOTE |
| D-REWRITE | upper ≤22.2% | UNDETERMINED |
| D-TIME | upper ~100% | UNDETERMINED; **INVALID** via V3 window bug |
| DECOMP no-op (≠ fallback) | **7/61** on M union61 | reported separately |

### V11 detail

Disagree 2/50: both judge=incorrect, rater=correct (`a89d7624` preference; `80ec1f4f_abs` gold 0).

---

## “Currently wrong” items (`brief.md`)

| Defect | Status | Key number / disposition | File | Changes F1–F4? |
|--------|--------|--------------------------|------|----------------|
| **512-token truncation** | **done** (flagged); S4 **not run** | 93.7% session units >512 | `truncation-audit.md` | **No** label change; dense-only sat unsafe |
| **Query fallbacks silent** | **done** | exact rates above; logging fixed (V4) | `fallback-count.md` | **No** |
| **D-TIME forced window** | **done → INVALID** | all D-TIME accuracy withheld (28 runs, 663 calls) | `findings-ledger.md` §4 | **No** |
| **D2 all-NONE** | **done** (not harness) | V7 PASS; model NONE on full gold text | `d2-rebuild.md` | **No** |
| **A59/A61 parse failures** | **done → INVALID** | A59-pre: **26** parse + **17** trunc / 74 writes; A61-pre: **5** parse; 21 INVALID runs, 1076 calls | ledger §4; `methods.md` V3 | **No** — supports F4 cost story only |
| **`real_calls=0` runs** | **done → EXCLUDED** | **340** EXCLUDED_NO_REAL_CALLS (incl. 16 mode=real with 0 calls) | `findings-ledger.md` | **No** |
| **Judge rule (old vs abs_only)** | **done** | every numbered accuracy tagged; rescored where needed | ledger §2; `per-type-abs-report.md` | **No** |
| **Reasoning not applied** | **done** | R3: NEM 0→**127**, ERN 0→**33** reasoning_tokens | `checks/R3-result.md` | **No** (enables R4; F3 unchanged) |

---

## INVALID / EXCLUDED catalog (must not cite as accuracy)

| Class | What stays out of accuracy tables | Cost |
|-------|-----------------------------------|-----:|
| **INVALID_ACCURACY** | All **D-TIME** arches (A26/A28/A42–A45); all **A59 / A59-pre / A61 / A61-pre** | 1739 |
| **EXCLUDED_NO_REAL_CALLS** | fake/proxy/pack-only/replay; any `real_calls=0` | 1068 |
| **contaminated (not INVALID, not headline)** | fresh40; fresh_v1; TEMP on val40 / m_union61* | — |
| **Undetermined fallback (not re-cited)** | Historical D-REWRITE / D-TIME fallback rates | — |

**F-label impact summary:** none of V1–V12 or the defect closures flip F1–F4. They underwrite TV and which old numbers are unusable.
