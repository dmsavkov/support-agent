sha256:1941ba41561511de3608a8246e65c4c10cff9e522eed12a313af4823991eb0aa

# audit-trajectory audit - s11-m-eval - 2026-11-23

Snapshot: commit `c403ea6f2747985fb40e75ca29c83c33cbb534eb` (branch `cursor/s11-m-eval-plan-exec-1e5b`); plan freeze start `e0435946da5bed3a5cd3ae17020980aa7ee9db59`; scored REAL `m_union61` pins in `checks/accuracy-table-m-union61.json` (15 arms); Day-3 S6 `A61-pre__m_debug8/20261123_005807`, `A59-pre__m_debug8/20261123_013357`; ledger `results/lme/_budget/budget_day.json` `{day:2026-11-23,count:710}`; approvals include `2026-11-21`–`23` at 1000. Ask mode blocked shell/`CallDynamicTool`; git history read from `.git/logs/refs/heads/cursor/s11-m-eval-plan-exec-1e5b`; metrics spot-checked from run folders.

Purpose: mid-run trajectory audit — given everything executed in this stage, should the executor continue as is, adjust, or step back? | Decision it feeds: close the stage; what should the reader-replay spec and any later M run take from this?

Handoff note: the invoking message pinned scores (A72 36/61, A62 37/61, … ASM 5/14→11/16, Day-3 710/1000, NO_SCALE). Those were treated as claims and re-checked against metrics/checks, not as authority. `audits/TRAJECTORY-CLOSE-HANDOFF.md` was not read (executor framing).

## Verdict
**ADJUST** — close the stage on the substance (Vision answers, gates, NO_SCALE, Tier B, ASM screen), but before treating the done test / ledger as frozen, repair a few close-hygiene drifts so reader-replay and later M agents are not misled by stale pin notes or wrong call counts.

