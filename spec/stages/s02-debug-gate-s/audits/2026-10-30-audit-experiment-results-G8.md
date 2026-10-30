sha256: b2a5030ed1fbe5b3f9a4cba13cb1cd7b66fa9ba074f1ef8896b954ce3b67effa
auditor model = Composer (Task inherit)
source: G8 post-#f0 canary audit-experiment-results (bc-e8b60dc5-2625-5c40-b400-ea3609cb0be5)

# audit-experiment-results audit - s02-debug-gate-s - 2026-10-30

Snapshot: workspace HEAD `916d81333f948ecd1edbf3f20da6b047508415fd` (branch `cursor/s02-validity-g59-3637`); canary `git_sha` A18/A19=`8faab60084eab8c558f3315942d679140c5604af`, A21/A22/A23/A26=`714df8a32f53e57955ab0d79dca32f047d9b6bc2`; runs A18=`20261030_163623`, A19=`20261030_164240`, A21=`20261030_154406`, A22=`20261030_154419`, A23=`20261030_154425`, A26=`20261030_154433`; invariant `results/lme/_gate/G8-20261030_164338.json` (sha256 `e4db68ebb2f0fc1e3f4252b644a54c615799e039d9121f6ebc7c3d7d876a509b`); G8 **not** pinned in `results/lme/gate_s02.json`. Key artifacts (sha256-16): A18 store `9665548e9ada3693`, A19 store `46f95c923a03fd6b`, A18 writer `7984703db29e1590`, A19 writer `e5a81f5288e2aae5`, A22/A23/A26 writer `334567564fa3e663`. Auditor model = Composer (Task inherit). Handoff gave pointers only; executor conclusions disregarded.

Purpose: Can these results be trusted as evidence for the stage's goal? | Decision it feeds: accept G8 1-qid canary smoke after CRUD `#f0` unique-id fix (no debug8 / no pin / no Keep yet)?

## Verdict
**TRUSTWORTHY WITH CAVEATS** — for this decision only: the post-`#f0`-fix A18/A19 canaries are trustworthy evidence that multi-fact CRUD stores are intact (unique `#fN`, Sophia retained, `finish_reason=length=0`); they do **not** clear G8 for debug8 / pin / Keep, and A21 remains non-attributable.

n per arm: **1 in / 1 out / 0 excluded** on qid `3d86fd0a` (human canaries-only). Headline accuracy on n=1 is not a method claim (A21/A23/A26 correct; A18/A19/A22 abstain). Delta vs pre-fix A18=`20261030_160736`: `writer_items` 61→574, `recall_mean_non_abs` 0.0→1.0, still abstain. PROXY labelled where required (`dense=hash256` A18/A19/A21; `graph=no-walk` A22/A23; A26 `[]`). Gate `ok=false` with the same six literacy/attribution lines as the prior post-per-session gate — expected on n=1 for abstain, and still real for A21 parent-identity. Confidence high on the store-fix facts (full `.store.jsonl` dumps); high that abstain is now ranking/reading, not overwrite.

Blocking, in order of impact:
None. (For *this* decision. Issues below that would block pin/Keep/debug8 are MAJOR.)

## Issues

### #1 A18/A19 still abstain with recall=1.0 because dense top-k keeps Sophia follow-up, not the meeting fact - MAJOR
**What's wrong.** After the `#f0` fix the store holds the gold evidence fact, but the reader never sees it. Retrieval hits evidence session `s008` via `s008#f3` (“Follow-up action for Sophia…”) and misses `s008#f2` (“User met Sophia at a coffee shop in the city…”). Reader abstains; judge `no`. This looks like a method miss if you only read accuracy/gate abstain lines; it is not a return of the overwrite bug.

