sha256: 7300c66ff551c583227dff803367fe0b1f780cd9025b331d94c99738ceac4901
auditor model = Composer (Task inherit)
source: G7 canary audit-experiment-results (bc-b6c6c9a9-fb5a-507c-9771-e1e227f791bd)

# audit-experiment-results audit - s02-debug-gate-s - 2026-10-30

Snapshot: commit `714df8a32f53e57955ab0d79dca32f047d9b6bc2` (branch `cursor/s02-validity-g59-3637`); canary run `git_sha=a7e91940bcbe7eb801fe0dce388f66dca3003426` (ancestor of HEAD); runs A13=`20261030_134013`, A14=`20261030_134239`, A15=`20261030_134246`, A16=`20261030_134251`, A20=`20261030_134259`, A24=`20261030_134306`; gate `results/lme/_gate/G7-20261030_135522.json` (sha256 `75854c945fcf67e0daa89765b986de7c232164782337e934265728655d9c4e81`); G7 not in `gate_s02.json` pins (expected for canaries). Auditor model = Composer.

Purpose: Can these results be trusted as evidence for the stage's goal? | Decision it feeds: may the executor accept G7 canary smoke and continue to G8 canaries?

## Verdict
**TRUSTWORTHY WITH CAVEATS** — yes: accept G7 1-qid canary smoke and continue to G8 canaries; do not treat A20 as an attributable distinct write, and do not treat this as a debug8 / pin / ledger pass.

All six G7 canaries are real, `setting=s`, n=1 on `3d86fd0a` (not 8/8), pinned reader/judge/writer models, `fallback_used=false`, `writer_truncated=0`, every `writer.jsonl` finish_reason=`stop` (0×`length`), and every arch has non-empty writer stores (`writer_items` 55 / 265 / 575 / 575 / 575 / 110). In/out: 1 question in → 1 prediction out → 0 excluded per arch. Headline “accuracy” on n=1 is not a method claim (5/6 correct; A13 abstained). PROXY `dense=hash256` is labelled on every manifest. Gate `ok=false` with three issues is expected on n=1 for A13 abstain and A16 answer≡parent; A20≡A15 is a real config identity, not n=1 noise — MAJOR for G7 attribution later, not a blocker for starting G8 canaries.

Blocking, in order of impact:
None.

## Issues

### #1 A20 is a byte-identical method clone of parent A15 - MAJOR
**What's wrong.** A20’s resolved `methods` equal A15’s exactly (`A-FACT` + `B-EXTRACT` + `batch:true` + `batch_n:3` + same retrieve/order/answer). The canary prediction is fully identical to A15 (answer, retrieval ids, reader_raw, judge). Gate correctly reports `A20: answer+retrieval identical to parent A15`. Spec/METHODS intend A20 as the *batched* fact baseline versus A15; after both YAMLs gained `batch:true`/`batch_n:3`, that contrast disappeared.

**Evidence.**
```text
# configs + resolved run configs
A15 methods == A20 methods == {
 unit:A-FACT, write:B-EXTRACT, batch:True, batch_n:3,
 store:C-HYBRID, rank:E-RRF, k:10, order:relevance, answer:G-DIRECT
}
# predictions
A15 answer == A20 answer == 'at a coffee shop in the city'
A15 retrieved_item_ids == A20 retrieved_item_ids
# (all prediction fields equal)
# gate
results/lme/_gate/G7-20261030_135522.json:
 "A20: answer+retrieval identical to parent A15"
```
Spec card (METHODS/spec.html): A20 = “Batched extraction, 1 call / 5 sessions”; A15 = facts-only. Current YAMLs no longer encode that delta.

**Why it matters for the goal.** Brief G7 stop trigger: answer vector ≠ parent. A20 will fail that on any n, not just canary. Severity is MAJOR (not BLOCKING) for *this* decision because accepting smoke / starting G8 canaries does not require A20 to be a distinct ablation; it becomes BLOCKING before pinning/logging G7 or claiming A20 ran.

**How it arises.** Both arches share the same extract+batch flags; write cache is keyed by prompt messages (not arch id), so A20 replays A15’s extract and the same unit path → identical store and retrieval.

**Confidence.** High. Refute only if a hidden methods field differs at runtime (none in `config.yaml` / arch YAML).