The execution trajectory itself is sound: plan order held, real smoke→debug gates were kept, the reserve rule deferred A74 correctly, `pre` was labelled and not scaled after 5/8 = A72, audits cleared BLOCKING issues, and `m-eval-report.md` can answer the four Vision questions without inventing native expensive 61-q scores. Spot-checks of run `metrics.json` match the pinned accuracies. What is off is bookkeeping that would poison the next stage if left as the “source of truth”: the accuracy-table still says “A74 pending”, stores wrong `real_calls` for several arms vs metrics, `budget-by-manifest.json` stops at Day-2, EXPERIMENTS still says “A74/S6 pending”, and `ARCHITECTURE.md` still documents hard cap 950 (`fix_plan` AV-M-r1-#8 open). Those do not justify reopening the search or spending more OpenRouter budget.

Blocking, in order of impact:
None. (Close hygiene issues below are MAJOR/MINOR for the handoff, not for “stop the scored science.”)

**Alternatives (tradeoffs):**
1. **Close as-is** — zero edit cost; risk that a later agent pins `real_calls: 183` for A78/A76 or re-opens “A74 pending.” Low scientific risk if they always open `metrics.json`.
2. **Hygiene pass then close (recommended)** — rewrite pin `real_calls` from manifests, drop stale “A74 pending” note, append Day-3 to `budget-by-manifest` (or point cost claims only at per-run metrics + live day file), finalize EXPERIMENTS header/rows, promote SC3 to `ARCHITECTURE.md`. ~0 API; answers the close cleanly.
3. **Re-fire validity on Day-2/3 arms before close** — higher time cost; expected to confirm the same accuracies (spot-checks already match); useful only if the human distrusts Day-1-only validity coverage.

**Recommendation:** (2). Do not launch more scored runs. Do not scale `pre`. Freeze recommendations into the reader-replay brief from the report’s Conclusion table.

**Re-check trigger (copy into `orchestration.md`):** after the hygiene pass is committed, or immediately if anyone proposes another `pre` union61 / native expensive 61-q / unpaided “newest folder” accuracy claim. No further trajectory audit needed unless Day-3 call totals cannot be reconciled to ≤1000 or a fake folder is cited as a pin.

## Issues

### #1 Accuracy-table pin has stale note and wrong `real_calls` for some arms - MAJOR
**What's wrong.** `checks/accuracy-table-m-union61.json` still opens with `"A74 pending next UTC day"` while A74/Tier B rows are present. Several `real_calls` fields disagree with the pinned run folders’ `metrics.json`: A78 pin 183 vs metrics **175**; A76 pin 183 vs metrics **122**; A30 pin 130 vs metrics **122**. Accuracies (n_correct/n) match metrics. The report’s Calls column is closer to truth (A78 175, A76 122, A30 122) than the pin file.
**Evidence.** Pin rows for A78/A76/A30 vs `results/lme/A78__m_union61/20261123_032719/metrics.json` (`real_calls: 175`), `…/A76__…/20261123_051941` (`122`), `…/A30__…/20261122_022725` (`122`). Pin note line 2 still says A74 pending.
**Why it matters for the goal.** Brief A11 / Vision cost question: if later M or replay tooling trusts the pin for cost, Day-3 spend and per-arm cost are wrong. Severity MAJOR (not BLOCKING) because accuracies used for Vision 1 are correct and the decision is close, not “pick a winner from call counts.”
**How it arises.** Likely copy of `estimated_calls` (183) into `real_calls` for query-heavy arms, plus incomplete note cleanup after Day-3 pin script.
**Confidence.** High (direct metrics vs JSON).
**How to verify or refute.** For each pin path: `jq '.real_calls,.n_correct' <path>/metrics.json` vs the pin row. Refuted if they already match after a fix.
**Fix direction.** Regenerate pin `real_calls` from manifests/metrics; clear the A74-pending note; keep fake siblings out.

### #2 Day-3 spend not in `budget-by-manifest.json`; rolling ledger alone is incomplete history - MAJOR (cost attestation)
**What's wrong.** Validity #3 already flagged that `budget_day.json` is a single rolling day. The fix was `checks/budget-by-manifest.json` for Day-1 folder-sum (431) + Day-2 ledger (789). That file has **no Day-3 section**, while live ledger is now `2026-11-23: 710`. Close cost story for Day-3 rests on the live file + progress notes, not a durable per-run attestation parallel to Days 1–2.
**Evidence.** `budget-by-manifest.json` keys only `day_2026_11_21` / `day_2026_11_22`; `budget_day.json` = `{"day":"2026-11-23","count":710}`; approvals include `"2026-11-23": 1000`.
**Why it matters.** Done test 8 / A11: day totals must be recoverable after the next UTC reset overwrites the ledger. Severity MAJOR for close hygiene; not BLOCKING for “were we under 1000 today?” (710 is under hard and soft).
**How it arises.** Same rolling-ledger design; Day-3 pin updated accuracy table but not the manifest budget check.
**Confidence.** High for missing Day-3 section; medium that 710 equals the sum of Day-3 real runs (Ask mode blocked a full re-sum of every smoke/debug/union folder timestamped 20261123_*).
**How to verify or refute.** Sum `real_calls` from all real `results/lme/*/*/manifest.json` with `created_at` or folder prefix `20261123_` and compare to 710. Mismatch → escalate.
**Fix direction.** Append `day_2026_11_23` runs the same way as Day-2, or archive a committed snapshot of `budget_day.json` per UTC day at reset.

### #3 Validity audit covered Day-1 arms only; Day-2/3 entered the table without a second validity fire - MAJOR (coverage gap, not a score bug)
**What's wrong.** Orchestration validity trigger is after union61 judging before the report is evidence. The saved validity report (`2026-11-22-audit-experiment-results-validity-r1.md`) audits A72/A82/A75/A81. Later arms (A05…A30, A74, Tier B) were scored and pinned without a fresh validity round. Mechanics/quality/trajectory still ran; this is a process gap.
**Evidence.** Validity report snapshot table lists four Day-1 arms only; accuracy table now has 15 real rows; fix_plan Day-2/3 progress does not record a second validity audit.
**Why it matters.** Decision “close” assumes all accuracy-table rows are equally trustworthy. Spot-checks of A62/A74/A50/A78/A76 metrics match pins (accuracy), which weakens the chance of a silent fake pin — but fake siblings remain a known hazard (validity #1). Severity MAJOR for audit coverage; not BLOCKING given mode=real metrics match and no BLOCKING open in fix_plan.
**How it arises.** Validity fired once after Day-1; Day-2/3 continued under time/budget pressure after TRUSTWORTHY WITH CAVEATS.
**Confidence.** High that no second validity file exists under `audits/`; medium that Day-2/3 would pass the same checks.
**How to verify or refute.** For each Day-2/3 pin: confirm `manifest.mode=real`, `proxies=[]`, `n=61`, prompts/reader_raw present, smoke3+debug8 real predecessors. If any fake is pinned, escalate to BLOCKING.
**Fix direction.** Optional lightweight validity spot-check on A62 + one Tier B + A74 before close; or document “Day-2/3 validity = executor attestation + trajectory pin check” in fix_plan and accept the caveat in EXPERIMENTS.

### #4 EXPERIMENTS / ARCHITECTURE close debts still open - MINOR
**What's wrong.** `spec/EXPERIMENTS.md` section header still says “provisional — A74/S6 pending UTC reset” while Day-3 row `s11-day3-a74-s6-tierb` exists. `fix_plan` AV-M-r1-#8 / SC3: `ARCHITECTURE.md` still states hard cap 950; live stage used 1000 with approvals. Open items OP-* are done; this ARCHITECTURE line remains `open`.
**Evidence.** EXPERIMENTS lines 73–82; ARCHITECTURE budget bullet; fix_plan line AV-M-r1-#8 status `open`.
**Why it matters.** Log/Close step of the lifecycle; next stage agents reading ARCHITECTURE will think 950 is the hard law and may fight approvals already written.
**Confidence.** High.
**How to verify or refute.** Re-read ARCHITECTURE budget bullet after Log/Close.
**Fix direction.** At close: update ARCHITECTURE hard cap / approval story (s11); retitle EXPERIMENTS section; mark AV-M-r1-#8 done.

### #5 `m-failure-inventory` / error cards omit Day-3 arms - NOTE
**What's wrong.** `checks/m-failure-inventory.json` summary stops at A30 (pre–Day-3). Cards/coding were built while A74/Tier B were deferred. Report Vision 2 uses A72/A82 deep codes + hard30 S→M compare — not Tier B failure taxonomy.
**Evidence.** Inventory `summary` arches A72…A30 only; fix_plan 07:55 built 85 cards before Day-3.
**Why it matters.** Reader-replay should not expect Tier B deep cards from s11. Not a stage failure: brief OPEN-6 asked deep A72/A82, light unique losses of other scored arms *then available*.
**Confidence.** High.
**Fix direction.** Later M stage: either light-code A74/Tier B unique losses or explicitly leave them out of ASM-rise claims.

### #6 Assumptions under strain (not defects) - NOTE
**What's wrong / what weakened.** (1) “`pre` is a usable cheaper method on M this window” — falsified by method-cards / brief stop: both A61-pre and A59-pre debug8 **5/8 = A72** → NO_SCALE (`checks/s6-pre-debug8-scale.json`; metrics confirm). EVREC@P=50 still passed (any 0.967 / all 0.934). (2) “Cheap retrieval variants will separate clearly on n=61” — weakened: band ~43–61%, SE≈6 pt; A62 37 vs A72 36 is noise. (3) “Full 61-id S-vs-M for every Tier A arm” — never available for A82/A75/A81 (validity #2); report correctly uses hard30-screen. (4) Writer/`pre` parse cleanliness — A61 native smoke and A61-pre debug8 still show writer_parse_fail (6 / 5); A59-pre debug8 has writer_parse_fail=26 and truncated=17 — gate stopped scale, but any future `pre` retry must treat parse health as part of the gate, not only accuracy.
**Evidence.** As cited above; A59-pre metrics `writer_parse_fail: 26`, `writer_truncated: 17`.
**Why it matters.** Reader-replay should target OVER-ABS / assembly on **saved A72 contexts**, not expect `pre` memory to have fixed M. Later M should not retry `pre` union61 without beating A72 on the same 8 **and** cleaner writes.
**Confidence.** High on NO_SCALE fact; medium on “same three fail ids as A72” (report claim; not re-diffed here).

## What I could not check
- Full held-out-110 grep across all stage outputs (Ask mode blocked shell). Prior validity sampled ids clean; `checks/m-sets-benches.json` reports `held_out_leaks: 0`. Risk: residual leak in a card or report prose — low given set check.
- Exact Day-3 call sum vs ledger 710 (see #2). Risk: under-count if some runs lacked `real_calls` in manifests.
- Byte-identical double-build of sets/benches (Done test 1) beyond hashes recorded in `m-sets-benches.json`.
- Whether `plan.md` file bytes changed after freeze commit (history shows freeze commit then many execution commits; plan content still declares frozen with start `e043594` — no contrary evidence in the reads).
- Blindness of all eight coder handoffs to `method-cards.md` (quality audit noted this as unchecked).
- Live paid-model absence beyond free model ids in sampled manifests and `LME_ALLOW_PAID` narrative in the report.

## Ambiguities and questions
1. **Close now vs hygiene-first:** Reading A = close with caveats in EXPERIMENTS; Reading B = fix #1–#4 then close. This audit recommends B. Human decides only if they want A for speed.
2. **Second validity on Day-2/3:** Optional; does not change the carry-forward recommendations if spot-checks stay clean.
3. **A59-pre parse dirt vs accuracy tie:** Debug8 still 5/8; NO_SCALE stands either way. A later stage deciding “retry pre” should treat parse/truncation as a stop even if accuracy somehow edges past A72.

## Outside the inventory
- `audits/TRAJECTORY-CLOSE-HANDOFF.md` (not read; executor framing).
- `checks/next-day-runbook.md`, `evrec-m-*.json`, `m-sets-benches.json`, second-rater artifacts, `artifacts/cards/` / coded wave1 — present and consistent with the report’s S7 story.
- Many `mode: fake` sibling run folders (known from validity #1); still on disk; must stay out of pins.
- EXPERIMENTS provisional header (listed in inventory as EXPERIMENTS.md).

## What I checked and found clean
- Plan freeze recorded; execution branch log from `e043594` → `c403ea6` shows gates → Day-1/2/3 → report freeze commit message.
- Pinned accuracies match metrics for A72 36, A62 37, A74 34, A63 26, A78 32, A50 31, A76 30, A61-pre/A59-pre 5/8.
- `pre` NO_SCALE consistent with brief Expected values and method-cards falsification (≤ A72 on same 8).
- EVREC@P=50 pass; not used as accuracy.
- ASM S→M hard30-id screen file: 5/14 → 11/16 matches pinned claim.
- Day-3 ledger 710 ≤ soft 800 and hard 1000; approvals present for all three UTC days.
- Prior audits: mechanics r2 TRUSTWORTHY; mechanics-pre WITH CAVEATS (no native A61 scale); validity WITH CAVEATS (no BLOCKING); quality 0/10 unsupported; planted suites TRUSTWORTHY after r2.
- Report answers Vision 1–4 without claiming native A59/A61 61-q scores or scaling `pre`.
- A72-M manifest: free reader/judge, `INSTR_DIRECT_V1`, `setting=m`, `mode=real`, split hash matches `m-sets-benches` union61 set hash.
- Reserve rule behavior (A74 deferred at 789) matches brief A7.

---

## Takeaways for reader-replay and later M (decision payload)

**Reader-replay spec should take:**
1. Frozen A72-M pin `results/lme/A72__m_union61/20261121_204850` — packed `prompts.md` + `reader_raw` are the replay substrate; do not change retrieval/write.
2. Primary reader failure pressure on M is assembly/retrieval into the packed context (ASM share up on hard30-id screen; EVREC@50 high ≠ gold in k=5 pack). Also OVER-ABS / judge-noise caveats from validity #5.
3. Do not treat s11 `pre` stores as a substitute memory for replay experiments.

**Later M runs should take:**
1. Carry pilots: A72 baseline; A62 / A64 / A05 / A47 / A82 as “not worse than noise” hybrids — **not** as proven winners.
2. Dead this window: A63; Tier B A50/A78/A76; native A59; native A61 scale; `pre` scale until debug8 **>** A72 on the same 8 **and** write parse is clean.
3. Process: never pin `mode=fake`; never newest-folder; hard30-only S arms stay labelled screen; keep day-budget history beyond the rolling file; fake siblings will keep appearing.

---

**ADJUST** 
**Blocking:** None 
**Report path:** `spec/stages/s11-m-eval/audits/2026-11-23-audit-trajectory-close.md`
