# plan — s02-debug-gate-s

## Freeze
- Status: **reopened for validity repair** (prior Gate 0/1 closeout invalidated by HANDOFF T01–T11)
- Prior freeze (historical): plan merges `c621f86` / `761e3c2`; closeout `02e1f37` — results **not valid as method evidence**
- This plan freeze commit: recorded at start of execution (after prep lands). Until then treat as draft-approved by human brief `c1926d7`.
- Do not edit after freeze. Deviations → `fix_plan.md`.

## Scope
Debug gate on **S** (`debug8` only). Goal is **valid, attributable** results for A01–A46 — not ranking. `val40` / M later.

Sources of truth for groups, expected values, prerequisites, done test: `brief.md`. Agent loop: `orchestration.md`. Issue catalogue and fix order: `context/v1/HANDOFF-technical-issues-stage2.md`.

## Why reopen
Latest real runs (confirmed locally): answer vectors of A13,A15,A16,A18–A23,A26,A41,A43,A46 equal closed book A04 (1/8). Many ablations equal parents. Writer path uses reader `max_tokens=600`; write cache can replay truncated JSON. Ledger rows currently treat these as findings. Stage continues only after prerequisites in the brief land and groups re-run under the orchestration loop.

## Models and budget
| Role | Id |
|---|---|
| Reader | `nvidia/nemotron-3.5-super-vl:free` |
| Writer | dedicated `writer:` block in `configs/base.yaml` (new; not reader) |
| Query | dedicated `query.max_tokens` (new; not derived from reader) |
| Judge | `poolside/laguna-s-2.1:free` |

- Hard cap: 950 real OpenRouter calls per UTC day.
- No silent paid fallback on 429 (HANDOFF T18). Transport/billing fallback only, flagged per row; flagged row fails invariants.
- Cache root after T03: `cache/llm/<setting>/v2/{write,query}/`. Never read pre-T03 `write`/`query` entries for new runs.
- No real API calls until `pytest` is green and `scripts/check_gate.py --fake` passes (HANDOFF §9–10).

## Setting per architecture
| Arch | Setting | Note |
|---|---|---|
| A02 | oracle | Rerun or correct manifest/`setting`; free judge; not mixed into S average |
| A03 | S | SPEC-CHANGE vs catalogue oracle — keep, mark `spec_change_pending` until human confirms (T33) |
| A45 | S | SPEC-CHANGE vs catalogue M — same |
| A01, A04–A44, A46 | S | Default |

Placeholder ablations (if not truly implemented) are skipped by invariants and are not ledger results (T06/T08 option).

## Workstreams (order)

### W0 — Process prep (this commit family)
1. Human brief + orchestration (`c1926d7`) + `spec/PROJECT.md`.
2. Patch `.cursor/rules/spec.mdc` per `spec-mdc-patch.md`.
3. Flatten audit agents to `.cursor/agents/*.md`; drop `goal-reviewer.mdc`.
4. Rewrite this plan; queue HANDOFF work in `fix_plan.md`.

### W1 — Prerequisites (brief; no real API)
Follow HANDOFF recommended groups G1→G6 of issues (T-IDs), not architecture groups:
1. **T32** — `tests/test_invariants.py` + `scripts/check_gate.py` (must **fail** on current pinned/latest results first).
2. **T19, T03** — cache key + validity; bump to `v2`.
3. **T18, T16, T17** — no 429 fallback; real_calls at HTTP layer; honest estimator.
4. **T01, T02, T04, T30, T31** — writer config/parse/stats/raw outputs; CRUD window; no gold into writer.
5. **T05** — remove positional retrieval fallback.
6. **T11, T12** — RRF confidence normalisation; G-SC distinct seeds.
7. **T06–T10** — ablations actually differ, or `placeholder: true`.
8. **T13, T20, T21** — PROXY labels; honest accuracy/recall.
9. **T34** — pin file `results/lme/gate_s02.json`.
10. Remaining brief prerequisites as listed; other T-IDs may land mid-stage (record in `fix_plan.md`).

Gate 0 replay: fake A01–A46, 0 real calls, `writer.jsonl` present for writer archs, `check_gate.py --fake` exits 0.

### W2 — Group loop (architecture G1→G9)
Exact loop in `orchestration.md`:

```
Gate0 fake-all → for G in G1..G9:
  canary (1 q) → check_gate --canary → full debug8 → check_gate
  → audit-experiment-results (BLOCKING) → audit-trajectory
  → CONFIRMED/REFUTED in fix_plan → EXPERIMENTS rows for that group only
→ final audit-experiment-results-all → close
```

- Budget days: non-writers first (G1–G6), then cheap writers (G7), expensive/CRUD (G8–G9).
- Rerun only arches that need it (HANDOFF §11). Label-only PROXY changes (T13/T14) do not force a full 46 rerun.
- Canary families before writers: A15, A18, A13, A22, A41, A40 on question `3d86fd0a`.
- Pin after each group step 4. Story + `leaderboard_latest.csv` read pins only.
- Planted-bug test of `audit-experiment-results` on an unfixed writer run **before** trusting audits (orchestration).

### W3 — Closeout
- T25 correction row(s) in `EXPERIMENTS.md` for invalid prior stage-2 rows; new rows only for audited groups.
- T26 `sets/label_notes.json`; story shows accuracy with/without doubtful gold.
- T22 A02 setting/judge consistency; T23/T24/T28/T29/T37 housekeeping as listed in HANDOFF.
- `audit-trajectory` after G9 says CONTINUE; final all-groups audit saved; `fix_plan.md` clear; `val40` not started.

## Artifacts (additions over prior Gate 1)
Per run folder, as HANDOFF / orchestration inventory:
- `writer.jsonl`, `items/<qid>.jsonl` (T04); `query.jsonl` (T09)
- `manifest`: `writer_model`, `proxies`, `cache_hits`, `prompt_versions`, `setting`, …
- `metrics`: `writer_*`, `accuracy_all`, error split `retrieval_fail` / `reading_fail` (T15)
- Pin: `results/lme/gate_s02.json`
- Gate logs: `results/lme/_gate/<group>-<UTC>.json`
- Audits: `audits/<date>-audit-experiment-results-<Gx>.md`, `…-audit-trajectory-<Gx>.md`

## Story page
Still offline `analysis/story/index.html` from **pinned** runs. Must show PROXY labels, doubtful gold notes, audit paths, and not treat invalid pre-fix runs as the board once pins exist.

## Non-goals (from brief)
No new methods/archs; no `val40`/M; no gold/`sets` edits; no judge prompt/model change; no raising `max_calls` to pass; no silent reuse of pre-v2 write/query cache.
