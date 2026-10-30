sha256: 0fc7616f609f767ef6af3e07fb18099c355f73691a9a217ddae1fe97b15030fc
auditor model = Composer (Task inherit)
source: G9 canary audit-experiment-results (bc-2fcd730f-cb1a-5ae4-86f0-7d58b634fa41)

# audit-experiment-results audit - s02-debug-gate-s - 2026-10-30

Snapshot: commit `8faab60084eab8c558f3315942d679140c5604af` (+ tip `916d81333f948ecd1edbf3f20da6b047508415fd` on `cursor/s02-validity-g59-3637`); G9 **not** pinned in `results/lme/gate_s02.json`; invariant `results/lme/_gate/G9-20261030_164339.json` (sha256-16 `b1df7d53a35fbc4e`, ok=false). Canaries: A42=`20261030_154800` (git `714df8a3`), A43=`20261030_164305` (git `8faab600`), A44=`20261030_164318` (git `8faab600`), A45=`20261030_155106` (git `d994822e`), A46=`20261030_155117` (git `d994822e`). Key artifact sha256-16: A43 pred `b1340060e800cb59`, A43/A44 store `46f95c923a03fd6b` (byte-identical stores), A44 pred `3f0dc0d31112abcc`, A42 pred `86a84b464175075a`, A45 pred `2d72633fbc246c14`, A46 pred `e7b720368db88cd1`. Auditor model = Composer (Task inherit). Handoff gave pointers only; executor conclusions disregarded until after raw review.

Purpose: Can these results be trusted as evidence for the stage's goal? | Decision it feeds: accept G9 1-qid canary smoke after CRUD #f0 fix (no debug8 / no pin / no Keep yet)?

## Verdict
**TRUSTWORTHY WITH CAVEATS** — yes, accept this G9 1-qid canary smoke as evidence that the CRUD `#f0` overwrite fix restores a multi-fact store and a correct IE answer on A43/A44; do **not** treat gate-red or n=1 scores as group validity, and do not pin/log/Keep/debug8 from these runs.

All five arms are real `mode=real`, `setting=s`, status success, n=1 on canary qid `3d86fd0a` (“Where did I meet Sophia?” / gold “a coffee shop in the city”), pinned reader `nvidia/nemotron-3.5-super-vl:free` and judge `poolside/laguna-s-2.1:free`, `fallback_used=false`. Per arm: **1 in / 1 out / 0 excluded**. Headline n=1 accuracy is not a method claim. Post-`#f0` A43/A44: `writer_truncated=0`, all writer `finish_reason=stop`, store **575** facts with Sophia retained at `s008#f2` (not clobbered to session-`#f0`), judge **correct**. Pre-fix A43 `20261030_161308` contrast: `writer_items=53`, retrieved only `*#f0`, abstain. Gate `ok=false` issues are exactly the handoff-expected n=1 literacy lines (A44 D-TIME≡A43; A46 abstain). PROXY labels present (`dense=hash256`/`rerank=overlap` on A42–A45; `graph=no-walk` on A46). Confidence high on `#f0` store+answer facts; medium that A44’s gate D-TIME line will stay red on debug8 by design until the gate distinguishes inherited vs newly introduced D-TIME.

Blocking, in order of impact:
None.

## Issues

### #1 A44 D-TIME retrieval ≡ parent A43 is a gate false-positive for this combo delta - MAJOR
**What's wrong.** `check_gate.py` emits `A44: D-TIME retrieval identical to parent A43` whenever `methods.query == "D-TIME"` and retrieved ids match the parent. A44’s YAML delta vs A43 is **not** query: both already have `query: D-TIME`; A44 adds `answer: G-VERBAL`, `verbal: true`, `abstain: true`. On this canary, retrieval is identical (expected), answers match (easy IE), but verbal clearly ran: `prompts.md` gains the CONFIDENCE line; A44 `confidence=1.0` vs A43 `confidence=null`; `reader_raw` differs.

**Evidence.**
```text
# results/lme/_gate/G9-20261030_164339.json
issues: ["A44: D-TIME retrieval identical to parent A43", "A46: abstain rate 100% on non-abs"]

# configs: A43 and A44 both query:D-TIME; A44 only adds G-VERBAL/abstain
# predictions retrieved_item_ids identical:
['s001#f0','s002#f3','s002#f7','s003#f12','s003#f13','s003#f16','s008#f2','s008#f3','s034#f2','s039#f1']
# prompts.md diff (A43→A44): + "Also add a last line 'CONFIDENCE: ...'"
# scripts/check_gate.py ~150-151: if query == "D-TIME" and same_ret: issues.append(...)
#   (fires before attributable_null / verbal exemption)
```

