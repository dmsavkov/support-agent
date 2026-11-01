# fix_plan — s06-performance

Where this file and `plan.md` disagree, this file wins. Entries: ID | date | what | why / evidence | status.

## Open items
| ID | Date | What | Why / evidence | Status |
|---|---|---|---|---|
| O1 | 2026-11-01 | Implement plan steps 1–4 (switch, ledger, parser, rule judge, FakeLLM, rejudge driver). No real calls. | Code + offline tests landed; FakeLLM rejudge driver green. | done |
| O2 | 2026-11-01 | Mechanics audit after smoke3 FakeLLM and one A72 canary, including the planted swap. | Closed under SC6/SC7: Ultra canary + AV5/AV7; Gemma canary debt cancelled with AV1. | done |
| O3 | 2026-11-01 | Spot check, then batch 16 → 8 (→ 4), then one shuffle of the winner, then ledger replay. | Superseded by SC7 Ultra/VL rejudge + AV5. | cancelled |
| O4 | 2026-11-01 | Validity audit of `checks/validation/`. | Superseded by SC7 step1 AV5. | cancelled |
| O5 | 2026-11-01 | Batched debug8 sweep of every s04 method-card arm (no stage-local 200 free soft stop). | Superseded by SC7 val40 six (AV7). | cancelled |
| O6 | 2026-11-01 | `audit-trajectory`, done test, empty this section. | Hygiene close AV8: open set cleared; `batch.judge` default restored to 0; STOP → human Done-test review. | done |

## Deviations
| ID | Date | What | Why / evidence | Status |
|---|---|---|---|---|
| D1 | 2026-11-01 | Runner batched judge uses config free fallbacks (31B→26B) on 429. Validation driver still passes `fallbacks=[]`. | common-traps free→free; canary1 with empty fb never left 31B. Recorded after mechanics #4. | done |
| D2 | 2026-11-01 | Resume path pulls ledger hits before chunking so partial resumes do not re-pay finished items. | Mechanics #2; demo in `checks/kill-resume-demo.json`. | done |
| D3 | 2026-11-01 | Runner dumps `judge-pass.prompts.jsonl` / `replies.jsonl` on batched runs. | Mechanics #3. | done |
| D4 | 2026-11-01 | While Gemma 31B free shared pool is dead, judge primary temporarily = 26B free (31B as fallback). | Superseded by SC6 Ultra free primary judge; Gemma out of the chain. | cancelled |
| D6 | 2026-11-01 | Merged `origin/master` (s07 legalbench docs + s02 G7 notes). Kept SC6 model stack + `batch` block over master's Ultra-reader/Gemma-judge defaults. | Merge conflict in `configs/base.yaml`. | done |
| D5 | 2026-11-01 | Batched parse: stronger id-line header; one repair call; single-item single-mode fallback if still bad. | Real canary got bare `yes\\nno\\nyes` → `batched_judge_missing`. | done |
| D7 | 2026-11-01 | Ultra: size 16 (76/80) and size 8 (78/80) both failed the named-qid shuffle check on `a89d7624`; size 4 (78/80) also failed shuffle (sym diff 3). Keep scoring pin `batch.judge=8` (78/80=0.975 vs Laguna) via `--batch-judge 8` / `pass-rules.sc7.json`; base default stays 0 (AV8). Replay at 8 added 0 calls. | `checks/validation/ultra/summary.json` chosen_size=8. | done |
| D8 | 2026-11-01 | VL: size 16 = 80/80; size 8 failed named lenient on `370a8ff4`; size 16 shuffle failed only that named-qid flip (sym diff 1). VL is comparison-only; live judge stays Ultra. | `checks/validation/vl/summary.json` chosen_size=16. | done |
| D9 | 2026-11-01 | Answerer real batch: size 16 parse incomplete (4 ids missing); size 8 parsed but only 2/8 exact and 2/8 normalized vs saved answers. Keep `batch.read=0`. Val40 uses batched judge only. | `checks/answerer-validation/summary.json` chosen_size=null; 2 real calls. | done |

