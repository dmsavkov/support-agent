# fix_plan — s13-reader-robustness

## Ops

| ID | Date | Item | Detail | Status |
|---|---|---|---|---|
| OP-S0 | 2026-11-25 | Stage scaffold + branch | `cursor/s13-reader-robustness-plan-exec-6f28` from s12 close | done |
| OP-QUOTA | 2026-11-25 | Phase A deferred | Day count 771; remaining 229 < 510+100 | closed 2026-11-26 (UTC reset, count 0, approval 1000) |
| OP-S1 | 2026-11-25 | 0-call selection-corrected + fresh40 | TEMP +7/71 ALL-gold fresh; fresh40 frozen | done |
| OP-FREEZE | 2026-11-25 | Freeze plan after S0 prep green | winner rule + fresh40 sha in plan | done |
| AP1 | 2026-11-25 | Soft-cap exceed for UTC 2026-11-26 (and 27–28 as needed) up to hard 1000 | Brief reserve 100; Phase A~510; approvals written | done |

## Decisions / SPEC-CHANGE

| ID | Date | Item | Reason | Status |
|---|---|---|---|---|
| D1 | 2026-11-25 | Branch from s12 execution HEAD (not bare master) | master lacks s12_replay/prompts; s13 reuses them | accepted |
| D2 | 2026-11-25 | Expand uploaded s13 note into full brief/orch/plan | Spec system needs Vision/acceptance/winner rule | accepted |
| D3 | 2026-11-25 | Winner rule = paired net ALL-gold vs CUR-RERUN + `_abs` guard + length tie-break | Brief OPEN 3 | accepted |
| D4 | 2026-11-25 | Reserve 100 (brief), not s12's 150 | Follow s13 brief | accepted |

## Progress notes

| ID | Date | Note | Evidence | Status |
|---|---|---|---|---|
| PN-0 | 2026-11-25 | Selection-corrected preview: TEMP ALL-gold fresh +7/71 (CUR 59→TEMP 66); matches brief claim | preview script | done |
| PN-PREP | 2026-11-25 | Prep gate green; Phase A blocked on quota (229<610); timer for 2026-11-26 | checks/status-note.md | done |

## Audit verdicts

### audit-base r1 (mechanics, after smoke3) - TRUSTWORTHY WITH CAVEATS
Report: `audits/2026-11-26-audit-base-r1.md`. Smoke3: 4 arms x 3 qids, 24 calls, 0 parse fallback by inspection.

