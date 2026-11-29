sha256-of-body: ab751cd08c9753923e5045ba4f15d1cf773613181693ad5258b903bc81f52ecd

# audit-base r1 - mechanics, Phase A smoke3 - s13-reader-robustness - 2026-11-26

Auditor: audit-base (agent bc-36c2463d-4c1a-5107-a358-b0ea159afd6f), read-only session, could not write files.
Executor note: the auditor's text is condensed here (headings, verdict, evidence and fix directions kept; prose shortened). Full text is in the chat transcript.
Snapshot: smoke3 runs `results/lme/S13-{CUR-RERUN,SCRATCH-SOFT,TEMP,REASON-CUE}__smoke3/*`; budget 2026-11-26 count=24.

## Verdict: TRUSTWORTHY WITH CAVEATS
Debug8 may proceed. Val40 scored runs need fixes #1-#4 and #6 first.

## Confirmed clean
- Arm table matches plan.md / s12; reasoning on only for REASON-CUE (cache tokens show ~140-160 hidden reasoning tokens).
- Same saved A72 pack for every arm; prompt_tokens deltas vs CUR-RERUN identical across questions (SCRATCH-SOFT +73, TEMP +45, REASON-CUE +47) so only the instruction differs.
- Reader nemotron-3.5-super-vl:free, judge nemotron-3-ultra :free; LME_ALLOW_PAID forced 0; no retrieval imports; held-out guard = confirm150 - val40 (110).
- 6 calls per arm, 12 ledger rows, count=24 consistent. CUR-RERUN reproduces saved A72 reader output on 2 of 3 qids.
- Abstention rule runs before the LLM judge; `_abs`-only.

## Issues
| # | Sev | Finding | Fix direction |
|---|---|---|---|
| 1 | MAJOR (blocks val40) | `parse_fail` hard-coded 0; `_fb` from parse_reader discarded | wire `_fb`, save `parse_fallback`, test |
| 2 | MAJOR | Budget guard: est = n + ceil(n/8) (undercount); 100 reserve not enforced (cap 1000); kill switch Budget(max(200, 2*est)) never binds; failed HTTP attempts and a reader call lost when judge errors are not counted | est ~ 2n; cap 900; real kill switch; persist partial calls; reconcile with dashboard |
| 3 | MAJOR | No request-level provenance: finish_reason, tokens, prompt hash absent; `retrieve:false` literal; truncated answer with ANSWER: accepted | save finish_reason/tokens/prompt sha; count truncations |
| 4 | MINOR | `abstained()` substring anywhere; curly apostrophe dodges pattern; other phrasings uncovered | normalise apostrophe; flag long hedged abstentions; add tests |
| 5 | MINOR | `_load_set` silently falls back to val40 pin; fresh40 not blocked in Phase A | KeyError; refuse fresh40 without flag |
| 6 | MAJOR for val40 | No Phase A summariser / s13_replay mechanics tests; plants are inert JSON | implement + test + freeze before val40 |
| 7 | MINOR | No resume/idempotency; judge call unwrapped | optional --resume |
| 8 | NOTE | SCRATCH-SOFT/TEMP/CON omit the "most recent fact" sentence (extra difference vs DIRECT); CUR-RERUN is an API-noise control; per-question judge vs saved batched judge; CON/COMB first contact with s13_replay is debug8 | record in report |

## Required before val40
#1, #2, #3, #4, #6 then audit round r2.
