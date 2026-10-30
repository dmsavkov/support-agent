sha256: 7db91d77f3893a16d9cd27fd9b057d59be999fee0444c0b006aefb78137751de
auditor model = Composer (Task inherit)
source: G9 canary audit-trajectory (bc-8a92f4ef-8714-584d-a978-4b058d478895)

# audit-trajectory audit - s02-debug-gate-s - 2026-10-30

Snapshot: commit `916d81333f948ecd1edbf3f20da6b047508415fd` (branch `cursor/s02-validity-g59-3637`); plan freeze `b7a7a41` — `git diff b7a7a41 -- spec/stages/s02-debug-gate-s/plan.md` empty; pin file `results/lme/gate_s02.json` still G1–G6 only (sha256 `0b209a3d605be6d105436b4f79df58b0864db3e25f438da5fc56899a960e4cda`); invariant `results/lme/_gate/G9-20261030_164339.json` (sha256 `b1df7d53a35fbc4ea1094b5f8b6ba6f8965cd3559221da7b0e11768220a7f82a`, `ok:false`, `canary:true`); G9 canaries A42=`20261030_154800`, A43=`20261030_164305`, A44=`20261030_164318`, A45=`20261030_155106`, A46=`20261030_155117`; budget `cache/budget_day.json` `{day:2026-10-30,count:473}` (sha256 `e0d7df07905c167dd494349fb503609da200b1d5c17ab4f41f2f0996c7ea776f`); cache `cache/llm/s/v2/` write=237 query=46 read=1 judge=1 (285 files); experiment audit `audits/2026-10-30-audit-experiment-results-G9.md` (TRUSTWORTHY WITH CAVEATS); G8 post-`#f0` experiment audit also TRUSTWORTHY WITH CAVEATS. Auditor model = Composer (Task inherit).

Purpose: Given everything executed so far in this stage, should the executor continue as is, adjust, or step back? | Decision it feeds: CONTINUE to EXPERIMENTS canary notes + PR #11 merge, ADJUST, or STEP BACK?

Handoff gave pointers only (canaries-only runbook; G9 run ids; budget ~473; `#f0` executed; open debts named). Those were treated as claims to check, not evidence. Raw manifests/metrics/predictions/writer.jsonl/query.jsonl/prompts/store dumps/gates/budget/git/`check_gate.py` were read first; `plan.md` / `fix_plan.md` / `EXPERIMENTS.md` / prior audits last.

## Verdict
**CONTINUE** — under the human canaries-only runbook, the G7→G9 1-qid ladder has done its job: writer harness failures that blocked smoke (CRUD truncation → per-session consolidate → `#f0` overwrite) were found, fixed, and re-canaried, and post-`#f0` A43/A44 now keep a multi-fact store and answer the Sophia IE canary correctly. Do **not** launch debug8 fulls, do **not** extend `gate_s02.json` with G7–G9, and do **not** log Keep rows. Next executor step is EXPERIMENTS canary-status notes + merge PR #11 (after resolving its current conflicts). Re-check this trajectory **before any G7–G9 debug8 full / pin / Keep / stage-closeout claim**, or immediately if a new writer truncation / store-clobber appears, or if the human lifts the canaries-only hold.

Blocking, in order of impact:
None. (Remaining issues are MAJOR/NOTE debts for pin/debug8 or merge hygiene; none force ADJUST or STEP BACK on the canaries-only closeout decision.)

## Issues

### #1 A44 D-TIME≡A43 remains a gate false-positive for verbal combo deltas - MAJOR
**What's wrong.** Latest G9 canary gate is still red with `A44: D-TIME retrieval identical to parent A43`. A44’s YAML delta vs A43 is `answer: G-VERBAL` (+ verbal/abstain), not query: both already have `query: D-TIME`. On canary `3d86fd0a`, retrieval is identical by design; verbal clearly ran (`prompts.md` gains the CONFIDENCE line; A44 `confidence=1.0` vs A43 `null`; answers both correct Sophia).

**Evidence.**
```text
results/lme/_gate/G9-20261030_164339.json
  issues: ["A44: D-TIME retrieval identical to parent A43", "A46: abstain rate 100% on non-abs"]

# retrieved_item_ids A43==A44:
['s001#f0','s002#f3','s002#f7','s003#f12','s003#f13','s003#f16','s008#f2','s008#f3','s034#f2','s039#f1']

# scripts/check_gate.py ~150-151 fires before attributable_null / G-VERBAL exemption:
if query == "D-TIME" and same_ret:
    issues.append(f"{arch}: D-TIME retrieval identical to parent {parent}")
```

