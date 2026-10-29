# Suggested edits to `.cursor/rules/spec.mdc`

Minimal. Line numbers refer to the current file.

1. Layout (lines 13–24). Add one line under `spec/`:
   ```
   PROJECT.md                   # project direction and blocks; short (≤40 lines); not a brief
   ```
   Fix the agents path under the tree: `.cursor/agents/*.md` (flat).

2. `brief.md` section (lines 51–58). Add:
   - "The brief is self-contained. Restate the essentials of the decisions it depends on (dataset, settings, budget, pinned models). Link the source as well."
   - "Groups (arch IDs, parents, run order) and expected values per group live in the brief. `orchestration.md` links to them."
   - Add "Prerequisites" to the field list: fixes that must land before execution, by ID.

3. `orchestration.md` section (lines 68–70). Add:
   - "Each subagent inventory also says what to check against: expected values, parents/baselines, known bad labels, proxy list, known-issue file."
   - "Audits run per group (or per batch named in the brief), not per run."
   - "An audit blocks progression: the next group starts only after its report is saved and every blocking issue has a verdict in `fix_plan.md`."

4. Handing off (from line 93). Add:
   - "Subagents are `readonly`. They return the report as the final message. The executor saves it verbatim to `audits/<date>-<agent>-<group>.md`, adds its sha256, and does not edit it."
   - "Agent files are flat in `.cursor/agents/`. Extensions reference `.cursor/agents/audit-base.md` by repo path."

5. `EXPERIMENTS.md` rule (line 49). Add: "A result later found invalid gets a correction row that references the old ID."
