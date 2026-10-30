sha256: f3a0ace27258f9c35092a524cf1d83cbee54845693f782221703e68ac2d1e1f9
auditor model = Composer (Task inherit)
source: G8 canary audit-trajectory (bc-45a6bc8d-de46-52b5-9207-7a08e9bff011)

# audit-trajectory audit - s02-debug-gate-s - 2026-10-30

Snapshot: commit `e29cd2d29e81a671510e1a7156c8c8455254115d` (branch `cursor/s02-validity-g59-3637`); plan freeze `b7a7a41` — `git diff b7a7a41 -- spec/stages/s02-debug-gate-s/plan.md` empty; pin file `results/lme/gate_s02.json` still G1–G6 only (sha256 `0b209a3d605be6d105436b4f79df58b0864db3e25f438da5fc56899a960e4cda`); invariant `results/lme/_gate/G8-20261030_161831.json` (sha256 `e4db68ebb2f0fc1e3f4252b644a54c615799e039d9121f6ebc7c3d7d876a509b`, `ok:false`, `canary:true`); G9 gate `results/lme/_gate/G9-20261030_161831.json` (sha256 `45c1b514e02b433aa7ff3b0b8b9f68ece357fa2cf93060a7f97e27dd95e7cf6a`); post-fix G8 canaries A18=`20261030_160736`, A19=`20261030_161253`, A21=`20261030_154406`, A22=`20261030_154419`, A23=`20261030_154425`, A26=`20261030_154433`; G9 canaries A42=`154800`, A43=`161308`, A44=`161818`, A45=`155106`, A46=`155117`; budget `cache/budget_day.json` `{day:2026-10-30,count:408}` (sha256 `a3f9c014988867e83647d83b7528d4892364c0e5226007d3ba152bbade5532e1`); cache `cache/llm/s/v2/` write=184 query=46; experiment audit `audits/2026-10-30-audit-experiment-results-G8.md` (post-fix). Auditor model = Composer (Task inherit).

Purpose: Given everything executed so far in this stage, should the executor continue as is, adjust, or step back? | Decision it feeds: CONTINUE to G9 canary audit loop, ADJUST, or STEP BACK?

Handoff note: pointers named post-fix TRUSTWORTHY WITH CAVEATS, G7 ADJUST(a) executed, and “CONTINUE to G9.” Those labels were treated as claims to check, not as evidence. Raw manifests/metrics/writer.jsonl/predictions/prompts/gates/budget/git and `apply_crud` / `facts_to_items` source were read first; `plan.md` / `fix_plan.md` / prior audits last.

## Verdict
**ADJUST** — truncation and one-shot consolidate clobber are fixed (G7 ADJUST(a) did its job), and the human canaries-only / no-debug8-full runbook is still the right cost control, but post-fix B-CRUD still does not produce an attributable memory store: sequential `ADD` ops all mint `session#f0` and overwrite each other, so the Sophia evidence fact is written in the LLM ops then discarded before retrieval. That is a harness bug, not an n=1 “dense miss.” Do **not** CONTINUE into the G9 experiment-audit loop as if G8 canary smoke were cleared for ladder progress. Do **not** STEP BACK the stage: extract writers, non-CRUD G8 arms, budget headroom (542/950), and the per-session CRUD direction remain sound.

Re-check after the `#f0` overwrite is fixed and A18/A19 (and CRUD-dependent A43/A44, then A22/A46 if they share the write path) are re-canaried; or immediately if another `finish_reason=length` appears; or before any G7–G9 debug8 full / pin / EXPERIMENTS Keep.

