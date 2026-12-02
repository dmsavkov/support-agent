sha256-of-body: 2575b81f309a8b02f8aaf323dadef5537ec2890f633ed3c464489ebb6e6b9f38

# audit-experiment-results audit - s14-closeout - Phase 1b/1c r2 (NEM S3 + r1 fix verification) - 2026-12-02

I could not write this file under `audits/` (Ask mode). The executor should save it as `spec/stages/s14-closeout/audits/2026-12-02-audit-experiment-results-p1b-r2.md` with a `sha256:` line on top.

Snapshot: handoff commit `8364c4f` (shell blocked; `git rev-parse` not run). Run manifests record their own `git_sha` (NEM noise arms: `f268d2a` for S 30k; `08813c9` / `9983014` / `be2d596` for the three 2026-12-02 arms). Key artifacts read: `checks/s3/S3-NEM-report.{md,json}`, four `S14-NEM-CUR__fresh_v2_noise40_{s,m}_n{30k,100k}__rep1/*/`, NEM S2 oracle folders, `scripts/s14_{s2,s3}_report.py`, `lme/s14_stats.py`, `checks/s2/S2-{ERN,NEM}-report.md`, `checks/{arm-S3,arm-Q3,std-phase1b}.md`, `fix_plan.md` disposition table, `spec/EXPERIMENTS.md` v2 rows, `findings-ledger.md`, prior audit `audits/2026-12-01-audit-experiment-results-p1b-r1.md`.

Purpose: can these results be trusted as evidence for the stage's goal? 
Decision it feeds: (1) may corrected Phase 1b labels (S2-v2, R2-v2, S3-ERN-v2) and the new S3-NEM "length does not hurt" label enter findings-ledger / EXPERIMENTS; (2) are the r1 BLOCKING fixes actually in reports and code; (3) may Tier 2 continue (X1 running, Q3 queued).

## Verdict

**TRUSTWORTHY WITH CAVEATS** — the r1 BLOCKING label/reporting failures are fixed in code and regenerated reports; the NEM S3 "length does not hurt" label matches the frozen `arm-S3.md` rule on complete real runs; Tier 2 may continue. Caveat: regenerate `findings-ledger` and `std-phase1b` so the three 2026-12-02 NEM noise arms are listed before those runs are cited from the ledger (A1).

The raw NEM S3 data hold up: four arms, 20/20 rows each, `status: success`, `cache_hits: 0`, served model `nvidia/nemotron-3.5-super-vl:free`, judge Ultra free or `rule:abstention`, `finish_reason: stop` on all 80 noise rows sampled by count, `parse_fallback: false` throughout the M 30k file. Correct counts match the report (S30k 14, M30k 8, S100k 15, M100k 9 → pooled noise 22 and 24). S-only + M-only W/L add to the pooled cells (0/2 + 2/1 = 2/3; 0/3 + 1/1 = 1/4). Floor and upper90 arithmetic match `0.082·n` and the reported bounds. I did not re-litigate r1 #1–#3 as open defects; I checked that their fixes landed.

**n per arm (in / out / excluded):**

| Arm | n |
|---|---|
| NEM S3, each of 4 noise arms | 20 / 20 / 0 |
| NEM S3 pooled primary | 39 / 40 / 1 (`gpt4_70e84552_abs`, by design) |
| NEM S3 sensitivity | 40 / 40 / 0 |
| S2 / R2 / S3-ERN (r1 fix verification only) | unchanged from r1; reports regenerated |

**Headline deltas and uncertainty (NEM S3 primary):**

- +30k: harm net −1 (2/3, p=1.0); upper90 +2.53 vs floor 3.20 → **length does not hurt (within noise)**
- +100k: harm net −3 (1/4, p=0.375); upper90 +0.84 vs floor 3.20 → **length does not hurt (within noise)**
- Joint Jeffreys bounds (JSON): +1.89 and −0.159, both also ≤ floor (stricter than the frozen exact-bound rule; same label)

**PROXY components:** none. All four arms `mode: real`, `fake: false`, `cache_hits: 0`.

**Decision answers:**

1. **Labels may enter EXPERIMENTS** as written in the v2 / S3-NEM rows, with the caveats already in those Notes columns. **Findings-ledger citation of the three Dec-2 NEM noise runs waits on ledger regeneration** (#1 below). The corrected S2/R2/S3-ERN-v2 labels may stand.
2. **r1 BLOCKING fixes landed** in `s14_s2_report.py`, `saturation_cell` / `joint_net_upper`, S2 report MD (no "saturated" wording; all-rows first; both ERN reps), EXPERIMENTS superseding rows, `fix_plan` disposition table, `arm-Q3.md` net≥+6.
3. **Tier 2 may continue.** X1 and Q3 do not depend on Phase 1b labels; Q3's tighter rule is in the arm card.

Blocking, in order of impact: 
None.

## Issues

### #1 Findings-ledger and std-phase1b omit three of four NEM S3 scored runs - MAJOR

**What's wrong.** `findings-ledger.md` lists only `S14-NEM-CUR | fresh_v2_noise40_s_n30k | … | 20261201_132625`. It does not list `fresh_v2_noise40_m_n30k` (`20261202_094217`), `m_n100k` (`20261202_094537`), or `s_n100k` (`20261202_094934`), although those folders exist with `status: success`. `checks/std-phase1b.md` likewise has NEM noise only for `s_n30k` (ERN's four noise arms are present). The handoff said the ledger was regenerated at r1; the Dec-2 NEM completions landed after that snapshot.

