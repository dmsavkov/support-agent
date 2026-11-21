# plan — s11-m-eval

Intent: [`brief.md`](brief.md). Constraints: [`orchestration.md`](orchestration.md). Theory: [`method-cards.md`](method-cards.md). Cost numbers: [`m-eval-cost-inventory.md`](m-eval-cost-inventory.md) (reconstructed from orchestration; see SPEC-CHANGE-2).

Do not start scored `m_union61` OpenRouter runs until S0–S2 gates are clean. This file is the step list. It does not change the brief.

## Freeze
- Status: **frozen — execution started 2026-11-21**
- Start commit: set on the first execution commit of this stage
- Human confirmation: chat 2026-11-21 (“planned & prepared … proceed to executing”)

## Diagnosis (checked on master `e19a163`, 2026-11-21 ~19:17 MSK)

| ID | Fact | Where |
|---|---|---|
| Folder name | Brief OPEN-1 / header say `s11-m-eval/`. Commit `e19a163` landed files under `s11-m-expensive/`. | OP-1 (renamed) |
| Cost inventory | Brief cites `m-eval-cost-inventory.md`; file was not in the commit. Orchestration §7 already has the step estimates. | SPEC-CHANGE-2 |
| Scaffold | Stage had brief + orchestration + method-cards only. No `plan.md`, `fix_plan.md`, `audits/`, `checks/`. | this commit |
| M source | `data/longmemeval_m_cleaned.json` absent on VM. Expected sha256 `9d79e5524794a2e6900a3aa9cb7d9152c5a3e8319c9a87c25494ba1eacee495f` (s05 `original-hashes.json`). Download from HF cleaned release. | P0 |
| M benches | `sets/m_{smoke3,debug8,val40}.json` exist (val40 ≡ S val40). `data/bench/m_*` gitignored and absent here. No `m_union61` / `m_hard30` sets or benches. | S0 |
| `lock_clean_ids` | Raises on duplicate raw session ids. M rows have 1–5 content-equal dups. `to_pair` already assigns per-position `sNNN`. | S0 / A6 |
| dense_backend | 34 legacy retrieve configs refuse validation (list in inventory). Tier A scored arms already have it except A05 (BM25, exempt). A18 lacks it (needed for A18-pre). | S0 |
| Day budget | `daily_cap` 950, `soft_cap` 750. Today UTC `2026-11-21` already has 107 s10 calls. Need cap 1000 + approvals for both UTC dates. Reset 03:00 MSK. | S0 / A7 |
| A72-M canary | `results/lme/A72__m_smoke3/20261031_160249` real, n=1, 2 calls — retrieval path already worked once on M. | baseline |
| `pre` | Not implemented. New YAMLs + write-time top-P filter. | S0 / S3 |
| Packed context | Runner writes `prompts.md` + `predictions.jsonl.reader_raw`. A4 requires both for every scored qid — verify before union61; add per-qid dumps only if missing. | S1+ |
| ARCHITECTURE | Still lists s10 as current stage; hard cap 950. | close / SPEC-CHANGE-3 note |

## SPEC-CHANGE (proposed defaults; recorded in fix_plan; brief not edited)

1. **Folder path.** Canonical stage path is `spec/stages/s11-m-eval/` (brief OPEN-1). `s11-m-expensive` was a landing-name mismatch.
2. **Cost inventory.** Reconstruct `m-eval-cost-inventory.md` from orchestration §7 + brief Expected values. No new invented request counts. If Dmitry later supplies the original file, replace and diff.
3. **Hard day cap.** Raise `configs/base.yaml` `budget.daily_cap` from 950 → 1000 for this stage (brief A7). Soft cap stays 750. Update `spec/ARCHITECTURE.md` at Log/Close (not mid-run).
4. **`lock_clean_ids` on M.** Position-based public/write indexes (same order key as `to_pair`); do not raise on duplicate raw ids. Content-equal duplicates keep both positions (writers may re-see equal content). Retrieval-only path unchanged.
5. **A22-pre.** Skip unless the session-list hook is a ≤20-line filter reuse of the shared `pre` helper (brief OPEN-5). Default: skip; note gap in report.
6. **A77.** Defer on Day 2 (brief OPEN-4). Keep only with an explicit `fix_plan.md` line.
7. **Second rater.** Default: second Cursor subagent, 0 OpenRouter (brief OPEN-7).

## Layout (new / touched)

