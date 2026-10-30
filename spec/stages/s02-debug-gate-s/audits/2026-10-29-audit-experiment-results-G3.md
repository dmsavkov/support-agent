sha256: 5c36abe747acda00371c0ae477cf10867cb8dd0022a1faf5fd4d3fa9a8cf5bee
auditor model = Composer (cloud Task inherit)
source: Audit G3–G4 pinned runs (bc-38b87837-be9e-5e07-82e7-45849fcaa56f)

# audit-experiment-results audit - s02-debug-gate-s - 2026-10-29

Snapshot: handoff commit `29d705f`; pinned run `git_sha` `2a9eec35cf93caece39196e743e71e5e0f7a5b38` on all G3/G4 + A07 folders below; pin file `results/lme/gate_s02.json`; invariant artifacts present: `results/lme/_gate/fake-*.json`, `results/lme/_gate/all-20261029_201543.json` (no `G3-*` / `G4-*` group files).  
Pinned runs: G3 A11=`20261029_161017`, A12=`20261029_161057`, A17=`20261029_161158`, A25=`20261029_161249`; G4 A27=`20261029_161337`, A28=`20261029_162541`, A29=`20261029_161609`, A30=`20261029_161720`, A31=`20261029_161830`; parent A07=`20261029_160637`.  
Purpose: Can these results be trusted as evidence that G3–G4 arches are valid and attributable on debug8/S? | Decision it feeds: may the executor log G3–G4 and continue after budget reset

## Verdict
**NOT TRUSTWORTHY** - G3 and G4 cannot both be logged as fully attributable gate results; A25 is an unlabelled hash-dense PROXY, and A28’s retrieval is still identical to A07 (brief stop trigger / residual T09).

n per arm is 8 in / 8 out / 0 excluded for every pinned arch. Headline deltas on n=8 are not the claim (attribution is). PROXY: dense=`hash256` is used by every hybrid arch; A25’s manifest incorrectly lists `proxies: []` while running `C-TIERS` → hybrid hash retrieve.

Most of G3 (A11, A12, A17) and most of G4 (A27, A29, A30, A31) look real: correct models/setting, complete rows, non-null query plans where required, retrieval/answer vectors that move vs parents. Two arches break the stage goal (“component under test really ran **and changed something**” / labelled stand-ins). `scripts/check_gate.py` does not catch either failure mode as currently written, so a green gate here is not sufficient evidence.

