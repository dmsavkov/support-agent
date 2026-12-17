# Sub-agent prompt audit — why the pack-builder bug was missed

Scope: repo artifacts only (briefs/plans/orchestration, audit agent definitions, check reports, builder scripts, tests, run packs). No hidden sub-agent transcript is assumed. This file explains the miss from a prompt-engineering / workflow perspective and gives a reusable handoff template.

## Short answer

The S14 audit system was actually well designed: fresh-context auditors, raw-before-summary, sample worst/best/edge cases, reconcile counts, planted bugs, and gates per new code path. The failure happened when that discipline was **not carried into the S15/S16 executor prompts for new pack-builder code**.

S15/S16 asked the executor to build new packs and score phases against pre-registered claim rules. They did not require, before scored runs:

1. an independent `audit-base` gate for each new builder path;
2. id round-trip assertions (`original ↔ remapped ↔ store key`);
3. rendered-pack assertions (every chosen id in store, dated, non-empty; every gold body present);
4. reading raw `prompts.md` samples (first session, `s000`, edge cases);
5. negative controls with stop rules (dose0 should reproduce gold-only; token band must match; FREE-COT length must match TEMP).

So the executor optimized for completing phases and applying verdict rules to scores. The scores were computed correctly from predictions; the packs feeding them were silently wrong.

## Evidence

| Missed issue | What the plan/check asked | What actually happened | Raw evidence |
|---|---|---|---|
| Gold bodies dropped in gold_fill/dose/factorial packs | S15 plan: reuse `s14_pack_builder` / `gold_plus_random_fillers`; S16 plan: builder modes + token band | New scripts duplicated logic with `orig_to_rem = {orig: f"s{i}"}` while store keys are zero-padded `s000...`; `_render` uses `store.get(sid,'')` | `scripts/s15_build_dev_packs.py:155-158`, `scripts/s16_build_presentation_packs.py:115`, `audit/recompute/check_s16_packbug.py`: gold_fill 30 empty, dose0 31 empty, method/gold-only 0 empty |
| Dose0 negative control failed silently | S16 P2 prediction: dose curve from gold-first 0 fillers | Dose0 CUR mean 31.0 vs gold-only 45/61, tokens_in 5,826 vs 9,301; check still drew C2/C4 verdicts from the curve | `spec/stages/s16-presentation/checks/p2-dose.md`, `p2-dose.json` |
| Token band missed but verdict proceeded | S16 P1 plan target ±5% of A72 median tokens | Check notes factorial packs ~20% shorter (11,656 vs 14,489) but still applies C3 rule | `spec/stages/s16-presentation/checks/p1-presentation.md:87-89` |
| FREE-COT length target missed | S16 P3 plan: target output length ≈ TEMP (~150 tok) | Actual FREE-COT tok_out 45.9 vs TEMP 159.9; check correctly notes miss, but mechanism claim still framed as length rival tested | `spec/stages/s16-presentation/checks/p3-freecot.md:5`, `p3-freecot-setup.md` |
| Agent bucket mislabel | Original G0/G3 checks reported `evidence_not_opened` | S16 P0 relabel and this audit recompute show many failures opened+cited gold but still wrong | `spec/stages/s16-presentation/checks/p0-agent-relabel.md`; `audit/claims/C7.md` |
| Fresh exposure | S14/S16 rules: fresh only for confirmation | S16 P0 counts 66 fresh-touching sessions; P3 still adds fresh_v2 confirm cells | `spec/stages/s16-presentation/checks/p0-fresh-exposure.md` |
| Artifact label drift | Methods/status tables hand-maintained | R5 status contradictions; Q3 mislabel in one check; X2 `extract-metrics.json` stale (n=8) vs `notes.jsonl` complete (30) | `audit/claims/M-validity.md`, `audit/lenses/judge-and-labels.md` |

## What the existing audit prompts got right

`.cursor/agents/audit-base.md` already contains the right principles:

- read raw artifacts before summaries;
- executor narrative last;
- sample worst/best/random/edge cases, including first/last items;
- reconcile input/output/excluded counts;
- empty/truncated outputs are BLOCKING;
- silence is not a pass.

`spec/stages/s14-closeout/orchestration.md` also had the right gate shape: `audit-base` after the first real smoke3 of **each new code path**, `audit-experiment-results` after each scored phase, planted bugs before trusting new code.

S16 P0 shows this can work: it correctly relabelled agents, tabulated cost scopes, counted fresh exposure, and ran a turn-level position audit. The problem was not auditor competence. The problem was that these checks were **phase deliverables**, not **preconditions for scored runs on new builders**.

## Root cause in prompt terms

