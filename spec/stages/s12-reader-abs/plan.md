# s12-reader-abs — plan (mini stage)

**Goal.** Fix abstention scoring mechanics; measure whether a prompt (and/or free Ernie reader) converts OVER-ABS failures on **saved** A72 contexts without new retrieval.

**Budget.** ≤ **200** OpenRouter requests total (reader + judge). Soft day 750 / hard 950 still apply. `LME_ALLOW_PAID=0`. Real **smoke3** first; **stop on any infra error**.

**Pins (reuse s10).**
- A72 hard30: `results/lme/A72/20261106_100918` (16/30 screen)
- A72 val40: `results/lme/A72/20261101_163235`
- A72 pool120: `results/lme/A72/20261105_131455`
- All s10 hard30 arms under `analysis/s10/pins.py` HARD30
- OVER-ABS qids: unique qids from `artifacts/report-full-coded-index.json` primary=OVER-ABS where gold pack is ALL (after A2)
- Unstable: `checks/a72-instability.json` + explicit `gpt4_1e4a8aeb`
- Models: reader default Nemotron free; R2/R3 `baidu/ernie-5.5-flash-preview:free`; judge Ultra free

## Part A — mechanical (0 requests)

| # | Work | Deliverable |
|---|---|---|
| A1 | Deterministic pre-judge: abstention correct **iff** `qid.endswith("_abs")`; else abstention → wrong. Wire into runner/batching; script re-scores saved predictions | `checks/abstention-rescore.json` old vs new acc per arm |
| A2 | Gold pack status `ALL` / `PARTIAL` / `ABSENT` (all / some / none of answer-bearing spans in packed memory) beside any-hit `GOLD_PRESENT` | `analysis/s10/gold_mark.py` + card field `gold_pack_status`; rebuild index locally |
| A3 | A02/oracle packing: overlay session + question dates from cleaned S `haystack_dates` / `question_date` by session id | code + unit tests; **no A02 re-run** |
| A4 | Flag `gpt4_1e4a8aeb` + A72-unstable qids as noisy; dual verdict tables | `artifacts/noisy-qids.json`; rescore/verdict with/without |
| A5 | Mechanics plant: non-`_abs` abstention must score wrong | planted case in s12 mechanics check / extend plant script |

## Part B — abstention mini test (reader-only replay)

**Set.**
- OVER-ABS: each qid with an s10 OVER-ABS row and `gold_pack_status=ALL` on the A72 saved context (~25 qids target; drop PARTIAL/ABSENT).
- Guard: all `_abs` qids in hard30 ∪ pool120.

**Contexts.** Replay from A72 `prompts.md` / card `context_text` only — no retrieval, no history rebuild.

**Prompt (R1/R3).** Abstain only if memory has nothing relevant; never abstain on preference questions (use stated preferences); if any relevant fact/addend is found, answer with it.

**Arms (same contexts, same judge + A1 rule).**
| Arm | Reader | Prompt |
|---|---|---|
| R0 | saved A72 outputs | current (reuse; 0 calls if identical) |
| R1 | Nemotron free | new |
| R2 | Ernie free | current |
| R3 | Ernie free | new |

**Smoke.** Real smoke3 (3 qids) through R1 path before full set; abort on infra.

**Report.** Per arm: correct / wrong-answer / abstained on OVER-ABS set; correct-abstain vs over-answer on `_abs` guard. Every flip vs R0 with question, gold, answer. **Falsifier:** if R1 abstentions mostly become WRONG (not correct), say the prompt only hid reading failures.

## Audits / stop
1. Mechanics check including planted non-`_abs` abstention.
2. One results audit on B numbers + quote sample.
3. Stop. No further arms.

## Non-goals
New retrieval, A02 re-run, paid models, held-out 110, M-set.

## Order
plan → A1–A5 → smoke3 → B → results audit → stop.
