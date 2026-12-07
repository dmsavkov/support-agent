# Arm card R3: reasoning probe

- **Finding / paper section:** F3 (stronger reader) and TV (reasoning was sent but never verified).
- **Set:** 1 debug qid from `debug8` (dev); pack from the saved real debug8 A72 run `results/lme/A72/20261101_103141`. Reads only, no judge.
- **Models / levels:** {NEM, ERN} x {reasoning off, on}; `reasoning.max_tokens = 800` for both models (no `reasoning_effort`; fix_plan section H, audit r1 #6). 4 requests: 1 qid x 2 models x 2 settings.
- **Baseline:** the "off" row of the same model on the same qid.
- **Rule (methods.md R3):** `reasoning_tokens > 0` in raw usage for a model -> R4 (low) for that model; 0 or absent -> record "reasoning not exercised", skip R4. A row whose request was retried without reasoning (`reasoning_body_dropped`) does not count as "on"; for ERN that outcome reads "not exercised by this request form" and triggers an effort-mode probe before R4 is skipped. Extra evidence: `tokens_out` on minus off with `answer_chars`.
- **Estimate:** 4 requests (approved in `plan.md`); preflight `--step R3 --estimate 4 --check-ernie`.
- **STD-ACC:** not applicable (reads only). **STD-COST:** `reasoning_tokens` (None when omitted, never 0), `finish_reason`, latency, tokens in/out.
- **Validity gates:** ERN row served by a non-ERN id -> `INVALID_MODEL`, stop.