```
spec/stages/s11-m-eval/
  brief.md              # human-owned (do not edit)
  method-cards.md       # pre theory + path index
  orchestration.md
  plan.md               # this file (frozen)
  fix_plan.md
  m-eval-cost-inventory.md
  m-eval-report.md      # final
  audits/
  checks/               # set hashes, EVREC tables, gate logs, budget tags
  artifacts/            # M cards, coded rows, matrices (reuse s10 shapes)
analysis/s11/           # optional helpers (EVREC@P, pre filter, report)
scripts/s11_*.py        # thin CLIs
configs/base.yaml       # daily_cap 1000
configs/archs/          # dense_backend on 34 legacy; new *-pre YAMLs
sets/m_union61.json
sets/m_hard30.json
data/bench/m_{smoke3,debug8,val40,hard30,union61}.json   # gitignored
lme/data.py             # lock_clean_ids fix
lme/write.py or pipeline.py  # pre top-P filter hook
```

## Arm tiers (scored only after own real gate)

| Tier | Arms | Gate before score |
|---|---|---|
| Baseline | A72 | smoke3+debug8 on M |
| Day-1 cheap | A82, A75, A81 | each: smoke3+debug8, then union61 with A72 |
| Day-2 Tier A (no A77) | A05, A47, A48, A74, A62, A63, A64, A30 | each: smoke3+debug8 → union61 |
| Expensive native | A61, A59, A22 | smoke1 on qid `3d86fd0a` only (cost claims; **not** in 61-q table) |
| `pre` | A61-pre, A59-pre; A18-pre if leftover ≥ 501 | smoke1 → debug8 of `pre`; scale only if > A72 on those 8 |
| Tier B leftover | A50, A78, A76 | after `pre` debug8 priority |
| Out | A01/A03, native A18 61-q, Tier C, held-out 110 | — |

M configs for scored/smoke runs: either dedicated `A72__m_*.yaml` style overlays (`data.setting: m`, `history_path` / set pointing at M benches) or CLI overrides that keep the same reader/judge as S A72. Reader prompt ids must match the S A72 used in the S-vs-M table (`INSTR_DIRECT_V1` / `READER_USER_TEMPLATE_V1` unless the pinned S run says otherwise).

## Steps

### S0 — 0-request prep (must finish before any real smoke)

1. **P0 dataset.** Download `data/longmemeval_m_cleaned.json`; verify sha256 = `9d79e552…`. Record in `checks/data-sha.txt`. Refuse to continue if mismatch → human.
2. **Sets.** Build deterministic:
   - `sets/m_hard30.json` = `sets/lme-hard30.json` (same 30 ids, same order).
   - `sets/m_union61.json` = `val40` order, then `hard30` ids not in val40 (61 ids; 9 overlap once).
   - Confirm `m_val40` / `m_smoke3` / `m_debug8` unchanged and byte-equal to S twins where claimed.
   - Held-out grep: 0 hits of confirm150−val40 in any new set.
   - Build each set twice; byte-identical.
3. **Benches.** Script `scripts/s11_build_m_benches.py`: subset M source by set order → `data/bench/m_{smoke3,debug8,val40,hard30,union61}.json`. Run twice; byte-identical. Do **not** call `lock_clean_ids` inside the extract (raw M rows).
4. **`lock_clean_ids` fix.** Position-based indexes; unit test with a fixture that has a duplicate raw id (contents equal). Existing S robustness tests must still pass.
5. **dense_backend.** Set `methods.dense_backend: fastembed` on all 34 legacy retrieve YAMLs that currently refuse (including A18). Do not change method intent otherwise.
6. **Caps / approvals.** `daily_cap: 1000`. Write `approvals.json` entries for UTC `2026-11-21` and `2026-11-22` (and `2026-11-23` if runs spill) at 1000 after a `fix_plan.md` approval line. Tag all s11 calls `s11`.
7. **EVREC@P (0 calls).** Hybrid A72-style index on `m_union61` (and debug8) at P ∈ {20, 50, 100}: any-gold / all-gold. Write `checks/evrec-m-union61.json`. Apply brief stop before write spend if P=50 fails thresholds.
8. **Embedding prewarm + `estimate_calls`.** Dry-run estimates for smoke1 / debug8 / union61 of every scheduled arm with `n_sessions≈500` (or measured). Save `checks/estimate-calls.json`.
9. **`pre` hook + YAMLs.** Shared filter: at write time, retrieve top-P≈50 hybrid sessions, restrict writer input to that slice; read path unchanged. New configs `A59-pre.yaml`, `A61-pre.yaml`, `A18-pre.yaml` with distinct `arch` ids, `methods.pre_top_p: 50`, manifest/prediction text saying "question-aware write". Unit tests: filter returns ≤P sessions; gold-below-P is detectable. A22-pre only if hook reuse is trivial (SPEC-CHANGE-5).
10. **Planted-bug fixtures** for mechanics + validity (orchestration §4). No API calls.
11. **Prep gate.** Tests green; EVREC table exists; approvals written; M sha recorded. Then S1.