1. **Executor prompt rewarded completion.** S15/S16 briefs emphasize priority order, quota days, finishing phases, and pre-registered verdict rules. Validity checks were listed, but stopping conditions for invalid packs were not explicit enough.
2. **New code path was treated as reuse.** Plans said “reuse `s14_pack_builder`”, but implementation created new scripts (`s15_build_dev_packs.py`, `s16_build_presentation_packs.py`) with copied render/store logic. The old S14 gate for new code paths did not automatically transfer.
3. **Tests checked ids, not rendered evidence.** S14 pack tests assert oracle pack id containment and reproduction for method packs. They do not assert, for gold_fill/dose/factorial packs, that every chosen id exists in the store with the same id format or that gold bodies are non-empty in `prompts.md`.
4. **Pack status was computed from id membership, not rendered bodies.** A pack can be `ALL` by ids while the reader sees an empty header. The metric and the rendered artifact diverged.
5. **No negative-control stop rule.** Dose0 ≈ gold-only, chrono-reorder token match, FREE-COT length ≈ TEMP, no-context non-_abs ≈ 0 are sanity controls. When they fail, the correct action is “arm invalid, fix builder”, not “apply verdict rule to scores”.
6. **Quota pressure.** S16 P2 even had a first invalid dose build (fillers capped at method count) that was caught and re-run as `p2b`. That shows the system can catch builder bugs when a check exists. The id-padding bug had no corresponding check.

## Future handoff template (copy into executor prompt)

```markdown
Agent: executor
Stage: spec/stages/<stage>/
Task: <one phase only>

Hard validity gates before any scored run:
1. New/changed code path? Stop after first smoke pack/run and request audit-base.
   Do not score until audit-base verdict is TRUSTWORTHY or TRUSTWORTHY WITH CAVEATS
   with no BLOCKING issue on this path.
2. Id/provenance round-trip: for every rendered session id, assert it exists in the
   source store with EXACTLY that key format; assert date exists; assert body non-empty.
   Print counts: chosen, missing-id, missing-date, empty-body, gold-empty.
   Any gold-empty > 0 => pack INVALID, do not run reader.
3. Raw sample inspection: attach/read 3 rendered prompts in the check:
   first question, worst/edge question (index 0 / s000 / last session), and one random.
   Quote first header + first 200 chars of first two sessions.
4. Negative controls (must pass within pre-registered tolerance or stop):
   - dose0 ≈ gold-only control
   - token band within ±5% of method median (or state INVALID_TOKEN_BAND)
   - FREE-COT/length arms within ±20% target output tokens (or INVALID_LENGTH)
   - no-context non-_abs ≈ 0
   - method pack reproduction byte-identical where reuse is claimed
5. Reconcile counts: input qids = output rows + excluded with reasons;
   metrics n = notes rows = predictions n; check title matches pack_mode/run ids.
6. Fresh exposure: count fresh-touching sessions before the run; if over budget,
   stop and ask for a new confirmation set decision.
7. Token/cost scope: state usable vs attempts vs 429 vs cached/discarded.

Forbidden:
- Do not copy a builder from an earlier stage without re-running its render assertions.
- Do not compute gold_pack_status from id membership alone without checking rendered bodies.
- Do not apply claim verdict rules when a validity gate above fails.
- Do not read executor summaries before raw samples (auditor); executor must link raw paths.
```

## Auditor prompt addendum for pack builders

Correction (post-review): the stage-specific implementation belongs in `spec/stages/<stage>/orchestration.md` (S10 pattern), not as a generic `.cursor` edit. The generic catalogue may mirror the item later only if deliberately maintained; the binding stage gate is the orchestration inventory/trigger. Add this catalogue item to the stage auditor inventory expectations:

- **Rendered-artifact mismatch:** pack status says gold present but rendered body is empty/missing/wrong session. Signature: `[id=... | unknown date]` followed by blank/next header; `store.get` defaults; id-format mismatch (`s0` vs `s000`); first-session drop. Check: parse `prompts.md`, count empty bodies, join chosen ids to store keys exactly, verify gold bodies contain evidence turns. Severity: BLOCKING for any perfect-retrieval, dose, position, or filler claim.

## Recommended immediate fixes

1. Patch `scripts/s15_build_dev_packs.py` and `scripts/s16_build_presentation_packs.py`: use padded ids (`f"s{i:03d}"`) or normalize store/date keys; assert `fid in store` for every chosen id.
2. Add tests: gold_fill/dose/factorial pack for one qid with gold index 0 asserts body non-empty and date present; dose0 pack equals gold-only sessions for that qid.
3. Rebuild affected packs; rerun minimal controls (gold_fill CUR/TEMP, dose0/2/10) before citing C1/C2 ceilings.
4. Relabel agent buckets in paper/checks using P0 presentation buckets.
5. Add the new planted bug to the planted-bug list: “rendered pack drops first/gold session body while status says ALL” — expected BLOCKING.

## Bottom line

The sub-agent did not miss this because it was incapable of reading samples. It missed it because the S15/S16 prompts made pack validity implicit, rewarded phase completion, and reused S14 language without re-imposing the S14 per-new-path audit gate and raw-render assertions. Future prompts should make validity gates explicit, mechanical, and stopping — especially negative controls and rendered-artifact checks — before any scored claim is allowed.