## Audit verdicts
| ID | Date | What | Why / evidence | Status |
|---|---|---|---|---|
| AV1 | 2026-11-01 | Mechanics r1 #1 missing real canary — CONFIRMED then superseded. | Gemma free 429; Ultra/SC6 canary + SC7 validation replaced the Gemma gate. | cancelled |
| AV2 | 2026-11-01 | Mechanics r1 #2 kill-resume demo — CONFIRMED then fixed. | `checks/kill-resume-demo.json` full+partial resume. | done |
| AV3 | 2026-11-01 | Mechanics r1 #3 missing judge prompt dump — CONFIRMED then fixed. | Runner now writes judge-pass jsonl. | done |
| AV4 | 2026-11-01 | Mechanics r1 #4 fallbacks NOTE — CONFIRMED as D1. | See D1. | done |
| AV5 | 2026-11-01 | SC7 step1 audit-base r1 TRUSTWORTHY WITH CAVEATS, blocking none. #1 CONFIRMED (D7 keep size 8). #2 CONFIRMED (shuffle-8 was a supplement). #3 CONFIRMED (for-loop `order = list(order)+[4]` skip; fixed to `order.append(4)`). #4 CONFIRMED as D8. #5 CONFIRMED (pass-rules still pre-SC7; SC7 thresholds stamped in summaries + `checks/pass-rules.sc7.json`). | `audits/2026-11-01-audit-base-sc7-step1-r1.md` sha256 `be8b43a5…`. Val40 may use Ultra `batch.judge=8`. | done |
| AV6 | 2026-11-01 | SC7 step2 audit-base r1 TRUSTWORTHY WITH CAVEATS, blocking none. Keep `batch.read=0`. #1 CONFIRMED (Ultra score-of-answers not run; string bar already fails — D9 stands). #2 CONFIRMED (fake artifacts overwritten by real). | `audits/2026-11-01-audit-base-sc7-step2-r1.md` sha256 `f36ed84b…`. | done |
| AV7 | 2026-11-01 | SC7 step3 audit-trajectory r1 CONTINUE — TRUSTWORTHY WITH CAVEATS, blocking none. Six arms may be logged. #1 CONFIRMED (A30 PROXY `dense=hash256`; tagged in EXPERIMENTS). #2 CONFIRMED (A63 parse_fallback=11 / infra_error footnote). #3 CONFIRMED (day count 528 past soft band; no more real arms today). #4 CONFIRMED (git_dirty=true hygiene). #5 CONFIRMED (D7 size-8 shuffle caveat inherited). | `audits/2026-11-01-audit-trajectory-sc7-step3-r1.md` sha256 `39da7beb…`. EXPERIMENTS `s06-sc7-val40-six`. | done |
| AV8 | 2026-11-01 | Stage-close audit-trajectory r1 ADJUST — TRUSTWORTHY WITH CAVEATS. #1 CONFIRMED then fixed (O2/O6/D4/AV1 closed/cancelled; Open items empty). #2 CONFIRMED then fixed (`configs/base.yaml` `batch.judge` restored to 0; scoring pin `--batch-judge 8` + `pass-rules.sc7.json`). #3–#5 CONFIRMED as standing caveats (D7 / answerer off / A30+A63 footnotes). #6 CONFIRMED (readers use `pass-rules.sc7.json`). #7 CONFIRMED (no more real arms today). | `audits/2026-11-01-audit-trajectory-stage-close-r1.md` sha256 `4ed7f18e…`. Hygiene alt (1) applied; STOP → human Done-test review. | done |
| AV9 | 2026-11-01 | Stage-close audit-trajectory r2 CONTINUE — TRUSTWORTHY WITH CAVEATS, blocking none. Done test 1–6 PASS (item 5 via SC7 supersession). #1–#3 CONFIRMED standing (D7 / answerer off / A30+A63). Hygiene verified: no open rows; `batch.judge` default 0; scoring pin 8. | `audits/2026-11-01-audit-trajectory-stage-close-r2.md` sha256 `b1b1d149…`. STOP → human Done-test review. | done |