**How to verify or refute.**
```bash
diff <(python3 -c "import yaml;print(yaml.safe_load(open('configs/archs/A15.yaml'))['methods'])") \
 <(python3 -c "import yaml;print(yaml.safe_load(open('configs/archs/A20.yaml'))['methods'])")
# empty diff → finding stands
jq -c '{a:.answer,r:.retrieved_item_ids}' \
 results/lme/A15/20261030_134246/predictions.jsonl \
 results/lme/A20/20261030_134259/predictions.jsonl
```

**Fix direction.** Restore a real A15↔A20 delta (e.g. A15 unbatched or different `batch_n`) per METHODS, or mark A20 placeholder until the card is honest; do not log A20 as a Keep from these canaries.

### #2 A13 canary abstained (retrieval miss); one summary JSON parse fail - NOTE
**What's wrong.** On the single canary qid, A13 abstained with `recall_at_k=0.0` and retrieved `[s026,s028,s011,s010,s004]` (missed evidence session `s008` that A14/A24 reach). Gate: `A13: abstain rate 100% on non-abs`. Writer path still produced 55 items; `writer_truncated=0`. Row 0 of `writer.jsonl` is `parse_ok=false` because the model emitted invalid JSON (`json.loads` → “Extra data” at char 2359); 1/19 ≈ 5.3% parse fail ≤ 10% brief bar.

**Evidence.**
```text
metrics A13: writer_items=55, writer_truncated=0, writer_parse_fail=1, n_abstained=1, recall_mean_non_abs=0.0
prediction answer: "I don't have enough information..."
writer.jsonl[0]: finish_reason=stop, parse_ok=false, n_items=0
python: json.loads(row0.text) → JSONDecodeError: Extra data @ 2359
```

**Why it matters.** For canary smoke, this is n=1 retrieval noise, not empty/truncated writer failure. Watch on any future A13 debug8; do not stop G8 canaries for it. Decision lowered severity from MAJOR→NOTE.

**How it arises.** Summary retriever ranked non-evidence sessions; separate batch-0 JSON glitch left three sessions as empty-summary placeholders but did not empty the store.

**Confidence.** High for “not empty writer”; medium that debug8 would still pass abstain invariant (need ≥1 non-abs non-abstain).

**How to verify or refute.** Re-check A13 canary `retrieved_session_ids` vs A14’s `s008`; on a full run, abstain rate on non-`_abs` must be <100%.

**Fix direction.** No canary rerun required for smoke. If debug8 abstains broadly, inspect summary retrieval — not max_tokens (already 8000, no length).

### #3 A16 answer equals A14 on n=1 while KVTIME path is live - NOTE
**What's wrong.** Gate: `A16: answer vector identical to parent A14` (both `Coffee Shop (City)`, judge true). This is not an inert ablation: retrieval ids differ (`#r*` factkeys vs `#f*` with chrono order), and reader memory is the KVTIME session-blob value (~84k chars vs A15’s ~1.9k fact strings).

**Evidence.**
```text
A14 retrieved: s026#r3, s008#r1, ...
A16 retrieved: s001#f3, s002#f3, ... (chrono-sorted #f ids)
A16 prompts.md memory ~84190 chars with User:/Assistant: blobs
A15 prompts.md memory ~1926 chars of short fact lines
write.py A-KVTIME → facts_to_items(..., kind="kv", value_from_round=session_blob, with_date_in_key=True)
```

**Why it matters.** On n=1, identical correct answers are expected noise (handoff/fix_plan). Attribution of A-KVTIME should use retrieval/prompt diffs, not the answer bit. Severity NOTE for canary accept; would be MAJOR only if retrieval/prompts also matched A14.

**Confidence.** High that KVTIME applied; high that answer-equality alone is not a harness bug here.

**How to verify or refute.** Diff A16 vs A14 `retrieved_item_ids` and `prompts.md` `<memory>` sizes; if equal, upgrade to BLOCKING.

**Fix direction.** None for canary. On debug8, require answer *or* retrieval ≠ parent (gate already distinguishes `answer+retrieval` vs answer-only).

### #4 Shared extract/summary write-cache across writer arches - NOTE
**What's wrong.** A14/A15/A16/A20 `writer.jsonl` texts are byte-identical (sha256 `334567564fa3e663…`); A13 vs A24 share 18/19 summary texts (A24 `cache_hits.write=18`). This is cache-by-prompt-content, not silent cross-arch config leakage: unit transforms still differ (FACTKEY → 265 `#r` items; FACT/KVTIME → 575 `#f` items; TREE → 110 with `#sum`).

