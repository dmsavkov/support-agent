sha256: ce8e8c3356c1dc59b8056399597f15a403d3ddb0581b84e508477c1999cdc238
auditor model = Composer (Task inherit)
source: G3-G4 audit-trajectory (bc-f0873925-0c4d-50f1-a184-ea6ef1648fe3) G3 section

# audit-trajectory audit - s02-debug-gate-s / G3 - 2026-10-29

Snapshot: branch `cursor/s02-validity-g59-3637` HEAD `7976ce40d31b7674eeb76b7c15068c59a1ce8ae0`; pinned run `git_sha` `2a9eec35cf93caece39196e743e71e5e0f7a5b38`; pin file `results/lme/gate_s02.json` (G3: A11=`20261029_161017`, A12=`20261029_161057`, A17=`20261029_161158`, A25=`20261029_161249`; parent A07=`20261029_160637`); gate `results/lme/_gate/G3-20261029_202515.json` (`ok: true`, `issues: []`; prior `G3-20261029_201609.json` also ok); budget `cache/budget_day.json` day `2026-10-29` **937/950**; experiment audit `audits/2026-10-29-audit-experiment-results-G3.md` (**NOT TRUSTWORTHY** at write time; A25 PROXY since relabeled); G1–G2 trajectory `audits/2026-10-29-audit-trajectory-G2.md` (**ADJUST→a**); plan freeze claimed `2dc948ef…`.

Purpose: Given everything executed so far in this stage, should the executor continue as is, adjust, or step back? | Decision it feeds: after G3–G4 catch-up, CONTINUE ordered resume after UTC reset (G5 remainder first), ADJUST further, or STEP BACK?

Auditor model = Composer (Ask / inherit; read-only; shell unavailable — manifests/gate/query.jsonl inspected directly).

---

## Verdict

**CONTINUE** — G3’s execution trajectory is sound enough to leave the group alone and resume the ladder after UTC reset; A25’s PROXY hole was a labelling/gate miss, not a reason to re-run G3 or replan the stage.

Pinned A11/A12/A17 show unit/order changes that move retrieval (and sometimes answers) vs parents; A25 differs from A11 with `dense=hash256` now labelled and gate G3 clean after the C-TIERS proxy check. Partial ledger + dispositions already match attribution-over-accuracy. Remaining day budget (13) cannot usefully re-run anything. Watch: do not treat the *saved* experiment-audit verdict string “NOT TRUSTWORTHY” as forever binding for G3 alone once A25 is relabeled — a later G3-only re-check / note in fix_plan is enough for done-test hygiene; do not burn 64 calls to “purify” G3.

Call trajectory again **after G5 full run + experiment audit are saved**, or sooner if any G3 arch is re-run, if G3 gate regresses, or if A25 is reinterpreted as preference-aware core without a harness change.

---

## Issues

### #1 Experiment-audit verdict string still NOT TRUSTWORTHY for G3 after PROXY relabel — MINOR (done-test hygiene)
**What's wrong.** Brief must-have #4 wants each group’s experiment audit verdict ≠ NOT TRUSTWORTHY. The saved G3 experiment report still says NOT TRUSTWORTHY (jointly with G4/A28). A25’s substantive PROXY issue is dispositioned by manifest relabel + gate tighten; G3 group gate is now `issues: []`.

**Evidence.** `audits/2026-10-29-audit-experiment-results-G3.md` verdict line; `results/lme/A25/20261029_161249/manifest.json` `"proxies": ["dense=hash256"]` + `proxy_relabel_note`; `results/lme/_gate/G3-20261029_202515.json` `"ok": true`, `"issues": []`; `fix_plan.md` dispositions #1 CONFIRMED (relabel).

**Why it matters for the goal.** Paper trail for done-test vs scientific readiness diverge. Severity MINOR for *trajectory* (G3 need not stop); would be MAJOR if executor logged G3 as “fully closed” without noting the audit-string debt.

**How it arises.** Combined G3–G4 experiment audit; dispositions fixed A25 without rewriting the audit verdict.

**Confidence.** High.

**How to verify or refute.** If a new G3-only experiment audit returns TRUSTWORTHY WITH CAVEATS on current pins, this issue is closed.

**Fix direction.** Record in fix_plan that G3 is attribution-OK post-relabel; optionally re-run audit-experiment-results on G3 only (0 calls) after A28 is no longer contaminating a joint file — or accept partial-keep + note until final all-groups audit.

### #2 A25 positional core (`s000#r0..r2`) — NOTE
**What's wrong.** Tiers “core” is chronological head packing, not preference-aware selection. Already noted in experiment audit; trajectory agrees — do not re-spend on A25 for this stage’s attribution goal.

