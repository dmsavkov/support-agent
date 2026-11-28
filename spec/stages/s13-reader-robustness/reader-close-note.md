# s13 reader close-out note (fresh-v1 confirmation + ablation, 2026-11-28)

## Verdict
**Keep TEMP as the default reader: NO (not supported).** TEMP is not shown to beat the current reader (CUR) on a set it never touched, and it gives up abstention accuracy for the small answerable-row gain it does show. This is "not supported", not "harmful": the evidence is too small to say either.

## Evidence (fresh-v1: 40 questions, none seen in any earlier selection; 32 are on the primary board = gold fully in the pack, answerable)
| arm | acc, all 40 | acc, primary 32 | paired vs CUR on primary (W/L, net, p) | `_abs` over-answered (of 4) | over-abstained (answerable) | median answer (chars) |
|---|---|---|---|---|---|---|
| CUR-RERUN / CUR-RERUN-2 | 30 / 30 | 24 / 24 | - | 0 / 0 | 4 / 4 | 13 / 13 |
| TEMP / TEMP-2 | 31 / 29 | 26 / 25 | 3/1 +2 p=0.62 / 3/2 +1 p=1.00 | 1 / 2 | 3 / 1 | 68 / 57.5 |
| SCRATCH-ONLY | 32 | 27 | 3/0 +3 p=0.25 | 1 | 3 | 56 |
| TEMP-WORDS-ONLY | 32 | 28 | 5/1 +4 p=0.22 | 2 | 0 | 32 |

- Frozen rule 1 (SC8) fails on condition (b): in the second pairing TEMP-2 answers 2 of the 4 unanswerable (`_abs`) questions that CUR correctly declines (0), more than the allowed CUR + 1. The net condition (a) passes (+2 and +1), as do (c) and (d).
- On all 40 questions TEMP scores 31 and 29 (mean 30) against CUR's 30 and 30: the answerable gain is cancelled by lost abstentions (`09ba9854_abs` is answered by all four non-CUR runs; `80ec1f4f_abs` by TEMP-2 and WORDS-ONLY).
- Blind rater (34 anonymised answers on the 10 discordant questions): agrees with the judge on 29/34. With blind labels replacing the judge on those rows the primary nets shrink: TEMP +1 / +1, SCRATCH-ONLY +2, WORDS-ONLY +2 (all p >= 0.5). The disagreements are one preference row each way, one judge-too-strict row on CUR (`66f24dbb`), and `80ec1f4f_abs` (gold begins "0."), where the rater and the frozen `_abs` rule disagree; the frozen rule is kept.

## Which part drives it
Neither the scratchpad nor the temporal wording separates from the other. Each ablation does as well as or better than full TEMP on answerable rows (+3 and +4 vs +2 and +1), so the gain is not a product of the two together, and the arms cannot be ranked against each other at this size (3/0 vs 5/1). All three TEMP-family arms share three things CUR lacks and the ablations did not isolate: the "abstain only if nothing relevant; never abstain on preference" clause, the removal of the "most recent fact" line, and sentence-style answers (median 32-68 chars against 13). The shared clause fits the pattern best (over-abstention on answerable rows falls from 4 to 0-3 while `_abs` over-answering rises from 0 to 1-2), but that is a hypothesis; this stage did not test it. The net is concentrated in one type: single-session-user, +2 in every arm. One of the two rows is a real miss by CUR (`58ef2f1c`: "February 2023" where the gold is the date); the other (`66f24dbb`) is the judge scoring a near-identical answer differently, and the blind rater marks CUR correct there.

## Noise floor
- CUR reruns are identical in label on all 40 (0 flips); TEMP reruns differ on 1 primary row and 2 of 40 (31 vs 29 correct). So reader noise is about 1-2 rows at temperature 0 on this set, and the TEMP-vs-CUR net swung by 1 between the two pairings (+2, +1).
- The registered heuristic (mean net 1.5 > half the larger flip count 0.5) calls the effect "above noise"; I do not rely on it. The heuristic is lax when CUR has no flips, and the exact sign tests (p = 0.62 and 1.00) do not separate the effect from zero.
- Pooled earlier numbers (`checks/pooled-temp-vs-cur.md`: 17 wins, 4 losses over 86 independent questions, mostly contaminated boards) point the same way as fresh-v1's 3/1; they were selection-exposed and are not a confirmation.

## What this does and does not support
- Supports: the TEMP family reads answerable questions slightly better than CUR (primary net +1 to +4 in every arm and pairing, all small) and abstains worse on unanswerable ones.
- Does not support: replacing CUR with TEMP as the default, or claiming reasoning/temporal prompting as the cause.
- Limits: n = 32 primary and 4 `_abs` rows; one set; judge-primary labels with a 5/34 blind disagreement; abstention clause and recency line not ablated.

## Next step
No change to the default reader prompt. If the project wants the abstention trade-off studied, a separate stage should test the abstention clause and the recency line directly (a three-way split against CUR), with a set large enough that `_abs` rows number at least 15. This note closes s13 reader work as the brief requires; H1/S4/R5/R6, E2/D2 fixes and Phase D were not started.

Files: `checks/fresh-v1-report.{json,md}`, `checks/fresh-v1-blind-{items,key,verdicts,agreement}.json`, `checks/fresh-v1-log.txt`, `fix_plan.md#SC8`. Calls: pack build 46 (canary 2 + full 44), gates 42 for the two new arms (smoke3 12, debug8 30), scored arms 447 (CUR 72+72, TEMP 74+77, SCRATCH-ONLY 74, WORDS-ONLY 78); ledger for 2026-11-28 ends at 737 of the 900 plan cap.
