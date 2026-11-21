# plan — s10-error-analysis

Intent: [`brief.md`](brief.md). Constraints: [`orchestration.md`](orchestration.md). Cards: [`../../../context/v3/method-cards.md`](../../../context/v3/method-cards.md) (SSOT; see SPEC-CHANGE-1).

Do not start OpenRouter calls or coder waves until P0–P2 are done and this plan is human-approved. This file is the step list. It does not change the brief.

## Freeze
- Status: **frozen — execution started 2026-11-21**
- Start commit: set on the first execution commit of this stage
- Human confirmation: chat 2026-11-21 (“that's good enough. do it.”); SPEC-CHANGE-1..4 accepted as plan defaults

## Diagnosis (checked on master `d2d0704`, 2026-11-21)

| ID | Fact | Where |
|---|---|---|
| Cards path | Brief says `method-cards.md` in the stage folder. The committed file is `context/v3/method-cards.md` only. | SPEC-CHANGE-1 |
| Scaffold | Stage has `brief.md` + `orchestration.md` only. No `plan.md`, `fix_plan.md`, `audits/`, `checks/`. | this commit |
| `.cursor` | Submodule at `dddbbef`; agents `audit-base`, `audit-experiment-results`, `audit-trajectory` match ARCHITECTURE. Cloud VMs must `git submodule update --init .cursor`. | `.gitmodules` |
| `data/` | `data/longmemeval_s_cleaned.json` is gitignored and **absent** on this VM. Card gold-turn marking needs it (or a documented fallback). | P0 |
| Pins | 25 full hard30 real runs (n=30) exist; 7 canary folders (n=1) must be excluded. Two A72 hard30 runs both 16/30. | P1 |
| A72 “10→16” | Meta `a72_baseline.correct=10` is the **construction projection** (`sets/lme-hard30.meta.json`). The two hard30 re-runs (`20261105_153035`, `20261106_100918`) have **0 judge flips** (29/30 same answers). | SPEC-CHANGE-2 |
| Official judge | `get_anscheck_prompt` is yes/no only. Spot-check with rationale needs a **separate** prompt id; do not edit `JUDGE_PROMPT_V`. | P3 / S2 |
| Context text | `predictions.jsonl` stores ids, not text. Each run’s `prompts.md` holds the assembled reader memory (ids remapped `sNNN`). Rebuild must use `reader_context_ids` + dataset, cross-check vs `prompts.md`. | S1 |
| Id spaces | Gold `evidence_ids` are original ids; reader sees remapped `s0NN`. Planted-bug #1 targets off-by-one remaps. | S1 |
| Spot-check load | Discordant rows vs A72 for A02/A82/A01/A03/A62/A59/A75/A63 ≈ **75** (under cap 80). | S2 |
| Fail rows | ~424 failing (question, arm) rows on the pinned hard30 set if every failure is carded; deep scope is much smaller (OPEN-1). | S1 / S3 |
| Held-out | `confirm150 − val40` = 110; ∩ hard30 = 0; ∩ pool120 = 0. Never load that id list into card sets. | A10 / plant 4 |
| Val40 A72 | Three real runs: `20261101_163235` 31/40; noise pair `20261105_133045` / `134602` both 30/40, 0 flips between them, 1 flip vs 31/40. | P1 |
| Pool120 | One A72 real: `20261105_131455` 71/120. | P1 |
| A04 | Closed-book floor: do not deep-code failures; only check the 1 correct row (brief / orchestration). | S3 |
| Analysis helper | Repo has `analysis/` (leaderboard etc.) but **not** an s10 failure-card builder. New code under `analysis/s10/` (or `scripts/s10_*`). | S1 |

## SPEC-CHANGE (proposed, not applied to brief.md)

1. **Cards path.** SSOT = `context/v3/method-cards.md`. Stage does **not** copy the file (keeps coder inventory away from expectations). Orchestration / plan / taxonomist / verdict steps link there. Update the brief header line that says “same folder”.
2. **A72 instability.** Redefine Option 11 / A5 “run-to-run flip” as: (a) construction baseline labels vs canonical hard30 A72 labels on the 30 ids; (b) pool120 ∩ hard30 label flips (`20261105_131455` vs hard30); (c) answer-text diffs between the two hard30 A72 runs when the judge agrees. Do **not** claim two hard30 answer runs flipped 10→16.
3. **Canonical A72 hard30.** Pin `results/lme/A72/20261106_100918` as the comparison baseline (matches G2 + explore). Keep `20261105_153035` only for instability (c).
4. **Dataset gate.** P0 must place `data/longmemeval_s_cleaned.json` (sha recorded) before S1. Fallback if blocked: mark gold by `evidence_ids` ∩ context from `prompts.md` only; `GOLD ABSENT` quotes skipped; note degraded A2 in `fix_plan.md` and stop → human if EPW auto-locate rate < 50 %.

## Frozen run pins (do not redraw)

Hash of hard30 ids: `19457d1e27a623c6` (`sets/lme-hard30.json`).

### hard30 — canonical full runs (n=30, mode=real, git_dirty=false)

| Arm | Folder | Acc | Role |
|---|---|---:|---|
| A72 | `results/lme/A72/20261106_100918` | 16/30 | **baseline** |
| A72 | `results/lme/A72/20261105_153035` | 16/30 | instability twin only |
| A62 | `results/lme/A62/20261105_153352` | 17/30 | deep / spot |
| A63 | `results/lme/A63/20261105_153805` | 11/30 | deep-scope light + spot |
| A38 | `results/lme/A38/20261105_154246` | 11/30 | light |
| A41 | `results/lme/A41/20261105_154631` | 10/30 | light |
| A64 | `results/lme/A64/20261105_155056` | 12/30 | light |
| A80 | `results/lme/A80/20261105_155453` | 9/30 | light |
| A79 | `results/lme/A79/20261105_160149` | 10/30 | light |
| A75 | `results/lme/A75/20261106_101245` | 14/30 | light + spot |
| A76 | `results/lme/A76/20261106_101612` | 15/30 | light |
| A47 | `results/lme/A47/20261106_102151` | 12/30 | light |
| A77 | `results/lme/A77/20261106_102511` | 15/30 | light |
| A78 | `results/lme/A78/20261106_103027` | 14/30 | light |
| A73 | `results/lme/A73/20261106_103556` | 10/30 | light |
| A59 | `results/lme/A59/20261106_103913` | 17/30 | deep / spot |
| A01 | `results/lme/A01/20261107_105746` | 14/30 | deep / spot |
| A02 | `results/lme/A02/20261107_110429` | 18/30 | deep / spot |
| A03 | `results/lme/A03/20261107_110717` | 16/30 | deep / spot |
| A04 | `results/lme/A04/20261107_111405` | 1/30 | sanity only |
| A48 | `results/lme/A48/20261107_111629` | 12/30 | light |
| A50 | `results/lme/A50/20261107_111944` | 13/30 | light |
| A81 | `results/lme/A81/20261107_113423` | 14/30 | light |
| A82 | `results/lme/A82/20261107_113702` | 18/30 | deep / spot |
| A74 | `results/lme/A74/20261107_114548` | 14/30 | light |
| A61 | `results/lme/A61/20261107_114847` | 13/30 | light |

Exclude every `n=1` canary under the same arch folders.

### Other sets

| Set | Arm | Folder | Acc |
|---|---|---|---:|
| val40 | A72 | `results/lme/A72/20261101_163235` | 31/40 |
| val40 noise | A72 | `20261105_133045`, `20261105_134602` | 30/40 each (instability only) |
| pool120 | A72 | `results/lme/A72/20261105_131455` | 71/120 |

## Layout (new)

```
analysis/s10/
  __init__.py
  inventory.py          # discover + validate pins; refuse held-out ids
  cards.py              # build failure cards (0 LLM)
  gold_mark.py          # has_answer spans + evidence_id fallback
  context_rebuild.py    # ids → text; cross-check prompts.md
  judge_spotcheck.py    # single-qid re-judge + rationale (separate prompt)
  second_rater.py       # Ultra free category rate on 25 rows
  taxonomy_io.py        # load/save open codes, categories, mappings
  verdicts.py           # card→category map + brief verdict rule
  counts.py             # question-level vs arm-level
  packet.py             # human review packet
  report.py             # errors-report.md
  planted_bugs.py       # throwaway plants for auditor tests
scripts/s10_*.py        # thin CLIs wrapping analysis/s10
spec/stages/s10-error-analysis/
  checks/               # machine outputs (inventory, card hashes, κ, ledger tags)
  audits/               # auditor reports
  artifacts/            # cards/, coded/, taxonomy/, verdicts/, packet/  (git-tracked summaries; large card bodies ok if needed)
  errors-report.md      # final
  fix_plan.md
  plan.md
```

## Card schema (plan territory)

One JSON object per failing `(question_id, arm, set)` row (and selected A04 correct check). Required fields:

| Field | Source |
|---|---|
| `qid`, `arm`, `set`, `run_dir` | inventory |
| `auto_failure_class` | `predictions.jsonl` / `failure_class()` |
| `a72_stable` | instability table (bool + reason codes) |
| `question`, `question_date`, `question_type`, `gold` | predictions |
| `reader_raw`, `answer`, `judge_label`, `judge_raw` | predictions |
| `reader_context_ids`, `reader_context_ids_remapped`, `ranked_session_ids`, `evidence_ids` | predictions |
| `context_text` | rebuild; sessions in reader order; remapped headers |
| `gold_spans[]` | `{session_id, remapped_id, date, quote, has_answer}` or `GOLD ABSENT` + rank |
| `context_hash`, `card_hash` | sha256 of normalised card body |
| `spotcheck` | filled after S2: `{label, rationale, agrees_batched}` |
| `coded` | filled after S3: open text, failing_step, evidence_quotes[], confidence, depth, flags |

Light vs deep forms follow the brief Inspection depth standard. Identical `(context_hash, reader_raw hash)` across arms → link, do not re-code.

## Steps

### P0 — dataset on disk (0 OpenRouter)

1. Place `data/longmemeval_s_cleaned.json` (and oracle if needed for tools) locally. Record sha256 in `checks/data-sha.txt`.
2. Smoke: `load_rows` returns every hard30 / val40 / pool120 id; `data_sha256` matches manifests that cite `d6f21ea9…` (or record the live sha and stop → human if it diverges from s09 manifests).
3. If data cannot be obtained this session: apply SPEC-CHANGE-4 fallback and stop → human before S1 gold claims.

### P1 — inventory + pin lock (0 calls)

1. Write `checks/run-inventory.json`: every pin above, metrics `n`/`n_correct`/`failure_class_counts`, git_sha, set path, set hash, and exclude canaries.
2. Assert card-eligible failure counts match `metrics.json` per run.
3. Build `checks/a72-instability.json`: construction-vs-hard30 flips; pool120∩hard30 flips; hard30 twin answer diffs; val40 31-vs-30 flip id(s).
4. Build held-out id list in memory only for greps; never write held-out ids into card artifacts. Test: inventory paths ∩ held-out = ∅.
5. Commit inventory.

### P2 — scaffolding commit

`audits/`, `checks/`, `artifacts/` placeholders; budget tag `s10` documented in `fix_plan.md`. Freeze start commit in this plan header.

### S1 — card build (0 calls) → planted bugs → mechanics audit

1. Implement `analysis/s10/cards.py` + CLI. For each in-scope failing row: rebuild context, mark gold, attach auto class, write card file.
2. Scope for **files**: all hard30 failing rows of pinned arms (except A04 failures); A72 val40 failures; A72 pool120 failures (light later). Deep/light coding scope is OPEN-1 (applied at S3).
3. Determinism: run twice; `diff -rq` empty; per-run failure count = `metrics.json`.
4. Planted-bug test (orchestration §4 plants 1–4) on a throwaway copy → `audits/<date>-planted-bug-test.md`.
5. Fresh `audit-base` mechanics audit; fix loop cap 3.

### S2 — judge spot-check (≤ 80 Ultra free calls; parallel with S3 wave 1)

1. New prompt `s10-spotcheck-rationale@1`: official anscheck text **plus** “then one short rationale”; parse yes/no **and** rationale. Log under role `judge`, ledger tag `s10`, separate from `JUDGE_PROMPT_V`.
2. Targets: (a) construction/pool instability rows on hard30 A72; (b) every discordant row vs baseline A72 for A02, A82, A01, A03, A62, A59, A75, A63.
3. Map by `question_id` only. Write `checks/judge-spotcheck.jsonl`. Disagreement rate vs batched judge; stop if > 30 %.
4. Merge rationales into cards before S4.

### S3 / S3' — open coding (Cursor subagents, 0 OpenRouter)

1. Wave 1 deep (default OPEN-1): A72/A02/A82/A01 hard30 failures + A72 val40 failures + pool120 non-hard30 EPW. Batch ~12, group by question. Blind to method-cards.
2. Quality audit w1 (planted bugs 5–7 first). Pass ≤ 2/10 unsupported.
3. Taxonomist → 5–10 categories; map wave-1 rows.
4. Wave 2 light: remaining win/loss rows of other s09 arms; A72 pool120 remainder per OPEN-4. Recode to final categories.
5. Quality audit w2.
6. Rows where both arm and A72 fail: list, do not code (unless arm is deep-coded). A04: check the 1 correct row only.

### S5 — second rater (≤ 30 Ultra free)

25 coded rows, not judge-disputed. Cohen’s κ on primary category. Stop if κ < 0.4 after one redefinition.

### S6 — card→category mapping (0 calls)

Commit `artifacts/card-to-category.json` **before** any verdict file. Map seed codes from method-cards “Should fix” onto final category names.

### S7 — verdicts (0 calls) → results audit

Apply brief verdict rule; exclude unstable / JUDGE / GOLD from W/L. Write `artifacts/card-verdicts.json` + table. Results audit.

### S8 — human packet

~20 cards stratified per A8 → `artifacts/human-packet.md`.

### S9 — `errors-report.md` → trajectory audit → Dmitry review → revision

Conclusion-first; every number traces to `checks/` or `artifacts/`; Implications for reader solutions and M; screen caveat on hard30.

## Tests ↔ acceptance

| Test | Acceptance |
|---|---|
| Two card builds identical; counts = metrics | A1 |
| ≥ 5 cards: rebuilt context == prompts.md memory block; gold marks vs has_answer | A2 |
| Coded row schema includes 7 inspection fields or UNRESOLVED | A3 |
| Quality sample script + auditor | A4 |
| Spot-check file keyed by qid; required arms covered | A5 |
| Taxonomy 5–10; counts sum; dual level | A6 |
| 24 verdicts; mapping commit older than verdicts | A7 |
| Packet stratification checklist | A8 |
| Report links + Implications section | A9 |
| Budget ledger tag `s10`; grep held-out ids = 0; no `read` role | A10 |
| Coder handoffs omit method-cards path | A11 |

## Budget

| Step | Cap |
|---|---:|
| S2 spot-check | 80 |
| S5 second rater | 30 |
| Reserve | 40 |
| **Stage hard** | **300** (target 150) |

Day soft cap 750 shared; do not spend > 150 s10 calls on one UTC day without a `fix_plan.md` line. Free models only; no paid; no reader answer runs.

## Out of this plan

New answer runs, new methods, legal error analysis, held-out 110 scoring, M evaluation runs, editing `brief.md` without SPEC-CHANGE approval.