**Why it matters for the goal.** For *this* decision (canary notes + PR merge, no pin), severity is not blocking — smoke acceptance does not require `ok:true` under the human canaries-only framing, and G9 experiment audit already CONFIRMED this as gate FP. It stays MAJOR because the same rule will keep any future G9 full/pin gate red on A44 even when verbal is healthy. Decision-it-feeds moved this down from BLOCKING relative to a pin/log decision.

**How it arises.** Gate treats “has D-TIME” as “must move retrieval vs parent,” which is right for A28-style introductions and wrong for L7 combos that inherit D-TIME and ablate answer mode.

**Confidence.** High (configs + identical retrieval + prompts/confidence delta + code order).

**How to verify or refute.** Diff A43/A44 `retrieved_item_ids`; compare YAML `query` fields; if A44’s only live delta is verbal and parent also D-TIME, finding stands. Refute if A44 query differs or verbal prompts/confidence are absent.

**Fix direction.** Only flag D-TIME same-ret when parent’s resolved query ≠ `D-TIME` (or child’s sole delta is query/time); otherwise fall through to the existing prompt-format / `attributable_null` path. Do this before any G9 pin, not before canary-note merge.

### #2 Open pin/log debts (A21 reflect; A18/A19 dense; A46 n=1 abstain) are real but outside this CONTINUE gate - MAJOR (as pin debt) / NOTE (for canary closeout)
**What's wrong.** Canary gates for G7–G9 remain red for known non-`#f0` reasons: A21 answer+retrieval ≡ A15 with `reflect` `parse_ok=false`; A18/A19 post-`#f0` have `writer_items≈574–575` and `recall_mean_non_abs=1.0` but still abstain (wrong Sophia-ranked context under dense); A46 abstains with PROXY `graph=no-walk` and retrieval ≡ parent A22. These do not undo A43/A44 `#f0` smoke.

**Evidence.**
```text
A21/20261030_154406 vs A15/20261030_134246: same_ans=True same_ret=True;
  reflect parse_ok=False, text starts {"notes": [{"text": Verbatim transcripts… (unquoted)

A18/20261030_163623: writer_items=574 recall=1.0 n_abstained=1 accuracy=0.0
A19/20261030_164240: writer_items=575 recall=1.0 n_abstained=1 accuracy=0.0

A46/20261030_155117: abstained=True confidence=0.0 recall_at_k=0.0;
  retrieved only s001/s002; same_ans+same_ret vs A22/20261030_154419; prompts_differ=True
G8-20261030_164338.json still lists A18/A19/A21/A22 canary issues
```

**Why it matters for the goal.** Stage must-have is attributable debug8 results. Logging these as Keep now would violate Intent (“bug logged as method finding”). For the canaries-only decision, they are debt to carry into EXPERIMENTS notes, not a reason to STEP BACK or burn more canaries today.

**How it arises.** Reflect JSON fragility; hash-dense ranking on CRUD stores; graph stand-in without walk — all labelled or previously audited.

**Confidence.** High on A21 no-op and A46 parent-tie; high that A18/A19 store is multi-fact post-`#f0` but retrieval/reading still fails the IE canary.

**How to verify or refute.** Re-diff A21 vs A15; inspect A18 top-k vs store Sophia ids; check A46 PROXY and parent equality. Refute A21 debt if a newer canary has `reflect parse_ok=true` and retrieval ≠ A15.

