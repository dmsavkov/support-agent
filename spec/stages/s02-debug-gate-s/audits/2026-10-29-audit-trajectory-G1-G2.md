sha256: e5892afcd33db661b6d4cf23fed0d8074d85bf0b95b8e19ee87cb5ab48b99897
auditor model = Composer (Task inherit)
source: G1-G2 audit-trajectory (bc-b128a9b0-15c5-5ba3-9ddb-dbbc88f742c1)

# audit-trajectory audit - s02-debug-gate-s - 2026-10-29

Snapshot: branch `cursor/s02-validity-g59-3637` HEAD `ad9ac01c77bd921addf9a36adda4ad8a9484ea73`; pinned run `git_sha` `2a9eec35cf93caece39196e743e71e5e0f7a5b38` for G1–G5 pins; pin file `results/lme/gate_s02.json`; invariant outputs `results/lme/_gate/G1-20261029_201608.json`, `G2-20261029_201608.json` (both `ok: true`, `issues: []`); also on disk `G3-…201609.json`, `G4-…201609.json` (`ok: true`), `all-20261029_201543.json` (`ok: false`); budget `cache/budget_day.json` day `2026-10-29` count **937/950**; experiment audits `audits/2026-10-29-audit-experiment-results-G1.md` and `-G2.md` (identical sha256 header `24872c93…`); plan freeze commit claimed `2dc948ef…`.

Purpose: Given everything executed so far in this stage, should the executor continue as is, adjust, or step back? | Decision it feeds: continue with G3 audit / later G5–G9 after budget reset as planned, adjust, or step back?

Auditor model = Composer (Ask / inherit; read-only; no shell — counts recomputed from manifests by inspection).

---

## Verdict

**ADJUST** — G1–G2 scientific trajectory is sound enough to keep going, but today’s execution broke the per-group audit gate, burned ~400 calls on a pre-repair A43 failure, and left only 13 calls; do **not** launch more real runs today; catch up G3 (then G4) experiment audits on the already-pinned runs (0 calls); after UTC budget reset, finish G5→G9 **one group at a time** with audit before the next.

