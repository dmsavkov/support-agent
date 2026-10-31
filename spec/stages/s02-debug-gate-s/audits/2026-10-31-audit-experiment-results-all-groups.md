sha256: c37debaec802da18ae967ed96319afe9a900c70d7a6fcee5f52cf947ad2a322c
# audit-experiment-results audit - s02-debug-gate-s (all groups, final closeout) - 2026-10-30

Snapshot: branch `cursor/s04-doc-paths-823a` (commit sha not readable: shell was blocked and the ref is not loose under `.git/refs`); pin file `results/lme/gate_s02.json` (A01–A12, A17, A25, A27–A41); latest gates `G1-20261030_101721`, `G2-20261029_202516`, `G3-20261029_202515`, `G4-20261030_210326`, `G5-20261030_112331` (per fix_plan), `G6-20261030_132756`, `G7/G8/G9-20261030_210326`; canary runs as cited in the `s02-G7/G8/G9-canary` ledger rows.
Purpose: can these results be trusted as evidence for the stage goal? | Decision it feeds: close s02 and start s04.
Auditor note: the handoff included executor framing (the proposed claim and the list of known debts). I treated both as claims to test, not as evidence.

## Verdict
**TRUSTWORTHY WITH CAVEATS.** The claim "G1–G6 trustworthy-with-caveats on debug8, attribution only (no ranking); G7–G9 canary-only, not evidence" is supported by the files. It is not the same as "s02 done" under the brief's done test.

**What holds:**
- G1–G6 have green gates on the pinned runs.
- Every ledger accuracy for G1–G6 matches the pinned `metrics.json`.
- The pinned judge and reader are on A02 and on all real 2026-10-30 runs.
- A25 now carries its PROXY label.

**What doesn't:**
- The brief requires every group to have debug8 runs, green invariants, and passing audits. G7–G9 have none of these: they are 1-question runs with red gates on G7 and G8.
- G3's only experiment audit still says NOT TRUSTWORTHY.
- fix_plan still has four open items.

Confidence is high on the ledger and gate checks and medium on G3, where I did not re-read the answer vectors.

**Counts:**
- G1–G6: n=8 in, 8 out per arm. No exclusions were found in the metrics I read.
- G7–G9: n=1 per arm (qid `3d86fd0a`).
- Headline delta: none claimed. With n=8, one question equals 0.125, and gold labels alone can move about ±2/8, so no ranking is supported.
- PROXY components:
  - hash dense: A06–A10, A25
  - overlap rerank
  - graph/PPR without a walk: A22/A23/A26/A46 class

Blocking, in order of impact:
None for starting s04 on the stated claim. Two items block calling s02 "done" under the brief as written: #1 (done test unmet) and #3 (open fix_plan items). Both need human sign-off rather than new runs.

## Issues

