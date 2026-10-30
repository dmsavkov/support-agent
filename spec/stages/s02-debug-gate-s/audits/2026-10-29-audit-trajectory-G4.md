sha256: 3d70eab21e5e4e3181a8693a5f6bb4bc35d53166dd387bee96b61b731ad6b59d
auditor model = Composer (Task inherit)
source: G3-G4 audit-trajectory (bc-f0873925-0c4d-50f1-a184-ea6ef1648fe3) G4 section

# audit-trajectory audit - s02-debug-gate-s / G4 - 2026-10-29

Snapshot: same branch/HEAD/budget/plan freeze as G3 section; pins A27=`20261029_161337`, A28=`20261029_162541`, A29=`20261029_161609`, A30=`20261029_161720`, A31=`20261029_161830`; gate `results/lme/_gate/G4-20261029_202515.json` (`ok: false`, issues: `["A28: D-TIME retrieval identical to parent A07"]`; older `G4-20261029_201609.json` was `ok: true` **before** D-TIME tighten); experiment audit `audits/2026-10-29-audit-experiment-results-G4.md` (**NOT TRUSTWORTHY**); A28 also `20261029_161427` (cold), `20261029_162405` (warm).

Purpose: same standing purpose | Decision it feeds: same catch-up → resume / adjust / step back question.

Auditor model = Composer (Ask / inherit; read-only).

---

## Verdict

**ADJUST** — Keep the G4 query ladder and partial-keep logging for A27/A29/A30/A31, but do **not** treat G4 as closed or “CONTINUE into G5 as if query validity is done”: A28 remains attribution-failed (brief stop / residual T09), the pin is a warm query-cache replay, and three real A28 attempts the same day already burned budget without moving retrieval.

G5 remainder-first after UTC reset is still the right *cheap* spend **if and only if** A28 stays explicitly held (no silent “G4 green”), and the next A28 attempt is a **cold** run after a harness/window change recorded in `fix_plan.md` *before* launch — not another warm rerun. STEP BACK is not warranted: four of five G4 arches look attributable; the stage goal is still answerable.

Call trajectory again **before the first A28 real call next day**, and again after G5 experiment audit; also if A28 exceeds 2 cold attempts after a named harness fix, or if parse/query-null rates spike on G5.

---

## Issues

### #1 A28 D-TIME still retrieval-identical to A07; G4 gate red — BLOCKING for “G4 complete / CONTINUE as closed”
**What's wrong.** Brief G4: stop if retrieval identical to A07. Tightened `check_gate` now fails the pin. Experiment audit #2 CONFIRMED; hold in EXPERIMENTS. Trajectory: launching G5 without keeping this hold visible would repeat logging-invalid-as-valid.

**Evidence.**
- `results/lme/_gate/G4-20261029_202515.json`: `"ok": false`, `"A28: D-TIME retrieval identical to parent A07"`.
- `scripts/check_gate.py` lines 121–124: D-TIME + `same_ret` → issue.
- Pinned `query.jsonl`: `370a8ff4` `date_range: ["2023-06-17","2023-10-15"]` (120-day heuristic); other qids `[null,null]`.
- Metrics A28 ≡ A07 (5/8, recall 0.786); experiment audit cites identical `retrieved_item_ids` on all 8.
- `fix_plan.md` / `spec/EXPERIMENTS.md` row `s02-A28-D-TIME` Invalid/hold.

**Why it matters for the goal.** Attribution must-have; date_range alone ≠ component changed retrieval. Severity BLOCKING for declaring G4 done or CONTINUE-without-adjustment; MAJOR (not stage-STOP) for “resume G5 with A28 held” because dispositions already encode the hold.

**How it arises.** Wide window leaves A07’s top-5 inside the filter (`retrieve.py` 176–190); filter becomes a no-op on debug8.

**Confidence.** High on identical retrieval + gate fail; medium that a tighter window will move ids (T09 acceptance implies it should be possible).

**How to verify or refute.** Experiment audit’s python zip of A07 vs A28 retrieved lists; expect 8/8 equal. If `<8`, refute.

