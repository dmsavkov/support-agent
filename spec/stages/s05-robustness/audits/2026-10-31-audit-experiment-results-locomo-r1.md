sha256: 3f99aedf9ed600e3325bf88c5b6d93bb014f1b4d68baf3cce36014774169e1d4

# audit-experiment-results audit - s05-robustness (LoCoMo) - 2026-10-31

Snapshot: commit `612cefa2735207b9527c9fa218271f5366e76f4b` at report time (branch `cursor/s05-robustness-trial-f28d`; HEAD moved during the audit from `7c027b3` → `54c8b13` → `612cefa` — LoCoMo artifact hashes below are the stable evidence); runs `A72B__locomo_smoke3/{20261031_123506 fake, 20261031_123509 EVREC}`, `A72B__locomo_debug10/{20261031_123513 fake, 20261031_123516 EVREC}`, `A72B__locomo_val100/{20261031_125800 fake, 20261031_125807 EVREC}`, `A72B__locomo_full/{20261031_131219 fake, 20261031_131306 EVREC}`; key artifacts `lme/locomo.py` (sha256 `4a2740c1fae0c106…`), `data/locomo/locomo10.json` (`79fa87e90f040813…` = acceptance A1 hash), `data/bench/locomo.json` (`715eb108ac6f25df…` = `locomo_meta.sha256`), `sets/locomo_{smoke3,debug10,val100,full}.json`, `checks/locomo_meta.json`, `checks/evrec/locomo_*.json` incl. `locomo_full.json` (`evidence_recall` ≈ 0.882, n=1986).

Purpose: Can these results be trusted as evidence for the stage's goal (variant validity before any architecture runs the bench)? | Decision it feeds: is the LoCoMo adapter + ladder valid enough to enter the bench?

Auditor model: inherit (per brief/orchestration). Handoff listed prerequisites as done; that framing was disregarded — raw artifacts and code were checked first. `plan.md` / `fix_plan.md` / prior audits were read only after the independent view was formed.

## Verdict
**NOT TRUSTWORTHY** - the thin adapter's category mapping, cat-5 abstention gold, and summary/observation exclusion look sound, but the fixed ladders fail A14 and LoCoMo EVREC is not a valid evidence-recall signal for ~22% of items (cat 5), so the variant is not ready to enter the bench as a selectable suite.

n per arm: smoke3 3/3/0; debug10 10/10/0; val100 100/100/0; full 1986/1986/0 (FakeLLM + EVREC each; no silent drops). Headline EVREC: smoke3 0.667; debug10 0.60; val100 0.88; full ≈0.882 — but cat-5 retrieval hits are counted as EVREC-correct (val100: 26/27 cat5 judge True; full: 414/446), so the headline is not uncertainty-qualified transfer evidence. Components: FakeLLM and proxy-reader/proxy-judge are PROXY (`mode: fake|proxy`, `source_tag: EVREC`); no LoCoMo real canary in `checks/canaries.json`.