**Evidence.** Experiment audit G3 NOTE #2; pipeline tiers path; A25 recall 0.738 < A07 0.786 but retrieval ≠ A11 and stop trigger is identical-retrieval-to-parent, not recall<.

**Why it matters.** Misleading method story if logged as “core+archival helps preferences” without the note. Not a trajectory stop.

**Confidence.** High.

**Fix direction.** Keep ledger note; no G3 rerun.

### #3 Prior batch-past-audit for G3 — NOTE (already dispositioned)
**What's wrong.** G3 was paid/pinned before G1–G2 audits (G2 trajectory #1). Catch-up experiment + this trajectory close that debt for G3.

**Evidence.** Pin `created_at` ~16:10–16:13 UTC; G1–G2 trajectory ADJUST→a; fix_plan trajectory dispositions CONFIRMED.

**Why it matters.** Process lesson for G5+; not a reason to discard G3 pins.

**Confidence.** High.

**Fix direction.** Enforce one group → experiment audit → trajectory → next after reset (already in fix_plan).

---

## Alternatives

CONTINUE does not require alternatives. For completeness if someone wants to “re-sanitize” G3:

**(a) Leave G3 pins; 0-call paperwork only (recommended companion to CONTINUE).** 
**(b) Full G3 rerun (~64 calls)** — low information after green gate + attributable unit diffs. 
**(c) STEP BACK / human on A25 core design** — only if method card requires preference-aware core before any G3 log; brief allows note + PROXY.

Recommend **(a)** with CONTINUE.

---

## Plan conformance / goal fit / trend (G3)

| Item | Status |
|---|---|
| G3 full debug8 + pin | Done |
| check_gate G3 | Done; post-tighten `issues=0` |
| experiment audit + dispositions | Done (A25 CONFIRMED/relabel) |
| This trajectory | Done |
| EXPERIMENTS partial keep | Done (`s02-G3-units`) |
| Further G3 real runs | Not needed |

| Arch | Acc | Recall non-abs | real/est | Attribution signal |
|---|---|---|---|---|
| A07 | 5/8 | 0.786 | 16/16 | parent |
| A11 | 5/8 | 0.786 | 16/16 | `#r` units; ≠ A07 |
| A12 | 3/8 | 1.000 | 16/16 | `#t` units; ≠ A11 |
| A17 | 5/8 | 0.786 | 16/16 | chrono vs A11; answer text moves |
| A25 | 5/8 | 0.738 | 16/16 | tiers ≠ A11; PROXY labelled post-hoc |

Trend: flat-in-band for attribution; A12 accuracy drop is reading/unit, not empty harness. Must-have least evidenced for *stage* remains writers (G7–G9), not G3.

Machinery: all G3 pins `success`/`real`/`s`/pinned models/`fallback_used=false`/`n_errors=0`/`cache_hits.write=0`/`real_calls=16`. Same 8 qids. No G3 thrashing (one real pin each).

Efficiency: G3 cost 64 calls; no projected further G3 spend. Next-day order G5 remainder first remains efficient for G3’s sake.

Assumption from plan still holding for G3: store-all unit/order ablations can show attribution on n=8 without tuning.

---

## What I could not check
- Shell aggregates / sha256 of predictions lines (Ask mode).
- On-disk `cache/llm/s/v2` file counts (not visible here).
- `git diff` plan freeze vs HEAD.
- Whether A25 original empty proxies was runner bug at `2a9eec35` vs later `proxies_for` fix only — relabel note asserts post-audit patch.

## Ambiguities
1. Does must-have #4 require rewriting the G3 experiment audit file to a non-NOT-TRUSTWORTHY verdict, or is fix_plan + green gate enough until final audit? **Who decides:** executor with human if done-test wording is strict.

## Outside the inventory
- Extra G3 folders `20261028_*`, `20261029_152*` (fake/old) — ignore for pins.
- Untracked/newer gate stamps `G3-20261029_202515.json` vs inventory’s older stamp — **use the newer** (post-tighten).

## What I checked and found clean
- Brief G3 expected/stop vs pins; A11/A12/A17 attributable.
- A25 PROXY now present; gate G3 empty issues.
- Models/setting/row counts/call match.
- Dispositions recorded before further real spend (no more today).
- No identical A11≡A07 answer+retrieval on visible evidence fields (`#r` cites; `0a995998` answer text).

## Blocking list
None for CONTINUE on G3 / ordered resume that does not re-open G3.

Report path: `spec/stages/s02-debug-gate-s/audits/2026-10-29-audit-trajectory-G3.md`