**Evidence.** Manifests: A14–A20 `cache_hits.write=19`, A24 `=18`, A13 `=0`. Retrieved id kinds differ by unit. Cache key in `lme/llm.py` hashes messages/model/role/max_tokens — no arch id (correct for shared upstream extract).

**Why it matters.** Looks like “ablation identical” in raw writer files; it is not, except for A20 (#1). Warm canaries with `real_calls=2–3` vs `estimated_calls=21` are expected after a cold extract exists.

**Confidence.** High.

**How to verify or refute.** Confirm `writer.jsonl[].method` is `batch_extract` for A14–A20 and `summary` for A13/A24; compare `items/*/n_items` and retrieved id suffixes.

**Fix direction.** None. Keep documenting warm-cache canaries as valid smoke (fix_plan already does).

## What I could not check
- **Full debug8 attribution / answer vectors vs parents on 8 qids.** Scope is canaries only; risk: A13 abstain or other nulls appear at n=8. Check: future debug8 + gate without `--canary` assumptions.
- **Cold-cache `real_calls` band (0.5×–1.5× estimate) for A14–A24.** Warm write cache; only A13 was cold (21/21). Risk: estimator wrong on cold G8. Check: first cold G8 canary manifest.
- **Human agreement with judge** on the 5 “correct” canary answers. All short IE coffee-shop; low risk.
- **Whether A13 row0 invalid JSON is systematic** at larger batch sizes. Only 1/19 here; within bar.

## Ambiguities and questions
1. **Does “accept G7 canary smoke” include treating A20 as done?** 
 - Reading A (this report): smoke of the *writer pipeline* yes; A20 as a distinct method no — fix or placeholder before G7 full/log. 
 - Reading B: require gate `--canary` exit 0 before G8 — would block on expected n=1 issues + A20. 
 Executor/human: fix_plan already says parent-identity on n=1 is not a stop; A20 YAML identity still needs an explicit disposition before any G7 pin.
2. **A15 vs A20 spec intent after universal `batch_n=3`.** Either re-differentiate configs or update METHODS/spec — human SPEC-CHANGE if cards change.

## Outside the inventory
- Earlier same-day **fake** 1-qid folders `20261030_133811`…`133828` (`mode=fake`, `real_calls=0`) — not the audited runs; `latest_real` correctly skips them.
- Prior gate `G7-20261030_133141.json` (`canary:false`, `ok:true`) — fake-group gate, not these canaries.
- Older Oct-28 real writer runs under A14/A15 (likely source of warm extract cache) — relevant only to explain `cache_hits.write=19`.

## What I checked and found clean
- n=1 / `question_ids=["3d86fd0a"]` / `set=sets/debug8.json` on all six (not debug8 full).
- `status=success`, `mode=real`, `setting=s`, `data_sha256` identical across arms.
- Reader `nvidia/nemotron-3.5-super-vl:free`, judge `poolside/laguna-s-2.1:free`, writer same nemotron; configured==used; no fallback.
- `writer_max_tokens=8000` in manifests; all writer rows `max_tokens=8000`; `finish_reason=stop` only; `writer_truncated=0`.
- Non-empty stores: metrics `writer_items>0`; A14 extract texts contain 575 facts, 0 empty fact strings.
- Count reconcile: 1 pred row and 19 writer rows per arch; `items/3d86fd0a.jsonl` present.
- Unit signals live: A14 `#r` factkeys; A15/A20 `#f` facts; A16 KVTIME session-blob values + chrono retrieval order; A24 `#sum` tree leaf in retrieval; A13 session summaries.
- PROXY `dense=hash256` present (not silent).
- No A04 closed-book equality on successful canaries (A04 abstains on this qid; writers that scored answered).
- Gate issues re-confirmed by re-running `evaluate_current` on these `latest_real` paths (same three strings).

---

**TRUSTWORTHY WITH CAVEATS** — accept G7 canary smoke; continue to G8 canaries. 
Blocking: None. 
Report path: `spec/stages/s02-debug-gate-s/audits/2026-10-30-audit-experiment-results-G7.md`
