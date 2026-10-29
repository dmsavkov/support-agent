# fix_plan — s02-debug-gate-s

Stage 2 only. Spec: `context/v1/spec.html`. Decision: `context/v1/DECISION-001-dataset-settings.md`. Issues: `context/v1/HANDOFF-technical-issues-stage2.md`. Brief/orchestration: this folder (human commit `c1926d7`).

## Process lock (human confirmed)
- **Never skip** `audit-experiment-results` or `audit-trajectory` because of budget pressure.
- Finish a group only when: full debug8 + `check_gate` + both audits saved + every blocking issue has CONFIRMED/REFUTED here. **Only then** start the next group.
- Goal: all G1–G9 with audits saying we are good to go. Non-attributable / incorrect runs are **invalid** as method evidence (do not log as Keep).
- Remaining ≥ 1.5× group estimate before starting a group; rerun cap ≤2 unless this file names a harness fix first.

## Named harness — A28 D-TIME (before next cold run)
- [done code] Clamp D-TIME window to **≤28 days** (`lme/query.py` `_DTIME_MAX_DAYS`); 120d left A07 top-5 inside the filter on debug8.
- [done code] Log `hyde_texts` in `query.jsonl` (`lme/pipeline.py`).
- [ ] After UTC reset & after G5 audit (order **a**): cold A28 only (≤2 tries); pin must show retrieval ≠ A07; then re-gate G4 + experiment audit until not NOT TRUSTWORTHY on A28. No warm query-cache thrash.

## Next-day runbook (after OpenRouter UTC reset)
1. Finish **G5** (A34–A37; A32–A33 already pinned) → `check_gate` → experiment audit → trajectory → dispositions → EXPERIMENTS.
2. **G6** same loop.
3. Cold **A28** rework (harness above) → re-close G4 audits if attributable.
4. **G7→G8→G9** same loop (writers; 2× estimate headroom).
5. Merge to `master` when each audited slice is ready (default).

## Prior Gate 1 (INVALID as method evidence)
1. [done] Phase A–D historically (S setting, Gate0/1, story, reorg, B-CRUD batch).
2. [superseded] Those real runs are **not attributable** (HANDOFF T01–T11). Correction row `stage2-S-debug8-INVALID` written.

SPEC-CHANGE? open, accepted for this stage pending human confirm (T33):
- A03 on S (catalogue: oracle).
- A45 on S (catalogue: M).
- T30 CRUD related-fact retrieval (not first-40 only) — recorded here.