**Fix direction.** No positive D-TIME ledger claim. Next attempt: change window/filter until retrieval differs on ≥1 q (prefer temporal), cold cache, ≤2 tries, then re-gate + re-audit G4.

### #2 A28 thrice + warm pin — MAJOR (efficiency / machinery)
**What's wrong.** Orchestration signal: >2 reruns. Pin `162541` has `cache_hits.query=8`, `real_calls=16` vs est 24. Cold `161427` and mid `162405` `query.jsonl` show temporal `date_range: [null,null]` while pin shows dates — warm/replay archaeology is muddy; thrashing did not fix attribution.

**Evidence.** Manifests: `161427` real=24 query_hits=0; `162405` & `162541` real=16 query_hits=8. Query.jsonl null vs dated as above. Cost ≈ 24+16+16=56 vs one cold 24. G2 trajectory #3 already CONFIRMED; fix_plan rerun cap ≤2.

**Why it matters.** Same-day waste; next-day risk of repeating. Decision severity: MAJOR → ADJUST (cap + cold-only), not STEP BACK.

**Confidence.** High on counts/cost; medium on null→dated under full query cache hits.

**How to verify.** Diff three `query.jsonl` + query cache keys; if mid runs had a pre-written harness fix in fix_plan before each rerun, downgrade.

**Fix direction.** Unpin warm run when replacing; bump/invalidate query cache for A28; no fourth attempt without fix_plan harness note.

### #3 `query.jsonl` omits `hyde_texts` (A29) — MINOR
**What's wrong.** HyDE effect not inspectable from logged plan; A29 still shows call count 24/24 and answer/recall move vs A07 (6/8, recall 1.0; preference item answered vs A07 abstain).

**Evidence.** `pipeline.py` query_plan dict only `queries`/`date_range`; A29 `query.jsonl` raw questions only; metrics vs A07.

**Why it matters.** Observability for falsifying HyDE; not blocking G4 partial keep.

**Fix direction.** Log `hyde_texts` later; do not rerun A29 for this alone.

### #4 Gate/brief divergence was real; post-audit tighten is good — NOTE
**What's wrong.** Older `G4-201609` passed with A28 identical retrieval; new gate catches it. Trajectory should trust **202515** stamp, not the earlier green G4 JSON.

**Evidence.** Two G4 gate files; check_gate D-TIME comment; fix_plan disposition #5.

**Fix direction.** Prefer latest group gate after code change; do not cite pre-tighten green as absolution.

### #5 Batch-past-audit + G5 partial already pinned — MAJOR (process; shared with G2 trajectory)
**What's wrong.** A32/A33 pinned before G3–G4 trajectory existed. Catch-up is happening now; next day must not skip audits again.

**Evidence.** `gate_s02.json` includes A32/A33; budget 937; fix_plan W2 partial G5; G2 trajectory ADJUST→a CONFIRMED.

**Why it matters.** Same integrity failure mode that invalidated prior stage-2. Severity MAJOR for process; CONTINUE-to-G5 is OK only under restored loop.

**Fix direction.** Finish G5 remainder → experiment audit → trajectory → then G6; insert A28 cold fix as scheduled rework, not as silent G4 “done.”

---

## Alternatives (required for ADJUST)

