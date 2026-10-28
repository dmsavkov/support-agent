# fix_plan

Stage 1 only. Spec: `context/v1/spec.html`. Contract: `project-intelligence/v1/STAGE.md`. Keep this list under 30 lines. The executor updates it in the same commit as the code. The executor does not edit the spec.

1. [plan] Accept `STAGE.md` (this file's parent contract).
2. [R-data] Download oracle JSON into `data/`. Commit `sets/debug8.json` and the nested id lists. Do not commit `data/`.
3. [R-harness] A02 + fake LLM on those 8 ids. 0 API calls. Log schema valid.
4. [R-real] Same 8, real reader + judge. Stop at 20 calls. Commit JSONL, prompts, reflection.
5. [R-verifier] One readonly subagent review committed as written.

SPEC-CHANGE? none