**Evidence.**
```text
# A18 store (574 unique ids; 0 colliding sessions; 52/53 multi-fact)
s008: 16 facts #f0..#f15
s008#f2: "User met Sophia at a coffee shop in the city; she is into indie music and coffee."
s008#f3: "Follow-up action for Sophia: Send her a list of new indie music releases."
Sophia mentions in store: 2 (both retained)

# A18 prediction retrieved_item_ids:
['s002#f7','s007#f7','s050#f7','s002#f3','s039#f6','s032#f9','s049#f0','s039#f7','s008#f3','s001#f3']
# prompts.md has s008#f3 only; meet_fact_in_prompt=False; recall_at_k=1.0; abstained=True

# Contrast pre-fix A18/20261030_160736: n_items=61, retrieved all …#f0, recall=0.0
# Contrast A15 parent canary: retrieves both s008#f2 and s008#f3 → answers correctly
```
A19 same pattern (store 575; Sophia at `s008#f2`; retrieved `s008#f3` only; abstain). Manifest PROXY `dense=hash256`.

**Why it matters for the goal.** Attribution for B-CRUD is about the store the component builds. The store is now attributable and non-empty. Treating canary abstain as “CRUD still broken” would mis-diagnose. Severity is MAJOR (not BLOCKING for accepting `#f0` smoke) because the decision explicitly excludes pin/Keep/debug8; it would become BLOCKING if someone used these accuracy=0 rows as a Keep/stop on CRUD itself. Decision lowered this from BLOCKING vs a “group green” reading.

**How it arises.** Hash-dense ranking over a now-large multi-fact store surfaces a Sophia-related but non-locative fact; reader correctly finds no meeting place in the prompt and abstains.

**Confidence.** High on mechanism (store vs prompt vs retrieval lists). Medium that a different seed/qid would answer — n=1.

**How to verify or refute.**
```bash
jq -r 'select(.item_id|startswith("s008")) | [.item_id,.value] | @tsv' \
  results/lme/A18/20261030_163623/items/3d86fd0a.store.jsonl
jq -r '.retrieved_item_ids' results/lme/A18/20261030_163623/predictions.jsonl
grep -n 's008\|Sophia\|coffee shop' results/lme/A18/20261030_163623/prompts.md
# Refute overwrite-regression if s008 has >1 #fN and Sophia text is in store.
# Refute this ranking story if s008#f2 appears in prompts.md and reader still abstains.
```

**Fix direction.** Do not “fix” CRUD ids again for this symptom. Optional: BM25/hybrid for CRUD arches, or debug8 before judging dense miss rate. Keep PROXY label on hash dense.

### #2 A21 reflect still null vs parent A15 — G8 smoke is not uniformly attributable - MAJOR
**What's wrong.** A21’s component under test (`reflect: true`) still fails: one uncached `reflect` call, `finish_reason=stop`, `parse_ok=false`, `n_items=0` (JSON with unquoted `"text":` values). Answer and `retrieved_item_ids` are **identical** to parent A15 canary `20261030_134246`. Gate: `A21: answer+retrieval identical to parent A15`. Unchanged since the pre-CRUD-fix canary (`git_sha=714df8a`, same run id `154406`).

**Evidence.**
```text
A21 writer: 19× batch_extract cached=True + 1× reflect cached=False parse_ok=False n_items=0
text head: {"notes": [{"text": Verbatim transcripts cover...  # missing quotes
A21 retrieved == A15 retrieved (hash match); answer both 'at a coffee shop in the city'
```

**Why it matters for the goal.** Brief: attribution over accuracy; answer vector ≠ parent. Accepting “G8 canary smoke” as a *group* cleared would launder A21. For the narrower `#f0`-fix decision this is out of scope of the fix under test — MAJOR, not BLOCKING for that decision; it **does** block any later pin/Keep of A21 on this run.

**How it arises.** Reflect JSON parse fragility; executor correctly re-canaried only CRUD arches after ADJUST(a)/`#f0`.

**Confidence.** High.

**How to verify or refute.** Diff A21 vs A15 predictions; `jq 'select(.method=="reflect")' writer.jsonl`. Refute if a newer A21 shows `parse_ok=true` and retrieval≠A15.

