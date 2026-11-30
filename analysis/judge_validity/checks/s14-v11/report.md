# Judge validity: s14-v11 (packet built, not yet rated)

- Seed 20261201; 50 items; rule `abs_only`; zero LLM calls.
- Rater instruction: `spec/stages/s14-closeout/artifacts/judge-packet-v11.rater-prompt.md`; packet: `spec/stages/s14-closeout/artifacts/judge-packet-v11.json`.
- Score with `python3 scripts/s14_judge_packet.py score --verdicts <rater jsonl>`.

## Strata (realised counts)

- question_type: knowledge-update=9, multi-session=9, single-session-assistant=8, single-session-preference=8, single-session-user=8, temporal-reasoning=8
- arm_family: A5x-A7x=8, A75=7, A82=8, CUR=9, OTHER=9, TEMP=9
- judge_verdict: correct=25, incorrect=25
- abstention_question: abs=8, non_abs=42
- arm: A72=5, S12-A53=2, S12-A71=1, S12-COMB=2, S12-CON=4, S12-CUR=3, S12-REASON-CUR=1, S12-TEMP=3, S13-CON=2, S13-CUR-RERUN=10, S13-D2=2, S13-E2=2, S13-SCRATCH-ONLY=1, S13-TEMP=9, S13-TEMP-2=2, S13-TEMP-WORDS-ONLY=1
