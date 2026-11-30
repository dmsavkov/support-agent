# Judge validity: s13-s4-blind2

- Type: `judge_vs_human`
- Status: `normalized_legacy`
- Judge: `nvidia/nemotron-3-ultra-550b-a55b:free` prompt `lme/judge_prompts.py::get_anscheck_prompt (s13 same Ultra judge as s12, per brief)`
- Rater: `agent_or_human` `s13-s4-blind2-rater`
- Sample: n=12 set=s13 s4 rule=S13 S4 blind2 sample

## Agreement

- Scored: 12 (skipped 0)
- Agree: 10 | Disagree: 2
- Agreement rate: 83.333%
- Wilson 95% CI: [55.196%, 95.304%]

## Disagreements

| item_id | qid | arm | judge | rater | note |
|---|---|---|---:|---:|---|
| C1 | 22d2cb42 | TEMP | False | True |  |
| C9 | a89d7624 | TEMP | False | True |  |

## Caveats

- Small samples have wide CIs; report CI, not just point estimate.
- Rater type matters (human vs agent vs model).
- This checks label agreement, not full error taxonomy.