Blocking, in order of impact:
1. val100 / debug10 ladders fail A14 stratification (#1)
2. LoCoMo EVREC treats cat-5 adversarial evidence hits as success (#2)

## Issues

### #1 Ladder stratification fails A14 (val100 open-domain; debug10 category coverage) - BLOCKING
**What's wrong.** Acceptance A14 requires LoCoMo ladders as fixed ID lists with seeds and, for val100, **≥ ~15 per category** (brief also discarded val40 because "~8 per category too few"). Regenerated ladders match the committed ID files at seed 42, but the **sampling rule does not meet the brief**.

**Evidence.**
- `sets/locomo_val100.json`: 100 ids, exactly 10 per conversation (good), category counts: single-hop 35, adversarial 27, temporal 18, multi-hop 16, **open-domain 4**.
- Command:
  ```bash
  python3 -c "import json; from collections import Counter
  rows={r['question_id']:r for r in json.load(open('data/bench/locomo.json'))}
  val=json.load(open('sets/locomo_val100.json'))
  print(Counter(rows[q]['locomo']['category_name'] for q in val))"
  ```
  → `open-domain: 4` (FAIL vs ≥~15). Max OD under a 10/conv cap is 82, so ≥15 is feasible; the sampler simply does not stratify.
- `build_locomo_ladders` (`lme/locomo.py` ~206–215): per conversation it `shuffle`s then takes `pool[:10]`, then **sorts only for ordering** — comment claims "try to keep category spread" but selection is already done.
- `sets/locomo_debug10.json`: categories **{1×9, 5×1} only** — missing temporal, open-domain, single-hop. Cause: after shuffle, code **re-sorts by `(category, question_id)`** then takes `pool[0]`, so every conversation contributes its lowest category id (always multi-hop when present). The "ensure all categories" loop only **replaces `debug10[-1]` once per missing cat**, so at most one missing category survives (here cat 5).
- smoke3 = first three conv-0 questions by id: cats **[2,2,3]** only — acceptable as a tiny smoke, but it is not a mixed-category probe.
- Regen check: `build_locomo_ladders(rows, seed=42)` **byte-matches** committed smoke3/debug10/val100 (seed 42 = `TRIAL_SEED`).

**Why it matters for the goal.** Entering the bench means any arch can select these suites. A val100 that undersamples open-domain (and a debug10 that is almost pure multi-hop) cannot support the brief’s transfer / per-category intent. Severity raised to BLOCKING by the “enter the bench” decision + A14 must-have.

**How it arises.** Stratification is commented but not implemented: sort-after-shuffle collapses debug10 to cat 1; val100 takes a random 10 without category quotas.

**Confidence.** High (recomputed from committed sets + code path).

**How to verify or refute.** Re-run the Counter above; if open-domain ≥15 and debug10 contains cats {1,2,3,4,5}, this finding is wrong. Refute only with a SPEC-CHANGE that weakens A14.

**Fix direction.** Rebuild ladders with explicit per-category quotas (val100) and true per-conversation category coverage (debug10); freeze new ID lists; re-run FakeLLM/EVREC on the new sets. Do not keep the current val100/debug10 as the stage ladder.

---

### #2 LoCoMo EVREC counts cat-5 evidence retrieval as success - BLOCKING
**What's wrong.** Cat 5 gold is correctly the harness abstention string (`expect_abstain=True`), but `answer_session_ids` still map official `evidence` dia_ids. EVREC proxy polarity is **non-`_abs`**: `correct = hit` (`runner.py` ~408–414). Retrieving the (misleading) evidence session marks cat 5 **EVREC-correct**, which is the opposite of the abstention task. Official eval scores cat 5 by abstention phrases, not F1 against `adversarial_answer`.

**Evidence.**
- Adapter (`lme/locomo.py` 127–160): cat 5 → `ABSTAIN_TEXT` + `expect_abstain=True`, but evidence sessions still filled from dias.
- Example `locomo_c00_q0152`: source `adversarial_answer` = "self-care is important"; evidence turn D2:3 contains that content; adapter gold = abstention. Good for judge gold; bad for EVREC ids.
- val100 EVREC (`20261031_125807`): overall `evidence_recall` 0.88 = 88/100 `judge_label` True; **cat5 26/27 True**; non-cat5 62/73 ≈ 0.849. Excluding cat5 or treating cat5 as always-wrong moves the headline substantially (≈0.85 or ≈0.62).
- full EVREC (`20261031_131306`): n=1986, `evidence_recall` ≈ 0.8817; **cat5 414/446 ≈ 0.928** “EVREC”; cats 1–4: 0.80 / 0.84 / 0.625 / 0.93. Headline is heavily buoyed by adversarial retrieval hits.
- Stored `failure_class: abstention_error` on many cat5 rows **disagrees** with current `lme/metrics.py` recomputation (`expects & abstained` → `failure_class=None`); metrics.py is dirty in the worktree. Do not trust stored failure_class histograms without recompute; the EVREC `judge_label`/`evidence_recall` inflation stands either way.

**Why it matters for the goal.** Vision/A13 use EVREC as the free validity/transfer signal. A number that grades “did we fetch the trap session?” as success is metric–goal mismatch (catalogue #12). Blocking for bench entry because the LoCoMo EVREC column would mislead the stability matrix and later agents.

**How it arises.** Deletion abstention reuses `expect_abstain` + keeps evidence ids so **missing** evidence yields EVREC 0. LoCoMo cat 5 reuses the same flags while evidence **remains in history**, so hits score 1 under non-`_abs` polarity.

**Confidence.** High.

**How to verify or refute.**
```python
# from val100 or full predictions.jsonl joined to bench category
# show judge_label rate for category==5 vs !=5
```
If cat5 EVREC is excluded or inverted in metrics and the report states that, refute the “headline is unusable” part; the adapter/EVREC interaction still needs an explicit rule.

**Fix direction.** Pick one explicit policy and encode it: (a) exclude cat 5 from EVREC denominator; (b) clear `answer_session_ids` for cat 5 and define EVREC polarity for abstain-without-`_abs`; or (c) score cat 5 only via abstention correctness, never evidence hit. Re-emit `checks/evrec/locomo_*.json` after the change.

---

### #3 No LoCoMo real canary (A12/A13 gap) - MAJOR
**What's wrong.** Default flow is FakeLLM → EVREC → one real canary per variant. `checks/canaries.json` has A72/A59 entries for LME mutations only; **no `locomo` entry**. No `results/lme/A72__locomo_*` real run. Handoff said “A72 canary if present” — it is not.

**Evidence.** `"locomo" in canaries.json` → false; only A72B FakeLLM/proxy dirs exist for LoCoMo; all manifests `real_calls: 0`.

**Why it matters.** Bench entry without a sanity canary leaves reader behavior on LoCoMo unsmoked. Severity MAJOR (not BLOCKING) because FakeLLM+EVREC exist and canary is cheap to add; still required by A13 before calling the variant done.

**How it arises.** Canary pass covered mutations; LoCoMo stopped at proxy.

**Confidence.** High.

**How to verify or refute.** Find an A72 real run with `variant`/`set` locomo_smoke3 and `real_calls>0` recorded in canaries.json.

**Fix direction.** One A72 `locomo_smoke3` canary (replay thereafter); optionally A59 only if write-cache claim is asserted for LoCoMo.

---

### #4 Four open-domain items have empty evidence (EVREC always fails) - MAJOR
**What's wrong.** Four non-cat5 rows have empty `evidence` in the source and thus empty `answer_session_ids`. EVREC cannot succeed; they appear as `failure_class: unknown` / `judge_label: False`.

**Evidence.** Ids: `locomo_c00_q0030`, `locomo_c00_q0046`, `locomo_c09_q0039`, `locomo_c09_q0042` (all cat 3). `locomo_c00_q0046` is in val100. Full-set EVREC: exactly 4 `unknown`. Dia→session mapping itself is consistent (1986/1986 recomputed maps match); these are empty because source evidence lists are empty.

**Why it matters.** Intent says drop doubtful items rather than keep them. Empty-evidence OD items are fine for a real QA judge (commonsense) but poison EVREC and any “accuracy-given-evidence” column.

**How it arises.** Official LoCoMo OD questions sometimes have `evidence: []`; adapter preserves that.

**Confidence.** High.

**How to verify or refute.** Grep bench for `category==3` and empty `answer_session_ids`; count should be 4.

**Fix direction.** Drop these four from EVREC sets (and preferably from ladders), or mark `skip_evrec` and exclude from the EVREC denominator with an explicit count.

---

### #5 No LoCoMo 5-sample self-review / HTML diff (A16) - MAJOR
**What's wrong.** Inventory expects per-variant self-review. Under `checks/`, LoCoMo has meta + EVREC JSON only — no 5-sample review or HTML diff page for the adapter.

**Evidence.** `glob **/*locomo*` under the stage finds meta/evrec only; `mutation-diff-smoke3.html` is mutations-only.

**Why it matters.** A16 is a must-have; independent sampling here found ladder and EVREC issues the executor review would have been meant to catch.

**Confidence.** High.

**Fix direction.** Seeded ≥5-item review covering all categories + one empty-evidence OD + one cat5; save verdicts beside checks.

---

### #6 Temporal gold often not literal in evidence text (label still LoCoMo-true) - NOTE
**What's wrong / observation.** Spot checks (e.g. `locomo_c00_q0000` “7 May 2023”) require combining session datetime (“8 May 2023”) with “yesterday” — exact answer string not in turn text. That matches LoCoMo temporal design, not an adapter corruption. Session-level evidence mapping D1:3 → `c00-session_1` is correct; turn text is the right support.

**Confidence.** High that this is expected LoCoMo behavior.

---

### #7 `locomo_meta.sha256` hashes the bench file, not `locomo10.json` - MINOR
**What's wrong.** Meta records sha of `data/bench/locomo.json`; acceptance-offline correctly hashes source `locomo10.json` (`79fa87e9…`). Easy to misread as a source-integrity mismatch.

**Fix direction.** Store both hashes with distinct keys.

---

### #8 LoCoMo runs use `data.setting: s` - NOTE
**What's wrong.** Manifests/configs set LongMemEval setting `s` while history is LoCoMo. Content-hashed write cache likely avoids cross-dataset hits; still blurs setting semantics in reports/cache paths.

**Fix direction.** Confirm intentional; if not, a distinct setting/tag for LoCoMo.

---

### #9 Stored cat5 `failure_class` vs current metrics.py - MINOR / dirty tree
**What's wrong.** Recomputing `failure_class` on saved predictions yields `None` for matched abstentions; on-disk rows still say `abstention_error`. Worktree has modified `lme/metrics.py`. Catalogue #11/#16 adjacent: don’t cite stored failure_class without recompute.

## What I could not check
- **Official GitHub eval.py byte-for-byte in-repo:** category mapping checked against public `task_eval/evaluation.py` / issues #6/#29 via web; no vendored copy in this tree. Risk low given exact map match and category counts (282/321/96/841/446).
- **Live A72 LoCoMo canary behavior:** absent (issue #3).
- **Human agreement on OD empty-evidence labels:** out of scope; only EVREC impact assessed.
- **Cache hit rates on LoCoMo vs LME-S:** no mutation frozen-evidence claim; FakeLLM/proxy show 0 real calls. Trajectory auditor territory.
- **Executor HTML diff in a browser:** no LoCoMo diff page to open.

## Ambiguities and questions
1. **Cat-5 EVREC policy:** exclude from EVREC vs invert polarity vs clear evidence ids? Each changes the headline (~0.88 → ~0.85 or ~0.62 on val100). **Human/executor must choose** before LoCoMo EVREC enters the stability matrix.
2. **A14 “≥ ~15 per category”:** hard gate or soft? Counts of 4 are not “~15”. If soft, still need a SPEC-CHANGE; until then treat as fail.
3. **Empty-evidence OD:** keep for real QA, drop for EVREC-only — needs an explicit rule.

## Outside the inventory
- `results/lme/A72B__locomo_full/` and `checks/evrec/locomo_full.json` (completed during audit; handoff said full-set EVREC may still be running — it finished: n=1986, recall≈0.882).
- Dirty/uncommitted tree around mutations, `lme/metrics.py`, other A72B variants — not LoCoMo-scoped but means failure_class on disk can drift from code.
- No LoCoMo canary dirs beyond A72B proxy/fake.

## What I checked and found clean
- Category map 1–5 = multi-hop / temporal / open-domain / single-hop / adversarial matches official eval-code consensus (not paper prose order).
- All 446 cat-5 rows: `answer == ABSTAIN_TEXT`, `expect_abstain=True`; non-cat5 never get that abstain gold; `adversarial_answer` not stored as gold.
- Source `session_summary` / `event_summary` / `observation` present on all 10 conversations; **zero** leak field names in `data/bench/locomo.json`; turn keys only `{role,content}`; 30 distinctive summary/obs needles not found in haystack text; FakeLLM run artifacts for smoke3/debug10 have no those needles.
- Dia_id → session map recomputed for all 1986 rows with 0 mismatches; no sessions dropped (haystack width = source session count per conv).
- Datetime parse: 288/288 session stamps parse without fallback placeholder.
- Ladder regen at seed 42 matches committed ID files (reproducible, even though stratified poorly).
- Pipeline counts: every set size equals predictions n; `real_calls=0` on all LoCoMo FakeLLM/EVREC runs; no denominator drops.
- `to_pair` public view has no `answer` field (R1 surface for methods).
- Sample ≥5 independent items (smoke3 all 3, debug10 head/tail, val100 cat5/OD/random, all 4 empty-evidence): evidence turns align with questions for non-empty evidence; cat5 gold is abstention not `adversarial_answer`.

---

**Verdict:** NOT TRUSTWORTHY  
**Blocking:** (1) A14 ladder stratification; (2) cat-5 EVREC polarity / metric–goal mismatch  
**Report path:** return-only — executor should save as `spec/stages/s05-robustness/audits/2026-10-31-audit-experiment-results-locomo-r1.md`
