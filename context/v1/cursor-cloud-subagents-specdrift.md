# Cursor cloud agents, subagent handoffs, and spec drift (Oct 28, 2026)
Sources (fetched 2026-10-28): cursor.com/docs/cloud-agent · /cloud-agent/setup · /cloud-agent/api/endpoints · /agent/subagents · ghuntley.com/ralph · anthropic.com/engineering/effective-harnesses-for-long-running-agents (verified earlier) · github.com/github/spec-kit (page reachable; command details unverified this pass).

## 1. Cloud agents
**What:** the same Cursor agent, running in an isolated Ubuntu VM with your repo cloned. Formerly called "Background Agents".
**Triggers:** cursor.com/agents (web), Desktop (pick Cloud), iOS, Slack `@cursor`, `@cursor` comment on a GitHub PR or issue (or a Bitbucket PR), Linear, the REST API `POST /v1/agents`, and `/in-cloud` from a local session.
**Run end to end:**
1. A trigger arrives with a prompt and a model (`model.id` + `params` via the API).
2. The environment resolves: personal saved env, then team saved env, then `.cursor/environment.json`.
3. The VM boots from the active **Build**. A Build = base image + repo clone + `install`, with disk state snapshotted. Processes and exported env vars are not kept.
4. `start` runs, then the `terminals` (tmux).
5. Secrets are injected as env vars.
6. The agent loop runs. It reads AGENTS.md, has subagents, MCP, hooks, and can run tests or a browser.
7. It pushes a `cursor/...` branch (or the current branch if `workOnCurrentBranch`) and optionally opens a PR (`autoCreatePR`). It also produces artifacts (screenshots, video, logs).
**Requirements:**
- Plan: Premium+, Teams, Enterprise or a **legacy paid plan**. Free and Plus are excluded.
- A source-control connection with **read-write** access to the repo and submodules.
- A spend limit, which you set on first use.
- Billing on legacy request-based plans: "API rates plus the Max Mode upcharge against your included requests".
**environment.json fields (as documented):** `build.dockerfile`, `build.context` (paths relative to `.cursor/`), `snapshot`, `install` (idempotent, runs per Build), `start`, `terminals`. The full schema is linked from the setup docs.
**Secrets:** the dashboard Secrets tab (runtime_secret, environment_variable, build_secret), either environment-scoped or team/personal. They are injected at agent start, so a running agent doesn't see new ones. The API also takes per-agent `envVars` (beta, silently ignored if not enabled). OIDC and AWS IAM roles are supported.
**Network:** outbound domains can be restricted (allowlist, see the "Cloud Agent security and network" page; details not fetched). Private services are reachable via Tailscale (userspace mode) or Cloudflare Tunnel.
**Data placement:**
| Data | Where |
|---|---|
| Code, specs, plan files, small fixtures (<~10 MB) | repo |
| Large datasets (tau2 tasks, LongMemEval haystacks) | fetched in `install` from a URL/bucket, using a token from Secrets; cached in the Build |
| API keys, DeepSeek key, bucket tokens | Cursor Secrets only, never in the repo or environment.json |
| Private Russian docs (context pack) | private repo or a secret-gated fetch; strip personal and client data; remember the content goes to model providers |
| **Held-out eval answers / grader** | NOT in the repo. The grader fetches them at grading time, or they're encrypted with the key held outside the agent. Best option: grade outside the VM (your machine or CI) on the pushed branch |
**Cheap testing before long runs:**
1. Run the setup and confirm a Build succeeds (Builds tab has logs).
2. Smoke task: "run `make test`, report the exit code, change nothing".
3. A task that proves secrets and data fetch work (print the dataset row count, never the secret).
4. Pilot one real item; read token usage at `GET /v1/agents/{id}/usage`.
5. Set the spend limit, then scale.
**Results back:** branch/PR, `result` text (`GET /v1/agents/{id}/runs/{runId}`), the SSE stream, artifacts (`/v1/agents/{id}/artifacts` + a 15-min presigned download), and the built-in Cloud MCP for transcripts and setup logs.