## Approvals
| ID | Date | What | Why / evidence | Status |
|---|---|---|---|---|
| AP1 | 2026-11-01 | Stage id `s06-performance`. Guards in every batch, outside the 80. ARCHITECTURE judge id and transport-cache sentence corrected to the code. (Sweep 200 free soft stop later lifted — SC2.) | Chat confirmation. | done |
| AP2 | 2026-11-01 | 16-pair Gemma single-mode spot check (A07, A72) before any batched call. Stop if agreement with saved Laguna is under 90 %. Measurement does not read the item ledger. One shuffle of the winning size only. | Chat confirmation, amending the call order. | done |
| AP3 | 2026-11-01 | Frozen sample, pass rules, and guards: `checks/sample-ids.json`, `checks/pass-rules.json`, `checks/reference-guards.json`. Written before any s06 call. | Brief A7. Hashes are in the sample file. | done |
| AP4 | 2026-11-01 | Plan start commit `2eed256a37ad936ba51c339448cbbd79d2f7a33c`. Later plan changes go in this file. | Commit that adds `plan.md` and the frozen checks. | done |
| AP5 | 2026-11-01 | Soft free-call budget 300–500 for this continuation; reuse tomorrow quota OK; do not re-ask for routine progress. | Chat. | done |
| AP6 | 2026-11-01 | Methods-status decisions: 1A Done-test item 5 via SC7 supersession; 2A A72 carry-forward baseline; 3A re-run A30 val40 with `dense_backend: fastembed` (~85 calls, ~140 headroom); 4A defer A59/A61 val40; 5A keep Ultra `--batch-judge 8` pin; 6A leave `batch.read=0`; 7A drop/ignore A60. Stale cleanup: mark `pass-rules.json` superseded by `pass-rules.sc7.json`; remove A15/A16 lightning/Gemma judge overrides; delete untracked incomplete/failed result folders listed in methods-status §5. | Chat after `audits/2026-11-01-methods-status.md`. | done |

## SPEC-CHANGE
| ID | Date | What | Why / evidence | Status |
|---|---|---|---|---|
| SC1 | 2026-11-01 | Brief A5 and A7–A14, expected values, done test, decision log, and the closed OPEN items match AP1 and AP2. | The drafted brief still described the ~15-call order and an open 90 % threshold. | done |
| SC2 | 2026-11-01 | Drop the stage-local 200/UTC-day free soft stop and `sweep-remaining.json`. Sweep every method-card arm; harness soft 750 / hard 950 only. No free soft stop unless chat turns one on. | Chat: no planned limits unless told; 200 was s05 practice, not a standing order. | done |
| SC3 | 2026-11-01 | This continuation soft-caps free spend at ~400 (range 300–500). Skip A15/A16/A13 and already-finished Laguna debug8 re-runs except **A72 batched debug8** (explicit). Prefer proving batching (canary) then A72 batched d8, then validation, then canary-only arms without d8. Keep going without asking unless critically blocked. | Chat 2026-11-01. | done |
| SC4 | 2026-11-01 | (superseded by SC5) Briefly used VL as judge with Ultra reader while Gemma was 429. | Chat then revised. | done |
| SC5 | 2026-11-01 | (superseded by SC6) Brief Gemma→Ultra-last attempt. | Chat revised. | done |
| SC6 | 2026-11-01 | **VL** = primary reader/writer. **Ultra free** = primary judge (paid Ultra fallback). Gemma out of the chain. Soft-cap unfinished batched debug8 continues; do not re-run arms already finished. | Chat: Gemma doesn't work; Ultra primary judge; VL primary executor. | done |
| SC7 | 2026-11-01 | Judge-quality rejudge of the frozen 80 (no new reader calls). Ultra first, then VL, each size 16 then 8 (4 only if 8 fails). Pass = agreement with saved Laguna ≥ 90 % (95 % preferred when picking the larger size). Artifacts under `checks/validation/ultra/` and `checks/validation/vl/`. Answerer batching is the same shape after the judge size is chosen: frozen reader prompts, size 16 then 8, compare answers, then score with the winning judge. Val40 batched, cap 500 calls, arms **A72, A47, A30, A62, A63, A64**. Not A59/A61. Not A15/A16/A13. A00–A46 stay out except A30. Fresh read-only sub-agent audit after each of the three steps. | Done. AV5/AV6/AV7. Val40 (310/500): A72 0.775, A47/A64 0.750, A62/A30 0.725 (A30 PROXY), A63 0.625 (parse/infra footnote). `batch.judge=8`, `batch.read=0`. EXPERIMENTS `s06-sc7-val40-six`. | done |