## Prep
- [done] P1–P5 plan freeze, spec.mdc patch, flat audits, ARCHITECTURE (merged via #6).

## W1 code prerequisites
- [done] T32 invariants + `scripts/check_gate.py` (fails on pre-fix results; planted-bug note in audits/).
- [done] T19/T03 v2 cache validity + schema in key.
- [done] T18 no 429 fallback; T16 HTTP `real_calls`; T17 estimator improved.
- [done] T01 writer block 8000 tokens; T02 WriteStats; T04 writer.jsonl; T30 related-fact CRUD; T31 no gold into writer.
- [done] T05 no positional fallback; T11 RRF norm; T12 G-SC seeds.
- [done] T06 A09 k=10; T07 A36 recite:false; T08 A24 tree; T09 D-TIME heuristic window; T10 follows writer fix.
- [done] T13 PROXY labels; T20/T21 metrics; T34 pin file.
- [done] Gate0 fake A01–A46; `check_gate.py --fake` exits 0.
- [done] Writer `batch_n=3` after canary truncation at batch_n=5 / 4000 tokens.
- [done] `proxies_for`: skip F-FULL/F-ORACLE/F-NONE; include C-TIERS/C-TREE. Pre-fix G1 pins still list stale `dense=hash256` on A01–A04 manifests — remanifest/rerun after budget (labels only; answers unchanged).

## W2 group loop (2026-10-29 UTC day, budget ended at 937/950)
- [done] Canaries A15/A18/A13/A22/A41/A40 (writers ok after batch_n=3; A41 confidence works).
- [done] G1–G4 full real debug8 pinned in `results/lme/gate_s02.json`.
- [partial] G5 started A32–A33; remaining A34–A37 + G6–G9 blocked on daily cap.
- [done] G1–G2 `audit-experiment-results` saved. Source: [Audit G1–G2 pinned runs](bc-06ed8156-66d5-584a-9e57-399bed5c6151). Verdict TRUSTWORTHY WITH CAVEATS.
- [done] G3–G4 `audit-experiment-results` saved. Source: [Audit G3–G4 pinned runs](bc-38b87837-be9e-5e07-82e7-45849fcaa56f). Verdict **NOT TRUSTWORTHY** (A25 PROXY, A28=A07).
- [done] G1–G2 `audit-trajectory` saved. Source: [G1-G2 audit-trajectory](bc-b128a9b0-15c5-5ba3-9ddb-dbbc88f742c1). **ADJUST→(a)**.
- [done] G3 `audit-trajectory` saved. Source: [G3-G4 audit-trajectory](bc-f0873925-0c4d-50f1-a184-ea6ef1648fe3). **CONTINUE** — G3 attribution-OK post-A25 relabel; leave pins; no G3 rerun. Experiment-audit file still says NOT TRUSTWORTHY (joint G3–G4) — hygiene debt until final/all or G3-only re-check (0 calls); not a spend reason.
- [done] G4 `audit-trajectory` saved (same source). **ADJUST→(a)** — A28 held; G4 not closed; G5 remainder first next day; A28 cold fix only after named harness/window change in this file, ≤2 cold tries, no warm thrash.
- [ ] G5–G9 after UTC midnight: **one group → experiment audit → trajectory → next**; remaining ≥ 1.5× group estimate before start; rerun cap ≤2. Order: **G5 remainder (A34–A37) → audit → trajectory → G6…**; schedule A28 cold rework after G5 audit (or before G6), not as silent G4-complete.
- [partial] EXPERIMENTS: G1–G2 keep (caveats); G3 partial keep (attribution-OK); G4 partial keep + A28 hold.

### Audit dispositions — G1–G2 (from experiment audit)
| ID | Severity | Verdict | Disposition |
|---|---|---|---|
| #1 A03 `json:true` inert on F-FULL | BLOCKING | **CONFIRMED** | **(A)** Log A03 pin as **CoN-only**; JSON no-op on F-FULL. No JSON attribution from this pin. Defer path fix+rerun (~16 calls) until claiming JSON-on-full; not required to continue. |
| #2 G1 manifests false `dense=hash256` | MAJOR | **CONFIRMED** | Code `proxies_for` fixed; ledger PROXY empty for A01–A04. Stale pin manifests noted. |
| #3 `answer_*` in stored id fields | MINOR | **CONFIRMED** | Do not block logging; remap later (T28). |
| #4 A10 λ pin 0.7 ≠ YAML 0.35 | MAJOR | **CONFIRMED** | Log λ=**0.7**; aligned `configs/archs/A10.yaml` to 0.7 to match pin. |
| #5 G2 PROXY must stay in ledger | MAJOR if omitted | **CONFIRMED** | Keep PROXY labels on A06–A10 rows. |
| #6 Answer vectors close; retrieval is signal | NOTE | **CONFIRMED** | No ranking claims from 1/8 on n=8. |
| #7 pin git_sha ≠ later handoff | NOTE | **CONFIRMED** | Reproduce from run commit + resolved config. |
| #8 Pending-audit draft rows | NOTE | **CONFIRMED** | Promote G1–G2 now with caveats above. |

### Audit dispositions — G3–G4 (from experiment audit)
| ID | Severity | Verdict | Disposition |
|---|---|---|---|
| #1 A25 `proxies: []` with C-TIERS/hash dense | BLOCKING | **CONFIRMED** | Relabeled pin manifest to `dense=hash256` + note. Tightened `check_gate` for C-TIERS/C-TREE and empty proxy lists. Positional core `s000#r0..r2` noted (NOTE #2); not preference-aware. |
| #2 A28 retrieval identical to A07 | BLOCKING | **CONFIRMED** | **Do not log A28 as D-TIME success.** Attribution-failed / T09 open. Gate now fails D-TIME when retrieval==parent. Cold rerun+tighter window after budget before any positive claim. |
| #3 A28 warm query cache pin | MAJOR | **CONFIRMED** | Prefer cold pin after cache bump when re-running A28. |
| #4 HyDE texts omitted from query.jsonl | MINOR | **CONFIRMED** | Log `hyde_texts` later; A29 still attributable via calls+retrieval move. |
| #5 Gate missed A25/A28; brief/gate diverge | MAJOR | **CONFIRMED** | Gate tightened (above). Group gate JSONs present after re-check: G3=0, G4=1 (A28). |
| #6 pin git_sha ≠ handoff | MINOR | **CONFIRMED** | Cite run `git_sha` in ledger. |
| Partial log OK? | — | **CONFIRMED** | Log A11/A12/A17 and A27/A29/A30/A31; hold A28; A25 only with PROXY+core note. Group verdict remains NOT TRUSTWORTHY until A28 fixed. |

### Trajectory dispositions — G1–G2 ([G1-G2 audit-trajectory](bc-b128a9b0-15c5-5ba3-9ddb-dbbc88f742c1))
| ID | Severity | Verdict | Disposition |
|---|---|---|---|
| #1 Batched past audit gate | MAJOR | **CONFIRMED** | Error (not waived). Catch-up audits kept pins (alt **a**). Going forward: no next group without saved experiment+trajectory audits. |
| #2 A43 `validation_failed` 400 calls | MAJOR | **CONFIRMED** | Superseded waste; not next-day priority. Reserve ≥1.5× group estimate before starting a group. |
| #3 A28 thrice | MAJOR | **CONFIRMED** | Rerun cap ≤2; A28 held from experiment audit; no further A28 until cold fix plan. |
| #4 Identical G1/G2 experiment files | MINOR | **CONFIRMED** | Accepted debt; later groups get separate files. |
| #5 EXPERIMENTS pending rows early | MINOR | **CONFIRMED** | G3–G4 rows now partial-keep / A28 hold after experiment audit. |
| #6 `all` gate mixes old/fake | NOTE | **CONFIRMED** | Trust pinned group gates only before G7. |
| Overall | — | **ADJUST → (a)** | No more real runs today; G3–G4 trajectory catch-up; ordered resume after UTC reset. |

### Trajectory dispositions — G3 ([G3-G4 audit-trajectory](bc-f0873925-0c4d-50f1-a184-ea6ef1648fe3))
| ID | Severity | Verdict | Disposition |
|---|---|---|---|
| #1 Experiment verdict string still NOT TRUSTWORTHY | MINOR | **CONFIRMED** | G3 scientifically OK post-relabel; keep partial-keep + note until final audit / optional 0-call G3-only re-check. Do not rerun G3 (~64). |
| #2 A25 positional core | NOTE | **CONFIRMED** | Ledger note only. |
| #3 Batch-past-audit | NOTE | **CONFIRMED** | Catch-up closed for G3. |
| Overall | — | **CONTINUE** | Leave G3; resume ladder after UTC reset without re-opening G3. |

### Trajectory dispositions — G4 (same source)
| ID | Severity | Verdict | Disposition |
|---|---|---|---|
| #1 A28 ≡ A07 / gate red | BLOCKING for G4-complete | **CONFIRMED** | Hold A28; G4 not closed; G5-with-hold OK. |
| #2 A28 thrice + warm pin | MAJOR | **CONFIRMED** | Cold-only next; ≤2 after harness note; invalidate query cache. |
| #3 hyde_texts omitted | MINOR | **CONFIRMED** | Log later; no A29 rerun. |
| #4 Prefer post-tighten gate | NOTE | **CONFIRMED** | Use `G4-20261029_202515.json`. |
| #5 G5 partial before trajectory | MAJOR | **CONFIRMED** | Restored loop next day. |
| Overall | — | **ADJUST → (a)** | G5 rem first; then cold A28 after named window/filter change. |

## W3 closeout
- [done] T25 correction row `stage2-S-debug8-INVALID`.
- [done] T26 `sets/label_notes.json`.
- [partial] `analysis/leaderboard_latest.csv` for current pins; story rebuilt (still mixes old board until all pins).
- [ ] T22 A02 already rerun with free judge on 2026-10-29.
- [ ] T24 orphan A42 move; T37 deletes after human confirm.
- [ ] Final all-groups audit.

## Defaults used (ask if wrong)
- A24: real tree implementation (not placeholder).
- A09: k=10.
- T14: proxies only (no new embedder dependency).
- T37: not deleted yet.
