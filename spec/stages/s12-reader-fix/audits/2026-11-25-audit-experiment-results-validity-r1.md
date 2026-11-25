sha256: df33f5bb850e68a745eea8099f8796879e91c87ab6b038b491bc492795b53e3c

# audit-experiment-results audit - s12-reader-fix - 2026-11-25

Snapshot: commit `a92a2b0f1dc0149be02ca99b74f07336da8d00e9` (branch `cursor/s12-reader-fix-plan-exec-6f28`); runs `S12-CUR__pool120/20261125_001427`, `S12-TEMP__pool120/20261125_002144`, `S12-CON__pool120/20261125_014517`, `S12-COMB__pool120/20261125_033318`; A72 pin `results/lme/A72/20261105_131455`; summary `checks/s6-pool120-summary.json`; flips `checks/s6-pool120-flips.json` (74); blind `checks/s6-blind25-{items,key,table,agreement}.*`; gold pack `spec/stages/s12-reader-abs/artifacts/gold-pack-status.jsonl`; noisy `spec/stages/s12-reader-fix/artifacts/noisy-qids.json`; budget day=`2026-11-25` count=`771`, approvals `2026-11-25:1000`.

Purpose: Can these reader-replay scores be trusted as evidence for the stage goal? | Decision it feeds: may these reader-replay scores be compared to re-scored A72 and used in the report?

Handoff note: the executor listed paths, spend, flip count, and blind PASS. Those were treated as pointers only; numbers below were recomputed from `predictions.jsonl` / logs / gold pack. Auditor: Task `bc-eb1e4e3d-8560-5574-b3ea-882d1ad2edee` (Ask mode blocked file write; executor saved verbatim).

## Verdict
**TRUSTWORTHY WITH CAVEATS** — yes: TEMP/CON/COMB pool120 scores may be compared to the CUR re-score of A72 and used in the report, provided the report leads with ALL-gold (and strict) boards, states uncertainty, and does not overclaim from the gains-only blind sample.

n per arm (in / out / excluded): all four arms **120 / 120 / 0** (`missing_context: []`, `skipped_heldout: 0`). Headline deltas vs CUR on ALL-gold (n=100): TEMP **+21** (87−66), CON **+16** (82−66), COMB **+14** (80−66); on full n=120: +23 / +17 / +16; on strict n=114: +19 / +13 / +15. No PROXY / stub / mock components (`fake: false`; reader `nvidia/nemotron-3.5-super-vl:free`; judge Ultra free or `rule:abstention`). Effect sizes are far larger than single-seed noise on n≈100; CUR is the right re-scored baseline (saved A72 answers + new `_abs`-only rule). Caveats: blind25 was gains-only with only ~18 unique qids (2 PARTIAL); summary does not ship CIs; the n=120 board still includes PARTIAL/ABSENT rows (allgold is the reader-only board).

Blocking, in order of impact:
None.

## Issues

### #1 Blind25 sample is gains-only, low unique coverage, and includes PARTIAL packs — MAJOR
**What's wrong.** The frozen blind set is not a fair sample of "verdict changes" (brief A9). Agreement json note: "all 25 were CUR→arm gains." Of 74 flips, 65 are gains and 9 are regressions; zero regressions were rated. Among the 25 rows there are only **18 unique qids**. Two items are PARTIAL pack.

**Evidence.** `checks/s6-blind25-agreement.json`; flips 65 gains / 9 losses.

**Why it matters.** A9 stop is disagreement >20%. 25/25 PASS is real on the rated set, but does not stress-test the judge on regressions. Severity MAJOR (not BLOCKING): gains drive the claim; nets remain large after removing PARTIAL/unstable.

**Confidence.** High.

**Fix direction.** Disclose gains-only; rate the 9 losses (0 API); drop PARTIAL from reader-only flip narrative.

### #2 No uncertainty / paired CI beside headline deltas — MAJOR (reporting)
**What's wrong.** Point deltas only; Vision asks for uncertainty.

**Fix direction.** Add bootstrap 95% CI next to every delta in `reader-fix-report.md`.

### #3 Full n=120 board mixes PARTIAL/ABSENT into a "reader" accuracy — MAJOR if mislabeled; NOTE if allgold is primary
**What's wrong.** Brief A2/A8: reader-only uses ALL rows only (100 ALL / 18 PARTIAL / 2 ABSENT on pool120).

**Fix direction.** Report: lead with ALL-gold and strict; label n=120 as all scored qids (includes PARTIAL/ABSENT packing).

### #4 Run folders lack `config.yaml` / `prompts.md` — MINOR
Prompt family is in `predictions[].prompt`. Not enough to block comparison.

## Blind-rater table review

**Protocol.** Frozen items contain only id/qid/question/gold/answer/pack. Key and post-hoc table add arm + LLM-judge after rating. Matches orchestration.

**Agreement.** Gains 25/25 (0% disagree). Post-audit supplement: all 9 losses rated independently — 8/9 agree with LLM (L05: rater=correct, LLM=wrong → judge stricter, not lenient). Combined **33/34 agree (2.9% disagree) < 20% stop**.

**Limits.** Initial sample gains-only; losses rated after validity r1 as CONFIRMED fix for #1.

## What I checked and found clean
- Recomputed: CUR 69, TEMP 92, CON 86, COMB 85; ALL-gold CUR 66 / TEMP 87 / CON 82 / COMB 80.
- `_abs`-only rule live; replay_only; no retrieve; free models; held-out empty; spend 771=99+228+226+218.

## Verdict line
**TRUSTWORTHY WITH CAVEATS** — BLOCKING none; MAJOR #1–#3 addressed in report + loss ratings + bootstrap CIs (see fix_plan).

