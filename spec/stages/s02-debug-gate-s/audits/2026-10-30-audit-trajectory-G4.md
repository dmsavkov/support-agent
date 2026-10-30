sha256: d9962d504c72bd303352b765543f126614e3a9e60179f7e1d0d9135a694817b6
auditor model = Composer (Task inherit)
source: G4 audit-trajectory (bc-747dcfe7-ebd0-5b25-bf50-bc0d6d79c630)

# audit-trajectory audit - s02-debug-gate-s / G4 - 2026-10-30

Snapshot: commit `a30f6ce7cc2be0bcad008e763e76d7bd7b6d0d78` (branch `cursor/s02-validity-g59-3637`); plan freeze `2dc948ef1b646a21419002e62bb2a3196640244a` (`plan.md` unchanged since freeze, `git diff` empty). Pins `results/lme/gate_s02.json` sha256 `5f80e592…d01e470`: A27=`20261029_161337`, A28=`20261030_101258`, A29=`20261029_161609`, A30=`20261029_161720`, A31=`20261029_161830`; parent A07=`20261029_160637`; also A03=`20261030_101354` (G1). Gates: `G4-20261030_101721.json` / identical twin `G4-20261030_102027.json` (`ok: true`, issues `[]`, sha256 `cd0aac81…`); `G1-20261030_101721.json` (`ok: true`). Budget `cache/budget_day.json` day `2026-10-30` count **51** (sha256 `ddae2872…`). Experiment audit processed: `audits/2026-10-30-audit-experiment-results-G4.md`. Cache: `cache/llm/s/v2/{query:42, write:47}` files.

Purpose: Given everything executed so far in this stage, should the executor continue as is, adjust, or step back? | Decision it feeds: CONTINUE to G1 re-audit then G5, ADJUST, or STEP BACK?

Handoff note: the executor handoff included conclusions (“TRUSTWORTHY WITH CAVEATS; A28 fixed; blocking none”; “G5 not started (process lock)”). Those were treated as pointers only and disregarded while forming this view; claims below are from raw runs, gates, manifests, and git.

Auditor model = Composer (Task inherit; read-only).

---

## Verdict

**CONTINUE** — G4’s prior trajectory failure mode is closed: A28 pin `20261030_101258` moves retrieval vs A07 on 2/8, G4 gate is green, the 2026-10-30 experiment audit is processed with no open blockers, `plan.md` remains frozen, and today’s budget (51/950) leaves ~899 calls — enough for G1 re-audit notes (0 calls) plus G5 (~104 est) and G6 (~80) with headroom. Do **not** STEP BACK. Do **not** ADJUST the ladder order: the correct next spend is **G1 experiment re-audit (A03 JSON pin) → then G5 remainder (A34–A37 full) → G5 experiment audit → G5 trajectory**, with G5 **full** still unstarted.

What to watch next: (1) no G5 full launch until G1 re-audit is saved and this trajectory is dispositioned; (2) A28/A03 rerun caps — today’s A28 path used **4 canaries + 1 full** after the named harness fix (over the stated ≤2); future harness fixes = **1 canary then 1 full**, stop; (3) do not spend another A28 cold re-pin unless a new blocker appears (warm query cache is already accepted as caveat).

Call trajectory again **after the G5 experiment audit is processed** (before G6), or earlier if: any arch exceeds 2 real full reruns without a new `fix_plan.md` harness note; `budget_day.count` would leave remaining < 1.5× next group estimate; G5 gate fails attribution; or a stop trigger from the brief fires.

---

## Issues

### #1 Prior G4 ADJUST reason (A28 ≡ A07) is resolved — NOTE (cleared)
**What's wrong.** Nothing currently — recorded so the executor does not keep acting under the 2026-10-29 ADJUST→(a) “hold A28 / G4 not closed” frame.
**Evidence.** Old gate `G4-20261029_202515.json`: `"A28: D-TIME retrieval identical to parent A07"`. New pin `A28/20261030_101258/predictions.jsonl` vs A07: retrieval differs on `26bdc477` (top-5 moved) and `370a8ff4` (0 ids, abstain); answers differ on `26bdc477` text only. `query.jsonl` has non-null `date_range` on all 8, temporal `["2023-09-17","2023-10-15"]`. Gates `G4-20261030_101721.json` and `G4-20261030_102027.json`: `ok: true`, `issues: []`. Experiment audit 2026-10-30: TRUSTWORTHY WITH CAVEATS, blocking none. EXPERIMENTS rows `s02-G4-query-v2` / `s02-A28-D-TIME-v2` Keep (caveats).
**Why it matters for the goal.** Stage goal is attributable results; D-TIME now changes retrieval. Severity NOTE (clearance), not an open defect. This is why the verdict flips from last trajectory’s ADJUST to CONTINUE.
**How it arises.** Harness: always-apply date filter (`lme/retrieve.py`) + ≤28d clamp (`lme/query.py`) at `git_sha` `7e6b87c9…` on the pin.
**Confidence.** High.
**How to verify or refute.** Zip `retrieved_item_ids` A28 vs A07; expect ≠ on ≥1. If 8/8 equal again, this clearance is wrong and verdict reverts to ADJUST/STEP BACK.
**Fix direction.** None for A28. Log caveats already named (narrow effect; no TR accuracy claim; warm query cache).

