# Arm card R3: reasoning probe

- **Finding / paper section:** F3 (stronger reader) and TV (reasoning was sent but never verified).
- **Set:** 2 debug qids from `debug8` (dev); packs from the saved debug8 A72 run. Reads only, no judge.
- **Models / levels:** {NEM, ERN} x {reasoning off, on}; `reasoning_max_tokens = 800` for NEM, `reasoning_effort` for ERN. 4 requests.
- **Baseline:** the "off" row of the same model on the same qid.
- **Rule (methods.md R3):** `reasoning_tokens > 0` in raw usage for a model -> R4 (low) for that model; 0 or absent -> record "reasoning not exercised", skip R4. A row whose request was retried without reasoning (`reasoning_body_dropped`) does not count as "on".
- **Estimate:** 4 requests (approved in `plan.md`); preflight `--step R3 --estimate 4 --check-ernie`.
- **STD-ACC:** not applicable (reads only). **STD-COST:** `reasoning_tokens` (None when omitted, never 0), `finish_reason`, latency, tokens in/out.
- **Validity gates:** ERN row served by a non-ERN id -> `INVALID_MODEL`, stop.