Blocking, in order of impact:
1. A25 empty `proxies` while using hash dense via `C-TIERS` (#1)
2. A28 retrieval identical to parent A07 on all 8 despite D-TIME plan (#2)

---

## G3 — Units, store-all (A11, A12, A17, A25)

### Summary table (pinned)

| Arch | Parent | Acc | Recall@k mean (non-abs) | real/est calls | proxies | vs parent |
|---|---|---|---|---|---|---|
| A07 (ref) | A05 | 5/8 | 0.786 | 16/16 | dense=hash256 | — |
| A11 | A07 | 5/8 | 0.786 | 16/16 | dense=hash256 | round `#r` ids; retrieval ≠ A07 |
| A12 | A11 | 3/8 | 1.000 | 16/16 | dense=hash256 | turn `#t` ids; retrieval ≠ A11 |
| A17 | A11 | 5/8 | 0.786 | 16/16 | dense=hash256 | same item *set* as A11, chrono reorder; answers nearly A11 |
| A25 | A11 | 5/8 | 0.738 | 16/16 | **[]** | tiers; every q starts with `s000#r0..r2` |

Expected (brief): recall ≥ A07’s; answer vector ≠ parent; stop if identical retrieval to parent. A11/A17 meet recall=A07; A12 exceeds; A25 is below A07 (0.738) but parent-comparison stop is vs A11, and A25 retrieval ≠ A11.

### G3 Issues

### #1 A25 manifest `proxies: []` while `C-TIERS` uses hash dense - BLOCKING
**What's wrong.** A25 is a hybrid/tiers retriever that instantiates `_hash_embed`, but the pinned manifest reports no PROXY labels. Inventory and brief treat unlabelled hash dense as unacceptable.

**Evidence.**
- Resolved config `results/lme/A25/20261029_161249/config.yaml`: `store: C-TIERS`, `tiers: true`, `rank: E-RRF`.
- Manifest: `"proxies": []` (empty list, not missing key).
- Sibling hybrid runs (A11/A12/A17/A07) all have `"proxies": ["dense=hash256"]`.
- Code path: `lme/pipeline.py` `store == "C-TIERS"` → `retrieve(..., store="C-HYBRID", ...)`; `proxies_for` *currently* includes `C-TIERS` → `dense=hash256`, but this run’s manifest does not.
- Gate hole: `scripts/check_gate.py` only flags `proxies is None` for stores matching `C-DENSE|C-HYBRID|E-RERANK|C-GRAPH` — not `C-TIERS`, and not `proxies == []`. `results/lme/_gate/all-20261029_201543.json` lists no A25 issue.

**Why it matters for the goal.** Must-have / intent: stand-ins must be labelled. Logging A25 without PROXY would repeat the stage-2 failure mode the brief forbids. Severity raised to BLOCKING by the decision (log + continue).

**How it arises.** Manifest writer calls `proxies_for(methods)` (`lme/runner.py`). Either the run-time `proxies_for` omitted `C-TIERS`, or an empty list was written despite `store=C-TIERS` in the resolved config. Gate then misses empty lists and misses `C-TIERS`.

**Confidence.** High on the unlabelled-PROXY fact (manifest vs config vs retrieve path). Medium on the exact historical cause of the empty list.

**How to verify or refute.** Recompute `proxies_for` on A25’s resolved `methods`; compare to manifest. Confirm `ItemIndex` dense path runs for A25. If manifest had `dense=hash256`, this issue is wrong.

**Fix direction.** Relabel (or rerun) so A25 manifest lists `dense=hash256`; extend gate to treat `proxies == []` + `C-TIERS`/`C-HYBRID` as fail.

### #2 (G3 NOTE) A25 “core” is positional first-3 items (`s000#r*`) - NOTE
**What's wrong.** Every A25 question’s `retrieved_item_ids` begins with `s000#r0`, `s000#r1`, `s000#r2`. That matches `core = items[:3]` in `lme/pipeline.py`, not the old T05 “empty → first-k” fallback (`retrieval_empty` is false; non-core ranks still appear).

**Evidence.** All 8 rows in `results/lme/A25/20261029_161249/predictions.jsonl` start with those three ids; remaining slots are hybrid hits (e.g. `s008#r1`, …).

**Why it matters.** Attribution of *some* tiers behavior is real (differs from A11). Interpreting it as preference-aware “core vs archival” would be wrong — it is chronological head packing. Does not alone block logging if PROXY is fixed and notes say so.

**Confidence.** High.

**How to verify.** Diff A25 vs A11 retrieved ids; read `pipeline.py` tiers branch.

**Fix direction.** Note in ledger; later redesign core selection if the method card requires it.

### G3 arches found clean (attribution)
- **A11:** unit `A-ROUND` with `#r` item ids; retrieval ≠ A07 on every question; models pinned; n=8/8; recall=A07.
- **A12:** unit `A-TURN` with `#t` ids; retrieval ≠ A11; recall 1.0; lower accuracy is reading/abstain pattern with turns, not empty outputs.
- **A17:** `order: chrono` vs A11 `relevance`; same round-id multiset as A11 but different order in `reader_context_ids` / retrieved lists; answer text differs at least on `0a995998` (`1 item` vs `1`).

---

## G4 — Query (A27–A31)

### Summary table (pinned)

| Arch | Query | Acc | Recall | real/est | cache query hits | query plans ≥6/8 | retrieval vs A07 |
|---|---|---|---|---|---|---|---|
| A27 | D-REWRITE | 5/8 | 0.786 | 24/24 | 0 | 8/8 | differs (≥1 q) |
| A28 | D-TIME | 5/8 | 0.786 | **16/24** | **8** | 8/8; temporal date_range set | **identical all 8** |
| A29 | D-HYDE | 6/8 | 1.000 | 24/24 | 0 | 8/8 | differs |
| A30 | D-DECOMP | 6/8 | 0.929 | 24/24 | 0 | 8/8 multi-query | differs |
| A31 | D-MULTI | 6/8 | 1.000 | 24/24 | 0 | 8/8 multi-query | differs |

Expected (brief): non-null query plan on ≥6/8; retrieval differs from A07 on ≥1; D-TIME gives a date range on temporal item; stop if null plans or **retrieval identical to A07**.

### G4 Issues

### #2 A28 D-TIME retrieval identical to A07 on all 8 - BLOCKING
**What's wrong.** The pinned A28 answer+retrieval vectors match A07. The time filter did not change what was retrieved. Brief G4 stop trigger: “retrieval identical to A07”. HANDOFF T09 acceptance still unmet for this pin (`FakeLLM`/real plan must change `retrieved_item_ids` on `370a8ff4`).

**Evidence.**
- A07 `retrieved_item_ids` for all 8 questions equal A28 pinned (e.g. `3d86fd0a`: `s008,s039,s043,s026,s006`; `370a8ff4`: `s036,s045,s021,s044,s011`; same through `0a995998`).
- Answers/judge labels match A07 (5/8, same abstentions).
- Pinned `query.jsonl` has temporal plan `370a8ff4` → `date_range: ["2023-06-17","2023-10-15"]` (120-day heuristic window ending at question date). Other qids have `[null,null]`.
- Prior cold run `A28/20261029_161427` had `real_calls=24`, `cache_hits.query=0`, and **null** `date_range` on `370a8ff4` too; pinned `20261029_162541` is a warm rerun (`cache_hits.query=8`, `real_calls=16`).
- Gate exempts D-TIME from identical-to-parent failure (`check_gate.py`: `if query == "D-TIME": pass`), so `all-20261029_201543.json` reports no A28 issue despite identical retrieval.

**Why it matters for the goal.** Intent: attribution over accuracy; an arch equal to its parent with no explanation is unacceptable. A date_range field alone is not “the filter changed retrieval.” Logging A28 as a confirmed D-TIME result would be false method evidence. Severity BLOCKING for the log/continue decision (brief stop trigger).

**How it arises.** Query path runs and (on the pin) materializes a wide window; `retrieve.py` filters only when `any(plan.date_range)`, but the A07 top-5 for these items already lie inside that window (or filter is otherwise a no-op), so fused top-k is unchanged.

**Confidence.** High on identical retrieval/answers. High that this violates the brief stop condition. Medium on whether a tighter date_range would move ids (T09 acceptance implies it can).

**How to verify or refute.**
```bash
# should print 8/8 identical if finding holds
python - <<'PY'
import json
from pathlib import Path
def ret(p):
    return [tuple(json.loads(l)["retrieved_item_ids"]) for l in Path(p).read_text().splitlines() if l.strip()]
a=ret("results/lme/A07/20261029_160637/predictions.jsonl")
b=ret("results/lme/A28/20261029_162541/predictions.jsonl")
print(sum(x==y for x,y in zip(a,b)), len(a))
PY
```
If that count is &lt;8, refute. For effect: inject a narrow FakeLLM `date_range` and check `370a8ff4` ids move.

**Fix direction.** Do not log A28 as a positive D-TIME method finding. Either fix filter/window until retrieval differs on ≥1 item (prefer temporal), or mark arch attribution-failed / T09 open and exclude from “valid gate” rows. Align `check_gate` with the brief (D-TIME must differ retrieval **or** be explicitly waived by human).

### #3 A28 pin is warm-cache query replay - MAJOR
**What's wrong.** The pin is not the cold query run. Call accounting and plan content depend on cache replay of an earlier (possibly pre-heuristic) query generation.

**Evidence.** Manifest `cache_hits.query=8`, `real_calls=16` vs `estimated_calls=24`. Cold folder `20261029_161427` has null temporal `date_range`; middle `20261029_162405` also null in `query.jsonl`; pin `162541` shows non-null temporal range with full query cache hits.

**Why it matters.** Cold-cache invariant (0.5×–1.5× on cold; `cache_hits.write==0` after bump) is weakened for the query role. Combined with #2, confidence that “this pin is the attributable D-TIME attempt” drops. Severity MAJOR (not sole blocker because #2 already blocks; decision raised urgency to fix before log).

**Confidence.** High on warm cache; medium on cache-key/heuristic interaction explaining null→non-null across folders.

**How to verify.** Diff the three A28 `query.jsonl` files and cache entries under `cache/llm/s/v2/query/` for A28 keys; pin the cold run after a cache-version bump if re-running.

**Fix direction.** Pin a cold successful A28 after cache invalidation; require retrieval≠A07 before logging.

### #4 `query.jsonl` omits HyDE texts - MINOR
**What's wrong.** A29 `query.jsonl` only logs `queries` (raw question strings) and `date_range`; `hyde_texts` are not written, so HyDE content is not directly inspectable from the inventory artifact.

**Evidence.** `lme/pipeline.py` builds `query_plan` with only `queries` and `date_range`. A29 still has `real_calls=24` and retrieval ≠ A07 (e.g. preference item retrieves `s024,s034,...` and answers instead of abstaining), so the component likely ran.

**Why it matters.** Observability gap for falsifying HyDE; not enough alone to block given retrieval movement + call counts.

**Fix direction.** Log `hyde_texts` in `query.jsonl`.

### G4 arches found clean (attribution)
- **A27:** rewrite queries present; retrieval differs on multiple items (e.g. `70b3e69b`, `a89d7624`, `370a8ff4`); 24/24 calls; PROXY labelled.
- **A29:** 24/24 calls; retrieval and answers differ from A07 (preference item correct vs A07 abstain); PROXY labelled.
- **A30:** multi-query plans with several strings per qid; retrieval differs; 24/24.
- **A31:** multi-query plans; retrieval differs (incl. temporal answer `12 weeks` vs A07 abstain); 24/24.

---

## Cross-cutting Issues

### #5 No per-group `_gate/G3-*` or `G4-*` artifacts; all-gate false-passes A25/A28 - MAJOR
**What's wrong.** Inventory expects `results/lme/_gate/<group>-*.json`. Only fakes plus `all-20261029_201543.json` exist. That all-run reports `ok: false` only for later/other arches; **no G3/G4 issues**, because gate logic skips A28 identical-retrieval and misses A25 empty proxies.

**Evidence.** Glob of `results/lme/_gate/` ; issue list in `all-20261029_201543.json` (A13–A46 problems, nothing for A11–A12/A17/A25/A27–A31). `fix_plan.md` claims “`check_gate` OK for G1–G4” — true under current gate code, false under brief expected values.

**Why it matters.** Executor could treat green gate as license to log; that would ship #1 and #2. Severity MAJOR for process trust; the substantive blockers are #1–#2.

**Fix direction.** Save group gate JSONs; tighten checks to match brief (retrieval≠parent for D-TIME; proxies nonempty for `C-TIERS`).

### #6 Snapshot / git_sha mismatch - MINOR
**What's wrong.** Handoff snapshot cites commit `29d705f`; every pinned G3/G4 manifest records `git_sha` `2a9eec35…`. Branch tip observed elsewhere differs again. Reproducibility is weakened.

**Evidence.** Manifests quoted above; handoff text.

**Fix direction.** Record the run `git_sha` in EXPERIMENTS rows; pin audits to that sha.

---

## What I could not check
- **Shell/jq bootstrap CIs / md5 mass diffs:** Ask-mode blocked shell; comparisons done by reading JSONL/manifests directly. Risk: transcription error on a single id — refute with the python snippet in #2.
- **Raw LLM cache bodies** under `cache/llm/s/v2/query/` for A28 (why null vs dated plans across runs). Risk: mis-explain warm-cache story; does not change identical-retrieval fact.
- **Human–judge agreement** on preference wins (A29/A30/A31). Risk: judge leniency (known ±2/8); does not restore A28 attribution.
- **Data files** `data/longmemeval_s_cleaned.json` (gitignored); relied on manifest `data_sha256` `d6f21ea9…` shared across pins.
- **Live `check_gate.py --group G3/G4` stdout** for this pin set; inferred from code + `all-*.json`.

## Ambiguities and questions
1. **D-TIME success criterion:** Gate accepts “non-null temporal `date_range`” even if retrieval equals A07; brief stop says identical retrieval. If human waives retrieval movement when the plan is non-null, #2 becomes MAJOR documentation — still must not be logged as “D-TIME helped.” Who decides: human/brief owner.
2. **A25 logging with PROXY only:** If executor only patches the label without rerun, is that enough? Auditor: yes for PROXY honesty; still note positional core (#2 G3 NOTE).
3. **Partial log:** May A11/A12/A17 and A27/A29/A30/A31 be logged while holding A25/A28? Compatible with stage rules if rows are honest and A25/A28 marked not-yet-attributable — executor/human.

## Outside the inventory
- Extra A28 runs `20261029_161427`, `20261029_162405` (and older 10-28 folders) — matter for cache/plan archaeology (#3).
- `results/lme/_gate/all-20261029_201543.json` — matters as the only real invariant dump; shows gate/brief divergence.
- Pin file also contains A32/A33 (G5 started) — out of scope except as context that budget continued past G4.

## What I checked and found clean
- All pinned G3/G4 (+A07): `status=success`, `mode=real`, `setting=s`, `n_questions=8`, question ids = `sets/debug8.json` order.
- Row counts: 8 predictions each; `n_errors=0`; `fallback_used=false`; reader/judge models match `configs/base.yaml` on every sampled row.
- No empty `retrieved_item_ids`; no `retrieval_empty` true on these pins.
- Abstain rate on non-`_abs` items &lt; 100% for all G3/G4 pins.
- A11/A12/A17/A27/A29/A30/A31: answer and/or retrieval vectors differ from declared parents; query arches (except A28 effect) have non-null plans on 8/8.
- Shared `data_sha256`, `judge_prompt` hash, prompt version `v1` across compared arms.
- Doubtful gold `370a8ff4` / `0a995998` often wrong/abstained — not used as sole method evidence.
- Small-n ranking not claimed; validity/attribution is the bar applied.

---

**Verdict line:** NOT TRUSTWORTHY  
**Blocking:** (1) A25 unlabelled PROXY (`proxies: []` with `C-TIERS`/hash dense); (2) A28 retrieval identical to A07 (brief G4 stop / residual T09)  
**Report path:** return-only (Ask/read-only); executor should save verbatim to `spec/stages/s02-debug-gate-s/audits/2026-10-29-audit-experiment-results-G3-G4.md`