### #2 A28 retry thrash after named harness fix exceeded ≤2 — MAJOR
**What's wrong.** `fix_plan.md` process lock and the prior G4 trajectory required ≤2 real tries after a named harness change. On 2026-10-30 after `7e6b87c`, A28 burned **four n=1 canaries** (`101131`, `101206`, `101212`, `101244`, 2 calls each) **plus one full** (`101258`, 16 calls) = **24 real calls** the same day, before settling the pin. Lifetime since validity pins era: A28 alone ≈80 real calls (top spender).
**Evidence.** Manifests under `results/lme/A28/20261030_*`; `real_calls` sum today = 24. Orchestration: “more than 2 reruns of one arch = signal.” Prior trajectory #2 CONFIRMED thrash; board said “Cold **A28** … (≤2)”.
**Why it matters for the goal.** Goal allows harness fixes, not unbounded debug loops. Attribution eventually succeeded, so this is not BLOCKING for CONTINUE into G1/G5. It is MAJOR for **efficiency of the running machinery** going into writer-heavy G7–G9 (536–640 est): repeating 4 canaries per fix will blow the 950/day cap.
**How it arises.** Iterating canary outcomes (including a 0/1 recall miss at `101206`) instead of one canary → one full → gate.
**Confidence.** High on counts; medium that two of the canaries were necessary to validate empty-window vs filter bugs (still over ≤2 full-equivalent budget).
**How to verify or refute.** Count `mode=real` folders for A28 with `run_id >= 20261030_101131`. Refute if only ≤2 real launches exist after the harness commit.
**Fix direction.** Enforce: after a `fix_plan.md` harness checkbox, **one canary (3d86fd0a) → one full debug8 → gate**. No third launch without a new named code change. Do not cold-repin A28 again for cache hygiene alone (experiment #2 already MINOR/accepted).

### #3 G5 canaries raced before G4/A28 closure; full G5 correctly held — MAJOR (process, mitigated)
**What's wrong.** At 10:06Z, before A28/A03 fixes (10:11–10:16) and before G4 re-audit, the executor ran real canaries A34–A37 (`20261030_100627`…`100652`, 2+2+2+3=**9 calls**) and wrote `G5-20261030_100600.json` (failed: missing proxies / identical-to-parent on stale pins) then `G5-20261030_100659.json` (canary ok). Orchestration and process lock: next group only after experiment audit + blocking dispositions. Full G5 debug8 for A34–A37 is **absent** (only n=1 canaries); A32/A33 remain the only G5 pins from 2026-10-29. So the race started and was stopped — mitigated, not ongoing.
**Evidence.** Run folders and gate JSONs above; pin file still ends at A33 for G5; no `20261030_*` n=8 under A34–A37. `budget_day` 51 = 9 (G5 canaries) + 24 (A28) + 18 (A03: 2+16) + 0 fake.
**Why it matters for the goal.** Same batch-past-audit failure mode that forced earlier ADJUST. Severity MAJOR for process integrity; **not** BLOCKING for CONTINUE because full G5 did not proceed and fix_plan now sequences G1 re-audit → G5. Decision-it-feeds: if “CONTINUE” were read as “jump straight into G5 full now,” that would be wrong — CONTINUE means continue the **locked order**, including the owed G1 re-audit first.
**How it arises.** Day-start momentum toward “G5 remainder first” from the old ADJUST→(a), colliding with the morning blocker board that required A28/A03 first.
**Confidence.** High.
**How to verify or refute.** List `results/lme/A3{4,5,6,7}/20261030_*` metrics `n`; expect only `n=1`. If an n=8 G5 pin appears before G1 re-audit + this trajectory disposition, escalate to ADJUST.
**Fix direction.** Keep the lock. Optional: leave the 9 canary calls as sunk cost; re-canary only if configs changed since `100659`. Do not treat canary-green as permission to skip G5’s full+audit loop later.

### #4 G1 A03 re-pin is done; G1 experiment re-audit is still owed — MAJOR (ordering, not G4 science)
**What's wrong.** A03 was re-run to `20261030_101354` (JSON path via `assemble_memory`; acc 6/8; ≠ A01 on 4/8; G1 gate green). EXPERIMENTS already has `s02-A03-json-v2` **Pending audit**. There is **no** `audits/2026-10-30-audit-experiment-results-G1.md`. Must-have #4 / done-test require a non–NOT-TRUSTWORTHY experiment audit per group reflecting the pins you will stand behind.
**Evidence.** Pin map A03→`101354`; `G1-20261030_101721.json` ok; audits dir listing; EXPERIMENTS pending row; fix_plan checkbox “Re-audit G1 experiment (A03 JSON pin) then trajectory” still open.
**Why it matters for the goal.** Intent: invalid results must not be logged as Keep. Old G1 audit logged A03 as CoN-only / JSON no-op. Continuing to G5 **before** refreshing G1 would again widen audit debt. Severity MAJOR for **stage execution order**; not a reason to reopen G4 runs.
**How it arises.** Blocker board correctly prioritized A28 re-audit first; G1 refresh queued next.
**Confidence.** High.
**How to verify or refute.** `ls spec/stages/s02-debug-gate-s/audits/*G1*`; expect a 2026-10-30 G1 experiment audit after this trajectory. Refute debt if that file exists with dispositions for A03 JSON.
**Fix direction.** Run `audit-experiment-results` on G1 (pins A01–A04, focus A03 `101354`) **before** any G5 full. 0 API calls.

### #5 A28 pin remains warm on query cache — MINOR (accepted; don’t re-burn)
**What's wrong.** Pin manifest: `real_calls=16`, `estimated_calls=24`, `cache_hits.query=8`. Invariant 7’s cold-cache spirit is soft-violated; post-cache clamp/filter still produced attributable retrieval.
**Evidence.** `results/lme/A28/20261030_101258/manifest.json`; experiment audit #2 CONFIRMED/MINOR.
**Why it matters.** Trajectory efficiency: a further cold re-pin (~24 calls) buys little for attribution and competes with G5. Severity MINOR; do not let this reopen ADJUST.
**Confidence.** High.
**How to verify.** Read `cache_hits` on the pin.
**Fix direction.** Footnote in EXPERIMENTS only; no re-run.

### #6 Stale W2 runbook vs blocker board (doc drift) — MINOR
**What's wrong.** `fix_plan.md` still contains the older W2 line scheduling “G5 remainder first… schedule A28 cold rework after G5,” while the top board and EXPERIMENTS conclusion correctly say A28/A03 done → G1 re-audit → G5. Living deviation record is inconsistent with itself.
**Evidence.** fix_plan lines ~12–32 vs ~83–84; EXPERIMENTS conclusion: “G1 A03 re-audit next, then G5.”
**Why it matters.** Executors (and auditors) can re-apply the obsolete ADJUST→(a) order. Hygiene only — actual disk state follows the board.
**Confidence.** High.
**Fix direction.** When dispositioning this trajectory, strike or annotate the obsolete W2 order so only one runbook remains.

### #7 G4 metric trend is flat / non-ranking — NOTE
**What's wrong.** Nothing actionable. Accuracies vs A07 (5/8): A27 5/8, A28 5/8, A29–A31 6/8. Recall moves (A28 down to ~0.643; A29/A31 to 1.0). This is attribution smoke, not a search for a winner.
**Evidence.** Pinned `metrics.json` files; brief: do not rank on n=8.
**Why it matters.** Scores are inside brief G4 expected behavior (plans non-null; retrieval differs; D-TIME has date_range). No “implausibly high/low → bug” signal beyond the already-fixed A28 no-op.
**Fix direction.** None.

---

## Plan conformance (summary)

| Planned element | Status |
|---|---|
| `plan.md` freeze | Intact (diff vs `2dc948e` empty) |
| G4 full debug8 + gate | Done; gate green after A28 fix |
| G4 experiment audit | Done 2026-10-30; dispositions recorded |
| G4 trajectory (this) | In progress → CONTINUE |
| Deviations before action | A28/A03 harness fixes named in fix_plan before cold runs (good); G5 canaries before closure (bad, stopped) |
| Prior ADJUST→(a) G5-first | **Superseded** by process lock + blocker board (A28/A03 first) — correct escalation relative to “don’t start later groups until blockers closed” |
| G1 re-audit after A03 | **Not done** (#4) |
| G5 full | Not started (canaries only) |

Scope creep: none material (no val40; no new archs). Must-have least evidenced for next step: **honest G1 audit reflecting A03 JSON pin**, then G5 attribution.

---

## Efficiency / budget

| Slice | Real calls (approx) |
|---|---|
| G1–G4 pinned sum | 336 (G4 112 incl. warm A28 16) |
| All real since `20261029_160000` | ~462 |
| Today 2026-10-30 | 51 (matches `budget_day.count`) |
| Remaining today | 899 |
| Remaining groups est (G5–G9) | 104+80+536+640+568 = 1928 (~3 budget days at 950) |

Order of remaining work is still cheap-before-expensive: finish read-only G5/G6 before writers. Caching: query cache reused appropriately on A28 pin; write cache 47 files idle for G4. Dead configs: none still being swept. A28 is the only arch that breached the rerun signal hard.

---

## Assumptions under strain

1. **“D-TIME on debug8 can show retrieval movement without emptying TR.”** Strained: temporal `370a8ff4` empties under ≤28d + S resampled dates. Still attributable; do not assume TR help on debug8.
2. **“Query ablations must change answers.”** Strained for A27 (answers≡A07, retrieval≠). Gate Reading B holds; ledger must not claim accuracy lift.
3. **“G5-first after UTC reset.”** Strained and correctly overridden by blocker lock once A28/A03 were diagnosed.

---

## What I could not check

- **Whether G5 canary configs match the tree that will run full G5** after A03/A28 code landed (`dac4e5a`/`7e6b87c`). Canaries used `git_sha` `dac4e5a2…` before the A28/A03 fix commit. Risk: low for context ablations, but a fresh canary on HEAD before full G5 would be cheap insurance (~9 calls).
- **Human confirmation of SPEC-CHANGE T33 (A03 on S).** Open in plan; not a trajectory blocker for CONTINUE inside the stage’s accepted SPEC-CHANGE pending note.
- **Writer-path readiness for G7** beyond Gate0 fake — out of G4 scope; residual T-IDs may still matter later.

## Ambiguities and questions

1. **Must G1 get a full new trajectory after its re-audit, or only experiment audit?** Orchestration says trajectory once per group; G1 already had one (ADJUST). Reading A: re-audit experiment only, then G5. Reading B: also refresh G1 trajectory. This audit follows A (save cost/context) unless A03 re-audit returns NOT TRUSTWORTHY — then trajectory should re-fire. Executor decides; recommend A.
2. **Optional A29 re-pin for `hyde_texts`?** Experiment left optional. Trajectory: **do not** spend ~24 calls before G5; logging gap does not change CONTINUE.

## Outside the inventory

- Untracked/superseded run dirs from git status (`results/lme/A28/20261030_101*`, A03, A34–A37 canaries, extra gate JSONs) — expected archaeology; pin file is authoritative.
- `G4-20261030_102027.json` duplicate of `101721` (same sha256) — ignore; prefer `101721` as the inventory stamp.
- Incomplete A15/`A42` NO_MANIFEST folders (old) — irrelevant to G4 CONTINUE.
- Pin file only through A33 — expected until G5–G9 complete.

## What I checked and found clean

- Brief G4 expected-value surface on pinned runs: non-null query plans 8/8; retrieval ≠ A07 on ≥1 for A27–A31; A28 temporal `date_range` present.
- Pinned reader/judge models and `setting=s` on G4 manifests; PROXY `dense=hash256` labelled.
- `plan.md` frozen; no silent plan edit.
- Budget counter reconciles with today’s manifest `real_calls` sum (51=51).
- G4 gate green; G1 gate green after A03 pin.
- No identical-results-across-different-archs for G4 query arms on retrieval (A27/A29/A30/A31 each move lists).
- Remaining budget ≫ 1.5× G5 estimate (899 > 156).
- Stage still aimed at attribution on debug8/S, not ranking or val40.

---

**CONTINUE** — G4 closed enough to proceed; next = G1 experiment re-audit, then G5 full under the process lock.

Blocking: None.

Report path: `spec/stages/s02-debug-gate-s/audits/2026-10-30-audit-trajectory-G4.md`
