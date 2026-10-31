sha256: c5711504728c9ae955caedc0f1ae8e654ba0e3be47d49663d5ee286f9cafee35

# audit-experiment-results audit - s05-robustness / LoCoMo - 2026-10-31

Snapshot: commit `87ffb01e67f6abfafb27064750c790b298d31b46` (branch `cursor/s05-robustness-trial-f28d`); run manifests record `git_sha` `02d0dcfea8e97acc43a544d837a9d8eddb8d798b`. Model: **inherit** (orchestration AP1; `cursor-cloud/run-info` `originalModelName` unset). Round **r2 of 4** (r1 treated as not trustworthy).  
Runs audited (proxy EVREC unless noted):  
- `results/lme/A72B__locomo_smoke3/20261031_133446` (fake twin `…_133442`)  
- `results/lme/A72B__locomo_debug10/20261031_133453` (fake `…_133449`)  
- `results/lme/A72B__locomo_val100/20261031_133502` (fake `…_133456`)  
- `results/lme/A72B__locomo_full/20261031_133555` (fake `…_133508`)  
Key artifacts: `sets/locomo_{smoke3,debug10,val100,full}.json` (sha256 `8e44f240…`, `d6d31aec…`, `883903c4…`, `320884d1…`); `spec/stages/s05-robustness/checks/locomo_meta.json` (`d9053e19…`); `lme/locomo.py` (`3c76c50b…`); `lme/runner.py` (`eb268995…`); `data/locomo/locomo10.json` sha256 `79fa87e9…` (matches A1 hash files).  
Purpose: Can these results be trusted as evidence for the stage goal (valid LoCoMo variant)? | Decision it feeds: is LoCoMo adapter + ladders valid enough to enter the bench?

## Verdict
**NOT TRUSTWORTHY** - adapter labels, category map, leak exclusion, and A14 ladders look fixed since r1, but the refreshed LoCoMo EVREC headline still cannot be trusted because skipped cat-5 rows are counted as failures in `evidence_recall`.

Row-level cat-5 handling is correct (`judge_label=None`, `EVREC skip expect_abstain_no_evidence` on all 446). Ladder stratification now meets A14 on the frozen ID lists. Those parts support entering the bench *after* the metric wiring is fixed and EVREC tables/matrix cells are regenerated. As of this snapshot, the stability-matrix LoCoMo cells (`0.333` / `0.600` / `0.660` / `0.675`) are the wrong statistic for an “exclude from EVREC” design, so the free signal that A13 requires for this variant is not yet valid evidence.

n per arm (in / out / scored / excluded-from-score):  
- smoke3: 3 / 3 / 3 / 0 — reported `evidence_recall=0.333` (coincidentally equals scored-only here)  
- debug10: 10 / 10 / 7 / 3 — reported `0.600` vs scored-only **0.857**  
- val100: 100 / 100 / 80 / 20 — reported `0.660` vs scored-only **0.825**  
- full: 1982 / 1982 / 1536 / 446 — reported `0.67457` vs scored-only **0.870**  
Headline “delta”: not an ablation comparison; the material error is **~0.20 absolute** deflation on full (0.675 vs 0.870). Component: EVREC is PROXY (`source_tag=EVREC`, `reader_model=proxy-reader`, `judge_model=proxy-judge`, `real_calls=0`); FakeLLM arms are stubs by design.

