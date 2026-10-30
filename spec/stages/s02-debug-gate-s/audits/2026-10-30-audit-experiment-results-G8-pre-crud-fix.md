sha256: 954715a52f7d20e28c396ac0d4cc5fef1034dd1a23fa345455c6b82048da593d
auditor model = Composer (Task inherit)
source: G8 canary audit-experiment-results (bc-b8ccac24-82ce-51f7-a092-2a3749e1007f)

# audit-experiment-results audit - s02-debug-gate-s - 2026-10-30

Snapshot: commit `d994822e60a4f0a6ccd93613ad2389061cf79e6f` (branch `cursor/s02-validity-g59-3637`); canary run `git_sha=714df8a32f53e57955ab0d79dca32f047d9b6bc2` (ancestor of HEAD; A18 also `git_dirty=true`); runs A18=`20261030_154126`, A19=`20261030_154253`, A21=`20261030_154406`, A22=`20261030_154419`, A23=`20261030_154425`, A26=`20261030_154433`; gate `results/lme/_gate/G8-20261030_154756.json` (sha256 `d1d326384cb167bc5eef21b99e3dcaa6ec26809f13994aa016c6472b176575d1`); G8 not in `results/lme/gate_s02.json` pins (expected for canaries). Key artifact hashes (sha256-16): A18 writer `07423ec2c97008b3`, A21 writer `32b7c610f53489f0`, A22/A23/A26 writer `334567564fa3e663`. Auditor model = Composer. Handoff gave pointers only (plus “issues expected on n=1”); no executor conclusions adopted.

Purpose: Can these results be trusted as evidence for the stage's goal? | Decision it feeds: accept G8 canary smoke and continue to G9 canaries?

## Verdict
**NOT TRUSTWORTHY** — do not accept G8 canary smoke as green writer-validity evidence for the group: A18/A19’s component-under-test (B-CRUD) ends with `finish_reason=length`, which is an explicit brief G8 stop trigger.

All six runs are real, `setting=s`, n=1 on canary qid `3d86fd0a` only (not debug8), pinned reader/judge/writer models, `fallback_used=false`. In/out per arm: **1 question in → 1 prediction out → 0 excluded**. Headline “accuracy” on n=1 is not a method claim (A21/A23/A26 correct; A18/A19/A22 abstained). Extract stores are non-empty (`writer_items=575`, `items/*/n_items=575` for every arch). PROXY labels present where required (`dense=hash256` on A18/A19/A21; `graph=no-walk` on A22/A23; A26 `proxies=[]`). Gate `ok=false` with eight issues is largely the expected n=1 artifact (abstain 100%, answer≡parent, D-TIME checks keyed to `370a8ff4` / 6-of-8 plans). What is **not** expected noise: A18/A19 CRUD truncation (`writer_truncated=1`, last writer row `finish_reason=length`, `parse_ok=false`, `n_items=0`), also present on prior A18 canary `20261029_155901`. A21’s reflect call likewise failed to parse, leaving answer+retrieval identical to parent A15. Confidence is high on the truncation facts (raw `writer.jsonl`); medium on how far that should block the separate “start G9 canaries” half of the decision under the human canaries-only program.