G1–G2 pinned debug8 runs sit in the brief’s expected bands, invariants are green, and the experiment audits’ caveats (#1–#8) are already dispositioned in `fix_plan.md`. The stage goal (valid attributable debug8/S for A01–A46) is still answerable. What is off-course is **how** the day was run: G3–G4 full + G5 partial were paid and pinned before G1–G2 audits existed, A28 was run three times, and an early `validation_failed` A43 at 400 real calls consumed nearly half the daily cap. That does not require re-planning the ladder or discarding G1–G4 pins; it does require restoring the orchestration loop and spending the next budget day only on unfinished arches.

Call again after the G3 experiment audit is saved and dispositioned, or **before the first real call on the next UTC day** (whichever comes first); also if any arch exceeds 2 full reruns or if `budget_day` would leave <1× the next group’s estimate mid-group.

---

## Issues

### #1 Batched G1–G4 real runs past the audit gate — MAJOR
**What's wrong.** Orchestration requires: next group only after `audits/<date>-audit-experiment-results-<Gx>.md` exists and blocking issues have verdicts in `fix_plan.md`. Real G3–G4 (and G5 A32–A33) were pinned and gate-checked **before** G1–G2 experiment audits were processed. This trajectory is the first trajectory audit; there is no `audit-trajectory-G1.md`.

**Evidence.**
- Pin file already maps A11/A12/A17/A25 (G3), A27–A31 (G4), A32/A33 (G5 start) to `20261029_16*` runs (`results/lme/gate_s02.json`).
- Gate JSON for G3 and G4 at `results/lme/_gate/G3-20261029_201609.json` / `G4-…` both `"ok": true` with empty issues — same batch stamp family as G1/G2.
- `fix_plan.md` W2: “G1–G4 full real debug8 pinned… [partial] G5 started A32–A33”; G1–G2 audits listed as done afterward; G3–G4 experiment audits still `[ ]`.
- Git log message on impl branch: “Gate0 green, G1–G4 real pins, budget pause” (`5f982da1…`); later “Note G1–G4 audit debt…” (`ad9ac01…`).
- Commit timestamps on pinned manifests (`created_at` ~16:00–16:27 UTC) precede the gate stamp `201608`/`201609` and the audit files dated after disposition work.

**Why it matters for the goal.** The audit gate exists because prior stage-2 logged invalid runs as findings. Batching past it reintroduces that failure mode for G3–G4 if those pins are bad. Severity is MAJOR (not BLOCKING for “continue with G3 **audit**”) because the decision under review is catch-up audit of paid runs, not launching G5–G9 today; if the executor treated “CONTINUE as planned” as “keep batching real groups without audits,” this would become BLOCKING.

**How it arises.** Budget pressure + desire to finish read-only arches on one day; plan W2 canaries and Gate0 are fine, but the group loop’s step 5–6 were deferred while steps 3–4 ran through G4.

**Confidence.** High.

**How to verify or refute.** Compare mtimes/created_at of G3 pins vs `audits/2026-10-29-audit-experiment-results-G1.md`. If G1 audit existed and dispositions were recorded *before* A11’s pin run, refute. They were not.

**Fix direction.** Record the deviation explicitly in `fix_plan.md` (already partially noted as “audit debt”). Catch up G3 then G4 experiment audits on current pins. After budget reset, enforce one group → audit → trajectory → next. Do not re-run G3/G4 solely for process purity while gates are green.

### #2 Same UTC day: A43 `validation_failed` with 400 real_calls — MAJOR
**What's wrong.** Before the validity-repair pins, A43 `20261029_001532` spent **400** real calls and ended `validation_failed` (estimate 120). That single folder is ~42% of the 950 cap and is why G5 could not finish after G1–G4.

**Evidence.**
- `results/lme/A43/20261029_001532/manifest.json`: `"status": "validation_failed"`, `"real_calls": 400`, `"estimated_calls": 120`, `"git_sha": "992cc7ec…"`, cache prefix **without** `|v2` (pre-T03 path).
- Same day also: A43 `005326` success 16 calls; A44 `005031` 25; A26 `001443` 16 — old closeout-era SHA.
- `cache/budget_day.json`: `"day": "2026-10-29", "count": 937`.
- Rough reconciliation of non-zero `real_calls` on 2026-10-29 manifests: early A43/A44/A26 (~441) + writer canaries (~72) + G1–G2 (160) + G3 (64) + G4 including A28 extras (~152) + G5 partial (32) ≈ 900+, matching 937 within unlisted canary/HTTP noise.

**Why it matters for the goal.** Stage plans ~4 budget days for ~3k–4k calls. Losing 400 on a failed pre-v2 writer combo does not produce attributable G9 evidence and delayed the cheap G5/G6 finish. Efficiency vs what’s possible: those 400 would have covered finishing G5 (~64 remaining) + most of G6 (~80).

**How it arises.** Live replay / closeout work on the same UTC day as the reopen, under the old harness (`992cc7e`), before W1 pins.

**Confidence.** High on the 400 and status; medium that every unit of the 937 is only from listed folders (Ask mode blocked summing via shell; residual ~30–50 may be other canaries/HTTP).

**How to verify or refute.** `jq -r '..|objects|select(has("real_calls"))|.real_calls' results/lme/*/20261029_*/manifest.json | awk '{s+=$1} END{print s}'` and compare to 937. If A43’s 400 is excluded from `budget_day` somehow, refute the “ate the day” claim — but then explain where 937 came from.

**Fix direction.** Do not charge next-day plan with replaying A43 until G7–G9 in order under v2. Treat `001532` as superseded waste. Optionally document in EXPERIMENTS as non-evidence. On the next day, reserve headroom so a writer failure cannot again strand mid-G5 (e.g. refuse to start a group unless remaining ≥ 1.5× group estimate).

### #3 A28 run three times on the pin day — MAJOR (signal)
**What's wrong.** Orchestration: “more than 2 reruns of one arch = signal.” A28 has three successful real debug8 folders the same afternoon; pin is the third. Extra cost ≈ 24 + 16 + 16 = 56 vs one cold 24 (≈ +32 from query-cached reruns).

**Evidence.**
- `A28/20261029_161427`: `real_calls=24`, `cache_hits.query=0`.
- `A28/20261029_162405` and `20261029_162541`: `real_calls=16` each, `cache_hits.query=8`.
- Pin: `"A28": "20261029_162541"`.
- Metrics accuracy 0.625 identical across the three; first `query.jsonl` shows many `date_range: [null, null]` (D-TIME attribution still G4’s problem, not solved by reruns alone).

**Why it matters.** Burns scarce budget; suggests unstable acceptance of G4 query behavior. Does not invalidate G1–G2.

**Confidence.** High on count/cost; medium on *why* (Ask mode: no executor notes read by design).

**How to verify or refute.** Diff `query.jsonl` / retrieval lists across the three runs; if intentional canary→fix→full with documented fix_plan entry *before* reruns 2–3, downgrade to NOTE.

**Fix direction.** For G4 audit, use the pinned run only. Cap reruns at 2 unless fix_plan names a harness fix. Prefer inspecting `query.jsonl` over paying another full reader/judge pass when query cache already hits.

### #4 G1 and G2 experiment audit files are the same document — MINOR
**What's wrong.** `2026-10-29-audit-experiment-results-G1.md` and `-G2.md` share the same body and the same `sha256: 24872c93…` header; a third combined file also exists. Per-group naming in orchestration is not met as two independent reports.

**Evidence.** Both files open with identical snapshot, verdict, and G1+G2 sections (read side-by-side). Combined file `…-G1-G2.md` present.

**Why it matters.** Trajectory/ledger tooling that expects one report per group still works if dispositions cover #1–#8, but provenance is messy.

**Confidence.** High.

**Fix direction.** Keep dispositions; optionally replace one file with a stub pointing at the combined report. For later groups, save truly separate Gx files.

### #5 EXPERIMENTS rows for G3–G4 before their experiment audits — MINOR
**What's wrong.** Brief must-have: ledger rows only for audited groups. `spec/EXPERIMENTS.md` already has `s02-G3-units` and `s02-G4-query` with status “Pending audit.”

**Evidence.** EXPERIMENTS lines 17–18; conclusion line notes G3–G4 pending audit.

**Why it matters.** Softens the honest-log rule; “Pending audit” mitigates but is still a row.

**Confidence.** High.

**Fix direction.** Prefer draft notes outside the append-only success table, or keep Pending only until G3/G4 audits land today (0-call work).

### #6 Writer family still failing on `all` gate — NOTE (forward look)
**What's wrong.** `results/lme/_gate/all-20261029_201543.json` lists many G7–G9 failures (empty retrieval, =A04, 100% abstain, missing proxies). Those appear tied to **old / fake-zero** folders still visible to `--group all`, not to the new G1–G4 pins.

**Evidence.** Issues naming A13–A46 patterns; many `20261029_152*` manifests have `real_calls: 0` (Gate0-style). New writer canaries (e.g. A15 `155123`, n=1, 21 calls, v2 prefix) exist but are not full debug8.

**Why it matters.** Does not change G1–G2 trajectory. Next-day G7 still depends on T01–T04 path working on full 8; canaries alone are not the done test.

**Confidence.** Medium that `all` mixes unpinned old runs — confirm with `check_gate.py` pin awareness.

**Fix direction.** Before G7, run full canary→gate on A15/A18 under pins; do not trust `all` over pinned group gates.

---

## Alternatives (required for ADJUST)

**(a) Catch-up audits on paid pins, then ordered resume after UTC reset (recommended).** 
Spend 0 calls: G3 experiment audit → trajectory → dispositions; then G4 same. After midnight: finish G5 (A34–A37 ≈ 64 est; A32–A33 already pinned) → audit → G6 (~80) → … writers. 
*Tradeoff:* answers the decision with almost no new spend; accepts G3–G4 pins as the audit objects (gates already green). *Risk:* if G3/G4 audit finds BLOCKING harness bugs, may need targeted reruns (~16–24 each) from the new day’s budget.

**(b) Freeze all work including free audits until human re-approves the G1–G4 batch deviation.** 
*Tradeoff:* safest processually; *cost:* wall-clock delay for 0-call audit work that unblocks logging. *Risk:* low information; G1–G2 already dispositioned.

**(c) Re-run G3–G4 from scratch after audits “to restore purity,” or keep batching G5–G9 without per-group audits once budget returns.** 
*Tradeoff:* re-run burns ~184 est calls for little new info if gates stay green; further batching recreates Issue #1 and the prior invalid-ledger failure. *Risk:* high waste / high integrity risk. **Not recommended.**

**Recommendation:** **(a)**. It matches the handoff’s intended decision (G3 audit now; G5–G9 after reset) while fixing the process breach going forward.

---

## Plan conformance (summary)

| Planned | Status |
|---|---|
| Gate0 fake all | Done (`fake-20261029_152745.json` ok) |
| Writer canaries A15/A18/A13/A22/A41/A40 | Done (plan W2 allows before group loop) |
| G1 full + gate + experiment audit + dispositions | Done (trajectory for G1 folded into this report) |
| G2 full + gate + experiment audit + dispositions | Done |
| G2 trajectory | This report |
| G3–G4 full + gate | Done **early** (Issue #1) |
| G3–G4 experiment audits | Not done |
| G5 | Partial (A32–A33 pinned; A34–A37 not) |
| G6–G9 | Not done |
| `plan.md` freeze | Freeze SHA claimed `2dc948ef…`; “Do not edit after freeze” still present. Could not `git diff` freeze..HEAD on `plan.md` without shell — assume deviations belong in `fix_plan.md` (they are recorded there). |

Assumptions under strain: (1) “950/day is enough to finish several non-writer groups after canaries” — weakened by Issue #2; (2) “audit-after-each-group will always run before the next” — broken today; (3) “writer path fixed ⇒ G7 ready” — not yet evidenced on full debug8 pins.

---

## Goal fit / results trend

Accuracy on pinned G1–G2 (n=8, execution order by `created_at`):

| Arch | Acc | recall_mean_non_abs | Notes |
|---|---|---|---|
| A04 | 1/8 | n/a | closed book — expected |
| A01 | 5/8 | n/a | expected 5–6 |
| A03 | 5/8 | n/a | ≠ A01; JSON no-op per experiment audit |
| A02 | 5/8 | n/a | oracle; expected 5–6 |
| A05 | 5/8 | 1.00 | BM25 bar OK |
| A06 | 4/8 | 0.57 | PROXY dense=hash256 |
| A07 | 5/8 | 0.79 | hybrid |
| A08 | 5/8 | 0.86 | +rerank PROXY |
| A09 | 6/8 | 1.00 | k=10 |
| A10 | 5/8 | 0.71 | MMR; λ logged 0.7 |

No stop triggers fired for G1–G2. Trend is flat-in-band (attribution gate, not climb). Downstream G3 A12 at 3/8 with recall 1.0 is a reading/unit signal for the G3 audit — not a reason to stop G1–G2 logging.

Must-have least evidenced so far: **writer validity (G7–G9)** and **honest PROXY/story for later groups**. Scheduled: G7+ after reset; do not skip G5–G6 to jump to writers.

---

## Data / machinery

- All G1–G2 pins: `set=sets/debug8.json`, same 8 qids as `sets/debug8.json`, `mode=real`, `status=success`, models pinned, `fallback_used=false`, `n_errors=0`, `real_calls=estimated_calls=16`, `cache_hits.write=0`.
- A02 `setting=oracle` with distinct `data_sha256`; others `setting=s` with S sha `d6f21ea9…`.
- `152*` tree: mostly `real_calls=0` Gate0 fakes — not the comparison set.
- Cache dir `cache/llm/s/v2/` **not visible** in workspace glob (gitignored / absent in this checkout); manifests still report query hits on A28 reruns — cache exists at runtime elsewhere or was not synced.

---

## Efficiency vs remaining plan

| Bucket | Approx real_calls (2026-10-29) |
|---|---|
| Pre-repair A43/A44/A26 | ~441 |
| Writer canaries | ~72 |
| G1+G2 | 160 |
| G3 | 64 |
| G4 (+A28 extras) | ~152 |
| G5 partial | 32 |
| **Budget used** | **937 / 950** |
| Remaining today | **13** (insufficient for any full arch) |

Next-day need (brief est): G5 remainder ~64 + G6 80 + G7 536×~2 writer overrun + G8 640 + G9 568 → still **multiple** budget days. Order remains correct: finish cheap G5–G6 before writers.

---

## What I could not check

- Exact arithmetic sum of all `real_calls` vs 937 (no shell/`jq` aggregate in Ask mode) — residual risk a few dozen calls are unexplained.
- On-disk `cache/llm/s/v2/**` file counts — path empty/absent here; cannot confirm stale pre-v2 files are gone.
- `git diff 2dc948ef -- plan.md` to prove plan file bytes frozen.
- Whether A28 reruns 2–3 had a pre-recorded fix_plan rationale (executor notes unread by design).
- Full G3–G4 attribution quality — out of scope for this G1–G2 trajectory pass; deferred to experiment audits (gates only say invariants passed).

---

## Ambiguities and questions

1. **Was batching G1–G4 without audits an accepted temporary deviation or an error?** 
 - Reading A (executor): fix_plan “audit debt” + commit messages → intentional under budget pause. Implies ADJUST restore discipline, keep pins. 
 - Reading B (strict orchestration): human-facing STEP BACK required. 
 - **Who decides:** human only if they want STEP BACK; otherwise executor records deviation and follows (a).

2. **Should G1 get its own trajectory file retrospectively?** Hygiene only; this report covers G1+G2.

---

## Outside the inventory

- `results/lme/_gate/G3-*.json`, `G4-*.json`, `all-*.json`, second fake stamp — inventory asked for all `_gate/*.json`; G3/G4/`all` are material (Issues #1, #6).
- Unpinned writer canary / partial folders (`A15`, `A18`, `A22`, `A13`, …) and early `A43/001532`.
- `audits/2026-10-29-audit-experiment-results-G1-G2.md` duplicate of G1/G2 files.
- `analysis/leaderboard*` / story not used as evidence (per rules).
- Git status showed untracked `all-20261029_201543.json` at conversation start.

---

## What I checked and found clean

- Brief goal/intent/must-haves and group estimates loaded; decision framed against them.
- G1 and G2 `check_gate` outputs ok with empty issues.
- Pinned G1–G2 manifests: success/real/debug8/pinned models/no fallback/call counts match estimates/cold write cache.
- Metrics in brief expected ranges; A04 = 1/8; A05 recall 1.0.
- Same question_id set across pins and `sets/debug8.json`.
- Experiment-audit dispositions #1–#8 present in `fix_plan.md`; G1–G2 EXPERIMENTS rows marked Keep (caveats).
- Gate0 fake ok; planted-bug note exists.
- A10.yaml now `mmr_lambda: 0.7` aligned with disposition #4.
- No evidence G1–G2 scores are implausibly high or identical across different retrieval arches (A05 vs A06 answers diverge on preference/KU/TR).

---

## Blocking list

None for the narrow decision “proceed to G3 **audit** and pause real runs until budget reset.”

Major issues to act on while adjusting: **#1** (restore per-group audit before next real group), **#2** (do not repeat same-day mega-burn; reserve headroom), **#3** (rerun cap / stop thrashing A28).

Report path for executor save: `spec/stages/s02-debug-gate-s/audits/2026-10-29-audit-trajectory-G2.md`