Blocking, in order of impact:
1. LoCoMo EVREC `evidence_recall` uses all-item denominator after cat-5 skip (#1)

## Issues

### #1 LoCoMo EVREC `evidence_recall` counts skipped cat-5 as wrong - BLOCKING
**What's wrong.** Cat-5 rows are correctly *skipped* at prediction time (`judge_label=None`), but `evidence_recall` is copied from `summarize()`’s `accuracy` / `accuracy_all` = `n_correct / n`, which leaves skipped rows in the denominator as failures. The exclude semantics that the runner comment and the r1 fix aimed for live in `accuracy_scored` (`n_correct / n_scored`), which is computed and then discarded.

**Evidence.**  
`lme/runner.py` proxy skip:

```413:420:lme/runner.py
                # LoCoMo cat 5: expect_abstain with empty evidence ids — exclude
                # from EVREC (trap-session retrieval must not count as success).
                if gold.expect_abstain and not gold_ids and not is_abs:
                    correct = None
                    answer = ABSTAIN_TEXT
                    judged_text = "skip"
```

Aggregation:

```644:650:lme/runner.py
    if mode == "proxy":
        metrics["source_tag"] = source_tag
        metrics["evidence_recall"] = metrics.get("accuracy")
        # A2/A11: EVREC must not sit in the accuracy field.
        for key in ("accuracy", "accuracy_all", "accuracy_scored"):
            if key in metrics:
                metrics[key] = None
```

`lme/metrics.py`: `accuracy_all = len(correct)/n`, `accuracy_scored = len(correct)/len(scored)` with `scored` requiring `judge_label is not None`.

Full run `20261031_133555`: `n=1982`, `n_scored=1536`, `n_correct=1337`, `n_abstained=446`, `judge_label` counts `True=1337, False=199, None=446`, all 446 `None` have `reader_raw="EVREC skip expect_abstain_no_evidence"`. Reported `evidence_recall=0.67457` (=1337/1982). Independent scored-only recompute: **1337/1536 = 0.87044**. Same pattern on debug10 (0.600 vs 6/7) and val100 (0.660 vs 66/80). Stability matrix (`checks/stability-matrix.md`) records the deflated numbers. Pre-fix full run `20261031_131306` showed the old inflation (446 cat-5 with nonempty trap `evidence_ids`, 414/446 `judge_label=True`); non-cat-5 EVREC then was 0.868 on n=1540 — aligned with today’s scored-only 0.870 on n=1536 after dropping 4 empty-OD items.

**Why it matters for the goal.** Vision/A13 need a trustworthy LoCoMo EVREC before the variant is a selectable bench suite. r1 blocked on cat-5 *inflation*; this snapshot replaces it with *deflation* of ~20 points on full. Severity stays BLOCKING for the “enter the bench” decision because the matrix would publish a false drop vs a clean-style recall signal. (If the decision were only “are labels/ladders structurally OK?”, this would be MAJOR; the handoff decision includes the Re-EVREC artifact.)

**How it arises.** Skip sets `judged_text="skip"` → `judge_label=None` → excluded from `scored`, but `evidence_recall` binds to `accuracy_all` instead of `accuracy_scored`, then nulls both.

**Confidence.** High. Would change if product intent were “cat-5 always scores 0 in EVREC” *and* docs/comments said so; they say exclude.

**How to verify or refute.**  
```bash
python -c "
import json
p=[json.loads(l) for l in open('results/lme/A72B__locomo_full/20261031_133555/predictions.jsonl')]
sc=[r for r in p if r.get('judge_label') is not None]
print(json.load(open('results/lme/A72B__locomo_full/20261031_133555/metrics.json'))['evidence_recall'])
print(sum(r['judge_label'] for r in sc)/len(sc), len(sc), len(p))
"
```
Refute if `evidence_recall` equals the scored-only ratio (or if skipped rows are dropped before `summarize`).

**Fix direction.** Set `evidence_recall` from `accuracy_scored` (or summarize only non-skipped rows). Re-run proxy on smoke3/debug10/val100/full; refresh `checks/evrec/locomo_*.json` and stability-matrix cells. Do not rebuild ladders for this issue alone.

### #2 No LoCoMo real canary (A12 still open) - MAJOR
**What's wrong.** A12/A13 want one real canary per bench/mutation. `checks/canaries.json` / `models-used.json` list A72/A59 canaries on LongMemEval variants only; no LoCoMo canary run. Judge policy is SC8 `google/gemma-4-31b-it:free`, but that has not been exercised on a LoCoMo item.

**Evidence.** Canary list has no `locomo` arch/variant; LoCoMo manifests show `mode=proxy|fake`, `real_calls=0`. Handoff explicitly allows noting A12 open as MAJOR for this validity decision.

**Why it matters for the goal.** Does not invalidate adapter labels or EVREC math, but the Vision’s “reader behaves sanely on each (canary)” is unmet for LoCoMo. Severity kept MAJOR (not BLOCKING) per handoff for this round’s validity decision.

**How it arises.** Stage budget / free-only cap; LoCoMo work stopped at FakeLLM+EVREC.

**Confidence.** High.

**How to verify or refute.** Find any `results/lme/*locomo*` with `mode=real` and `real_calls>0`. Presence refutes.

**Fix direction.** One A72 LoCoMo smoke/debug canary under SC8 when budget allows; do not cite it as accuracy.

### #3 Proxy run still exposes per-type `accuracy` keys - MINOR
**What's wrong.** After setting `evidence_recall`, the runner tries to null nested accuracies under `metrics["by_type"]`, but `summarize` emits `by_question_type`. EVREC metrics still show `by_question_type.*.accuracy` (actually scored-only recall by harness type). Easy to misread as task accuracy.

**Evidence.** `runner.py` lines 651–654 check `by_type`; full metrics retain `by_question_type` accuracies (e.g. single-session-user n=841 accuracy 0.930). Those per-type figures match scored-only EVREC slices; the bug is labeling/clearing, not the slice math.

**Why it matters for the goal.** Hygiene / misreporting risk; headline issue is #1.

**Confidence.** High.

**How to verify or refute.** After a fix, `jq '.by_question_type' metrics.json` should not present raw `accuracy` on proxy runs (or should rename to evidence-recall).

**Fix direction.** Null or rename `by_question_type` / `by_ability` on proxy the same way as the headline.

### #4 `data/bench/locomo.json` still contains 4 empty-evidence open-domain rows - MINOR
**What's wrong.** Empty-OD ids are excluded from ladders/full (`locomo_meta.empty_evidence_excluded`: `locomo_c00_q0030`, `c00_q0046`, `c09_q0039`, `c09_q0042`) but remain in the history file (1986 rows). Safe while runs always pass `sets/locomo_*.json`; unsafe if someone runs the whole history path without a set filter.

**Evidence.** `rg` finds all four ids in `data/bench/locomo.json`; `sets/locomo_full.json` has 1982 and none of the four; build script writes all converted rows then filters only set files.

**Why it matters for the goal.** Low with current CLI discipline; residual footgun.

**Confidence.** High.

**How to verify or refute.** Run harness with `history_path=data/bench/locomo.json` and no set / full-history mode; if the four appear in predictions, confirmed risk.

**Fix direction.** Write filtered bench, or assert set membership before scoring.

## What I could not check
- **Official LoCoMo `evaluation.py` byte-for-byte in this tree:** mapping checked against brief / `ROBUSTNESS-GENERALISATION.md` (issues #6/#29) and category counts 282/321/96/841/446; no vendored eval file. Risk low.  
- **Full `prompts.md` for locomo_full (≈37MB) for leak strings:** smoke3+debug10 prompts have zero hits for `session_summary` / `event_summary` / `observation` / `adversarial_answer`; structural walk of all converted rows has zero those keys. Residual risk low.  
- **Real LoCoMo reader/judge behavior under Gemma 31B:** no canary (#2).  
- **Content-keyed write-cache hit rates on LoCoMo:** A72B proxy/fake show empty writer; cache hits all zero — expected for this arch/mode, not a LoCoMo mutation cache test.  
- **Auditor model id beyond “inherit”:** run-info did not resolve a concrete model name.

## Ambiguities and questions
1. **Should skipped cat-5 contribute 0 to EVREC or be omitted?** Code comments and r1 fix say omit; reported metric implements “0 via all-denominator.” Omit ⇒ fix #1 and re-publish (~0.87 full). Count-as-0 ⇒ SPEC-CHANGE and rewrite comments; still must not claim “excluded.” Executor/human should pick one; until then treat published 0.675 as invalid.  
2. **debug10 category balance:** all five cats present (A14), but 3/10 are cat-5 (30% EVREC skips) and 9/10 conversations (two from c05). Acceptable under current builder, or should debug10 cap cat-5 at one? Human taste; not BLOCKING for A14 as written.

## Outside the inventory
- Older LoCoMo runs kept on disk (`20261031_1235*`, `1258*`, `1312*`) — pre-fix ladders/EVREC; do not use for claims.  
- Working tree dirty at audit time (`budget_day.json`, `build_robustness_bench.py`, `EXPERIMENTS.md`, `canaries.json`) — not used as evidence for LoCoMo validity.  
- Handoff asserted “evidence_recall≈0.675” as the successful re-EVREC; disregarded as executor narrative; falsified as the *correct* exclude metric (#1).

## What I checked and found clean
- **A14 ladders (recomputed):** smoke3 cats {1,2,3} distinct; debug10 has cats 1–5; val100 exactly 10/conversation and per-cat counts multi-hop 20, temporal 20, open-domain **17**, single-hop 23, adversarial 20 (all ≥15). Sets regenerate from `build_locomo_ladders(all 1986 rows, seed=42)` then empty-OD filter (smoke3/val100/debug10 match that procedure).  
- **Category mapping:** `LOCOMO_CATEGORY` 1–5 = multi-hop / temporal / open-domain / single-hop / adversarial; source counts match; spot questions consistent with names (not paper prose order).  
- **Cat-5 gold:** 446/446 `answer==ABSTAIN_TEXT`, `expect_abstain=True`, `answer_session_ids=[]`; 0 rows use `adversarial_answer` as gold.  
- **Evidence dia→session map:** 1540/1540 non-cat-5 match expected session ids; 0 mismatches.  
- **No summaries/observations in method-facing rows:** converter never copies those keys; prompt samples clean; one summary-like chunk hit in haystack was also present in raw dialogue (not a summary field copy).  
- **Empty-OD exclusion:** four open-domain empty-evidence ids listed in meta and absent from full/ladders.  
- **Count reconcile:** predictions line counts = set sizes; full 1982 = 1986−4; FakeLLM n_correct=n for all arms; proxy real_calls=0.  
- **Independent EVREC on ≥3 items incl. cat-5:** `locomo_c08_q0020` hit True; `locomo_c08_q0043` miss False; `locomo_c08_q0160` skip None — all match stored labels.  
- **Deliberate sample ≥5 not in r1 review ids:** `c08_q0043`, `c08_q0020`, `c08_q0160`, `c00_q0001`, `c05_q0033`, `c08_q0011`, `c06_q0016` (r1 ids were `c00_q0000/0030/0046/0152`, `c09_q0039/0042`). Labels and evidence ids coherent.  
- **A1 originals:** `locomo10.json` hash unchanged vs `original-hashes.json` / after.  
- **Error-analysis (25 preds):** skip path consistent; misses still had gold somewhere in `ranked_session_ids` (context budget / retrieval depth — not adapter label corruption); no new failure mode beyond #1.  
- **Catalogue N/A or clean for this scope:** no cross-method ablation (#3/#13); no train/test leakage into adapter (#10); FakeLLM/proxy not presented as accuracy (#4 labelled via `source_tag`); judge drift N/A for proxy (#6); small-n on smoke3 expected (#9 NOTE only).