Blocking, in order of impact:
1. A18/A19 CRUD `finish_reason=length` (brief G8 stop) (#1)
2. `check_gate.py` does not enforce truncation / `finish_reason=length` (#2)

## Issues

### #1 A18/A19 CRUD writer truncated at max_tokens=8000 - BLOCKING
**What's wrong.** The distinguishing write for A18 (and inherited by A19) is `method=crud`. That single call finishes with `finish_reason=length`, fails JSON parse, and contributes **0** items. Metrics record `writer_truncated=1`. The 575 store items come only from the 19 cached `batch_extract` rows (same extract digest as A15). Brief G8 expected values: `finish_reason=length = 0`; stop if **any truncation**.

**Evidence.**
```text
# A18/20261030_154126/metrics.json
writer_calls=20, writer_parse_ok=19, writer_parse_fail=1, writer_items=575, writer_truncated=1

# writer.jsonl row [19]
method=crud, finish_reason=length, parse_ok=False, cached=False,
max_tokens=8000, n_items=0, text_len=28342, model_used=nvidia/nemotron-3.5-super-vl:free
# text starts {"ops":[...]} and ends mid-string:
# '...Senator Tom Cotton in June '
# json.loads → JSONDecodeError: Unterminated string ... char 28256
# ~162 ADD ops started (new=0..161) before cut

# A19 writer.jsonl sha256 identical to A18 (07423ec2c97008b3) — same truncated CRUD row
# Prior A18 canary 20261029_155901: also writer_truncated=1, crud fr=length, text_len=28342
```
Resolved config has `writer.max_tokens: 8000` (not reader’s 600). Truncated write correctly not cache-written (`cached=False`; ARCHITECTURE: cache only non-truncated parseable writes).

**Why it matters for the goal.** Stage must-have #2 is writer validity; G8 component under test for A18 is CRUD. A non-empty extract store does **not** show that CRUD ran successfully. Severity stays BLOCKING for “accept G8 canary smoke”; the decision’s “continue to G9 canaries?” half is ambiguous (see below) because G9’s parents are not A18.

**How it arises.** One-shot CRUD over the full fact set emits a huge `ops` JSON; 8k completion tokens is insufficient, so the model hits length, JSON breaks, parse yields 0 ops. Re-running without a successful cache entry reproduces the same wall (seen twice).

**Confidence.** High. Refuted only if another field shows a successful non-truncated CRUD apply that `writer.jsonl` omitted.

**How to verify or refute.**
```bash
jq -c 'select(.method=="crud")|{finish_reason,parse_ok,n_items,max_tokens,cached,text_len:(.text|length)}' \
  results/lme/A18/20261030_154126/writer.jsonl
# Expect length/false/0/8000/false/~28342. If finish_reason=stop and parse_ok=true, this finding is wrong.
```

**Fix direction.** Chunk CRUD (session batches / op pages), raise writer budget only for CRUD, or fail the run when `finish_reason=length` instead of continuing on extract-only store. Re-canary A18/A19 after the fix; do not pin/log G8 on these IDs.

### #2 Gate script ignores writer truncation - BLOCKING
**What's wrong.** `scripts/check_gate.py` checks writer parse-fail rate and `writer_items==0`, but never reads `writer_truncated` or `finish_reason`. A18 would pass the writer clause (1/20 fail ≤10%, items=575) despite brief-illegal truncation. `--canary` only sets `"canary": true` in the JSON; it does not relax or tighten checks.

**Evidence.** Grep of `scripts/check_gate.py`: no `writer_truncated` / `finish_reason`. Writer block (~191–196) only:
`w_fail/w_calls > 0.1 or w_items == 0`. Gate file issues list has no truncation line; issues are abstain/identity/D-TIME n=1 artifacts.

**Why it matters.** Without the auditor, truncated CRUD smoke can look “gate-explained by n=1” and proceed. Severity BLOCKING because it would let the purpose question be answered yes on incomplete evidence; decision elevated this from MAJOR.

**How it arises.** Invariants encode parse/empty-store but not the brief’s `finish_reason=length=0` stop.

**Confidence.** High (code inspection).

**How to verify or refute.** Search `check_gate.py` for `writer_truncated` / `finish_reason`; if present and failing A18, refute.

**Fix direction.** Fail gate when `metrics.writer_truncated > 0` or any `writer.jsonl` row has `finish_reason=length` for writer arches.

### #3 A21 reflect parse failure → null vs parent A15 - MAJOR
**What's wrong.** A21’s extra write is `method=reflect`. It returns `finish_reason=stop` but `parse_ok=false`, `n_items=0` (invalid JSON: unquoted string after `"text":`). Prediction is **identical** to parent A15 canary `20261030_134246` on answer, `retrieved_item_ids`, and sessions. Gate: `A21: answer+retrieval identical to parent A15`.

**Evidence.**
```text
A21 writer.jsonl[19]: method=reflect, fr=stop, parse_ok=False, n_items=0
text head: {"notes": [{"text": Verbatim transcripts cover...  # missing quotes around value
A15 answer == A21 answer == 'at a coffee shop in the city'
A15 retrieved_item_ids == A21 retrieved_item_ids
```

**Why it matters.** Component under test (reflect) did not land in the store; attribution fails on this qid. Severity MAJOR (not BLOCKING) for *this* decision: unlike CRUD truncation it is not a brief “any truncation” stop, and extract path still produced a non-empty store / correct IE answer. Becomes BLOCKING before pinning/logging A21 or claiming reflect ran.

**How it arises.** Model emitted malformed JSON; parser rejected; pipeline kept extract-only store (=A15).

**Confidence.** High.

**How to verify or refute.** Diff A21 vs A15 predictions; `json.loads` the reflect `text`. If reflect `parse_ok=true` and retrieval≠A15, refute.

**Fix direction.** Tighten reflect schema/prompt or repair-parse; re-canary A21 before any G8 full.

### #4 A18/A19 dense retrieval misses evidence (wrong session) - MAJOR
**What's wrong.** On the canary IE item, A18/A19 retrieve ten facts all from `s054` (A18 even exposes raw `sharegpt_4L5LmyO_3` in `retrieved_session_ids`), `recall_at_k=0.0`, abstain. Gold evidence session used by A21/A23/A26 is `s008`. Store is C-DENSE with PROXY `dense=hash256`. Order differs A18↔A19 (relevance vs chrono) over the **same** id set — consistent with `order:` config, not with a successful validity/CRUD rewrite of the store (CRUD added nothing).

**Evidence.** A18 items all `s054#f*`; prompts.md has `Sophia` but not `coffee`. A21/A23 cite `s008#f2`. Manifest proxies: `["dense=hash256"]`.

**Why it matters.** Abstain-on-canary alone is n=1 noise (as in G7 A13 NOTE), but here it coincides with failed CRUD and a PROXY dense store collapsing to one irrelevant session. Severity MAJOR for G8 attribution of CRUD/validity; labelled PROXY keeps it from being “unlabelled stand-in” BLOCKING. Decision did not raise to BLOCKING because #1 already blocks smoke accept.

**Confidence.** Medium-high on miss; medium that dense hash is the mechanism (vs CRUD side-effects).

**How to verify or refute.** Compare A18 vs A15/A21 `retrieved_session_ids` on same qid; inspect dense ranking code path.

**Fix direction.** After CRUD fix, re-check whether dense top-k still misses `s008`; keep PROXY label in ledger.

### #5 Gate n=1 false positives (expected) - NOTE
**What's wrong / not wrong.** Gate issues `abstain rate 100% on non-abs` (A18/A19/A22), `answer vector identical to parent` (A19/A22), `A26: query plans non-null on 1/8`, `A26: D-TIME date_range null on temporal item 370a8ff4` are expected when n=1 and the canary qid is not `370a8ff4`. A26 **does** emit a live D-TIME plan on `3d86fd0a`: `date_range=["2023-05-02","2023-05-30"]`, retrieval ≠ A16 parent — so D-TIME ran.

**Evidence.** Gate JSON `canary: true`, `ok: false`; A26 `query.jsonl` as above; `sets/debug8.json[0]==3d86fd0a`.

**Why it matters.** Do not treat these gate lines as G8 method failures. Handoff correctly flagged them.

**Confidence.** High.

**Fix direction.** Optional `--canary` relaxations for 6/8 plan count and `370a8ff4`-only D-TIME check; not required to proceed if humans keep reading gate with n=1 literacy.

### #6 Warm-cache real_calls ≪ estimate - NOTE
**What's wrong.** `real_calls` are 3/3/3/2/2/2 vs estimates 21–22 (ratios ~0.09–0.14), below the brief’s cold-cache 0.5×–1.5× band. Manifests show `cache_hits.write=19` (and A26 `query=1`). Expected for warm extract cache after G7; A18/A19/A21 still paid 1 uncached write (CRUD/reflect) + reader + judge.

**Why it matters.** Does not invalidate smoke; do not use these ratios to claim estimator health on cold G8.

**Confidence.** High.

### #7 A18 raw session ids in predictions - MINOR
**What's wrong.** A18 `retrieved_session_ids` are raw `sharegpt_4L5LmyO_3`; `reader_context_ids_remapped` is `s054`. T28 prefers remapped ids in stored artifacts. A19 already stores `s054`.

**Confidence.** High. Hygiene only for canary accept.

## What I could not check
- **Full debug8 attribution / answer vectors on 8 qids.** Scope is canaries only. Risk: CRUD truncation and A21 null-effect persist or worsen at n=8. Needs future debug8 + gate after harness fix.
- **Cold-cache call counts for G8.** Warm write cache; risk that cold G8 full burns far more than canary×8 if CRUD is reworked into many calls. Check: one cold A18 after fix.
- **Whether validity filtering changes the fact set when CRUD succeeds.** Here CRUD added 0 ops, so A19 cannot show validity attribution beyond order=`chrono`. Risk: A19 still null after CRUD fix. Check: re-canary A19 post-fix; diff store/retrieval vs A18.
- **Human agreement with judge** on A21/A23/A26 short IE answers. Low risk.
- **Live OpenRouter billing vs `budget_day.json` count=264.** Relied on manifests’ `real_calls` / `http_calls`.

## Ambiguities and questions
1. **Does “continue to G9 canaries” require accepting G8 smoke as green?**  
   - Reading A (strict brief): fix A18/A19 truncation (and preferably A21 reflect) before any further writer spend, including G9.  
   - Reading B (human canaries-only runbook in `fix_plan.md`): G7→G8→G9 canary loops without debug8 fulls; G9 parents are A14/A42/A22-family, not A18 — so G9 canaries can proceed **with G8 CRUD debt explicitly open**, and A18/A19 must not be pinned/logged until fixed.  
   Who decides: human/executor. This audit answers “accept G8 smoke?” with **no**; “G9 canaries?” only under Reading B with debt recorded.

2. **Is extract-only non-empty store enough for “facts non-empty” when CRUD/reflect fail?**  
   - Reading A: yes for empty-store stop; no for component attribution.  
   - This report uses Reading A for attribution (#1, #3).

## Outside the inventory
- Prior A18 canary `results/lme/A18/20261029_155901/` — same CRUD length failure (confirms systematic, not snapshot-specific).
- Older pre-fix G8 `n=8` folders under the same arch dirs — not used; `latest_real` for gate is these canaries.
- `results/lme/A18/20261030_154126/calls.jsonl` present (22 lines); other G8 canaries in this snapshot lack `calls.jsonl` — inventory listed it as optional/T16-related; not blocking.
- Budget `cache/budget_day.json` `count=264` on day `2026-10-30`.

## What I checked and found clean
- n=1 and `question_ids=["3d86fd0a"]` on all six manifests; `sets/debug8.json` first id matches.
- `setting=s` on manifest, config.yaml, and every prediction row; data_version `cleaned-2025-09`; shared `data_sha256`.
- Reader `nvidia/nemotron-3.5-super-vl:free`, judge `poolside/laguna-s-2.1:free`, writer same nemotron free; configured==used; judge_prompt `lme-official@9e0b455f…`; no `fallback_used`.
- `writer.max_tokens=8000` in manifests/config (no reader-600 leakage on writer).
- Non-empty stores: `writer_items=575` and `items/<qid>.jsonl` `n_items=575` for all six; retrieved_item_ids non-empty; `retrieval_empty=false`.
- A22/A23/A26 extract rows `finish_reason=stop` only; A21 extract rows stop; only A18/A19 have a length row (CRUD).
- PROXY labelled for dense/graph; A23 retrieval ≠ A22 (PPR moves ranking; answer becomes correct) — graph/PPR path is live on this qid.
- A26 D-TIME plan non-null on the canary qid; retrieval differs from A16.
- Count reconcile: 1 pred line each; `n_scored=1`; `n_errors=0`.
- Status `success`, mode `real` for all snapshot runs.

---

**NOT TRUSTWORTHY** — do not accept G8 canary smoke as green writer validity (A18/A19 CRUD `finish_reason=length`).

Blocking:
1. A18/A19 CRUD truncation (#1)
2. `check_gate.py` does not enforce truncation (#2)

Report path: returned in final message (readonly); executor saves verbatim to `spec/stages/s02-debug-gate-s/audits/2026-10-30-audit-experiment-results-G8.md`.