## 2. Subagents
**Definition:** `.cursor/agents/<name>.md` (also `.claude/agents`, `.codex/agents`, `~/.cursor/agents`). Frontmatter fields:
- `name`
- `description` (drives auto-delegation; "use proactively" encourages it)
- `model` (`inherit` or an ID, with `[effort=high,context=300k]` style params)
- `readonly` (no edits, no state-changing shell)
- `is_background`
**Invocation:** automatic, or `/name ...`, or by naming it in natural language. Several Task calls in one message run in parallel. You can ask for isolated copies (worktree or cloud VM per subagent). They can be resumed by agent ID. Nesting goes one level: the main agent and its direct subagents can spawn, but grandchildren can't.
**Context:** the subagent starts clean, with only the prompt the parent writes. It inherits tools and MCP; cloud subagents use the team MCP config.
**Return:** a single final message, or an error status. Background subagents write to `~/.cursor/subagents/`.
**Cost:** each subagent has its own context, so 5 parallel ≈ 5× tokens.
**Legacy-plan quirk (docs):** "On legacy request-based plans without Max Mode, subagents run using Composer regardless of any `model` configuration." With Max Mode, they default to the parent model.
**Brief template (parent → subagent):**
```
GOAL: <one sentence, the outcome>
WHY: <how it serves the spec item / fix_plan item #>
INPUTS: <paths, commits, data locations — no pasted blobs>
CONSTRAINTS: <don't touch tests/, evals/, spec/; no network; budget>
DONE WHEN: <command that must pass / observable check>
OUTPUT: write details to <path>; return the template below, ≤200 words
```
**Return template (subagent → parent):**
```
STATUS: done | partial | blocked
RESULT: <1–3 lines>
FILES CHANGED: <paths>
EVIDENCE: <command + exit code / test counts / file path of log>
OPEN ISSUES: <items for fix_plan.md>
```
Rules: large outputs go to files and you return paths; the verifier is `readonly: true` and must not be the subagent that did the work; Ralph's rule is one subagent for build/test (backpressure) and many for search.

## 3. Spec drift
Two kinds: (a) the **model drifts from the spec** (placeholders, scope creep, "already done" hallucinations, test edits); (b) the **spec goes stale versus reality** (the code or data shows the spec was wrong or incomplete).
**Files:**
- `plan.md` (= spec): the goal, the non-goals, numbered requirements R1..Rn each with an acceptance check, and a change log. It is the source of truth and changes only through an explicit, logged edit.
- `fix_plan.md`: a short prioritized to-do list of what's left. It's disposable and regenerable (Huntley deletes it and re-plans).
- `AGENTS.md`: how to build, test and run. Learnings only, no status.
**Per-loop ritual (Ralph + Anthropic harness):**
1. Read `plan.md` and `fix_plan.md`. Recite the goal plus the chosen item's requirement ID (recitation keeps the goal in recent attention).
2. Pick ONE top item. Search first ("don't assume not implemented").
3. Implement. Run the acceptance test for that R-id plus the suite.
4. Run the verifier subagent: diff vs requirement, placeholder/TODO grep, a check that no test or grader files changed.
5. Update `fix_plan.md` (remove done items, add found bugs). Commit with the R-id in the message. Next loop starts with fresh context.
**Anti-drift rules:**
- The spec wins. If the code must disagree, stop and propose a spec change (`SPEC-CHANGE:` note in fix_plan) instead of silently deviating.
- Acceptance tests are derived from the spec and kept read-only to the builder (hooks or `readonly`, a CI hash check).
- "No placeholder or minimal implementations." Periodic placeholder scans turn into fix_plan items.
- Tests carry a docstring saying why they exist, so future loops know whether a test may change.
- Keep `fix_plan.md` under ~30 lines; prune completed items.
**Against stale spec:**
- Planning mode every N loops or when the plan empties: compare the code against the spec, regenerate fix_plan, and flag spec inconsistencies for a **human** to approve.
- Keep a change log in plan.md.
- Run error analysis on failures to decide whether the cause is a bug or a spec error.
- Huntley lost a month to a lexer spec that defined a keyword twice.
- Spec-kit / Kiro style specs follow the same idea (spec → plan → tasks). Their exact commands are not verified here.
**Templates:** see the chat version (same).
