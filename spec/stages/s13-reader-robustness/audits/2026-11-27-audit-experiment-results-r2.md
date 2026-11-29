sha256-of-body: 610881b6a11ee27e1d97919f88546aa94d48a4ef64a890f9f4ee02583b43bb6b

# audit-experiment-results r2 - Phase B (B2 A75-M/A82-M, B3 E2, B4 D2) - s13 - 2026-11-27

Auditor: audit-experiment-results (agent bc-e330f7cd-38c7-52e7-bb97-028e46e626f4), read-only (Ask mode). Executor note: condensed; verdict, computed numbers, issues, and wording are kept. Snapshot: branch cursor/s13-reader-robustness-plan-exec-6f28; budget day 2026-11-27 count 771.

## Verdict: TRUSTWORTHY WITH CAVEATS
Numbers and p-values recomputed from raw rows match. The "WIN" label overstates M evidence; E2 and D2 conclusions are narrower than the tables suggest. Blocking: none, provided wording below is used.

## Recomputed boards
- A75 ALL-gold n=42: TEMP 9/2 (net +7), sign p=0.065. All-n +8 (10/2), includes one hedge-judged `_abs` row.
- A82 ALL-gold n=39: TEMP 4/0 (net +4), p=0.125.
- Deep-gold n=12 (descriptive): CUR 3, TEMP 7, E2 5, D2 1.
- Counts reconcile: A75 60 run (5d3d2817 excluded, SC6); A82 61; E2 60; D2 12. Reader finish_reason all `stop`; parse_fail 0.

## Issues
1. MAJOR "WIN" / "Winner: TEMP" on M is a rank under the frozen rule, not a significance verdict (no threshold). Relabel in the executor text; do not log as Winner. (Code left unchanged: frozen.)
2. MAJOR M questions are one set. Across A72, A75 and A82, the same 61 questions. Pooled win ids: 10 distinct winning questions, 2 losses (not 13 and 2). A82 wins are 3/4 also A75 wins. Deep-gold 4/0 is a subset of A75 wins. M is robustness only.
3. MAJOR (D2) and MINOR (E2):
   - E2 vs CUR-RERUN: 5/5, net 0, p=1.0 (all-n 7/5, both extra wins `_abs`).
   - E2 vs TEMP (same compose instruction, the clean isolation): 2 wins / 9 losses, net -7, p=0.065 (confirmed by script `scripts/s13_b_extras.py`).
   - E2 mechanism: 18 abstentions (TEMP 12); extraction loses facts (e.g. 6456829e). Two extractions hit the 1200-token cap (06878be2, ce6d2d27 a repeated-line loop); the summary column `trunc` does not show extraction truncation.
   - D2: 1/12. 5 of 12 rows have notes "(no relevant notes were extracted)" with 3 output tokens on all sessions, i.e. the NONE sentinel: extractor under-recall. The same packs gave TEMP/CUR correct answers (720133ac: $25 in s205 and $50 in s453 are both in the pack). Extractor per-session input is not saved, so the cause is not isolated. D2 as implemented fails on this set; it says nothing about deep-gold in general.
4. MAJOR noise floor on the boards actually used (now measured, `checks/s5-b-extras.json`, 0 calls):
   - A75: fresh CUR vs saved CUR: 4 label flips, 9 text diffs, net magnitude 2. TEMP +7 is above it.
   - A82: 1 flip, 4 text diffs, net 1. TEMP +4 is above it, but only just, on 61 questions.
5. MINOR judge leniency: gpt4_21adecb5 "7 months" vs gold "6 months" judged correct under the official off-by-one rule; without it A75 would be 9/3 (net +6). a89d7624 (TEMP A75): judge says wrong, blind rater says correct (the only blind disagreement). Preference items are judge-unstable.
6. MINOR hygiene: summary `trunc`/`inputs_compromised` ignore `extract_truncated`; header lacks "61 in, 1 excluded"; judge rows logged for D2 but not E2 in calls.jsonl; ledger 771 consistent with per-run sums (23, 50, 157, 265, 365, 470, 632, 771).
7. NOTE seen_in_smoke (06878be2, 07741c45, 720133ac) are in the D2/E2 n=12 denominator; SC5 prompt was edited after their smoke output. Honest; does not change any reported difference (smoke was 0/3 for D2 before and after SC5, and E2 1/3 both times).

## Blind check (74 items; key opened after verdicts)
73/74 agree (`checks/s5-blind-agreement.json`). Disagreement: D02 = a89d7624 (judge wrong, blind right). On the 27 arm-side judge-correct items, blind agrees on all 27. Covers discordant pairs only; not 6456829e_abs, not "7 months", not concordant items.

## Recommended EXPERIMENTS.md wording
- B2 A75-M, TEMP vs fresh CUR: Promising (not Winner). ALL-gold +7 (9/2), p=0.065; all-n +8. Same 61 qids as A72/A82: robustness only.
- B2 A82-M, TEMP vs fresh CUR: Promising (weak). +4 (4/0), p=0.125. 3 of 4 wins also on A75: not a replication.
- B3 E2 A75-M: Marginal vs CUR (net 0). Worse than TEMP under the same compose instruction (2/9, -7, p=0.065).
- B4 D2 deep-gold n=12 (descriptive): Failed as implemented (1/12; extractor under-recall: 5/12 empty). Not "Dead" in general; do not claim deep-gold needs or does not need a different method.

## Cannot claim
- E2 or D2 is "Dead" in general.
- Any independent confirmation from M.
- Anything about deep-gold beyond these 12 questions.