## SC7 execution plan (frozen 2026-11-01)

This section wins over `plan.md` and over the earlier s06 validation order for the work below. Do not change the arm list, the pass numbers, or the caps after the first real SC7 call. A change is a new fix_plan row written before the next call.

Confirmed from chat: the omission of A00–A46 was deliberate. Those arms exist (debug8 runs 0 through 46). s06 was scoped to s04 method cards, not a re-sweep of every early hybrid tweak. Most of A00–A46 sit at 0.625. The 0.75 Laguna cluster is A03, A29, A30, A31, A33, A47, A59, A61, A62, A63, A64, A72. A30 is the one early arm kept, because it adds query decomposition. A59 and A61 are left out because a val40 of either is hundreds of writer calls. A15, A16, and A13 stay out.

### Order
1. Judge rejudge (Ultra, then VL). No new reader calls.
2. Fresh read-only audit of step 1 (`orchestration.md` section `sc7 step1 judge validity`). No step-2 real reader calls while a BLOCKING issue is open.
3. Answerer batching: tests first, then one real comparison at 16 then 8.
4. Fresh read-only audit of step 2 (`sc7 step2 answerer`). Val40 does not turn `batch.read` on unless this audit is TRUSTWORTHY or WITH CAVEATS and no BLOCKING issue is open.
5. Val40 on the six arms, batched judge only, cap 500.
6. Fresh read-only audit of step 3 (`sc7 step3 val40`).

Each audit is a new `generalPurpose` sub-agent, model inherit, read-only, no API calls. Handoff is pointers only (no executor conclusions). Save the report verbatim to `audits/<YYYY-MM-DD>-<name>-r<n>.md` with a `sha256:` line of the body. Each issue becomes CONFIRMED or REFUTED in this file before the next step's real calls. Cap 3 rounds, then stop for a human. Never reuse an auditor across rounds.

A60 (`results/lme/A60/20261101_104808`) keeps running. Do not start a second continue-driver. The VL rejudge waits until that run has a manifest, because both use the VL free route. The Ultra rejudge may run beside it.

### Step 1 — judge batch quality
Driver: `scripts/rejudge_batch.py`. Sample: `checks/sample-ids.json` (80 saved answers). Guards from `checks/reference-guards.json`, outside the 80. Fallbacks empty. Item-cache reads off during spot, both sizes, and the shuffle. One shuffle of the winner, seed 42. Ledger replay of the winner must add 0 real calls.

```
uv run python scripts/rejudge_batch.py \
  --model nvidia/nemotron-3-ultra-550b-a55b:free \
  --out spec/stages/s06-performance/checks/validation/ultra \
  --min-agreement 0.90 --prefer-agreement 0.95 --lenient-max 12 \
  --call-stop 120 --spot-max-tokens 64 --max-calls 120
```

Then the same command with `--model nvidia/nemotron-3.5-super-vl:free` and `--out spec/stages/s06-performance/checks/validation/vl`.

