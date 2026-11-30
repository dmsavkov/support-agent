# Judge validity: s12-s6-blind25-gains

- Type: `judge_vs_human`
- Status: `normalized_legacy`
- Judge: `nvidia/nemotron-3-ultra-550b-a55b:free` prompt `lme/judge_prompts.py::get_anscheck_prompt (s12 reader-fix)`
- Rater: `agent` `generalPurpose:bc-f150d46a-2b0d-5792-b584-7c0e81b1d9b3`
- Sample: n=25 set=s12-reader-fix pool120 gains rule=25 frozen CUR->arm gains; pre-rated before looking at outcomes

## Agreement

- Scored: 25 (skipped 0)
- Agree: 25 | Disagree: 0
- Agreement rate: 100.000%
- Wilson 95% CI: [86.680%, 100.000%]

## Caveats

- Small samples have wide CIs; report CI, not just point estimate.
- Rater type matters (human vs agent vs model).
- This checks label agreement, not full error taxonomy.