**Why it matters for the goal.** For *this* decision (accept canary smoke after `#f0`), severity is **not** blocking: handoff already named this as possible n=1 noise, and `#f0` evidence does not depend on A44≠A43 retrieval. Severity stays MAJOR because the same rule will keep G9 canary/full gates red on A44 even when the component under test (verbal abstain) is healthy — that blocks later “step 4 → pin/log” unless fixed or waived. Decision moved this down from BLOCKING relative to a full-group log decision.

**How it arises.** Gate treats “has D-TIME” as “must move retrieval vs parent,” which is right for A28-style introductions, wrong for L7 combos that inherit D-TIME and ablate answer mode.

**Confidence.** High on mechanism (code + identical configs’ query field). Lower on whether executor prefers gate change vs documenting combo exemption.

**How to verify or refute.**
```bash
diff <(jq -c .retrieved_item_ids results/lme/A43/20261030_164305/predictions.jsonl) \
     <(jq -c .retrieved_item_ids results/lme/A44/20261030_164318/predictions.jsonl)
# empty diff expected. Refute if A44.yaml query differs from A43 or prompts/confidence are identical.
```

**Fix direction.** Only flag D-TIME same-ret when parent’s resolved `query` ≠ `D-TIME`, or when the child’s sole delta is query/time; for verbal/prompt ablations keep the existing `attributable_null` path.

### #2 A46 abstains on the IE canary (graph retrieval miss) - NOTE
**What's wrong.** A46 answers with the abstain string, `confidence=0.0`, `recall_at_k=0.0`, retrieved only early `s001`/`s002` facts — no Sophia. Gate: `A46: abstain rate 100% on non-abs`. Parent A22 canary `20261030_154419` has the **same** answer and retrieved ids; A46 prompts differ (verbal), so attribution-null is allowed. PROXY `graph=no-walk` is labelled in the manifest.

**Evidence.**
```text
A46 answer: "I don't have enough information..."
retrieved_item_ids: ['s001#f0','s002#f1','s002#f10','s002#f11','s002#f2','s002#f3','s002#f4','s002#f6','s002#f7','s002#f8']
A46==A22 answer True; retrieval True; prompts differ
manifest.proxies: ["graph=no-walk"]
writer_truncated=0; writer 19× batch_extract finish_reason=stop; n_items sum 575 (Sophia string present in writer text)
```

**Why it matters for the goal.** Brief G9 expects combos ≠ parent and A44 ≥ A04+2 on **debug8**, not on n=1. check_gate itself comments that 100% abstain on n=1 is expected noise recorded for literacy. Does not undermine `#f0` (A46 is B-EXTRACT, not B-CRUD). Keep as NOTE so debug8 does not surprise.

**How it arises.** Token-overlap graph stand-in ranks early unrelated sessions; reader correctly abstains given empty evidence for Sophia.

**Confidence.** High on the miss; medium whether debug8 will still show A46≢A22 often enough.

**How to verify or refute.** Re-read A46 `predictions.jsonl`; if Sophia appears in retrieved ids and the model still abstains, escalate. If retrieval includes `s008` and answer is correct, this NOTE is canary-specific noise.

**Fix direction.** No harness fix required for canary accept. On debug8, judge A46 against parent A22 with PROXY label retained; do not log graph quality as a real walk.

### #3 Heterogeneous canary `git_sha` across G9 arms - NOTE
**What's wrong.** Only A43/A44 sit on the `#f0` commit `8faab60`. A42 is `714df8a3`; A45/A46 are `d994822e`. That is acceptable for this decision because `#f0` touches CRUD id allocation (`lme/write.py` `_next_fact_suffix`), and A42/A45/A46 use `write: B-EXTRACT`. It is still a snapshot hygiene gap if someone later treats “latest G9 canary folder set” as one HEAD.

**Evidence.** Manifests as listed in Snapshot; `git show 8faab60` changes `apply_crud` / `facts_to_items(..., start_index=...)`.

**Why it matters.** Small risk of mis-citing A45/A46 as post-`#f0` validation. Not blocking for smoke accept.

**Confidence.** High.

**How to verify or refute.** `jq -r .git_sha results/lme/A4{2,3,4,5,6}/20261030_*/manifest.json` on the listed run ids.

**Fix direction.** Optional: re-canary A45/A46 on HEAD before pin for uniform sha; not required before accepting `#f0` smoke.

### #4 n=1 cannot certify G9 expected-value / attribution bar - NOTE
**What's wrong.** Brief G9 stop triggers (`each combo ≠ parent`; `A44 ≥ A04 + 2/8`) need debug8. On this canary, A42–A45 all answer the same correct string; A44≡A43 on answer+retrieval; A45≡A42 on retrieval. Writer/query components still show life (CRUD vs EXTRACT stores differ; D-TIME `date_range` present on A42–A45; A46 rewrite duplicates query string). Accuracy 4/5 is not evidence to Keep.