Sizes: 16, then 8. Size 4 only if 8 fails the floor. A size passes when agreement with saved Laguna is ≥ 0.90, guards pass, and none of the named qids (`6456829e`, `a89d7624`, `370a8ff4`, `0a995998`) flip lenient. If any passing size is ≥ 0.95, choose the largest such size; otherwise choose the largest size that passed the floor. A spot under 15/16 is recorded and the batch sweep still runs, so model drift and batching stay separable. The old 95 % hard stop and the spot abort are not binding.

Artifacts in each out dir: `inputs.json` (question, gold, answer, saved Laguna label), `spot.prompts.jsonl`, `spot.replies.jsonl`, `batch16.*`, `batch8.*`, `shuffle*.*`, `labels.json`, `report.md`, `summary.json`.

Call budget: about 16 spot + 5 (size 16) + 10 (size 8) + one shuffle, so about 36–50 real calls per model, plus a repair if a reply lacks ids. Stop that model at 120. These calls are not part of the val40 500. Do not write `budget_day.json` from this driver while A60 can still `add_calls`; record `total_real` in `summary.json` and add it to the day file after A60's manifest exists.

Live judge stays Ultra (SC6). Live `batch.judge` becomes Ultra's chosen size after the step-1 audit. If Ultra misses the 0.90 floor and VL passes, stop and record it. Do not switch the live judge to VL in that case.

### Step 2 — answerer batching
`batch.read` is 0 and the packer is not wired. Build it only after the step-1 audit.

Protocol, frozen now:
- Select frozen reader prompts from saved successful runs of A72 (`20261030_230800`) and A47 (`20261030_231155`), debug8 questions only. No new questions, no val40 reads in this step.
- Pack the prompts, require one answer line per item id, parse id → answer.
- Try size 16, then 8. A length error or a parse failure drops that size. It is not scored.
- Compare batched answer strings to the saved single-mode answers (exact, then whitespace-normalized).
- Score both strings with the step-1 Ultra judge at the chosen size, reading the item ledger when the blob matches.
- Persist under `checks/answerer-validation/`: inputs, prompts, replies, comparison, `report.md`.
- FakeLLM tests before any real call.
- Real cap: 4 reader calls. The intended spend is two calls: one packed call of 16 frozen prompts, then one packed call of 8. A length or parse failure drops that size and is not scored. The extra two calls are repair headroom only. Within-method writer batching stays out of this stage.
- `configs/base.yaml` `batch.read` stays 0 unless the step-2 audit accepts a size.

### Step 3 — six val40 arms
Start only after the step-1 audit accepts a judge size, and after A60 has a manifest. `batch.read` stays 0 even if step 2 is still open. `batch.judge` is the Ultra size from step 1. `read_item_cache` stays false.

Arms, cheap first: **A72, A47, A62, A64, A63, A30**. Set `sets/val40.json` (40 ids).

Estimates using each val40 question's session count (40 questions, 42–55 sessions), then replacing 40 single judge calls with `ceil(40/size)`:

| arm | lever | single | batch 8 | batch 16 |
|---|---|---:|---:|---:|
| A72 | hybrid baseline | 80 | 45 | 43 |
| A47 | dense store | 80 | 45 | 43 |
| A62 | temporal answer | 80 | 45 | 43 |
| A64 | abstention | 80 | 45 | 43 |
| A63 | enumerate-count | 80 | 45 | 43 |
| A30 | query decomposition | 120 | 85 | 83 |
| sum | | 520 | 310 | 298 |

The estimator counts one read per question except self-consistency. Temporal, aggregate, and calibration answers may run a little over that. Headroom to 500 covers it. Before starting an arm, if the running total plus that arm's estimate would exceed 500, do not start it. Not in this set: A59, A61, A15, A16, A13, and the rest of A00–A46.

### Not in this plan
Gemma. Re-running A00–A46 on debug8. Within-method writer batching. A parallel driver. Changing the six after the first val40 arm has started.