**Evidence.** Grep of `findings-ledger.md` for `noise40_m_n30k|noise40_s_n100k|noise40_m_n100k` → only ERN rows for those set names; NEM match is solely `s_n30k`. Manifests for the three missing arms exist under `results/lme/S14-NEM-CUR__…`. Brief A1: every cited run must appear in the findings ledger with validity metadata.

**Why it matters for the goal.** Decision (1) asks whether the S3-NEM label may enter the findings ledger. The label's arithmetic is fine, but citing runs that the ledger does not yet contain breaks A1. Severity is MAJOR (not BLOCKING) because the run artifacts themselves are complete and the decision can proceed for EXPERIMENTS / Tier 2 once the ledger is regenerated; it moved down from BLOCKING because it does not invalidate the measured effect.

**How it arises.** Ledger build at r1 preceded the three Day-3 NEM arms; `std-phase1b` was not re-run after those arms finished.

**Confidence.** High.

**How to verify or refute.** Re-run `scripts/s14_build_ledger.py` and grep for `S14-NEM-CUR__fresh_v2_noise40_m_n30k`. If all four NEM noise set names appear as VALID rows, this issue is closed. Same for regenerating `std-phase1b`.

**Fix direction.** Regenerate ledger + STD table; point `s14-S3-NEM` Evidence at this audit path when saving the report.

### #2 EXPERIMENTS `s14-S3-NEM` was written before this audit and lacks an audit Evidence path - MINOR

**What's wrong.** `spec/EXPERIMENTS.md` already has `s14-S3-NEM` with the "Length does not hurt" verdict. Its Evidence column cites only `checks/s3/S3-NEM-report.md`, not an audit. Spec rule: a row exists only after its audit (unless orchestration exempts it). The numbers match what I recomputed; the process ordering is wrong.

**Evidence.** `EXPERIMENTS.md` line with `s14-S3-NEM | 2026-12-02 | … | **Length does not hurt** | … | checks/s3/S3-NEM-report.md`.

**Why it matters for the goal.** Does not change the label. Risk is ledger hygiene / append-only discipline, same class as r1 #7 (already CONFIRMED then for other rows).

**Confidence.** High.

