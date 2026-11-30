# Judge validity: s13-fresh-v1-blind

- Type: `judge_vs_human`
- Status: `normalized_legacy`
- Judge: `nvidia/nemotron-3-ultra-550b-a55b:free` prompt `lme/judge_prompts.py::get_anscheck_prompt (s13 same Ultra judge as s12, per brief)`
- Rater: `agent_or_human` `s13-fresh-v1-blind-rater`
- Sample: n=34 set=s13 fresh_v1 (40q, 32 primary) rule=Discordant-question blind sample; see fresh-v1 report/close note

## Agreement

- Scored: 34 (skipped 0)
- Agree: 29 | Disagree: 5
- Agreement rate: 85.294%
- Wilson 95% CI: [69.872%, 93.551%]

## Disagreements

| item_id | qid | arm | judge | rater | note |
|---|---|---|---:|---:|---|
| F015 | 80ec1f4f_abs | ['CUR-RERUN', 'CUR-RERUN-2', 'TEMP', 'SCRATCH-ONLY'] | True | False | Refusal; gold is 0 |
| F016 | 80ec1f4f_abs | ['TEMP-2', 'TEMP-WORDS-ONLY'] | False | True |  |
| F023 | b0479f84 | ['TEMP-2'] | False | True | Includes Tiger King and nature titles matching tastes |
| F012 | 66f24dbb | ['CUR-RERUN', 'CUR-RERUN-2'] | False | True |  |
| F007 | 57f827a0 | ['TEMP-WORDS-ONLY'] | True | False | Generic tips; ignores dresser replacement and mid-century style |

## Caveats

- Small samples have wide CIs; report CI, not just point estimate.
- Rater type matters (human vs agent vs model).
- This checks label agreement, not full error taxonomy.
