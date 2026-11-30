# Judge validity: s13-s5-blind

- Type: `judge_vs_human`
- Status: `normalized_legacy`
- Judge: `nvidia/nemotron-3-ultra-550b-a55b:free` prompt `lme/judge_prompts.py::get_anscheck_prompt (s13 same Ultra judge as s12, per brief)`
- Rater: `agent_or_human` `s13-s5-blind-rater`
- Sample: n=74 set=s13 s5 rule=S13 S5 blind sample

## Agreement

- Scored: 74 (skipped 74)
- Agree: 73 | Disagree: 1
- Agreement rate: 98.649%
- Wilson 95% CI: [92.734%, 99.761%]

## Caveats

- Small samples have wide CIs; report CI, not just point estimate.
- Rater type matters (human vs agent vs model).
- This checks label agreement, not full error taxonomy.