Blocking, in order of impact:
1. None that force STEP BACK on the stage.
(ADJUST drivers are MAJOR #1–#3 below; #1 is BLOCKING for the CONTINUE-to-G9 decision.)

### Alternatives (required for ADJUST)

**(a) Pause G9 audit paperwork as “group cleared”; fix `apply_crud` item-id assignment; invalidate/ignore stale CRUD write-cache rows; re-canary A18/A19 then A43/A44; re-gate G8/G9; then resume G8 trajectory dispositions → G9 experiment audit.**  
Tradeoff: ~55–80 real calls if extract stays warm and only CRUD re-runs (A18 already burned 55 on post-fix); answers whether CRUD can keep multi-fact sessions; delays PR #11 merge paperwork by one fix cycle. **Recommend (a).**

**(b) Run G9 experiment audit now with CRUD `#f0` overwrite called out as open harness debt; fix before any further CRUD re-canary or merge claim that G8 is “smoke green.”**  
Tradeoff: 0 calls; finishes the unpaid G9 audit slot; risk of rubber-stamping a second group whose CRUD parents are still structurally broken, repeating the G7→G8 “audit while red” pattern.

**(c) STEP BACK / re-plan B-CRUD (new method card, drop validity stack until extract+CRUD id semantics are redesigned).**  
Tradeoff: largest process cost; unnecessary if a session-local counter or batched `facts_to_items(all_ADDs)` fixes the collision; only warranted if (a) fails after one named harness attempt.

## Issues

### #1 Post-fix B-CRUD still destroys multi-fact sessions via `#f0` overwrite - MAJOR (BLOCKING for CONTINUE→G9)
**What's wrong.** Per-session CRUD stopped truncation and the mid-fix “store size 1 under `sessions[-1]`” clobber, but `apply_crud` still applies each `ADD` as `facts_to_items([fact], …)`, and `facts_to_items` always assigns `item_id = f"{session.session_id}#f{index}"` with `index` inside the *passed list*. Every single-fact ADD therefore becomes `sXXX#f0`, and `by_id[item.item_id] = item` keeps only the **last** ADD per session. On the canary evidence session this deletes the Sophia fact after the model correctly emitted it.

**Evidence.**
- Code: `lme/write.py` `apply_crud` ADD branch calls `facts_to_items([fact], …)`; `lme/units.py` lines 148–164 mint `#f{index}` from that one-element list → always `#f0`.
- A18=`20261030_160736`: evidence `answer_19c24c11` remaps to `s008` (history index 8). CRUD call `#8` is the nonempty-session slot for `s008` (16 extract facts). Ops include Sophia at ADD index 2 of 16 (`NOT_LAST`); last ADD text is `Follow-up action for Alex: Thank him for podcast recommendations…`. Metrics `writer_items=61`, `writer_truncated=0`, 566 ADD / 0 DELETE across 52 parsed CRUD calls — consistent with ~1 survivor per session plus one parse-fail fallback appending a full extract (~61).
- Reader context (`prompts.md`) shows only unrelated `#f0` filler; prediction `recall_at_k=0.0`, abstain string, gate line `A18: abstain rate 100% on non-abs`.
- A43=`20261030_161308` (post-fix): retrieves `s008#f0` so `recall_at_k=1.0`, but still abstains — recall hit the evidence *session id* while the surviving fact text is not Sophia. That falsifies “dense miss of a present fact” as the sole explanation.
- Prior experiment audit #1 said Sophia was “written” and blamed hash-dense ranking; its own “What I could not check” noted no full store dump. The overwrite mechanism answers that gap: the fact is in the CRUD *response*, not in the final `by_id` store.

**Why it matters for the goal.** Stage goal is valid, attributable results; brief G7/G8 stop on empty/truncated writers and “component under test really ran and changed something.” CRUD *runs* (53 calls) but the store is not a faithful CRUD memory — it is “last ADD per session.” Accepting G8 smoke and moving to G9 audit loop would advance the ladder on a still-broken writer family (A18→A19→A22→A23/A46 and G9 A43/A44). Decision-it-feeds raised this to **BLOCKING for CONTINUE**; for the stage as a whole it remains a fixable harness ADJUST (not STEP BACK).

**How it arises.** Per-session CRUD fixed the consolidate prompt size and the chunked-under-last-session id clobber, but left the per-op `facts_to_items([one])` path that recreates a milder clobber inside each session.

**Confidence.** High on mechanism and on Sophia being overwritten on A18. Medium-high that A43’s `s008#f0` is likewise a non-Sophia survivor (recall+abstain pattern matches; A43 prompt dump for that id was not separately re-parsed here).

**How to verify or refute.**
```bash
python3 - <<'PY'
from lme.units import facts_to_items
from lme.types import Session
# after fixing Session construction for your dates helper:
# assert facts_to_items([{"text":"a"}], s, "o")[0].item_id == facts_to_items([{"text":"b"}], s, "o")[0].item_id
import json
from pathlib import Path
ops=json.loads([json.loads(l) for l in Path("results/lme/A18/20261030_160736/writer.jsonl") if json.loads(l).get("method")=="crud"][8]["text"])["ops"]
adds=[o for o in ops if str(o.get("op","")).upper()=="ADD"]
print(next(i for i,o in enumerate(adds) if "User met Sophia" in o["text"]), "of", len(adds)-1, "last=", adds[-1]["text"][:80])
PY
```
Refute if a post-fix run dumps the full store (not just assembled top-k in `items/*.jsonl`) and shows multiple `#fN` under `s008` including the Sophia text.

**Fix direction.** In `apply_crud`, either (1) collect all successful ADDs for the session and call `facts_to_items` once, or (2) allocate `#fN` with a session-local counter / max existing suffix + 1. Then re-canary A18/A19 (and A43/A44). Do not treat current `writer_items=61` as “healthy multi-fact store.”

### #2 A21 reflect still non-attributable; A22/A23/A26 never re-canaried on post-CRUD HEAD - MAJOR
**What's wrong.** A21’s component under test still fails: one `reflect` call, `parse_ok=false` (unquoted JSON strings), store unchanged vs parent A15, gate `answer+retrieval identical to parent A15`. Separately, A22/A23/A26 remain on git `714df8a` with `estimated_calls≈21` and `writer_items=575` — pre-`53fc043` canaries. A22’s parent is A19; its canary never exercised post-fix CRUD→graph.

**Evidence.** A21=`154406` writer last row `method=reflect`, text starts `{"notes": [{"text": Verbatim transcripts…` (invalid JSON); predictions match A15=`134246` on answer and `retrieved_item_ids`. A22/A23/A26 manifests `git_sha=714df8a3…`. G8 gate still lists A21≡A15 and A22≡A19 (both abstain on n=1).

**Why it matters for the goal.** Even if #1 is fixed, “G8 group canary loop done” is incomplete while the reflect arch is a known no-op and the graph child was never re-smoked on the fixed writer. Experiment audit accepted this as pin/log debt; for trajectory, carrying that debt *plus* #1 into G9 paperwork is how invalid families get normalized.

**How it arises.** Reflect prompt/parse fragility (pre-existing); executor re-canaried only CRUD arches after ADJUST(a), which was correct for truncation but left the rest of G8 on the old snapshot.

**Confidence.** High.

**How to verify or refute.** Diff A21 vs A15 predictions; check A22 `manifest.git_sha` and `estimated_calls`. Refute if a newer A21 shows `reflect parse_ok=true` and retrieval≠A15, and A22 exists on `53fc043+` with per-session CRUD call counts.

**Fix direction.** After #1, optional small A21 re-canary with stricter JSON / repair; re-canary A22 (and A46) once A19 store semantics are honest. Do not block the `#f0` fix on A21.

### #3 `items/<qid>.jsonl` logs assembled top-k, not the writer store — hides #1 - MAJOR
**What's wrong.** Runner writes `item_ids` from `pipe.assembled.item_ids` (retrieved/assembled) but `n_items` from `pipe.write_stats.items_out` (full store). A18 file is literally 10 retrieved ids with `"n_items": 61`. Auditors (and the post-fix experiment audit) cannot see whether Sophia survived without re-running, which is how “dense miss” became the headline instead of overwrite.

**Evidence.** `lme/runner.py` ~171–173; A18 `items/3d86fd0a.jsonl` sha256 prefix `473f60f9…` content as above.

**Why it matters for the goal.** Must-have audits depend on raw artifacts. A misleading items file systematically under-powers experiment-results and trajectory checks on writers.

**How it arises.** Logging assembled context as if it were the store, while borrowing `items_out` for the count field.

**Confidence.** High.

**How to verify or refute.** Read `runner.py` and any `items/*.jsonl` where `len(item_ids) != n_items`.

**Fix direction.** Persist full store ids (and ideally values or a store.jsonl) separately from assembled retrieval; keep `n_items == len(store_ids)`.

### #4 G9 canaries already show the same CRUD failure mode — continuing the audit loop without #1 repeats G7 process debt - MAJOR
**What's wrong.** G9 A43/A44 were re-canaried after per-session CRUD (`161308`/`161818`, git `53fc043`) and still gate-red on abstain; A43 has recall@1 with abstain (see #1). G9 canaries were originally launched ahead of G7/G8 audits (G7 trajectory #2); fix_plan now queues G9 experiment audit next. Auditing G9 “as the next CONTINUE step” without fixing #1 recreates inverted-order process debt: paperwork on a known broken family.

**Evidence.** `G9-20261030_161831.json` issues list A43/A44/A46 abstain; A43 metrics `writer_items=53`, `real_calls=46`, `recall_mean_non_abs=1.0`, `n_abstained=1`. fix_plan open item: `G8 trajectory → G9 experiment audit → … → PR merge`.

**Why it matters for the goal.** Orchestration: trajectory after experiment audit decides continue/adjust/step back. CONTINUE here would mean “G9 audit loop as planned.” That plan is only safe if G8 CRUD smoke is actually attributable.

**How it arises.** Eager canary pipelining + accepting post-fix smoke on truncation-only criteria.

**Confidence.** High that G9 CRUD arches are not yet valid smoke; medium that a G9 experiment audit *could* still be useful if explicitly scoped as “map debt, do not clear group.”

**How to verify or refute.** Same as #1 on A43 writer CRUD for `s008`. Refute if post-`#f0`-fix A43 answers the canary with non-abstain and multi-`#fN` store.

**Fix direction.** Prefer alternative (a). If choosing (b), the G9 audit handoff must say the decision is “document debt,” not “may start next / merge.”

### #5 Efficiency: three A18 canaries and 100 G8 real calls for one still-broken writer - MINOR
**What's wrong.** A18 alone: `154126` (3) → `160004` (25, items=1) → `160736` (55). G8 canary real_calls sum ≈100; day budget 408/950. The mid-fix `160004` items=1 was a predictable consolidate design bug caught only after spend.

**Evidence.** Manifests above; `budget_day.json` count=408.

**Why it matters for the goal.** Brief ~640 est for G8 fulls; canary discipline is right, but each CRUD harness miss costs a cold ~50-call canary. Remaining 542 fits one more A18-class re-canary, not sloppy retries.

**How it arises.** Iterate-on-canary without a store dump / unit test for multi-ADD id uniqueness.

**Confidence.** High on counts; low that this alone changes the verdict.

**How to verify or refute.** Sum `real_calls` on the listed run ids.

**Fix direction.** Add a cheap offline unit test: two ADDs in one `apply_crud` → two distinct item ids. Re-canary once after #1.

### #6 Assumptions under strain - NOTE
**What's wrong.** Plan/fix assumptions weakened by results: (1) “per-session CRUD ⇒ attributable writer store” — false until #1 fixed; (2) “gate abstain on n=1 is only noise” — true for closed-book string matching, false when abstain is caused by a destroyed evidence fact; (3) “dense=hash256 explains A18 miss” — incomplete; (4) “G8 post-fix smoke acceptance ⇒ CONTINUE to G9” — premature for trajectory.

**Evidence.** Issues #1–#4; experiment audit reading (B) whole-group smoke; gate `ok:false` still.

**Why it matters for the goal.** Trajectories exist to catch when execution still answers the wrong question (truncation fixed ≠ writer validity).

**Confidence.** High.

**How to verify or refute.** After #1 fix, if A18 canary retrieves Sophia and answers non-abstain (or at least keeps Sophia in a dumped store), assumption (1) is restored.

**Fix direction.** Update fix_plan dispositions when #1 is CONFIRMED/REFUTED; do not log EXPERIMENTS Keep for G8 CRUD until then.

## What I could not check
- Full in-memory store values for A18/A43 (only writer ops + assembled `items/` + prompts) — mitigated by #f0 code path + last-ADD evidence; residual risk that some other path re-inserts Sophia (no evidence of that).
- A22/A46 behavior on post-CRUD code — runs absent; risk they still hit old consolidate if somehow re-run on old sha only.
- Whether write-cache keys would replay bad CRUD ops after a code-only fix — need cache-key / version bump check at fix time.
- Live OpenRouter / judge quality — irrelevant to harness overwrite.
- G1–G6 pinned debug8 health — out of G8 trajectory scope; assumed held by prior CONTINUE trajectories.

## Ambiguities and questions
1. **What “CONTINUE to G9 canary audit loop” means:** (A) run G9 `audit-experiment-results` now as paperwork on already-disk canaries, or (B) treat G8 as cleared and G9 as the next group to *accept*. This report blocks (B). (A) is alternative (b) only if the handoff decision line is explicitly “map debt.” Executor/human should pick (a) vs (b).
2. **Canary success bar for writers:** Is “truncation=0 and non-empty `writer_items`” enough for smoke, or must the canary keep the extracted evidence fact through CRUD? Brief intent (attribution, non-empty facts that are really the component’s) favors the stricter bar once a mechanism shows facts are dropped.

## Outside the inventory
- Mid-ladder A18/A19 runs `160004` / `160542` (items=1) documenting the consolidate failure between truncation and per-session fix.
- Older G8 gates `G8-20261030_154756.json`, `G8-20261030_155813.json` (truncation-era).
- G9 post-fix canaries and `G9-20261030_161831.json` (not the decision target, but decisive for “don’t CONTINUE blindly”).
- Pre-CRUD G9 A43=`154806` / A44=`154923` superseded by `161308` / `161818`.
- `audits/2026-10-30-audit-experiment-results-G8-pre-crud-fix.md` historical NOT TRUSTWORTHY copy.
- Stale Oct-28/29 fake/partial folders under each G8 arch (ignored per orchestration “latest real”).

## What I checked and found clean
- `plan.md` frozen since `b7a7a41`.
- Pin file still G1–G6 only; no premature G7–G9 pins.
- Post-fix A18/A19: `writer_truncated=0`, zero `finish_reason=length`, per-session CRUD call shape (19×`batch_extract` + 53×`crud`), models pinned, `setting=s`, `fallback_used=false`.
- Non-CRUD A23/A26 canaries still answer the canary qid correctly with non-empty stores (smoke OK for those arms on their snapshot).
- Proxies labelled (`dense=hash256`, `graph=no-walk`).
- Budget 408/950 leaves room for alternative (a); human no-debug8-full hold still respected on disk.
- G7 ADJUST(a) truncation/gate work is real (pre→post gate lost all truncation issue lines).
- Count reconcile on pointed canaries: n_questions=1, one prediction row, qid `3d86fd0a`.
- Cache roles under `cache/llm/s/v2/` present; A19 warm-CRUD replay of A18 expected under shared write cache.

---

ADJUST — fix CRUD `#f0` overwrite and re-canary CRUD arches before treating G8 as clear for G9 acceptance; do not STEP BACK the stage.

Blocking for CONTINUE→G9: #1 (harness item-id overwrite). Stage STEP BACK blockers: None.

Report path: executor saves verbatim to `spec/stages/s02-debug-gate-s/audits/2026-10-30-audit-trajectory-G8.md`
