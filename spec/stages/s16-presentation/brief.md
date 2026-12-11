# brief — s16 presentation, mechanism and failure anatomy (NEM only)

**Human-owned intent.** Agents write `plan.md` first (with pre-registered rules), then execute. Do not merge. Do not edit `closeout-report.md` or s15 reports.

## Intent

The s15 audit shifted the thesis to: **retrieval recall is not the lever; reading the evidence and how it is presented are.** It also left rivals open. s16 tests them and looks for new patterns. Questions:

1. Does the **order and position** of evidence in the pack change accuracy?
2. Is the gold-only gain a **structure leak or a distraction effect**, and how does accuracy fall as distractors are added?
3. What in TEMP works: **listing records, or just generating more text first**? Is it safe on abstention questions?
4. Is the reasoning gain real?
5. Do agents fail at **navigation or reading** when gold is guaranteed open?
6. What do the remaining failures look like, and which new hypotheses do they suggest?

## Hard constraints

- Reader: **NEM only.** ERN is gone; no substitute.
- Never touch the held-out 110.
- **Pre-register** before any LLM call: prediction, decision rule, and which C1–C9 claim each result would change. Do not change rules after seeing results; if you must, log why.
- Every arm logs tokens (in, out, reasoning), calls, retries, latency, pack sha, prompt version and served model. Silent retry without reasoning = fail loudly.
- Noise: ≤3/35, ≤5/61 or ≤3/30. Per-question paired flips + bootstrap CI clustered by question. Replicates estimate reader noise, not new samples.
- Selection only on dev. fresh_v2 only for pre-registered confirmations.
- Soft day ~900 calls. Priority order so each finished phase is usable alone.
- Reuse harness, judge (`_abs`-only), report scripts. Don’t edit CUR/TEMP prompts.
- New branch + PR; **do not merge.**

## Phases (priority order)

0. Zero-call groundwork  
1. Presentation factorial  
2. Distraction dose curve  
3. TEMP mechanism + FREE-COT + abs safety  
4. Reasoning replicated + confirmed  
5. Agents with guaranteed evidence  
6. Failure anatomy + new hypotheses  

## Report

`s16-report.md`, conclusion first. Propose C1–C9 / limitation diffs only; do not apply them.
