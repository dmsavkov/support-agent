# fix_plan — s06-performance

Where this file and `plan.md` disagree, this file wins. Entries: ID | date | what | why / evidence | status.

## Open items
| ID | Date | What | Why / evidence | Status |
|---|---|---|---|---|
| O1 | 2026-11-01 | Implement plan steps 1–4 (switch, ledger, parser, rule judge, FakeLLM, rejudge driver). No real calls. | Code + offline tests landed; FakeLLM rejudge driver green. | done |
| O2 | 2026-11-01 | Mechanics audit after smoke3 FakeLLM and one A72 canary, including the planted swap. | Mechanics r1 WITH CAVEATS; canary still blocked on Gemma free 429 (AV1). Kill-resume demo saved (AV2). | open |
| O3 | 2026-11-01 | Spot check, then batch 16 → 8 (→ 4), then one shuffle of the winner, then ledger replay. | Brief A9, A11. Do not start until canary closes AV1 (or human waives A15). | open |
| O4 | 2026-11-01 | Validity audit of `checks/validation/`. | Brief A8–A12. | open |
| O5 | 2026-11-01 | Batched debug8 sweep of every s04 method-card arm (no stage-local 200 free soft stop). | Brief A13, A14 (SC2). | open |
| O6 | 2026-11-01 | `audit-trajectory`, done test, empty this section. | Stage close. | open |

## Deviations
| ID | Date | What | Why / evidence | Status |
|---|---|---|---|---|
| D1 | 2026-11-01 | Runner batched judge uses config free fallbacks (31B→26B) on 429. Validation driver still passes `fallbacks=[]`. | common-traps free→free; canary1 with empty fb never left 31B. Recorded after mechanics #4. | done |
| D2 | 2026-11-01 | Resume path pulls ledger hits before chunking so partial resumes do not re-pay finished items. | Mechanics #2; demo in `checks/kill-resume-demo.json`. | done |
| D3 | 2026-11-01 | Runner dumps `judge-pass.prompts.jsonl` / `replies.jsonl` on batched runs. | Mechanics #3. | done |
| D4 | 2026-11-01 | While Gemma 31B free shared pool is dead, judge primary temporarily = 26B free (31B as fallback). | Curl proved setup OK; 26B flickers open first. Revert when 31B recovers. | open |
| D6 | 2026-11-01 | Merged `origin/master` (s07 legalbench docs + s02 G7 notes). Kept SC6 model stack + `batch` block over master's Ultra-reader/Gemma-judge defaults. | Merge conflict in `configs/base.yaml`. | done |
| D5 | 2026-11-01 | Batched parse: stronger id-line header; one repair call; single-item single-mode fallback if still bad. | Real canary got bare `yes\\nno\\nyes` → `batched_judge_missing`. | done |

## Audit verdicts
| ID | Date | What | Why / evidence | Status |
|---|---|---|---|---|
| AV1 | 2026-11-01 | Mechanics r1 #1 missing real canary — CONFIRMED. | Gemma free 429 ×2 attempts; mapping not implicated. | open |
| AV2 | 2026-11-01 | Mechanics r1 #2 kill-resume demo — CONFIRMED then fixed. | `checks/kill-resume-demo.json` full+partial resume. | done |
| AV3 | 2026-11-01 | Mechanics r1 #3 missing judge prompt dump — CONFIRMED then fixed. | Runner now writes judge-pass jsonl. | done |
| AV4 | 2026-11-01 | Mechanics r1 #4 fallbacks NOTE — CONFIRMED as D1. | See D1. | done |

## Approvals
| ID | Date | What | Why / evidence | Status |
|---|---|---|---|---|
| AP1 | 2026-11-01 | Stage id `s06-performance`. Guards in every batch, outside the 80. ARCHITECTURE judge id and transport-cache sentence corrected to the code. (Sweep 200 free soft stop later lifted — SC2.) | Chat confirmation. | done |
| AP2 | 2026-11-01 | 16-pair Gemma single-mode spot check (A07, A72) before any batched call. Stop if agreement with saved Laguna is under 90 %. Measurement does not read the item ledger. One shuffle of the winning size only. | Chat confirmation, amending the call order. | done |
| AP3 | 2026-11-01 | Frozen sample, pass rules, and guards: `checks/sample-ids.json`, `checks/pass-rules.json`, `checks/reference-guards.json`. Written before any s06 call. | Brief A7. Hashes are in the sample file. | done |
| AP4 | 2026-11-01 | Plan start commit `2eed256a37ad936ba51c339448cbbd79d2f7a33c`. Later plan changes go in this file. | Commit that adds `plan.md` and the frozen checks. | done |
| AP5 | 2026-11-01 | Soft free-call budget 300–500 for this continuation; reuse tomorrow quota OK; do not re-ask for routine progress. | Chat. | done |

## SPEC-CHANGE
| ID | Date | What | Why / evidence | Status |
|---|---|---|---|---|
| SC1 | 2026-11-01 | Brief A5 and A7–A14, expected values, done test, decision log, and the closed OPEN items match AP1 and AP2. | The drafted brief still described the ~15-call order and an open 90 % threshold. | done |
| SC2 | 2026-11-01 | Drop the stage-local 200/UTC-day free soft stop and `sweep-remaining.json`. Sweep every method-card arm; harness soft 750 / hard 950 only. No free soft stop unless chat turns one on. | Chat: no planned limits unless told; 200 was s05 practice, not a standing order. | done |
| SC3 | 2026-11-01 | This continuation soft-caps free spend at ~400 (range 300–500). Skip A15/A16/A13 and already-finished Laguna debug8 re-runs except **A72 batched debug8** (explicit). Prefer proving batching (canary) then A72 batched d8, then validation, then canary-only arms without d8. Keep going without asking unless critically blocked. | Chat 2026-11-01. | done |
| SC4 | 2026-11-01 | (superseded by SC5) Briefly used VL as judge with Ultra reader while Gemma was 429. | Chat then revised. | done |
| SC5 | 2026-11-01 | (superseded by SC6) Brief Gemma→Ultra-last attempt. | Chat revised. | done |
| SC6 | 2026-11-01 | **VL** = primary reader/writer. **Ultra free** = primary judge (paid Ultra fallback). Gemma out of the chain. Soft-cap unfinished batched debug8 continues; do not re-run arms already finished. | Chat: Gemma doesn't work; Ultra primary judge; VL primary executor. | done |
