# fix_plan — s02-debug-gate-s

Stage 2 only. Spec: `context/v1/spec.html`. Decision: `context/v1/DECISION-001-dataset-settings.md`. Issues: `context/v1/HANDOFF-technical-issues-stage2.md`. Brief/orchestration: this folder (human commit `c1926d7`).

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
- [done] G1–G4 full real debug8 pinned in `results/lme/gate_s02.json`; `check_gate` OK for G1–G4 (0 issues each).
- [partial] G5 started A32–A33; remaining A34–A37 + G6–G9 blocked on daily cap.
- [ ] Formal `audit-experiment-results` / `audit-trajectory` **once per group after that group's gate** (orchestration). G1–G4 were run without these blocking audits (budget race). Catch-up cloud auditors ([Audit G1–G2](bc-06ed8156-66d5-584a-9e57-399bed5c6151), [Audit G3–G4](bc-38b87837-be9e-5e07-82e7-45849fcaa56f)) returned empty transcripts — **do not treat as done**. On resume: audit G1→G2→G3→G4 in order (save reports + fix_plan verdicts), then continue G5–G9 with audit after each group.
- [ ] G5–G9 real runs after UTC midnight.
- [ ] EXPERIMENTS rows after audits (draft pending-audit rows noted; correction INVALID row written).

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
