# s13 reader close-out note (fresh-v1 confirmation + ablation, 2026-11-28)

## Verdict
**Keep TEMP as the default reader: NO, under the frozen rule (SC8) - and the NO is fragile.** The data neither show TEMP beating the current reader (CUR) on a set it never touched nor show it losing. "NO" here means "not supported", not "keep CUR because TEMP is worse". No change to the default reader prompt follows from this stage.

The NO is decided by one contested item. Rule 1(b) fails only because TEMP-2 answered 2 of the 4 unanswerable (`_abs`) questions where CUR answered 0 (limit: CUR + 1). One of those two is `80ec1f4f_abs`, answered "0", whose gold reads "0. You did not mention visiting any museum in December"; the blind rater marks "0" correct, and the LLM judge (not the abstention rule) marked it wrong. With the blind labels on the disputed rows all four rule-1 conditions pass (net +1 and +1) and rule 1 would read YES at rank level, with p = 1.0 on 32 rows. The frozen reading stands because changing it after seeing results is a SPEC-CHANGE; both readings are shown so the reader can judge.

## Evidence (fresh-v1: 40 questions never used in any earlier selection; 32 on the primary board = gold fully in the pack, answerable)
| arm | acc, all 40 | acc, primary 32 | paired vs CUR on primary (W/L, net, p) | `_abs` over-answered (of 4) | over-abstained, answerable | median answer (chars) / ratio to gold | answers > 3x gold |
|---|---|---|---|---|---|---|---|
| CUR-RERUN / CUR-RERUN-2 | 30 / 30 | 24 / 24 | - | 0 / 0 | 4 / 4 | 13 / 13, ratio 1.0 | 7 / 7 |
| TEMP / TEMP-2 | 31 / 29 | 26 / 25 | 3/1 +2 p=0.62 / 3/2 +1 p=1.00 | 1 / 2 | 3 / 1 (4 / 2 counting one soft refusal) | 68 / 57.5, ratio 4.8 / 4.1 | 22 / 22 |
| SCRATCH-ONLY | 32 | 27 | 3/0 +3 p=0.25 | 1 | 3 | 56, ratio 3.7 | 20 |
| TEMP-WORDS-ONLY | 32 | 28 | 5/1 +4 p=0.22 | 2 | 0 | 32, ratio 1.0 | 13 |

- Answerable rows: every TEMP-family arm scores above CUR (+1 to +4), but every p is at least 0.22. One of TEMP's three gains (`66f24dbb`) is a judge inconsistency, not a better answer: CUR's "A yellow dress and a pair of earrings to match." was marked wrong while the same content from other arms was marked right, and the blind rater marks all of them right.
- Unanswerable rows: the only reproducible loss is `09ba9854_abs`, which all four TEMP-family runs answer with an invented bus-versus-taxi saving while CUR abstains. `80ec1f4f_abs` is the contested item above. With 4 rows, 2/4 against 0/4 is not distinguishable from chance (Fisher p about 0.43).
- All 40: TEMP 31 and 29 (mean 30) against CUR 30 and 30.
- Blind rater (34 anonymised answers on the 10 discordant questions, items file only): agrees with the judge on 29/34 distinct answers (16.7% of arm-rows disagree). The five disagreements are two preference rows, `66f24dbb` (judge too strict on CUR) and the two `80ec1f4f_abs` answers. With blind labels on those rows the primary nets are TEMP +1 / +1, SCRATCH-ONLY +2, WORDS-ONLY +2 (all p >= 0.5). Only discordant rows were rated, so errors shared by all arms are not measured.
- Answers are longer in every arm that has a scratchpad or temporal wording: 22 of 40 TEMP answers exceed 3x the gold length, against 7 for CUR.

## Which part drives it
**No component is identifiable from this stage.** SC8 rule 2 attributes only when rule 1 is YES, so nothing is attributed. Descriptively: SCRATCH-ONLY (+3) and WORDS-ONLY (+4) are each at least as good as full TEMP (+2, +1) on answerable rows, and with single runs and differences of one or two questions they cannot be ranked against each other or against TEMP. The two wins shared by every non-CUR arm (`58ef2f1c`: CUR said "February 2023" where the gold is the 14th; `gpt4_d9af6064`: CUR named the wrong device as set up first) are wrong CUR answers, not abstentions, so the abstention clause does not explain them. What the ablations did not isolate: the abstention clause, the removal of the "most recent fact" line, and any change at all from CUR's exact wording (there is no neutral-rewording control). These remain untested.

## Noise floor
- Reruns at temperature 0: CUR is identical in label on all 40 (0 flips). TEMP differs on 1 primary row (`b0479f84`, blind-correct in both runs) and 2 of 40 rows; TEMP scored 31 then 29. The TEMP-vs-CUR net moved from +2 to +1 between the two pairings. A fair reading is a floor of at least 1-2 rows on 40, from a single replicate pair per spec, with judge variance (as in `66f24dbb`) not included.
- The registered heuristic (mean net 1.5 > half the larger flip count, 0.5) calls the effect "above noise". I do not rely on it: it passes any net of +1 or more when CUR has no flips, and the exact sign tests (p = 0.62 and 1.00) do not separate the effect from zero. All-40 flips give threshold 1.0 and the same call.
- Same-day reruns 25 minutes apart under-represent day-to-day drift; earlier on M packs a CUR rerun differed from the saved answers on 5 of 61 labels (SC6).
- Earlier pooled numbers (`checks/pooled-temp-vs-cur.md`: 17 wins, 4 losses over 86 independent questions, boards exposed to TEMP's selection) point the same way as fresh-v1's 3/1. They are not a confirmation.

## What this does and does not support
- Consistent with: a small gain for the TEMP family on answerable questions, not distinguishable from zero on this set, and some loss of correct abstention on unanswerable questions (one robust item of four, one contested).
- Does not support: replacing CUR with TEMP as the default; saying that reasoning or temporal prompting is the cause; saying TEMP is worse.
- Limits: 32 primary rows and 4 `_abs` rows; one set; judge-primary labels with 5/34 blind disagreements; the set holds one twin pair (`80ec1f4f`, `80ec1f4f_abs`), so effective n is about 39; abstention clause and recency line not ablated; replicate runs share one day and one judge.

## Next step
No default change. If the abstention trade-off matters to the project, a separate stage should test the abstention clause and the recency line directly (a three-way split against CUR plus a neutral-rewording control), on a set with at least 15 `_abs` rows so the guard is not decided by one question. This note closes the s13 reader work as the brief requires; H1/S4/R5/R6, E2/D2 fixes and Phase D were not started. fresh_v1 is now on the leak-guard ban list.

Files: `checks/fresh-v1-report.{json,md}`, `checks/fresh-v1-blind-{items,key,verdicts,agreement}.json`, `checks/fresh-v1-log.txt`, `fix_plan.md#SC8`, `audits/2026-11-28-audit-experiment-results-fresh-v1.md`. Calls: pack build 46 (canary 2 + full 44), gates 42 for the two new arms (smoke3 12, debug8 30), scored arms 447 (CUR 72+72, TEMP 74+77, SCRATCH-ONLY 74, WORDS-ONLY 78); ledger for 2026-11-28 ends at 737 of the 900 plan cap.