| ID | Sev | Verdict | Fix (commit: this PR) | Status |
|---|---|---|---|---|
| AB1-1 | MAJOR | CONFIRMED | `parse_fail` wired to `parse_reader` fallback flag; `parse_fallback` per row; test `test_parse_fail_counted` | fixed, re-audit r2 |
| AB1-2 | MAJOR | CONFIRMED | est = ceil(2.0n); plan cap 900 (reserve 100); kill switch est+10; partial calls persisted on reader/judge failure (`partial` ledger rows). Uncounted by `lme/llm.py` (r2 #3): 429/5xx, timeouts/connection errors, empty bodies, length-without-ANSWER retries, reasoning-fallback second request. Mitigation: 2.0/qid margin vs ~1.8 measured, dashboard check after each scored phase. The est+10 kill switch bounds only counted calls | fixed except attempt counting (documented limit) |
| AB1-3 | MAJOR | CONFIRMED | rows now carry `finish_reason`, `tokens_in/out`, `prompt_sha256`; metrics `truncated_length` | fixed |
| AB1-4 | MINOR | PARTLY CONFIRMED | curly apostrophe normalised; `abstain_long` flag on rows (hedged abstentions reviewed in validity audit). Substring rule kept: changing it would break comparability with s12 and CUR-RERUN is scored by the same rule | fixed (flag) |
| AB1-5 | MINOR | CONFIRMED | no silent pin fallback; `fresh40` needs `--allow-fresh40` | fixed |
| AB1-6 | MAJOR | CONFIRMED | `scripts/s13_summarize.py` + `tests/test_s13_replay_mechanics.py` (13 tests incl. winner guard/tie-break/tie, ASM, heldout refusal, 0 retrieval) | fixed; summariser frozen before val40 (sha in plan) |
| AB1-7 | MINOR | ACCEPTED RISK | no `--resume`; a crashed arm is rerun and re-bills the full arm: reader/judge cache is read only under `LME_REPLAY=1` (r2 #4 corrected the earlier wrong 'cache serves at 0 cost'). Start-up now refuses `LME_REPLAY=1` so CUR-RERUN stays a live read | accepted risk (<=~80 calls per crash) |
| AB1-8 | NOTE | RECORDED | prompt-wording differences (no "most recent fact" sentence in TEMP/CON/SCRATCH-SOFT) and per-question judge go in the report | open |

### audit-base r2 (after fixes + debug8) - TRUSTWORTHY WITH CAVEATS
Report: `audits/2026-11-26-audit-base-r2.md`. Debug8: 6 arms x 8 qids, 90 calls, ledger 114 = `budget_day.json`.

| ID | Sev | Verdict | Disposition | Status |
|---|---|---|---|---|
| AB2-1 | MAJOR | CONFIRMED (9 val40 qids are hard30/mini; 8 in the ALL-gold answerable board; 22 selection-clean rows) | SC1 below: report a selection-clean board; a winner counts as confirmation only if clean net > 0 | fixed |
| AB2-2 | MAJOR | CONFIRMED | summariser rejects fake runs, requires qids == set file, missing pack status -> abort, records run dirs, flags `inputs_compromised` (parse_fail/truncation) | fixed |
| AB2-3 | MINOR | CONFIRMED | disposition text corrected (AB1-2) | fixed |
| AB2-4 | MINOR | CONFIRMED | AB1-7 text corrected; `LME_REPLAY=1` refused at start | fixed |
| AB2-5 | MINOR | CONFIRMED | `NO-GAIN` status if best net <= 0. Length ratio and >3x flag are noisy on short golds (debug8: 13.75 for three arms); blind rater will use net-win answers only, flag is context, not a gate | fixed / noted |
| AB2-6 | MINOR | ACCEPTED | after val40: 0-call check of label disagreements among identical answers | open |
| AB2-7 | MINOR | RECORDED | knowledge-update deltas for TEMP/CON/SCRATCH/COMB confounded with dropped recency sentence | report |
| AB2-8 | MINOR | CONFIRMED | actual count: 16 tests pass (`tests/test_s13_*.py`) | fixed |
| AB2-9 | MINOR | ACCEPTED | after val40: count rows lacking `ANSWER:` per arm vs tokens_out | open |

## SPEC-CHANGE (before any scored s13 call)

| ID | Date | Change | Reason |
|---|---|---|---|
| SC1 | 2026-11-26 | (a) Primary paired-net board = ALL-gold **answerable** (non-`_abs`) val40 rows, n=30; `_abs` rows enter only via the OVER-ANS guard and are reported separately. (b) Add selection-clean sub-board (ALL-gold answerable minus hard30 ∪ mini, n=22). Winner ranking unchanged (full primary board); a winner is a *confirmation* claim only if clean net > 0. (c) `NO-GAIN` when best eligible net <= 0. | audit r2 #1, #5; an arm abstaining more must not win on `_abs` rows; val40 contains selection movers. |

### audit-experiment-results r1 (Phase A val40) - TRUSTWORTHY WITH CAVEATS
Report: `audits/2026-11-26-audit-experiment-results-r1.md`. Blind grader (no arm names, 12 items: 4 TEMP wins + 8 long correct): 12/12 CORRECT, agrees with judge on all; one verbose-risk (06878be2 preference list).

| ID | Sev | Verdict | Disposition |
|---|---|---|---|
| AE1-1 | MAJOR | CONFIRMED | TEMP logged **Promising**, not Winner: 4/0, sign p=0.125 (clean 3/0, p=0.25); 2 of 4 wins shared by all five arms (06878be2 OVER-ABS conversion, 2788b940), so cause (temporal wording vs scratchpad vs soft abstention) not isolated; max-of-5 selection on the same 30 rows |
| AE1-2 | NOTE | CONFIRMED | CUR-RERUN equals saved A72 text on 38/40 (case-only and one reworded); only label change 06878be2 (rule vs batched judge) - baseline noise ~0 |
| AE1-3 | MINOR | CONFIRMED | verbosity not shown as artifact (SCRATCH-SOFT longest, +1; REASON-CUE shortest, +1); judge returns bare yes/no (no rationale); `>3x gold` flag mostly short golds |
| AE1-4 | MINOR | CONFIRMED | blind set lacked negative controls; extended in a follow-up check (see PN-A3) |
| AE1-5 | MINOR | CONFIRMED | OVER-ANS 1 = `6456829e_abs` partial abstention ("I don't have information about chili..." not caught by paraphrase list), judge said correct; guard at the +1 limit; paraphrase list not changed mid-stage |
| AE1-6 | MINOR | CONFIRMED | 9 overlap qids are exactly hard30 members |
| AE1-7 | NOTE | CONFIRMED | REASON-CUE a89d7624 truncated at 1200 (answer wrong in all arms anyway); rankings unchanged |
| AE1-8 | NOTE | CONFIRMED | ledger 24+90+428=542 = budget_day; uncounted retries possible (long gaps in ledger) |

## SPEC-CHANGE SC2 (before any Phase B scored call)
Summariser/replay extended for M (no rule change): sets `m_union61`, `m_union61_a75`, `m_union61_a82`; gold-pack status from `artifacts/m-gold-pack-status.jsonl` (zero-call, A72 ALL 37 / PARTIAL 13 / ABSENT 11; A75 47/8/6; A82 44/10/7). **Finding PN-B0:** all 61 m_union61 qids are in hard30 ∪ val40, and val40 became selection data when TEMP was picked on it. There is no selection-clean M board (n_clean = 0). Phase B on M therefore measures robustness to harder packs on the *same* questions, never independent confirmation; confirmation lives in Phase C (fresh40) and the unrun held-out 110.

## SPEC-CHANGE SC3 (before B2-B4; while B1 CUR-RERUN was running - additive, reader path for instr arms unchanged)
1. **Baseline for A75-M / A82-M = saved A75/A82 answers rescored with the `_abs`-only rule** (`--baseline-saved`, 0 calls), not a fresh CUR-RERUN. Reason: a fresh CUR-RERUN per M pack costs ~120 calls each and does not fit the 900 cap alongside E2/D2; on val40, CUR-RERUN matched saved A72 text on 38/40 (AE1-2), so reader noise is ~0, and the only label change (06878be2) came from the rule, which the rescore applies. B1 (A72-M) keeps a fresh CUR-RERUN. Saved labels come from the older batched judge; report this in the verdict.
2. **Missing-context qids:** `5d3d2817` has no memory in the A75 prompts file; the replay skips it (`missing_context` in metrics) and the summariser compares on qids every arm answered. No retrieval is run for it.
3. **E2** (`lme/s13_methods.py`): call 1 extracts per-session notes from the whole saved pack; call 2 composes from the notes alone using the TEMP instruction (so E2 vs TEMP isolates extract-then-compose). 3 calls/qid with the judge. **D2:** one extraction call per packed session (10), then the same compose call; per-qid cap = sessions + 1 reader calls plus the judge (13/qid estimate). Planted-bug tests: `tests/test_s13_methods.py` (compose never sees the raw pack, per-qid cap trips, 0 retrieve calls).
4. **SC4 D2 subset:** the brief asked ~20 deep-gold A75 questions. Deep-gold = non-`_abs`, A75 gold ALL in pack, and a gold session ranked >= 4 (`scripts/s13_deep_gold.py`, outcome-blind). Only 8 qualify at rank >= 6 and 12 at >= 4 (23 at >= 3). Chosen: rank >= 4, n=12 (cost ~156 calls instead of ~260). n=12 is descriptive only: no sign-test claim is drawn from it. Summariser set `deep_gold_a75` reuses TEMP/E2/baseline rows from the parent M runs, filtered to the subset.

## SPEC-CHANGE SC5 (E2/D2 extraction prompt, before any scored E2/D2 call)
Smoke on deep-gold qids 720133ac / 07741c45 / 06878be2 (real: E2 8 calls, D2 23 calls; counts 752 -> 783) showed mechanics are correct but the first extraction prompt let the model answer `NONE` on a multi-fact question. A **recall-biased rule** was added to both extraction prompts (include when unsure; keep older and newer values with dates; list every item/amount for totals). The edit follows the method's design (extraction must not filter on a guess) and not any gold answer; no further prompt edits are allowed. The three smoke qids stay in the D2 subset and are flagged `seen_in_smoke` in the report; the smoke dirs under `S13-E2__deep_gold_a75/` and `S13-D2__deep_gold_a75/` are smoke only and are not scored (qid sets differ from the set file).

## audit-base r3 (E2/D2/saved baseline) - verdict TRUSTWORTHY WITH CAVEATS; report `audits/2026-11-26-audit-base-r3.md`
| ID | Sev | Status | Disposition | State |
|---|---|---|---|---|
| AB3-1 | BLOCKING(B4) | CONFIRMED (the pre-commit pytest run deleted the real D2 smoke dir) | Test output now redirected to `tmp_path` (autouse fixture); the glob/rmtree is gone. Smoke re-run (E2 and D2, 3 qids each). | fixed |
| AB3-2 | MAJOR | CONFIRMED by reading llm.py | Extraction calls use `role="extract"` (no length-without-ANSWER retry; truncated notes are kept). Test `test_truncated_extraction_is_kept_not_retried` (1 request, 1 counted). `D2_EXTRACT_MAX_TOKENS` 300 -> 600 (call parameter, not a prompt edit). Per-extraction `extract_finish`, `extract_tokens_out`, `extract_prompt_sha256` recorded; `extract_truncated` now live. | fixed |
| AB3-3 | MAJOR | CONFIRMED | Real smoke with the SC5 prompt + fixed code: E2 and D2 on 720133ac/07741c45/06878be2 (6 qid-runs, counts 783 -> 827). Notes, finish reasons and answers inspected; mechanics correct. debug8 for E2/D2 runs first thing on 2026-11-27 (budgeted below). `seen_in_smoke` implemented in the summariser. | fixed (debug8 open) |
| AB3-4 | MAJOR | CONFIRMED by 0-call diff on A72-M: fresh CUR-RERUN vs saved rescored: text identical 50/61, 5 label flips, 31 vs 34 correct. Reader/judge drift on M is real and is as large as TEMP's B1 net (+3). | SC3 point 1 reversed (SC6 below): fresh CUR-RERUN on A75-M and A82-M; saved baseline kept only as a secondary descriptive comparison. | fixed |
| AB3-5 | MINOR | CONFIRMED | D2 cap trip now persists the partial calls before raising; cap kept as a sanity check, not a bound (uncounted retries remain; dashboard check after each phase). | fixed |
| AB3-6 | MINOR | CONFIRMED (parser artifact) | SC3 wording corrected; summariser asserts missing-context qids are a subset of {5d3d2817}. Parser not changed (post-freeze, ALL-gold board unaffected). | fixed |
| AB3-7 | MINOR | CONFIRMED | `descriptive_only` flag (ALL-gold n < 20) and `seen_in_smoke` in summary json/md; run dir already printed per arm. | partly fixed |
| AB3-9 | MINOR | CONFIRMED | See AB3-2. | fixed |

## SPEC-CHANGE SC6 (before B2; supersedes SC3 point 1 and the SC3 missing-context wording)
- **Baselines on M:** fresh CUR-RERUN on A72-M (done), A75-M and A82-M. Reason: 0-call diff of fresh vs saved CUR on A72-M shows 11/61 answers differ and 5 label flips (saved 34 vs fresh 31 correct), so a saved-answer baseline would mix reader/judge drift into the paired net. This also bounds B1: a +3 net on A72-M is the same size as the reader noise measured by an identical-prompt rerun. B1 stays "directional, robustness-only".
- **5d3d2817:** a parser artifact in `analysis/s10/prompts_extract.py` (an `## Origins` line inside its pack), not an absent pack; skipped, safe for the ALL-gold board.
- **Day-2 (2026-11-27) budget plan (est., counted calls):** debug8 E2 ~22 + D2 (4 qids) ~28 = 50; B2: TEMP A75 ~105, CUR-RERUN A75 ~105, TEMP A82 ~105, CUR-RERUN A82 ~105 = 420; B3: E2 A75 ~170; B4: D2 12 qids ~140. Total ~780 of 900; run in this order and check the dashboard after B2.

## audit-experiment-results r2 (Phase B: B2-B4) - verdict TRUSTWORTHY WITH CAVEATS; report `audits/2026-11-27-audit-experiment-results-r2.md`
| ID | Sev | Status | Disposition |
|---|---|---|---|
| AE2-1 | MAJOR | CONFIRMED | "WIN" is a ranking under the frozen rule. Logged as Promising (A75, A82) and Failed (D2); no Winner claim on M. Code unchanged (frozen). |
| AE2-2 | MAJOR | CONFIRMED | M boards are one question set. Pooled distinct wins 10, losses 2. Robustness only, stated in EXPERIMENTS. |
| AE2-3 | MAJOR (D2) / MINOR (E2) | CONFIRMED (E2 vs TEMP 2/9, -7, p=0.065 by `scripts/s13_b_extras.py`) | E2 Marginal; D2 Failed as implemented (extractor under-recall; NONE sentinel on 5/12). Extraction truncation column not surfaced: 2 E2 rows at the 1200 cap, recorded, not re-run. |
| AE2-4 | MAJOR | CONFIRMED (0-call, `checks/s5-b-extras.json`) | Noise floor on A75: 4 flips, net 2; A82: 1 flip, net 1. TEMP A75 (+7) above noise; A82 (+4) barely. |
| AE2-5 | MINOR | CONFIRMED | Judge off-by-one tolerance on gpt4_21adecb5 (A75 9/3 without it); a89d7624 judge vs blind disagreement. Both kept as judge-primary. |
| AE2-6 | MINOR | CONFIRMED | Summary hygiene (extract_truncated not in trunc column). Not fixed (frozen code); recorded here. |
| AE2-7 | NOTE | CONFIRMED | seen_in_smoke flagged in summary; denominators unchanged. |
| AE2-8 | NOTE | REFUTED | Auditor read the working tree as the s11 branch; `git branch --show-current` is cursor/s13-reader-robustness-plan-exec-6f28. |

## Phase C1 (2026-11-28) - validity finding AC1-1 (MAJOR, CONFIRMED)
- fresh40 is a subset of the s12 pool120 development set (40/40 qids scored by S12-TEMP). The "selection-clean" test used only hard30, mini, val40 and held-out 110, and missed this. C1 is a replication (39/40 vs 36/40, +3, 3/0), not an independent confirmation; s12 on the same qids gave +4 (4/0).
- Consequence: fresh40 can't confirm TEMP. Screens of new methods (H1, S4, R5, R6) on fresh40 would be unseen only for those new arms; the TEMP and CUR comparison would still be contaminated for TEMP. Needs a replacement fresh set outside pool120 and all M/val/hard/held-out sets, with saved packs available (see audit report). Decision for the user.
- Audit report: `audits/2026-11-28-audit-experiment-results-c1-validity.md`. Bundle caveat: TEMP differs from CUR in four ways (scratchpad, temporal wording, abstention rule, recency line); cause not isolated.

## SPEC-CHANGE SC7 (2026-11-28, close-out): leak guard
- `lme/leak_guard.py`, `scripts/s13_leak_guard.py`, `tests/test_s13_leak_guard.py` added. `scripts/s13_replay.py` main() now calls `assert_disjoint` for any `--set fresh*` before scoring. Scoring code paths are unchanged; the only behavioural effect is that `--set fresh40` is refused (C1 ran before this change, results stay valid as a replication).
- Reason: AC1-1 (fresh40 inside pool120). The earlier selection-clean test omitted pool120 and union61.
- fresh-N result (0 calls): 0 questions pass the guard and have a saved pack, so no set was built (brief: stop if N < 25). See `checks/fresh-n-report.json`.

## SPEC-CHANGE SC8 (2026-11-28, close-out task 4/5): fresh-v1 confirmation + ablation (pre-registered before any pack build or scored run)
**Set.** `fresh_v1`: 40 qids drawn by `scripts/s13_fresh_v1_select.py` (seed 20261128, outcome-blind) from the 218 full500 questions that pass the leak guard (exact + `_abs` twin) against pool120, hard30, mini, val40, union61 and held-out 110. Stratified by type (proportional, largest remainder): KU 6, MS 10, SSA 5, SSP 3, SSU 6, TR 10; 4 are `_abs`. List sha256 `5000a5ee1c107f799fb8408c634b103bada74425c495cb42e4472a314a446cd3` (`artifacts/fresh_v1_qids.json`). Used once, then retired to the ban list.
**Packs.** Built with the production A72 config unchanged (`python3 -m lme.runner --arch A72 --mode real --set <list> --batch-judge 8`): store-all, hybrid BM25+bge-small RRF, raw query, k=5. No tuning. Gold-pack status (ALL/PARTIAL/ABSENT) is computed from retrieval, not from any reader outcome.
**Arms (reader-only replay, same packs, `LME_ALLOW_PAID=0`).** CUR-RERUN, CUR-RERUN-2 (same spec), TEMP, TEMP-2 (same spec), SCRATCH-ONLY, TEMP-WORDS-ONLY.
- SCRATCH-ONLY = `INSTR_TEMPORAL_NOABS_V1` with the two date sentences removed and "dated events and arithmetic" replaced by "relevant facts": REASONING kept, no date/time instruction.
- TEMP-WORDS-ONLY = same prompt with the REASONING field removed; the two date sentences stay and the clause becomes "Use the dates and compute any time differences, then write ANSWER."
- Both keep TEMP's abstention clause and EVIDENCE line. Not isolated here (stated limit): the abstention clause and the dropped "most recent fact" line stay bundled with every TEMP-family arm, so "TEMP's gain" is attributed only between scratchpad (S) and temporal wording (W).
- Prompts are exact string derivations (`lme/prompts.py`, asserts at import); tests pin the differences.
**Primary board.** ALL-gold, answerable (non-`_abs`) rows of fresh_v1; paired vs CUR-RERUN (run 1), and each "-2" arm vs CUR-RERUN-2 (run 2). Judge = the pinned s12 judge, exact rule for `_abs`. Exact two-sided sign test is reported; it is not a gate.
**Verdict rules (frozen).**
1. *Keep TEMP as default reader = YES* only if all hold: (a) net(TEMP vs CUR-RERUN) >= +1 and net(TEMP-2 vs CUR-RERUN-2) >= +1 on the primary board; (b) `_abs` OVER-ANS(TEMP) <= CUR + 1 in both pairs; (c) over-abstention on answerable rows (abstain text on non-`_abs`) not above CUR by more than +1 in both pairs; (d) no parse failures or truncations that change a label. Otherwise NO (reported as "not supported", not as "harmful"). With ~25-30 primary rows a YES is a rank-level verdict, not significance; the p-values go next to it.
2. *Driver.* Mean net vs CUR across the two pairings for TEMP, SCRATCH-ONLY (one run, vs CUR run 1) and TEMP-WORDS-ONLY (one run, vs CUR run 1). If verdict 1 is NO there is nothing to attribute. If YES: the component whose net is >= 70% of TEMP's mean net and >= +1 drives it; both -> "both"; neither -> "bundle/interaction or noise".
3. *Noise floor.* Per-qid correctness flips between CUR-RERUN and CUR-RERUN-2, and between TEMP and TEMP-2, on the primary board and on all 40. An effect counts as above noise only if the mean TEMP-vs-CUR net exceeds half of the larger flip count (a net of random flips is at most the flip count, typically about half); this threshold is a stated heuristic.
4. *Also reported:* per-arm accuracy (all 40 and primary board), per-type delta, `_abs` guard, over-abstention, median answer length (chars), parse_fail/truncated.
5. *Blind rater* on discordant qids (any run's judge label differs from CUR-RERUN run 1 on the primary board or any of the six runs disagree with each other), all distinct answers shuffled with arm labels hidden; rater sees question, gold, answer only. Judge-primary stays the scored label; blind agreement is reported.
**Budget (est., counted calls; cap 900 plan / 100 reserve; 202 used on 2026-11-28).** Pack build ~45-60; gates (smoke3 + debug8 on val40 packs) for the two new arms ~42; six scored arms 40 qids x ~2 = ~470. Total ~560-600 of ~698 left. Stop if the ledger passes 800.
**Not done (brief):** no H1/S4/R5/R6, no E2/D2 fixes, no Phase D, no tuning, no merge.

## audit-experiment-results r1 (fresh-v1, SC8) - verdict TRUSTWORTHY WITH CAVEATS; report `audits/2026-11-28-audit-experiment-results-fresh-v1.md`
| ID | Sev | Status | Disposition |
|---|---|---|---|
| AF1-1 | MAJOR | CONFIRMED (0-call recount: blind nets 1/1; blind-adjusted `_abs` over-answer TEMP 1, TEMP-2 1) | Frozen verdict kept (NO); the note now says the NO is decided by the contested `80ec1f4f_abs` item, that blind labels give YES at rank level (p = 1.0), and that the judge, not the rule, scored "0". Verdict reworded to "not supported", not "worse". |
| AF1-2 | MAJOR | CONFIRMED | Driver paragraph replaced: no component identifiable (rule 2 n/a); shared wins are wrong CUR answers, not abstentions; abstention clause, recency line and a neutral-rewording control remain untested. |
| AF1-3 | MINOR | CONFIRMED | "Supports" wording softened to "consistent with ... not distinguishable from zero". |
| AF1-4 | MINOR | CONFIRMED | Noise floor restated as at least 1-2 rows from one replicate pair, judge variance excluded; the heuristic's laxness stated; same-day drift caveat added. |
| AF1-5 | MINOR | CONFIRMED for `a2f3aa27` (soft refusal in TEMP and TEMP-2); REFUTED for `1cea1afa` (correct answer with a caveat) | Over-abstention reported as 3/1 strict and 4/2 counting the soft refusal. Accuracy unaffected. |
| AF1-6 | MINOR | CONFIRMED | Blind rater process recorded: a generalPurpose subagent was given only `checks/fresh-v1-blind-items.json` (id, question, gold, answer; shuffled, no arm, qid or judge label) with written criteria and told not to open any other file; the key was written by the same script but not referenced in its prompt. Isolation cannot be proven from outside. Concordant rows were not rated; answer style leaks the arm family. |
| AF1-7 | MINOR | CONFIRMED | Median length ratio and answers > 3x gold added to the note (CUR 7, TEMP 22). |
| AF1-8 | MINOR | CONFIRMED, resolved | SC8 commit 0eb5f5c (10:42) precedes the pack run (10:42:57, git sha 296e809). `git diff bb08ac9 296e809 -- lme/` has no retrieval or embedding file; pipeline/write/data/llm changes are additive or opt-in. |
| AF1-9 | NOTE | CONFIRMED | `fresh_v1` contains the twin pair `80ec1f4f`/`80ec1f4f_abs` (guard checks bans, not twins inside a set): effective n about 39. Disclosed in the note. |