### #1 The brief's done test is not met; s02 can only close as a scoped closure - MAJOR (BLOCKING if recorded as "stage done")
**What's wrong.** Several done-test conditions fail on the files:
- The brief asks that every one of A01–A46 give a valid result on debug8.
- It asks for "Invariants green for every group" and "`audit-trajectory` after the last group says CONTINUE".
- G7–G9 were run only on one question, and the latest gates for G7 and G8 are `"ok": false`.
- The G9 trajectory CONTINUE is explicitly scoped to the canaries ("canaries-only closeout; not stage done-test", fix_plan line 69, issue #5).

**Evidence.**
- `G7-20261030_210326.json` lists these issues: "A16: answer vector identical to parent A14" and "A20: answer+retrieval identical to parent A15".
- `G8-20261030_210326.json` lists A19≡A18, A21≡A15 and A22≡A19.
- fix_plan line 50 records the human instruction "Canaries-only for unfinished groups (human) … no debug8 fulls".
- `s04-advanced/brief.md:104` acknowledges: "G1–G6 audited on debug8; G7–G9 are 1-qid canaries only".

**Why it matters.** The brief is human-owned. The scope change exists in fix_plan and the s04 brief, but the s02 brief and its done test were not amended. Closing s02 as "done" would contradict the file that defines done.

**How it arises.** The budget forced the canary-only path (G6 trajectory ADJUST (b)). That was a legitimate deviation, but it was recorded as a process note, not as a done-test amendment.

**Confidence.** High.

**Verify or refute.** Look for a human-approved amendment to `brief.md#done-test`, or a closure note signed off by the human. If one exists, this finding drops to NOTE.

**Fix direction.** Record in fix_plan a "scoped closure" entry: G1–G6 closed at attribution level; G7–G9 deferred to s04 with the debt list from #4. Have the human confirm it.

### #2 G3 has no passing experiment audit - MAJOR
**What's wrong.** The only experiment audit covering G3 is `2026-10-29-audit-experiment-results-G3-G4.md`, verdict "NOT TRUSTWORTHY". The 2026-10-30 G4 re-audit mentions no G3 archs (zero matches for G3/A11/A12/A17/A25). The ledger row `s02-G3-units` still reads "group NOT TRUSTWORTHY until clean", and no superseding row exists. Must-have 4 ("verdict not NOT TRUSTWORTHY" per group) is unmet for G3 on file.

**Evidence.**
- The two blocking causes from that audit have been addressed:
  - The A25 pinned manifest now has `"proxies": ["dense=hash256"]`.
  - The A28 issue belongs to G4, which was re-audited.
- `G3-20261029_202515.json` is `ok: true`.
- The pinned accuracies match the ledger: A11 0.625, A12 0.375, A17 0.625, A25 0.625.

**Why it matters.** The cause is fixed, but the audit trail is incomplete.

**Confidence.** Medium. I did not re-read the G3 predictions or retrieval against A07 in this audit.

**Verify or refute.** Run a G3-only re-check (0 calls), or let this final audit stand as that re-check for the PROXY label and the metrics. Then append a ledger row `s02-G3-units-v2` that cites it.

**Fix direction.** Add the correction row and cite this report.

### #3 fix_plan has open items - MAJOR (process blocker for "closed")
**Evidence.**
- fix_plan lines 340–342 are still `[ ]`: T22, T24 and "Final all-groups audit".
- Line 253 reads: "SPEC-CHANGE? open, accepted for this stage pending human confirm (T33)". It covers A03 on S, A45 on S, and T30.

**What the data shows.**
- **T22:** `A02/20261029_160450/manifest.json` has `judge_model: poolside/laguna-s-2.1:free` and `setting: oracle`. This can be ticked.
- **T24:** `_orphan/A42/` holds 3 runs (`20261028_215036`, `20261028_223217`, `20261029_152711`), and `results/lme/A42/` holds only `20261030_154800`. This can be ticked. T37 (deletes) still needs human confirmation.
- **Final audit:** this report.
- **SPEC-CHANGE:** genuinely needs the human. A03 and A45 results on S are only valid if the change is accepted.

**Fix direction.** Tick T22 and T24 with the evidence above, link this report, and get the human to confirm or reject the T33 SPEC-CHANGE.

### #4 G7/G8 answer duplicates: two are structural, three are noise or uninformative - MAJOR (carry-forward debt; BLOCKING for any s04 writer claim that uses A20/A21)
The five red-gate duplicates are not all the same kind of debt.

**A20 ≡ A15 is structural, not noise.** `configs/archs/A20.yaml` and `A15.yaml` have identical `methods`: A-FACT, B-EXTRACT, batch true, batch_n 3, C-HYBRID, E-RRF, k 10. Only `parent` and `prediction` differ. A20 cannot differ from A15 at any n. More debug8 runs will not fix it; it needs a YAML or SPEC fix, or A20 marked `placeholder`.

**A21 ≡ A15 means the mechanism did not run.** The G8 audit records a reflect parse failure. The component under test (`reflect: true`) produced nothing, so A21 is not attributable.

**A19 ≡ A18 is an expected null on this input.** Validity only acts on UPDATE/DELETE operations, and the canary question produced only ADD operations (G8 audit #4). Testing it needs a knowledge-update item.

**A16 ≡ A14 is a plausible true null.** There is one easy single-session-user question, and both answered correctly with the same string. The G7 audit #3 found KVTIME units live and retrieval/prompts different. This is weak evidence either way.

**A22 ≡ A19 is uninformative and ill-posed.**
- Both runs abstained, so "identical" just means two abstentions.
- A22 differs from its parent in two variables: write is B-EXTRACT versus B-CRUD, and store is C-GRAPH versus C-DENSE. That breaks rule R4 (one change per run).
- A22 run `154419` predates the CRUD `#f0` fix. Its parent's latest run is `164240`, so the comparison spans code versions.

**Acceptable as debts?** Yes, as long as nothing in s04 treats G7–G9 numbers as evidence and the s04 brief already says so (line 104). The A20 and A21 entries must be named in s04 as "not attributable", not as "pending".

**What s04 must do:**
1. Fix the A20 definition (distinct `batch`/`batch_n`, or a SPEC-CHANGE merging it into A15) before any A20 result.
2. Fix reflect parsing and require `writer_parse_fail` ≤ 10% on the reflect step for A21.
3. Judge A19 validity only on items with UPDATE/DELETE operations (knowledge-update questions), and log the operation counts.
4. Re-parent A22, or declare it a two-variable compound, and re-run A22–A26 on post-`#f0` HEAD.
5. Keep `check_gate` red on these until each item is resolved or explicitly listed as Reading B.

### #5 Ledger: no metric or pin mismatches; one labelling gap - MINOR
**What I checked.** Every accuracy in `s02-G1-bounds-v2`, G2, G3, `G4-query-v2`, G5, G6, `A28-D-TIME-v2` and `A03-json-v2` against `metrics.json` of the pinned runs. All match. For example: A12 0.375, A34 0.5, A33 0.75, A03 `101354` 0.75, A28 `101258` 0.625, A38–A41 all 0.625. The canary rows cite runs that exist and carry the stated scores (A43 `164305` 1.0, A44 `164318` 1.0, A18 `163623` 0.0, A46 `155117` 0.0).

**Gap.** `s02-G1-bounds-v2` reports "A01/A02=0.625" in one cell without marking A02 as oracle. This is not an average, but the brief forbids mixing A02 into S figures. Add an "A02 oracle" note.

**Also.** The G8 row's A21, A22, A23 and A26 runs (`1544xx`) are pre-`#f0`. The ledger notes this for A21 only.

### #6 The gate JSON does not record which run it checked; fake runs share arch folders - MINOR
The `_gate/*.json` files contain only `ok`, `issues`, `warnings`, `group` and `canary`. For unpinned groups (G7–G9), `check_gate.latest_real` picks the newest real run with `status=success` (`scripts/check_gate.py:44-61`) and does not filter on `git_sha`, although orchestration's "Run selection" requires that.

Fake runs sit beside real ones and show accuracy 1.0 with `judge_model: fake-judge`: A13–A24 `20261030_1338*`, A03 `101058`. The `mode` filter excludes them correctly, but a human reading the folders could be misled. Record run ids in the gate output before s04 relies on it.

### #7 Error-analysis pass - NOTE
I sampled the canary predictions and noted the first problem in each.

- Of the 1-question canaries, 4 of 15 G7–G9 real arms abstained: A13 (`134013`), A18, A19, A22, A46. That is 5 counting A46. The G8/G9 audits explain A18 and A19 as a recall=1.0 run where the wrong Sophia fact ranked in the top-k (dense ranking debt).
- A pattern not in the catalogue: abstention dominates writer failures, ahead of truncation or empty output. s04's D3 writing ladder should count abstain-with-recall-hit as its own failure type.

## What I could not check
- The commit sha and file hashes: the shell was blocked.
- The G5 gate file content: I relied on fix_plan's statement that it is green.
- Re-reading G1–G6 answer vectors against parents: I relied on green gates and the prior per-group audits.
- `cache/budget_day.json` and cache file counts.

## Ambiguities and questions
- **"Close s02".** If it means a done-test close, #1 and #3 block it. If it means a scoped closure approved by the human, nothing blocks starting s04. The human decides.
- **T33 SPEC-CHANGE** (A03/A45 on S): if rejected, the A03 G1 row needs a correction row.

## Outside the inventory
- Fake-mode run folders under real arch directories (see #6).
- Superseded real canaries for A18, A19, A43 and A44 (`154126`, `160004`, `160736`, `154253`, `160542`, `161253`, `154806`, `160549`, `161308`, `154923`, `160556`, `161818`). These are not pinned, and the newest-run selection resolves past them.
- `_gate/all-20261029_201543.json` mixes old and fake runs (already noted in G1–G2 trajectory #6).

## What I checked and found clean
- Pinned A02 uses the pinned judge and reader with setting oracle.
- No `fallback_used: true`, and no non-pinned judge or reader in real 2026-10-29_16* and 2026-10-30 predictions. The only hits were fake runs.
- The A25 PROXY label is present.
- The G1, G2, G3, G4 (`210326`) and G6 gates are `ok: true`. G9 is `ok: true` with only an A46 single-question abstention WARN.
- All G1–G6 ledger metrics match the pinned `metrics.json`.
- The orphan A42 runs were moved, and only `154800` remains under `A42/`.
- `gate_s02.json` pins only G1–G6 archs, consistent with "no G7–G9 pin/Keep".

---

**Verdict:** TRUSTWORTHY WITH CAVEATS. The scoped claim holds; it is not a done-test close.
**Blocking:** none for starting s04. #1 (done test unmet) and #3 (open fix_plan items) block calling s02 "done" unless the human records a scoped closure.
**Report path:** returned as this message, to be saved as `spec/stages/s02-debug-gate-s/audits/2026-10-30-audit-experiment-results-all.md`.

**Next steps for you:**
1. Save this report verbatim with its sha256.
2. Write CONFIRMED or REFUTED for #1–#7 in `fix_plan.md`.
3. Tick T22 and T24 with the evidence in #3.
4. Get the human to confirm both the scoped closure and the T33 SPEC-CHANGE.
5. Add the `s02-G3-units-v2` correction row and the A02 oracle note.
6. Copy the five-item debt list from #4 into the s04 inventory before any writer work.
