# fix_plan — s02-debug-gate-s

Stage 2 only. Spec: `context/v1/spec.html`. Decision: `context/v1/DECISION-001-dataset-settings.md`. Issues: `context/v1/HANDOFF-technical-issues-stage2.md`. Brief/orchestration: this folder (human commit `c1926d7`).

## Prior Gate 1 (historical — INVALID as method evidence)
1. [done] Phase A. S file, setting on config/manifest/cache, free judge, A02 free rejudge, daily cap.
2. [done] Phase B. Gate 0 fake A01–A46.
3. [done] Phase C. Real debug8/S for A01, A03–A46; A02 oracle + rejudge; A26/A43/A44 closeout.
4. [done] Phase D. Story page.
5. [done] Reorg to `spec/`; deleted unreliable analyst/planner STATUS files.
6. [done] B-CRUD `batch: true` after A43 max_calls 400.
7. [open→superseded] Those real runs are **not attributable** (HANDOFF T01–T11). Do not log new method claims from them. T25 correction row after validity rerun.

SPEC-CHANGE? open, accepted for this stage pending human confirm (T33):
- A03 on S (catalogue: oracle).
- A45 on S (catalogue: M).

## Validity repair queue (from brief prerequisites + HANDOFF order)

### Prep (process)
- [done] P1 Rewrite `plan.md` for validity gate / G1–G9 loop.
- [done] P2 Apply `spec-mdc-patch.md` to `.cursor/rules/spec.mdc`.
- [done] P3 Flatten `.cursor/agents/audit/*` → `.cursor/agents/*.md`; fix extension paths; drop `goal-reviewer.mdc`.
- [done] P4 Update `spec/ARCHITECTURE.md` for writer/cache/audit paths.
- [done] P5 Freeze recorded in `plan.md` at prep commit `2dc948e`. Next: W1. **No OpenRouter calls until W1 fake gate is green.**

### W1 code prerequisites (no real API until fake gate green)
- [ ] T32 invariant tests + `scripts/check_gate.py` (must fail on current results first).
- [ ] T19 cache key (`prompt_version`, `cache_schema: 2`, setting in blob).
- [ ] T03 cache only valid write/query; root `cache/llm/<setting>/v2/`; do not delete old cache.
- [ ] T18 remove 429 from fallbackable; flag fallbacks.
- [ ] T16 count real calls at HTTP; `cache_hits` in manifest.
- [ ] T17 estimator from fake write counts / true plan (±10%).
- [ ] T01 writer block in base.yaml + runner wiring; manifest writer fields.
- [ ] T02 WriteStats; `writer_failed` when parse_fail high or items empty.
- [ ] T04 `writer.jsonl` + `items/<qid>.jsonl`.
- [ ] T30 CRUD/reflect beyond first 40 (SPEC-CHANGE note when chosen).
- [ ] T31 remove gold session ids from writer entry.
- [ ] T05 no positional retrieval fallback; `retrieval_empty` flag.
- [ ] T11 RRF confidence normalisation for A41.
- [ ] T12 G-SC per-sample seeds + store samples.
- [ ] T06–T10 ablations differ or `placeholder: true` (A09, A36 recite false, A24 tree or placeholder, A28 query logging, A14 after writer fix).
- [ ] T13 PROXY labels in manifest.
- [ ] T20 `accuracy_all`; T21 recall null for F-FULL/ORACLE/NONE.
- [ ] T34 pin file `results/lme/gate_s02.json`.
- [ ] Gate 0 fake A01–A46 + `check_gate.py --fake` exits 0.

### W2 group loop (real API — after W1)
- [ ] Planted-bug audit on unfixed writer evidence (or fixture) before trusting auditors.
- [ ] G1…G9 per `orchestration.md` (canary → invariants → full → audit → trajectory → verdicts → ledger).
- [ ] Budget: G1–G6 day-first; G7 cheap writers; G8–G9 expensive last.

### W3 closeout
- [ ] T25 EXPERIMENTS correction row `stage2-S-debug8-INVALID` (+ new audited group rows only).
- [ ] T22 A02 setting/judge; T23 leaderboard_latest; T24 orphan; T26 label_notes; T28/T29 fields; T15 error split; T37 leftovers **after human confirms delete**.
- [ ] Final all-groups audit; trajectory CONTINUE; done test.

## Audit processing
(no `audit-*` reports under `audits/` yet)

## Human asks before acting
- T14: optional real local embedder (new dependency) — **ask before adding**.
- T37: delete `project-intelligence/v1/` and nested `.cursor/.cursor/` — **ask before delete** (nested `.cursor/.cursor` exists today).
- T08: implement RAPTOR tree vs mark A24 `placeholder` — default in execution: **placeholder** unless brief must-have forces tree (attribution: do not claim tree). Prefer placeholder to fake a tree.
- T06: A09 placeholder vs `k: 10` — default **`k: 10`** so it is a real ablation unless cost blocks.