**Fix direction.** Stricter reflect schema / repair; re-canary A21 before any G8 pin. Do not block accepting the `#f0` store evidence on this.

### #3 Gate still red; A18/A19/A22 abstain lines are canary literacy, not proof the `#f0` fix failed - NOTE
**What's wrong / observation.** `G8-20261030_164338.json` has `ok=false` with: A18/A19/A22 abstain 100% on non-abs; A19 answer≡A18; A21 answer+retrieval≡A15; A22 answer≡A19. `check_gate.py` itself comments that on n=1, 100% abstain is “expected noise — still record for literacy.” A19 vs A18: retrieval **differs** (so not answer+retrieval identical); stores differ by one fact (`s046#f5`) and six value edits — validity mostly inert because CRUD ops are almost all ADD (A18: 542 ADD / 1 UPDATE; A19 similar; 0 DELETE).

**Evidence.** Gate JSON as cited; `check_gate.py` lines ~182–185; op-count scrape of parse_ok CRUD texts.

**Why it matters.** A red canary gate must not be read as “`#f0` fix failed” nor as “ready to pin.” Severity NOTE for the fix-acceptance decision; the same file remains a hard stop before pin.

**Confidence.** High.

**How to verify or refute.** Re-read gate + `check_gate.py` abstain comment. Refute if `--canary` suppresses abstain issues (it does not today).

**Fix direction.** Keep gate red until debug8; optionally soften abstain-on-canary to warning-only once writer/truncation checks are enforced.

### #4 A22/A23/A26 not on post-`#f0` HEAD; A22 graph recall=0 on PROXY no-walk - MINOR
**What's wrong.** Non-CRUD G8 arms still sit on `714df8a` with `writer_items=575` extract path (`write: B-EXTRACT`), identical writer.jsonl digest across A22/A23/A26. They do not exercise `apply_crud` / `_next_fact_suffix`. A22 (C-GRAPH, PROXY `graph=no-walk`) retrieves a near-sorted `s002#f*` slab, `recall_at_k=0.0`, abstains. A23 (PPR) and A26 (table+D-TIME) answer correctly on the same extract store. No `.store.jsonl` dump on these older canaries (feature landed with the `#f0` commit).

**Evidence.** Manifests `git_sha=714df8a`; writer sha `334567564fa3e663`×3; A22 ids `['s001#f0','s002#f1',…]`; proxies labelled.

**Why it matters.** Does not falsify the CRUD id fix. Blocks only an over-claim that “all G8 canaries were re-proven on `8faab60`.”

**Confidence.** High.

**How to verify or refute.** `jq .git_sha` on manifests; confirm arch YAML `write: B-EXTRACT`.

**Fix direction.** Optional re-canary A22 after A19 if graph-over-CRUD is ever wired; otherwise leave until debug8. Keep PROXY labels.

### #5 A18 CRUD parse fails / one transport error within brief 10% bar; truncation gone - NOTE
**What's wrong / observation.** A18: `writer_parse_fail=3/72≈4.2%`, one `finish_reason=error`, **zero** `finish_reason=length`, `writer_truncated=0`. A19: `1/72≈1.4%`, all `stop`. Brief G8: parse failures ≤10%; `finish_reason=length=0`. Pre-fix truncation stop is cleared. A18 `real_calls=54` vs `estimated_calls=76` (within 0.5×–1.5×); A19 `real_calls=6` with `cache_hits.write=68` (warm) — estimate look skew is cache, not silent skip of judge/reader.

**Evidence.** `metrics.json` + `writer.jsonl` finish_reason counters as above.

**Confidence.** High.

**How to verify or refute.** `jq -r .finish_reason writer.jsonl | sort | uniq -c` — any `length` refutes “truncation fixed.”

**Fix direction.** None required for smoke accept; optional gate on `writer_truncated>0` remains good hygiene from the earlier audit.

