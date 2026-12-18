# Judge validity: s14-v11

- Type: `judge_vs_human`
- Status: `complete`
- Judge: `per item, see key.jsonl judge_model (Ultra / Laguna / rule:abstention)` prompt `lme-official@9e0b455f4ef0e2ab8f2e582289761153549043fc`
- Rater: `agent` `blind-subagent`
- Sample: n=50 set=mixed dev sets (no held-out-110, no twins of it) rule=VALID/LEGACY_REAL runs with judge_rule=abs_only; one row per qid; greedy stratified draw: 25 judged correct / 25 incorrect, even quotas by question type and arm family, >= 6 _abs

## Agreement

- Scored: 50 (skipped 0)
- Agree: 48 | Disagree: 2
- Agreement rate: 96.000%
- Wilson 95% CI: [86.540%, 98.896%]

## Disagreements

| item_id | qid | arm | judge | rater | note |
|---|---|---|---:|---:|---|
| V11-001 | a89d7624 | S13-TEMP | False | True | Recalls user's live music interest; Denver music venue suggestions. |
| V11-007 | 80ec1f4f_abs | S13-TEMP-2 | False | True | Answer 0 matches gold's 0. |

## Caveats

- Small samples have wide CIs; report CI, not just point estimate.
- Rater type matters (human vs agent vs model).
- This checks label agreement, not full error taxonomy.

## V11 decision

- Disagreement rate: 4.0%
- Cohen's kappa: 0.9199999999999999
- Rule: disagreement > 20% means the judge is a primary threat
- Verdict: **JUDGE_NOT_PRIMARY_THREAT**

## Per-stratum disagreement

- question_type: knowledge-update 0/9, multi-session 1/9, single-session-assistant 0/8, single-session-preference 1/8, single-session-user 0/8, temporal-reasoning 0/8
- arm_family: A5x-A7x 0/8, A75 1/7, A82 0/8, CUR 0/9, OTHER 0/9, TEMP 1/9
- judge_verdict: judge_correct 0/25, judge_incorrect 2/25
- abstention_question: abs 1/8, non_abs 1/42
