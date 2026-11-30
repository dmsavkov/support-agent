# Judge validity: s12-s6-blind-losses

- Type: `judge_vs_human`
- Status: `normalized_legacy`
- Judge: `nvidia/nemotron-3-ultra-550b-a55b:free` prompt `lme/judge_prompts.py::get_anscheck_prompt (s12 reader-fix)`
- Rater: `agent` `s12-blind-losses-rater`
- Sample: n=9 set=s12-reader-fix pool120 losses rule=S12 blind losses sample

## Agreement

- Scored: 9 (skipped 0)
- Agree: 8 | Disagree: 1
- Agreement rate: 88.889%
- Wilson 95% CI: [56.499%, 98.011%]

## Disagreements

| item_id | qid | arm | judge | rater | note |
|---|---|---|---:|---:|---|
| L05 | gpt4_f49edff3 | CON | False | True |  |

## Caveats

- Small samples have wide CIs; report CI, not just point estimate.
- Rater type matters (human vs agent vs model).
- This checks label agreement, not full error taxonomy.
