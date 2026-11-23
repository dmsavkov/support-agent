# plan — s12-reader-fix

Intent: [`brief.md`](brief.md). Constraints: [`orchestration.md`](orchestration.md). Theory: [`method-cards.md`](method-cards.md), [`brainstorm.md`](brainstorm.md).

Do not start scored mini / hard30 / pool120 OpenRouter runs until S0–S2 gates are clean. This file is the step list. It does not change the brief.

## Freeze
- Status: **frozen — execution started 2026-11-23**
- Start commit: `bec0b8755b90ab0c4fb90fbd22dae5860f5f6c0b`
- Human confirmation: chat 2026-11-23 (“planned & prepared … proceed to executing”)

## Diagnosis (checked on branch after master merge, 2026-11-23 ~23:15 UTC)

| ID | Fact | Where |
|---|---|---|
| Stage scaffold | `s12-reader-fix/` has brief + orchestration + method-cards + brainstorm. No `plan.md` / `fix_plan.md` / `audits/` / `checks/` / `artifacts/` until this commit. | OP-1 |
| Sibling stage | `s12-reader-abs/` already shipped Part A mechanics + Ernie mini test + follow-up (PRs #27/#28). **Out of this stage’s scored tables** (ERNIE deferred). Reuse its 0-call artifacts and harness pieces. | reuse |
| Abstention rule | `lme.parse.abstention_rule_label` + wire in `judge_batch` / `runner`. Tests in `tests/test_s12_reader_abs.py`. Rescore artifact at `s12-reader-abs/checks/abstention-rescore.{json,md}` (A72 hard30 16/30 → 11/30). | S0 reuse |
| Gold pack | `analysis/s10/gold_mark.py` emits `gold_pack_status` ALL/PARTIAL/ABSENT. Status dump: `s12-reader-abs/artifacts/gold-pack-status.jsonl`. | S0 reuse |
| A02 dates | `lme.data.overlay_cleaned_dates` + `methods.overlay_s_dates` on A02. Unit tests exist. Leftover CoN-on-A02 only after 0-call re-pack. | S0 reuse |
| Noisy qids | `s12-reader-abs/artifacts/noisy-qids.json` (7 unstable + `gpt4_1e4a8aeb`). | S0 reuse |
| Part B set | `s12-reader-abs/artifacts/partb-set.json`: 23 OVER-ABS ALL-gold + 6 `_abs` guards (29 total). Reuse as mini set (brief OPEN 2). | S4 |
| Replay script | `scripts/s12_reader_abs_replay.py` is Ernie/R0–R3 oriented and writes under `s12-reader-abs/`. Need a **generalized** replay CLI for this stage. | S0 |
| Prompts | `INSTR_ABS_SOFT_V1` = mid strictness. Missing: hard strictness, enum-no-abs, combined, JSON-CALC schema instr, CoN+no-illegal-abs, revised type prompts (TEMP/AGG/KU/PREF without illegal-abs invite). | S0 |
| Reasoning | Harness **disables** OpenRouter reasoning by default (`extra_body.reasoning.enabled: false`). S12-REASON needs an explicit enable + `reasoning.max_tokens` (no `reasoning_effort`). | S0 / OP |
| Routing | `lme/route.py` + A71/A53 YAMLs exist but those YAMLs **retrieve**. Replay-only A71/A53 = instruction overlay on **saved A72 memory**, not `configs/archs/A71.yaml` as a retrieve run. | S5 |
| JSON-CALC | No extract-then-our-code path yet. Must forbid `eval`/`exec` of model text. | S0 |
| Pins | A72 hard30 `20261106_100918`, val40 `20261101_163235`, pool120 `20261105_131455` — all have `prompts.md`. | ok |
| Budget | UTC day `2026-11-23` ledger **710/1000** (s11 Day-3). Remaining 290 < Day-1 plan (~512–546) with 150 reserve. **Wait for UTC `2026-11-24` reset** before S2 real calls. S0–S1 are 0-call and run now. | A10 |
| Caps | `daily_cap` already 1000; soft 750. Need `approvals.json` entry for `2026-11-24` (and `2026-11-25` if Day-2 spills). | S0 |
| s11 clash | s11 closed (PR #26). No interruption risk. | ok |
| Held-out 110 | `confirm150 − val40` = 110. Grep new sets/outputs for 0 hits. | A10 |

## SPEC-CHANGE (proposed defaults; recorded in fix_plan; brief not edited)

1. **Reuse s12-reader-abs Part A.** Do not re-implement abstention rule / gold pack / A02 overlay / noisy qids. Copy or regenerate durable checks into `s12-reader-fix/checks/` and `artifacts/` so this stage is self-contained. Cite sibling paths in the report.
2. **ERNIE / follow-up numbers are prior evidence only.** Never appear in scored s12-reader-fix tables (brief non-goals).
3. **Reasoning control.** Add harness support for `reasoning: {enabled: true, max_tokens: N}` on reader calls when a config/methods flag requests it. Default stays disabled (current behaviour). Cap N in plan: **800** reasoning tokens; reader `max_tokens` stays ≥ 1200 so visible ANSWER survives.
4. **Replay-only routing.** S12-A71 / S12-A53 are replay script modes (oracle label vs `classify_rules`), not retrieve runs of A71/A53 YAML.
5. **Day split vs leftover.** Day-1 real calls start on UTC `2026-11-24` (after reset). Do not burn the 290 leftover on S2 tonight unless the next step + 150 reserve still fits after S2+S3 — it does not for S3, so wait.

## Layout (new / touched)

```
spec/stages/s12-reader-fix/
  brief.md orchestration.md method-cards.md brainstorm.md   # human / already present
  plan.md fix_plan.md
  reader-fix-report.md                                      # final (S7)
  audits/ checks/ artifacts/
scripts/s12_replay.py              # generalized reader-only replay
scripts/s12_rescore.py             # re-point / refresh old-vs-new tables into this stage
scripts/s12_zero_call_analysis.py  # A63 lists / A62 timelines / synthetic routing
scripts/s12_json_calc.py           # deterministic sum / date-diff (no eval)
analysis/s12/                      # optional helpers
lme/prompts.py                     # new INSTR_* + instructions_for hooks
lme/llm.py                         # reasoning enable path
tests/test_s12_reader_fix.py      # rule, gold, no-eval, A02 (extend), reasoning flag
results/lme/_budget/approvals.json # 2026-11-24 (+25 if needed)
```

## Arms (scored only after own real smoke3+debug8 on replay path)

| ID | Family | Prompt / mode | Sets |
|---|---|---|---|
| S12-ABS-CUR | baseline | saved A72 answers, new judge (0 reader) | mini / hard30 / pool120 re-score |
| S12-ABS-CUE | mid abs | `INSTR_ABS_SOFT_V1` (exists) | mini; winner → wave 1 |
| S12-ABS-HARD | hard abs | new `INSTR_ABS_HARD_V1` | mini; winner → wave 1 |
| S12-REASON | reasoning | current + CUE, `reasoning` on | mini only (planned); hard leftover |
| S12-ENUM | enumerate | new enum-no-illegal-abs on saved A72 | hard30 |
| S12-TEMP | temporal | revised TEMP instr on saved A72 | hard30 |
| S12-COMB | stack | winner-abs + enum + temp | hard30 |
| S12-JSON | JSON-CALC | extract JSON → our Python | hard30 (gate: debug8 parse ≤20%) |
| S12-CON | CoN+JSON | CoN + JSON + no-illegal-abs on A72 | hard30 |
| S12-A71 | ORACLE route | gold type → revised type prompt | hard30; tag ORACLE |
| S12-A53 | rule route | only if A71 strict net ≥ +1 | hard30 |
| S12-LW / S12-CON-A02 | leftover | only if reserve ≥ need + 150 | optional |

Reader always `nvidia/nemotron-3.5-super-vl:free`. Judge `nvidia/nemotron-3-ultra-550b-a55b:free`. `LME_ALLOW_PAID=0`.

## Steps

### S0 — 0-request prep (must finish before any real smoke)

1. **Scaffold.** `fix_plan.md`, `audits/`, `checks/`, `artifacts/` under this stage. Freeze start commit.
2. **Import Part A artifacts.** Copy/link: abstention-rescore, noisy-qids, gold-pack-status summary, partb-set → this stage’s `checks/` / `artifacts/`. Re-run `scripts/s12_abstention_rescore.py` (or a thin `s12_rescore.py`) writing into this stage so paths are local.
3. **Prompts.** Add `INSTR_ABS_HARD_V1`, `INSTR_ENUM_V1` (no illegal abs), `INSTR_COMB_V1` builder (or static once winner known — mid default until S4), revised `INSTR_*_NOABS_V1` for TEMP/AGG/KU/PREF, `INSTR_JSON_CALC_V1`, `INSTR_CON_NOABS_V1`. Wire `instructions_for` / replay arm map. Keep `INSTR_ABS_SOFT_V1` as CUE.
4. **Reasoning enable.** `lme/llm.py`: when methods/config request reasoning-on, send `extra_body.reasoning = {enabled: true, max_tokens: 800}`; default path unchanged (disabled). Record flag in run manifest. Unit test: payload shape; no `reasoning_effort`.
5. **JSON-CALC compute.** `scripts/s12_json_calc.py` / `analysis/s12/json_calc.py`: parse JSON list → `sum_amounts` / `date_diff_days`. Refuse `eval`/`exec`. Parse failure → wrong. Unit tests + planted “eval called” plant for mechanics.
6. **Generalized replay CLI.** `scripts/s12_replay.py`:
   - Load saved `<memory>` via `analysis.s10.prompts_extract.load_memories` from pinned A72 run.
   - Args: `--arm`, `--set` (smoke3|debug8|mini|hard30|pool120|qid-list), `--fake` / real, `--reasoning on|off`.
   - Missing context → skip + list (never retrieve).
   - Score with `abstention_rule_label` then judge batch.
   - Tag budget `s12`. Write under `results/lme/S12-<arm>__<set>/<ts>/` (or stage `artifacts/runs/…` — prefer `results/lme/` for harness consistency) + stage ledger `checks/budget-s12.jsonl`.
7. **Sets.** Confirm smoke3/debug8/hard30/pool120 hashes; build `artifacts/mini-set.json` from partb (23+6). Held-out grep = 0 on new set files.
8. **Caps / approvals.** Ensure `approvals.json` has `2026-11-24: 1000` (and `2026-11-25` if Day-2 may spill) after fix_plan approval line.
9. **Planted-bug fixtures** (orchestration §4 mechanics 1–7 + validity 8–11). Save throwaway under `checks/plants/` (0 calls).
10. **Prep gate.** `pytest tests/test_s12_reader_abs.py tests/test_s12_reader_fix.py` green; rescore tables present; approvals written; replay `--fake` smoke3 identity check passes (saved A72 answers match on current prompt). Then S1.

### S1 — 0-call analysis

1. Parse saved A63 hard30 lists: complete vs arithmetic-wrong vs abstain-after-list.
2. Parse saved A62 timelines: arithmetic wrong vs miss.
3. Synthetic routed score: A62 answers on TR qids + A63 on multi-session/count qids vs re-scored A72 (same qids).
4. Write `checks/zero-call-analysis.json` (+ short md). 0 OpenRouter.

### S2 — smoke3 real (~32, cap 50) — **after UTC 2026-11-24 reset**

Eight smoke slots (orchestration §7): (1) identity current, (2) CUE, (3) HARD, (4) REASON-on current, (5) ENUM, (6) COMB (covers TEMP), (7) JSON-CALC, (8) CON+JSON.

Gate: no infra errors; identity match on (1); non-`_abs` abstention scores wrong; missing-context path refuses retrieve.

→ **mechanics audit** (`audit-base`). Block S3 until TRUSTWORTHY / WITH CAVEATS and no open BLOCKING/MAJOR.

If JSON-CALC or reasoning first appear only later, re-fire mechanics for that path.

### S3 — debug8 real (~90, cap 130)

Every config that will be scored on S4 or S5, including S12-TEMP and S12-A71.

Stop on infra. JSON-CALC parse failures > 20% → do not scale JSON-CALC.

### S4 — mini abstention test (~152, cap 200)

Set = mini (23 OVER-ABS ALL + 6 `_abs` guards). Arms: CUR reuse 0 reader; CUE; HARD; REASON-on current; REASON-on CUE (brief OPEN 3).

Report falsifier + guard. Pick mid vs hard for wave 1 (OPEN 5). Drop reasoning arm on smoke/infra failure.

### S5 — wave 1 hard30 (~238–306, cap 320 + A53 50)

Required: no-illegal winner, ENUM, TEMP, COMB, JSON-CALC (if gate ok), CON, A71(ORACLE). A53 only if A71 strict net ≥ +1. Leftover LW / CON-A02 only if reserve ≥ need + 150.

Both boards; ALL-gold reader-only n; dual tables.

**Day-1 stop** before UTC reset if next step would cross day or leave reserve < 150.

### S6 — pool120 survivors (~405, cap 550) — Day 2

≤ 3 arms by OPEN 9. Blind rater on ~25 flips → validity audit (`audit-experiment-results`). Disagreement > 20% → stop → human.

### S7 — report + trajectory close

`reader-fix-report.md` answers Vision 1–4. Trajectory audit. Log EXPERIMENTS / ARCHITECTURE only as brief requires at close.

## Test list (mapped to acceptance)

| Test | Acceptance |
|---|---|
| non-`_abs` abstention → wrong; `_abs` → correct | A1 |
| ALL / PARTIAL / ABSENT gold_pack_status | A2 |
| replay refuses missing context (no retrieve) | A4 |
| JSON-CALC never calls eval/exec; bad parse → wrong | A7 |
| A02 overlay matches cleaned dates on fixtures | A2 / leftover |
| reasoning payload `{enabled:true,max_tokens:800}`; no effort | OPEN 4 |
| held-out 110 absent from mini/hard30/pool120 artifacts | A10 |
| planted-bug file for mechanics+validity plants | orch §4 |

## Budget ledger plan

| UTC day | Steps | Planned | Cap |
|---|---|---|---|
| 2026-11-23 (today) | S0–S1 only | 0 | leftover 290 unused for real |
| 2026-11-24 | S2–S5 | ~512–546 | 1000; stop if reserve < 150 |
| 2026-11-25 | S6–S7 | ~405 | 1000 |

## Success criteria (plan-level)

- [ ] Prep gate green; Part A checks local to this stage
- [ ] Mechanics audit TRUSTWORTHY after first real smoke3
- [ ] Mini + hard30 tables under new judge; A71 ORACLE-tagged
- [ ] Report answers four Vision questions; trajectory closed
- [ ] No paid models; 0 held-out hits; day spend ≤ 1000