### S1 — smoke3 real A72 + A82 (~8, cap 16)

1. Real `setting=m` smoke3 for A72 and A82.
2. Assert: no infra errors; packed context present; `reader_raw` present; resume safe.
3. Mechanics planted-bug test → fresh `audit-base` mechanics audit. Cap 3 rounds.

### S2 — debug8 real A72 + A82 (~18, cap 30)

1. Real debug8 both arms.
2. Plausibility vs S (do not overclaim). Stop on infra failure.

### S3 — expensive smoke1 (~437, cap 650)

Order: A61, A59, A22, A18-pre on qid `3d86fd0a` (or the smoke1 set that contains it).
1. After first writer/`pre` path: second mechanics audit.
2. Cost gate: ledger vs estimate; if >1.5× or parse/truncation blow-up → no native debug8; switch to `pre` or stop → human.
3. These rows are **cost evidence only**, never 61-q accuracy rows.

### S4 — Day 1 scored

1. smoke3+debug8 of A75, A81 (~26).
2. union61 A72, A82, A75, A81 (~276) with batch judge 8.
3. Stop before 03:00 MSK if the next run would cross the UTC day without reserve ≥150.

### S5 — Day 2 Tier A (A77 deferred)

For each remaining Tier A arm: smoke3+debug8 → union61 if clean.
Planned ~728 without A77. Validity audit after judging.

### S6 — leftover

1. `pre` debug8: A61-pre, A59-pre; A18-pre only if remaining ≥ 501.
2. Scale a `pre` family only if debug8 accuracy > A72 on the same 8 ids **and** EVREC@P passed.
3. Then Tier B A50, A78, A76 if leftover remains.

### S7 — M error cards + report

1. Build M failure cards via s10 pipeline (reuse `scripts/s10_*.py` / `analysis/s10/`); deep-code A72 and A82 union61 failures; light-code unique losses of other scored arms.
2. Blind coders (~12/batch); quality audit per wave.
3. Optional Ultra spot-check ≤40 from leftover on S→M flips / lenient-match suspects.
4. Write `m-eval-report.md` answering the four Vision questions; trajectory close audit.

## Tests ↔ acceptance

| Test | Acceptance |
|---|---|
| Set/bench double-build identical; 61 ids; 9 overlap once; held-out grep 0 | Done 1, A12 |
| A72-M reader/judge match S A72 in comparison table; contexts+raw present | A3, A4, Done 2 |
| Every scored arm has clean smoke3+debug8 log (expensive: smoke1 only, not in 61 table) | A1, A2, Done 3 |
| EVREC@P table; `*-pre` naming; EVREC never in accuracy table | A5, Done 4 |
| Writer smoke1 after lock fix, or report says writers skipped + why | A6, Done 5 |
| Cost table ledger vs estimate | A11, Done 6 |
| Report covers Vision 1–4; question vs arm counts separate | A8–A10, Done 7 |
| Budget ≤1000/UTC day; tag s11; no paid | A7, A12, Done 8–9 |
| Audits saved with sha256; no open BLOCKING/MAJOR | Done 10 |

## Budget (OpenRouter free only)

See `orchestration.md` §7 and `m-eval-cost-inventory.md`. Plan ≤800/day; hard 1000; stop if next 2/q union61 would leave reserve <150. Reader `nemotron-3.5-super-vl:free`; judge `nemotron-3-ultra-550b-a55b:free`. `LME_ALLOW_PAID=0`.

## Out of this plan

Reader-prompt fixes, legal track, held-out 110 scoring, native 61-q expensive evals, A01/A03 on M, cache-key changes, METHODS-v0.2 rewrite, editing `brief.md` without SPEC-CHANGE approval.