**Evidence.** Cross-arch equality matrix from raw predictions; A04 pinned debug8 abstains on this qid (`20261029_160056`), so A42–A45 ≠ A04 here, but that is one item.

**Why it matters.** Accepting smoke ≠ logging method rows. Aligns with human canaries-only constraint in `fix_plan.md`.

**Confidence.** High.

**How to verify or refute.** If a debug8 G9 pin already existed with n=8, this NOTE would be wrong for that artifact; none exists.

**Fix direction.** Hold debug8/pin/Keep until human asks; use this audit only for `#f0` canary acceptance + trajectory.

## What I could not check
- **Full debug8 discrimination / A44≥A04+2.** No G9 debug8 runs; out of scope for the stated decision. Risk: combo null effects or A46 parent-ties appear only at n=8.
- **Cold-cache CRUD cost on A43.** 71/72 writer calls cached; one uncached CRUD (`n_items=3`, `finish_reason=stop`). Residual risk that a cold re-canary surfaces a different CRUD failure mode (prior length truncation was already fixed separately). Checking would require a destructive cache miss / re-run (forbidden here).
- **Human–judge agreement.** Single obvious IE item; judge `yes` matches gold. No labelled sample beyond this.
- **Live data file bytes.** `data_sha256` identical across arms (`d6f21ea9…`); `data/` gitignored — trusted via manifests only.

## Ambiguities and questions
1. **Does “accept canary smoke” include waiving gate-red for trajectory CONTINUE?** Reading A: smoke accept = `#f0` fixed on A43/A44, proceed to G9 trajectory / EXPERIMENTS canary notes / PR merge under canaries-only. Reading B: smoke accept requires `check_gate` ok=true. Artifacts match A; gate still false under B. **Human/executor should pick A** (handoff already framed gate issues as n=1 noise); if B, fix issue #1 first.
2. **A18/A19 post-`#f0` still abstain despite Sophia in store** (outside G9 but same fix). Implies `#f0` necessary but not sufficient for dense CRUD retrieval. Does not contradict A43/A44 hybrid success. Executor should not read G9 green as G8 dense retrieval green.

## Outside the inventory
- Pre-`#f0` A43 `20261030_161308` / A44 `20261030_161818` (53-item `#f0`-only collapse; abstain) — essential before/after contrast; not named in inventory beyond gate history.
- Earlier G9 gate `G9-20261030_161831.json` (A43/A44 abstain + D-TIME) — superseded by `164339`.
- G8 post-`#f0` A18=`163623` / A19=`164240`: Sophia present, still abstain — context for issue #2’s sibling failure mode.
- Shared writer digest `334567564fa3e663…` across A42/A45/A46 `writer.jsonl` (all-cached `batch_extract`) — expected content-addressed extract cache, not cross-arch config leak (resolved configs differ; A43/A44 have distinct CRUD digests).

## What I checked and found clean
1. **Empty/truncated writer outputs (#1 catalogue):** post-`#f0` A43/A44 `writer_truncated=0`; 72 rows `finish_reason=stop`; `parse_ok=true` all; gate now enforces truncation (unlike earlier G8 audit gap).
2. **`#f0` overwrite fixed:** A43 store 575 facts / 53 sessions; `s008` has `#f0`…`#f15`; Sophia at `s008#f2`/`#f3`; pre-fix 53×`#f0` only.
3. **Correct IE canary after fix:** A43/A44 answer gold-aligned; cite `s008#f2`; judge true; not abstaining.
4. **Count reconcile:** each canary 1 prediction; metrics `n=1`; no dropped errors (`n_errors=0`).
5. **Pinned models / setting / no fallback:** all five manifests + prediction rows.
6. **PROXY labelled:** dense/rerank or graph as required; none silent.
7. **No T05 first-k `s000..s004` on A42–A45;** A46 early-session concentration noted under #2, not unlabelled positional fallback.
8. **Writer max_tokens=8000** in resolved configs (not reader 600) — no config leakage on the variable under test.
9. **D-TIME plans non-null** on A42–A45 (`date_range` `2023-05-02`…`2023-05-30`); A46 rewrite path has `date_range: null` as expected for D-REWRITE.
10. **Same data_sha256 / cleaned-2025-09** across arms; remapped retrieval ids (no `answer_` in `retrieved_item_ids`).
11. **A45≠A44 retrieval** (EXTRACT rounds vs CRUD facts) — combo writer difference visible on n=1.
12. **A42/A45 verbal attribution via prompts+confidence** despite same retrieval.

---

**Verdict:** TRUSTWORTHY WITH CAVEATS — accept G9 1-qid canary smoke after `#f0` (A43/A44 correct IE, multi-fact store, trunc=0); no debug8/pin/Keep.  
**Blocking:** None.  
**Report path:** returned in full above for executor verbatim save to `spec/stages/s02-debug-gate-s/audits/2026-10-30-audit-experiment-results-G9.md` (readonly auditor).
