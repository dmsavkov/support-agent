# Judge validity: s13-c1-blind

- Type: `judge_vs_human`
- Status: `normalized_legacy`
- Judge: `nvidia/nemotron-3-ultra-550b-a55b:free` prompt `lme/judge_prompts.py::get_anscheck_prompt (s13 same Ultra judge as s12, per brief)`
- Rater: `agent_or_human` `s13-c1-blind-rater`
- Sample: n=30 set=s13 c1 rule=S13 C1 blind sample

## Agreement

- Scored: 30 (skipped 30)
- Agree: 30 | Disagree: 0
- Agreement rate: 100.000%
- Wilson 95% CI: [88.648%, 100.000%]

## Caveats

- Small samples have wide CIs; report CI, not just point estimate.
- Rater type matters (human vs agent vs model).
- This checks label agreement, not full error taxonomy.
