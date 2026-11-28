sha256-of-body: fb5b5e61e363db4a24b6531898e9809c032207a7be2f0ed6cbbed184d8cb46e4

# audit-experiment-results - fresh-v1 close-out (r1 of 3) - s13 - 2026-11-28

Auditor: audit-experiment-results (read-only; agent bc-ece2b1ca-be2f-50c4-b6e2-cb782c1448f7; it had no shell, so it could not write this file; condensed by the executor). Snapshot: commit 1adab02. Verdict, computed facts and wording kept. Executor checks (not independent) are listed at the end.

## Verdict: TRUSTWORTHY WITH CAVEATS (blocking: none)
Numbers in the note, the report json, the manifests and the ledger agree (n_correct 30/31/32/32/30/29; real_calls 72/74/74/78/72/77; 202 + 46 + 42 + 447 = 737). SC8 rules were applied as written and "keep TEMP: NO" follows from condition (b). The note's reasons and attribution text were firmer than 32 primary rows and 4 `_abs` rows allow.

## Issues
| # | Sev | Finding | Executor check |
|---|---|---|---|
| 1 | MAJOR | NO rests on one contested `_abs` item. Rule 1(b) fails only because TEMP-2 answered 2 of 4 `_abs` questions (limit CUR-2's 0 + 1). One is `80ec1f4f_abs`, answered "0" (gold: "0. You did not mention visiting any museum in December"); the blind rater marks "0" correct and CUR's abstention wrong. With blind labels all four conditions pass (net +1/+1, over-answer 1 <= 1) and rule 1 would be YES at rank level. The label came from the LLM judge (`abstention_rule_label` returns None for non-abstention text), not from the rule. The only reproducible abstention failure is `09ba9854_abs` (all four non-CUR runs answer, CUR abstains). 2/4 vs 0/4 gives Fisher p about 0.43. Of TEMP's 3 gains, 1 (`66f24dbb`) is blind-disputed (33%, above the 20% threshold; the aggregate 5/34 hides it). | CONFIRMED (blind nets 1/1; blind-adjusted over-answer TEMP 1, TEMP-2 1) |
| 2 | MAJOR | "Which part drives it" over-reads a null (rule 2 = n/a). Only "neither separates" is supported. The two wins shared by all non-CUR arms (`58ef2f1c`, `gpt4_d9af6064`) are wrong CUR answers, not abstentions, so the abstention clause cannot explain them; `66f24dbb` is judge inconsistency. Blind-adjusted nets are +1/+1, +2, +2 from single runs. No neutral-rewording control exists, so "any prompt change from CUR" is not separable from the TEMP-family bundle. | CONFIRMED |
| 3 | MINOR | "Supports: TEMP family reads answerable questions slightly better" is too firm: all p >= 0.22, blind-adjusted nets +1 to +2 on 32 rows. | CONFIRMED |
| 4 | MINOR | Noise floor is one replicate pair per spec and excludes judge variance; threshold 0.5 passes any net >= +1; the one primary TEMP flip (`b0479f84`) is blind-true in both runs; the pack run (31/40) is a third CUR-prompt sample not diffed; same-day reruns under-represent day-to-day drift (SC6: 5 label flips of 61). Report uses primary-board flips only; all-40 flips (threshold 1.0) leave `above_noise` true. | CONFIRMED |
| 5 | MINOR | Soft abstentions are not classified as abstentions: `a2f3aa27` under TEMP and TEMP-2 says "I don't have ... more recent updates". Over-abstention is at least 4/2, not 3/1. Accuracy unaffected. | CONFIRMED for `a2f3aa27` in both runs; `1cea1afa` (TEMP) is a correct answer with a caveat, not an abstention |
| 6 | MINOR | Blind rater: items file is clean (id, question, gold, answer; shuffled), but rater identity and isolation are unverifiable; answer style leaks the arm family; only discordant questions rated (no concordant sample). Agreement 29/34 by distinct answer, 10/60 by arm-row. Auditor read all five disagreements and finds the rater defensible. | CONFIRMED; process recorded in fix_plan (AF1-6) |
| 7 | MINOR | Length flag not reported: median length ratio 4.84 (TEMP), 4.09 (TEMP-2), 3.74 (SCRATCH-ONLY). | CONFIRMED; added (answers longer than 3x gold: CUR 7, TEMP 22, TEMP-2 22, SCRATCH-ONLY 20, WORDS-ONLY 13; median ratio 1.0 for CUR and WORDS-ONLY) |
| 8 | MINOR | "Unchanged production A72 config" proven only indirectly (config_hash differs from every earlier pack; pack git_sha 296e809). Suggested checks: diff retrieval/packing code since the pool120 pack; show SC8 was committed before packs. | CONFIRMED and resolved: SC8 is commit 0eb5f5c (10:42), the pack run is 10:42:57 at 296e809; `git diff bb08ac9 296e809 -- lme/` touches no retrieval/embedding file, and the pipeline/write/data/llm changes are additive or opt-in (`pre_top_p` off unless set, extra recorded RRF-confidence field, M-duplicate session ids, opt-in date overlay) |

## Outside the inventory
- `fresh_v1` contains the twin pair `80ec1f4f` and `80ec1f4f_abs`; the guard checks bans, not twins inside a set, so effective n is about 39.
- `cache/llm/s/v2/{read,judge}` holds entries from these runs; a later `LME_REPLAY=1` run would serve them. Harmless.

## Ambiguities
1. What should OVER-ANS mean when an `_abs` gold is numeric ("0. ...")? As coded, any non-abstention counts (rule 1 = NO); judged against gold, "0" is correct and (b) passes (rule 1 = YES at rank level). Changing it is a SPEC-CHANGE, so the frozen reading stands; the note shows both.
2. NO means "no evidence either way", not "keep CUR"; the Verdict sentence must say so.

## Checked and clean
SC8 rules 1-5 as coded; counts, W/L, p-values and blind-adjusted nets recomputed by the auditor; ledger and `budget-s13.jsonl` (240 fresh_v1 rows); "-2" arms hit the live reader (replay refused, cache read only under replay, `real: true`, 4-9 s between calls, TEMP and TEMP-2 differ under one prompt hash); leak guard and outcome-blind selection (sha matches SC8); prompts are exact derivations; gold-pack status comes from retrieval (ALL 35, PARTIAL 5); blind items carry no arm, qid or judge label.

## Not checked by the auditor
Shell was refused: no pytest, hashes, mtimes or git history; concordant rows not read individually; rater identity; pack-run vs CUR diff. The executor covered git history and the pytest run (41 passed at the snapshot).