**Fix direction.** Record explicitly in EXPERIMENTS canary notes; fix reflect / dense / gate carve-outs before debug8 pins. No further A18 burns without a new named harness (G8 traj #5).

### #3 PR #11 is OPEN but CONFLICTING — merge is not a one-click next step - MAJOR (merge hygiene)
**What's wrong.** `gh pr view 11` reports `mergeable: CONFLICTING`, `mergeStateStatus: DIRTY`, head `cursor/s02-validity-g59-3637` → `master`. `git merge-tree` against `origin/master` shows multiple `changed in both` / conflict markers (including `.cursor` submodule and other paths). Canary smoke CONTINUE does not make the PR mergeable.

**Evidence.**
```text
gh pr view 11 → number=11 state=OPEN mergeable=CONFLICTING
url=https://github.com/dmsavkov/support-agent/pull/11
title="s02: G7–G9 1-qid canaries + CRUD fix (no debug8 fulls)"
merge-tree vs origin/master: multiple "changed in both" / <<<<<<< .our hunks
```

**Why it matters for the goal.** Decision-it-feeds includes “PR #11 merge.” Continuing the *experiment* trajectory is fine; claiming merge-complete without conflict resolution would stall the human’s merge vehicle. Severity MAJOR for the merge half of the decision, not for canary validity.

**How it arises.** Long-lived branch (37 commits on PR) vs moving `master`.

**Confidence.** High on current GitHub mergeability; medium on which files matter after human resolution (submodule noise possible).

**How to verify or refute.** Re-run `gh pr view 11 --json mergeable,mergeStateStatus`. Refute if already MERGEABLE.

**Fix direction.** Resolve conflicts on the PR branch (0 API calls), then merge. Do not open new experiment work while waiting.

### #4 Post-`#f0` A43/A44 canary trend is the right smoke signal — earlier red A43/A44 were real harness bugs, now cleared - NOTE
**What's wrong.** (Positive check, recorded as NOTE for the trajectory.) A43/A44 passed through four canary generations today; only the post-`#f0` pair is acceptable smoke.

**Evidence.**
```text
arch/run                 real  writer_items  trunc  acc  abstain  git
A43/154806                 3      575         1    1.0     0     d994822e  # length trunc in metrics
A43/160549                 2        1         0    0.0     1     01f202e9  # store collapse
A43/161308                46       53         0    0.0     1     53fc0432  # #f0-only survivors
A43/164305                 3      575         0    1.0     0     8faab600  # FIXED: s008 has #f0..#f15, Sophia in store
A44/164318                 2      575         0    1.0     0     8faab600  # FIXED + verbal conf=1.0

A43/164305 items/3d86fd0a.store.jsonl: 575 rows; 16× s008#f*; Sophia present
A43/161308 items assembled: s008 ids ['s008#f0'] only
```

**Why it matters for the goal.** Trajectory ADJUST loops (G7 a → G8 a → `#f0`) were warranted; continuing those loops further without a new bug would waste budget. Confidence high that `#f0` was the last CRUD-store blocker for hybrid A43/A44 canary smoke.

**How it arises.** Sequential harness fixes with re-canary discipline.

**Confidence.** High on before/after store contrast.

**How to verify or refute.** Re-read `3d86fd0a.store.jsonl` suffix set under `s008`; refute if post-`#f0` store again shows only `#f0` per session.

**Fix direction.** None for CONTINUE; cite `164305`/`164318` in EXPERIMENTS canary notes as the CRUD smoke ids.

### #5 Plan conformance under human canaries-only override is intact; stage done-test CONTINUE is not yet earned - NOTE
**What's wrong.** Frozen `plan.md` W2 still specifies canary→full debug8→gate→audits per group. Human/`fix_plan` overrode G7–G9 to canaries-only before acting (`714df8a` / `986072b` runbook). G1–G6 remain the only pinned debug8 slice. Brief done test (“`audit-trajectory` after the last group says CONTINUE” + invariants green for every group + `fix_plan` clear) is **not** satisfied by this CONTINUE.

**Evidence.**
```text
gate_s02.json keys: A01–A41 only (no A13–A26, A42–A46)
G1–G6 latest gates ok=true canary=false; G7–G9 latest gates ok=false canary=true
fix_plan: "Canaries-only for unfinished groups (human)… Merge PR only after G7–G9 canary loops complete"
plan.md unchanged since freeze b7a7a41
```

**Why it matters for the goal.** Ambiguity risk: mistaking this trajectory CONTINUE for stage closeout. Two readings: (A) CONTINUE the canaries-only closeout → notes + merge; (B) CONTINUE means stage done-test. Artifacts support (A) only. Human/executor must not close the stage on this report alone.

**How it arises.** Documented runbook deviation, not silent scope creep.

**Confidence.** High.

**How to verify or refute.** If `gate_s02.json` gained G7–G9 debug8 pins and full gates were green, reading (B) might apply; it does not today.

**Fix direction.** EXPERIMENTS conclusion should say canary ladder status only; keep `val40`/debug8 fulls blocked until human asks.

### #6 Efficiency / budget — headroom exists; stop CRUD re-canary churn - NOTE
**What's wrong.** Day count 473/950 (remaining 477). G9 est. 568 for fulls is intentionally not spent. Warm write cache dominates post-`#f0` A43/A44 (`cache_hits.write` 71–72). Further A18-style 50+ call CRUD canaries without a new harness would be waste (already flagged G8 traj #5).

**Evidence.** `cache/budget_day.json` count=473; A43/164305 real_calls=3 with 71 write cache hits; A18/163623 real_calls=54.

**Why it matters.** Protects headroom for when human asks for debug8.

**Confidence.** High.

**How to verify or refute.** Re-read budget file; refute if count≥950 or a new harness bug appears.

**Fix direction.** Paperwork + conflict resolve only until human asks for fulls.

## What I could not check
- **Cold-cache CRUD on A43/A44.** Post-`#f0` runs are almost fully write-cached. Residual risk of a cold-path regression. Checking needs a destructive cache miss / re-run (forbidden here).
- **debug8 discrimination / brief G9 expected values** (`combo ≠ parent`, `A44 ≥ A04+2/8`). No G9 debug8 runs by human constraint. Risk: A44 verbal null, A45/A42 ties, A46≡A22 persist at n=8.
- **Whether PR conflict resolution is clean vs needs content decisions.** Saw CONFLICTING + merge-tree hunks; did not apply a merge. Risk: merge stalls on `.cursor` submodule / ledger conflicts.
- **Live `data/` bytes.** Trusted via identical `data_sha256` across canaries only.
- **A22–A26 re-canary on post-`#f0` HEAD.** Still on older shas for non-CRUD re-runs; optional before G8 pin (G8 audit #4).

## Ambiguities and questions
1. **Does CONTINUE here close the stage?** Reading A (recommended): no — only closes the canaries-only G9 trajectory loop toward EXPERIMENTS notes + PR merge. Reading B: brief done-test CONTINUE. Verdict assumes A; human must not treat B as satisfied.
2. **Must gate be green before PR merge?** Reading A: no — canary notes should state gate-red literacy (A44 FP, A46 abstain) honestly. Reading B: fix #1 before merge. Artifacts and fix_plan dispositions match A; choose B only if human wants green canary gates in CI.
3. **A18/A19 abstain with recall=1.0 after `#f0`:** is that still “dense ranking debt” or a remaining store/reader bug? Store is multi-fact; Sophia can be present while top-k text is wrong. Executor should not read G9 hybrid success as G8 dense success (same as G9 experiment audit ambiguity #2).

## Outside the inventory
- Superseded G9 CRUD canaries `A43/154806,160549,161308` and `A44/154923,160556,161818` — required before/after contrast; inventory named only the final ids.
- Earlier gate `G9-20261030_161831.json` (A43/A44 abstain + D-TIME) — superseded by `164339`.
- Parallel G8 post-`#f0` gate `G8-20261030_164338.json` and A18=`163623` / A19=`164240` — context for open dense debt.
- Untracked `results/lme/A43/20261030_160549`, `A44/20261030_160556`, and other Oct-30 result dirs in git status — present on disk; treat as local canary history, not pins.
- PR #11 mergeability (CONFLICTING) — not in inventory; material to the decision-it-feeds merge half.

## What I checked and found clean
1. **Plan freeze:** `plan.md` byte-unchanged since `b7a7a41`.
2. **`#f0` store fix on A43/A44:** 575-item stores; `s008` has `#f0`…`#f15`; Sophia retained; answers correct; `writer_truncated=0`; all writer `finish_reason=stop`.
3. **Pinned models / setting / no fallback:** all five G9 canaries `setting=s`, reader/judge pinned, `fallback_used=false`.
4. **Count reconcile:** each canary 1 prediction in / 1 out; `n_errors=0`.
5. **PROXY labels:** dense/rerank on A42–A45; `graph=no-walk` on A46.
6. **A44 verbal attribution live** despite same retrieval (prompts + confidence).
7. **A42/A45 extract path healthy** on canary (correct IE; non-empty writers; D-TIME `date_range` present).
8. **Pin file discipline:** still G1–G6 only — matches canaries-only hold.
9. **Budget:** 473/950; not launching G9 fulls (est. 568) is correct under the hold.
10. **G9 experiment audit** present, verdict not NOT TRUSTWORTHY; fix_plan dispositions CONFIRMED for its issues.
11. **No silent scope creep into val40 / new methods.**
12. **Cache roles:** write/query dominate; reader/judge not disk-cached as policy (1 stray read/judge file each — not used as success path for these canaries).

---

**CONTINUE** — canaries-only G9 trajectory is sound for EXPERIMENTS canary notes + PR #11 merge (resolve conflicts first); no debug8/pin/Keep.

Blocking: None.

Report path: return-only (readonly); executor saves verbatim to `spec/stages/s02-debug-gate-s/audits/2026-10-30-audit-trajectory-G9.md` with `sha256:` + `auditor model = Composer (Task inherit)`.