## What I could not check
- **debug8 / pin / Keep artifacts** — intentionally absent per decision; risk if someone promotes these canaries anyway.
- **Full store dumps for A21/A22/A23/A26** — only assembled top-k `items/*.jsonl`; residual risk of hidden store bugs on those arms is low for `#f0` (they are extract writers) but unaudited at store-dump depth.
- **Whether A19 validity meta (`valid_to`) is persisted** — dump schema is `{item_id,session_id,value,kind}` only; cannot see meta intervals in the artifact even if set in memory.
- **Re-score / second seed** — readonly; n=1 ranking variance for #1 unquantified.
- **Live data file bytes** — gitignored; relied on manifest `data_sha256=d6f21ea9…` equality across arms.

## Ambiguities and questions
1. **“Accept G8 canary smoke” = validate `#f0` fix vs declare G8 group smoke green?**  
   - Reading A (adopted for verdict): accept evidence that the `#f0` overwrite is fixed; proceed past that ADJUST cycle; still no pin/Keep/debug8. → TRUSTWORTHY WITH CAVEATS.  
   - Reading B: every G8 arch attributable on canary. → would be NOT TRUSTWORTHY because of A21 (#2).  
   Executor/human should state which reading when dispositioning.
2. **A18/A19 answer string equals closed-book abstain phrasing on this qid** — on n=1 vs A04’s debug8 vector the gate does not fire A04-identity; on debug8 it might. Who decides whether canary abstain≡A04-string is a stop foreshadow: executor at debug8 time.

## Outside the inventory
- Prior G8 gates `G8-20261030_{154756,155813,161831}.json` (same issue shape as 164338 for the latest two).
- Pre-fix A18 runs `160736` / `160004` / `154126` (useful contrast; `160736` shows `#f0`-only top-k / 61 items).
- G9 re-canaries A43=`20261030_164305`, A44=`20261030_164318` on same `#f0` HEAD (out of G8 scope; noted because fix_plan ties them to the same fix).
- Workspace HEAD `916d813` is one commit past run `git_sha` `8faab60` (re-canary + gate commit); runs themselves record `8faab60`.

## What I checked and found clean
- Counts: 1 prediction row per named canary; `n=n_scored=1`; `n_errors=0`.
- Models pinned on every row: reader `nvidia/nemotron-3.5-super-vl:free`, judge `poolside/laguna-s-2.1:free`; `fallback_used=false`; `setting=s`; `mode=real`.
- `#f0` unique-id fix: A18/A19 `.store.jsonl` unique ids = row count; multi-`#fN` per session; Sophia retained; code path `_next_fact_suffix` + `start_index` in `lme/write.py`; unit test `test_crud_add_ops_get_unique_fact_ids` present.
- No `finish_reason=length` on any G8 canary writer row in the audited set; `writer_truncated=0` on A18/A19.
- Writer parse-fail rates under 10%; non-empty stores (`writer_items` 574/575/575…).
- No T05 first-k `s000..s004` retrieval pattern.
- PROXY labels present for hash-dense and graph-no-walk; A26 unlabelled with empty proxy list.
- Same `data_sha256` / `data_version=cleaned-2025-09` across arms.
- A18≠A15 on answer and retrieval (CRUD changed something vs parent extract).
- A23≠A22 and A26≠A16 on retrieval (store/query components move).
- `items/<qid>.jsonl` now carries `store_item_ids` matching store dump length (A18/A19).
- Catalogue items N/A or clean for this scope: train/test leakage, judge drift across these runs, unfair budget vs parent for the `#f0` claim, cherry-picked examples (all six arms read).

---

Verdict: **TRUSTWORTHY WITH CAVEATS** — accept `#f0`-fix canary evidence; do not pin / Keep / debug8 yet.  
Blocking: None (for this decision).  
Report path: returned in final message (readonly); executor saves verbatim to `spec/stages/s02-debug-gate-s/audits/2026-10-30-audit-experiment-results-G8.md`.