**How to verify or refute.** After saving this audit, either leave the row and add the audit path in Notes via a superseding row if the project forbids editing, or (if the executor's local rule allows a same-day Evidence tweak before close) attach this report path. Prefer a superseding row if any field must change.

**Fix direction.** Attach this audit path; do not change the numeric verdict unless a later audit disagrees.

### #3 Arm-card F-link for S3 still says F1/F3 while EXPERIMENTS rows say F2 - MINOR

**What's wrong.** `checks/arm-S3.md` still opens with "F1 and F3". EXPERIMENTS `s14-S3-ERN-v2` / `s14-S3-NEM` say F2. r1 #7 already flagged this; the superseding ERN row kept F2 and noted it, but the arm card was not aligned.

**Evidence.** `arm-S3.md` line 3; `EXPERIMENTS.md` S3 rows.

**Why it matters for the goal.** Paper-section linkage (brief: every experiment links to one finding). Does not change the NEM label or Tier 2.

**Confidence.** High that the texts disagree; medium on which finding id the human wants (noise/length is closer to F2 packing/finding threats, while the arm card's F1/F3 reading is about length per reader).

**How to verify or refute.** Ask Dmitry which finding id S3 feeds; then edit only the arm card or a SPEC-CHANGE if the brief inventory needs it.

**Fix direction.** One-line alignment of `arm-S3.md` to the chosen finding id; no re-run.

### #4 Cross-session oracle and S/M asymmetry remain material caveats on the NEM "does not hurt" claim - NOTE

**What's wrong.** Nothing new as a defect: the frozen rule is satisfied. The point estimate has noise *better* than oracle (−1 / −3), which can be day-to-day reader noise (arm card: 1–2 rows on 40; r1 noted ~8% NEM same-prompt flips). S-only cells drive the "noise better" lean (0/2 and 0/3); M-only is underpowered (+1 / 0). S 100k is nearly the whole haystack; M 100k is top-ranked fill. The label correctly means "harm upper bound ≤ floor", not "length helps".

**Evidence.** `arm-S3.md` known limits; `S3-NEM-report.md` S-only vs M-only rows; oracle manifests dated 2026-12-01 09:37–09:43 vs noise arms spanning 2026-12-01 13:26 and 2026-12-02 09:42–09:49; named S discordance examples `50635ada` and `6d550036` (oracle wrong → noise correct at +30k), which alone produce S-only 0/2.

**Why it matters for the goal.** Keeps the paper from over-claiming a positive length benefit. Already mirrored in EXPERIMENTS Notes.

**Confidence.** High on the caveat; high that the frozen rule still fires.

**How to verify or refute.** Same-day oracle control (~80 requests/reader) would tighten this; out of scope / Tier 3 per arm card.

**Fix direction.** Keep caveats in the ledger row; do not upgrade the label to a confirmed Finding claim beyond the frozen wording.

## What I could not check

- **Handoff commit `8364c4f` and file hashes.** Shell blocked in Ask mode. Risk: low for label validity (reports and code content were read directly). Check: `git rev-parse HEAD` and `sha256sum` on the report body when saving.
- **Full per-qid recompute of all 39 primary pairs for both points.** Shell blocked; I reconciled counts, S/M W/L additivity, and sampled named discordances. Residual risk: a report-script bug on one qid. Check: `python3 scripts/s14_s3_report.py NEM` and diff against the saved report.
- **Noise-pack prefix identity for the 100k packs.** Script asserts `_prefix_ok` at report time; prior audit-base verified 30k. I did not re-load pack memories. Check: re-run the report (assert would fail loud) or compare memory prefixes for one S and one M 100k qid.
- **pytest (365 claimed).** Not run here. `tests/test_s14_stats.py::test_joint_bound_is_positive_with_zero_discordant_pairs` is present in the tree.
- **X1 in-flight extract.** Out of scope per handoff.
- **Provider day counter vs local ~111.** Not re-checked; no label impact.

## Ambiguities and questions

1. **Finding id for S3 (F1/F3 vs F2).** See #3. Verdict for the NEM label does not depend on it; paper linkage does. Human decides.
2. **How strong a paper sentence "NEM length does not hurt" may be.** Under the frozen rule it is allowed. Under a stricter reading that demands same-day oracle controls, it stays a powered null for harm with cross-session caveats. I treat the frozen rule as binding (arm card written before scored calls). Human may still soften the prose.

## Outside the inventory

- `S14-NEM-CUR__fresh_v2_noise40_s_n100k_smoke__rep1` (diagnostic smoke; already known).
- `S14-PACK-A75-M__union61-sweep3` (Q3 pack; 0 calls) — relevant to Tier 2, not to NEM S3 labelling.
- Old EXPERIMENTS rows `s14-S2-NEM` ("Saturated…") and `s14-R2` ("not reader-limited") remain in the append-only ledger; correctly superseded by v2 rows, not deleted.

## What I checked and found clean

- **r1 #1 fix:** `s14_s2_report.py` puts **all rows** first; ALL-gold is labelled "ordering control, NOT a test of reader saturation"; S2 MD has zero matches for `saturated` as a user-facing label (JSON still has an internal `saturated` boolean keyed to both bounds).
- **r1 #2 fix:** `joint_net_upper` + `saturation_cell` requires both exact and joint bounds ≤ floor; test pins zero-discordant joint > 0; NEM S all-rows shows exact 3.10 > floor while joint 2.35 ≤ floor → "gain not excluded", not "saturated".
- **r1 #3 fix:** EXPERIMENTS `s14-R2-v2` states paired-by-qid ERN−NEM (+7 / +6), diagnostic/selected/cross-session; "not reader-limited" withdrawn.
- **r1 #5:** S2-ERN report includes rep1 and rep2 baselines.
- **r1 #9:** `arm-Q3.md` rule is net ≥ +6, with baseline rerun if net in +3..+8.
- **fix_plan disposition table** for p1b r1 lists #1–#3 CONFIRMED with the above fixes.
- **EXPERIMENTS superseding rows** `s14-S2-ERN-v2`, `s14-S2-NEM-v2`, `s14-R2-v2`, `s14-S3-ERN-v2` present.
- **NEM S3 frozen rule application** in `s14_s3_report.py` uses exact `net_upper90` (as arm-S3 freezes), not the S2 joint gate; both points pass; joint would also pass.
- **Model / validity hygiene** on the four NEM noise arms: success, no cache hits, NEM served id only, stop finish reasons (20/20 per file checked by count), real_calls > 0.
- **Error-analysis sample (~25 rows across S/M 30k/100k):** wrong multi-session counts, temporal order errors, preference misses, canonical abstentions, one `_abs` OVER-ANS (`gpt4_70e84552_abs`, excluded from primary). No empty answers, no mid-sentence truncations, no wrong served model. No new failure mode beyond r1's known abstention-regex gap (still MAJOR historically; scoring unchanged; NEM primary label does not rest on OVER-ABS).

---

**Verdict:** TRUSTWORTHY WITH CAVEATS — r1 BLOCKING fixes landed; NEM S3 "length does not hurt" matches the frozen rule on complete real runs; regenerate ledger/STD before citing the Dec-2 NEM arms; Tier 2 may continue.

**Blocking:** None.

**Report path:** `spec/stages/s14-closeout/audits/2026-12-02-audit-experiment-results-p1b-r2.md` (executor saves; Ask mode forbade writing).
