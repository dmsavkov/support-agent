# Judge validity: s12-s6-blind-combined

- Type: `judge_vs_human`
- Status: `normalized_legacy`
- Judge: `nvidia/nemotron-3-ultra-550b-a55b:free` prompt `lme/judge_prompts.py::get_anscheck_prompt (s12 reader-fix)`
- Rater: `agent` `s12-blind-combined-rater`
- Sample: n=34 set=s12-reader-fix pool120 gains+losses rule=S12 combined blind gains+losses; synthesized from agreement rows

## Agreement

- Scored: 34 (skipped 0)
- Agree: 33 | Disagree: 1
- Agreement rate: 97.059%
- Wilson 95% CI: [85.084%, 99.479%]

## Disagreements

| item_id | qid | arm | judge | rater | note |
|---|---|---|---:|---:|---|
| L05 | gpt4_f49edff3 | CON | False | True |  |

## Caveats

- Small samples have wide CIs; report CI, not just point estimate.
- Rater type matters (human vs agent vs model).
- This checks label agreement, not full error taxonomy.