**(a) Ordered resume: G5 remainder first (~64 est), A28 held; A28 cold fix after G5 audit (or before G6), with harness change in fix_plan first (recommended).** 
*Cost:* ~64 then ~24 cold A28 (+maybe one more). *Tells you:* whether context ablations (G5) are attributable before burning more query-cache chaos; keeps day-2 spend decisive. *Risk:* G4 audit verdict stays NOT TRUSTWORTHY longer (done-test #4 debt).

**(b) Fix A28 first next day (harness + cold pin + gate + G4 re-audit), then G5 remainder.** 
*Cost:* ~24–48 before any G5. *Tells you:* closes G4 attribution gap first; restores must-have #4 for G4 sooner. *Risk:* if window tuning needs >2 tries, delays cheap G5/G6; can re-burn like today.

**(c) STEP BACK / human: waive D-TIME retrieval movement or mark A28 placeholder / out of stage.** 
*Cost:* 0 calls; needs human (SPEC/brief stop). *Tells you:* whether debug8 is the wrong set for D-TIME attribution. *Risk:* changes done-test; only if T09 cannot be met on debug8 after honest tries.

**Recommendation:** **(a)**, matching prior ADJUST→a and fix_plan’s “G5 remainder first,” with hard constraints from #1–#2: no warm A28, ≤2 cold tries after a named filter/window change, no G4 “CONFIRMED complete” until gate G4 `issues=[]` and experiment audit is no longer NOT TRUSTWORTHY on A28.

---

## Plan conformance / goal fit / trend (G4)

| Item | Status |
|---|---|
| G4 full pins | Done (early vs audits) |
| A27/A29/A30/A31 | Attributable; partial keep |
| A28 | Held; gate fail; T09 open |
| experiment audit + dispositions | Done |
| This trajectory | Done |
| G4 closed for done-test | **No** until A28 fixed + re-audit |

| Arch | Query | Acc | Recall | real/est | query cache | vs A07 |
|---|---|---|---|---|---|---|
| A27 | D-REWRITE | 5/8 | 0.786 | 24/24 | 0 | plans rewritten; gate passed |
| A28 | D-TIME | 5/8 | 0.786 | 16/24 | 8 | retrieval identical — **fail** |
| A29 | D-HYDE | 6/8 | 1.000 | 24/24 | 0 | moves (answers/recall) |
| A30 | D-DECOMP | 6/8 | 0.929 | 24/24 | 0 | multi-query plans |
| A31 | D-MULTI | 6/8 | 1.000 | 24/24 | 0 | multi-query; TR answers |

Assumption under strain: **T09 / “D-TIME heuristic window makes retrieval differ on debug8”** — weakened; window present on pin, retrieval unchanged. Assumption holding: rewrite/HyDE/decomp/multi can show attribution via plans + retrieval/answer movement without accuracy ranking.

Must-have least evidenced in G4: **A28 attribution**. Scheduled work: cold fix after named harness change — not more blind reruns.

Efficiency: G4 useful arches ~96 calls; A28 extras ~+32 wasted. Remaining today 13 — stop. Next day: G5 rem ~64 vs A28 ~24 — (a) prefers G5 first.

Data: same debug8 ids, S sha `d6f21ea9…`, models pinned, `n_errors=0`, fallback false on pins. A29 HyDE texts not in `query.jsonl` (#3).

---

## What I could not check
- Byte-level retrieved_item_ids equality (line truncation in tools); relied on gate + experiment audit’s quoted ids — residual transcription risk, refutable with their python snippet.
- Query cache object bodies explaining null vs dated plans under hits=8.
- Shell budget sum vs 937.
- Live `check_gate.py --group G4` stdout (inferred from JSON artifact).

## Ambiguities
1. **Resume order:** G5-first with A28 held **(a)** vs A28-first **(b)**. Executor already leaned (a) in fix_plan; this audit endorses (a) unless human prioritizes must-have #4 closure for G4 immediately.
2. **D-TIME success:** if human waives retrieval≠parent when date_range is non-null, #1 drops to documentation — still must not log “D-TIME helped.” Who decides: human/brief owner.

## Outside the inventory
- A28 superseding runs `161427`, `162405`.
- Pre-tighten `G4-201609.json` (do not trust over `202515`).
- G5 pins A32/A33 and `all-20261029_201543.json` (writers still red on unpinned/old — forward risk, not G4 content).

## What I checked and found clean
- A27/A29/A30/A31: success/real/s/24 calls cold query/non-null plans ≥6/8/PROXY labelled/models pinned.
- A28 query path *ran* (plans logged; temporal range on pin) — failure is effect/no-op filter, not missing component call.
- Dispositions hold A28; EXPERIMENTS has explicit invalid row.
- No evidence to discard G4 non-A28 pins or to STEP BACK the stage ladder.

## Blocking list
1. A28 D-TIME retrieval ≡ A07 / G4 gate red (#1) — blocks “G4 complete / CONTINUE without adjustment,” not “G5 with hold.”

Report path: `spec/stages/s02-debug-gate-s/audits/2026-10-29-audit-trajectory-G4.md`
