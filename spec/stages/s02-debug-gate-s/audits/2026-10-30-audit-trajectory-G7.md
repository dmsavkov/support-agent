sha256: dc7950033ef0bc667966a1635b651db228cf24e37080d6c39e52102ac4b21d95
auditor model = Composer (Task inherit)
source: G7 canary audit-trajectory (bc-80ce404b-4b7b-5bba-94c8-b2e9c735dba8)

# audit-trajectory audit - s02-debug-gate-s - 2026-10-30

Snapshot: commit `714df8a32f53e57955ab0d79dca32f047d9b6bc2` (workspace HEAD; G7 canary manifests `git_sha=a7e91940…`; G8/G9 canaries `714df8a3…` / A43+ `d994822e…`); plan freeze content unchanged since `b7a7a41` (`git diff b7a7a41 -- plan.md` = 0 lines); pin file `results/lme/gate_s02.json` still G1–G6 only (sha256 `0b209a3d605be6d105436b4f79df58b0864db3e25f438da5fc56899a960e4cda`); G7 canaries A13=`20261030_134013` (manifest sha256 `bf6352a1042f08026c4eb08df4bd38bfbcb705164af15cae26f4cc62de231745`), A14=`134239`, A15=`134246`, A16=`134251`, A20=`134259`, A24=`134306`; gate `results/lme/_gate/G7-20261030_135522.json` sha256 `75854c945fcf67e0daa89765b986de7c232164782337e934265728655d9c4e81` (`ok:false`, `canary:true`); G8 canaries A18=`154126` … A26=`154433`; gate `G8-20261030_154756.json` sha256 `d1d326384cb167bc5eef21b99e3dcaa6ec26809f13994aa016c6472b176575d1` (`ok:false`); G9 canaries A42=`154800` … A46=`155117` already on disk; budget `cache/budget_day.json` `{day:2026-10-30, count:271}` sha256 `831d2300407aaf5d2bfe198f42d1c4f67aa18bf96a0b58b38b286c0e174eb100` (handoff said ~259; rose while G9 finished); cache `cache/llm/s/v2/` write≈65 query≈46; experiment audit `audits/2026-10-30-audit-experiment-results-G7.md` present. Auditor model = Composer (Task inherit).

Purpose: Given everything executed so far in this stage, should the executor continue as is, adjust, or step back? | Decision it feeds: CONTINUE to G8/G9 canaries, ADJUST, or STEP BACK?

Handoff note: pointers named G7 experiment-audit TRUSTWORTHY WITH CAVEATS and human canary-only runbook. Those labels were treated as claims to check, not as evidence; raw manifests/metrics/writer.jsonl/gates/budget/git were read first.

## Verdict
**ADJUST** — G7 1-qid canary smoke itself is on course for the human canary-only runbook (non-empty writers, no G7 truncation, pinned models, experiment audit already TRUSTWORTHY WITH CAVEATS), but the stage trajectory has already drifted: G8 and all of G9 canaries were launched before this G7 trajectory and before any G8 experiment audit, and every B-CRUD canary (A18/A19/A43/A44) shows `finish_reason=length` on the live CRUD call — a brief G7/G8 stop trigger that `check_gate.py` does not currently enforce.

Do **not** CONTINUE “as planned” into treating G8/G9 canaries as cleared smoke or into any debug8 full. Do **not** STEP BACK the whole stage: extract/summary writers (G7 + non-CRUD G8/G9) are behaving, budget remaining is **679/950**, and the human hold on debug8 fulls is still the right cost control. Re-check after CRUD truncation is diagnosed and the red CRUD arches are re-canaried (or immediately if another `finish_reason=length` appears, or before any debug8 full / pin / EXPERIMENTS Keep row for G7–G9).

Blocking, in order of impact:
1. None that force STEP BACK on the stage.
(ADJUST drivers are MAJOR #1–#3 below.)

### Alternatives (required for ADJUST)

**(a) Pause new runs; fix CRUD truncation; re-canary A18/A19/A43/A44; then G8 experiment audit → G8 trajectory → G9 audit loop.**  
Tradeoff: ~3–4 cold CRUD calls if only the failed CRUD step retries, or ~21×4 if write cache for those prompts is invalidated; answers the brief stop trigger before more process debt; delays finishing “G9 canary loop paperwork.” **Recommend (a).**

**(b) Keep G9 canaries as already-finished evidence map; run G8+G9 experiment audits now with truncation called BLOCKING; fix harness; one batch re-canary of CRUD arches only.**  
Tradeoff: uses the canaries already spent (~G8 15 + G9 ~12 real); faster ledger of what’s red; risk of auditing a knowingly stop-triggered group and normalizing “gate red + truncated = still moved on.”

**(c) CONTINUE canary paperwork only (save this trajectory, G8/G9 experiment audits) and defer CRUD fix until before debug8 fulls.**  
Tradeoff: cheapest now (0 calls); highest risk of logging invalid writer validity and forgetting the stop trigger; conflicts with brief “investigate before the next step.”

## Issues

### #1 Brief stop trigger `finish_reason=length` already fired on every CRUD canary - MAJOR
**What's wrong.** Brief expected values for G7/G8: `finish_reason=length = 0`. A18, A19, A43, and A44 each have exactly one live `crud` writer line with `finish_reason=length`, `parse_ok=false`, and `metrics.writer_truncated=1`. The other 19 writer lines are warm `batch_extract` cache hits. So the component under test for CRUD (B-CRUD) did not produce a valid write on the canary question; the store still shows extract-sized `writer_items=575` from the cached extract path.

**Evidence.**
```text
A18/20261030_154126 writer mix:
  ('batch_extract', True, 'stop', True) ×19
  ('crud', False, 'length', False) ×1
metrics.writer_truncated=1 writer_parse_fail=1
# same pattern: A19/154253, A43/154806, A44/154923
# truncated text ends mid-sentence, e.g. A18:
# "...Senator Tom Cotton in June "
```
G7 extract/summary canaries (A13–A16/A20/A24): `writer_truncated=0`, all `finish_reason=stop`.

**Why it matters for the goal.** Writer validity is must-have #2. A truncated CRUD call is exactly the failure mode that reopened this stage (plan.md: write cache replaying truncated JSON; T01/T02). Severity is MAJOR for trajectory (not STEP BACK): the canary did its job and caught the bug; continuing to treat G8/G9 as “smoke green” would violate the brief stop rule. Decision raised this above “n=1 noise.”

**How it arises.** CRUD consolidation prompt on a full-history fact store exceeds `writer_max_tokens=8000` on at least one call; `cache_writable` correctly refuses to cache `length` results (`lme/llm.py`), so the failure stays visible — but the run still `status=success` because extract cache filled the store.

**Confidence.** High for “CRUD truncated on these canaries.” Medium that bumping tokens or shrinking the CRUD window fixes it without a new failure mode.

**How to verify or refute.**
```bash
python3 -c "
import json
from collections import Counter
for a,r in [('A18','20261030_154126'),('A19','20261030_154253'),('A43','20261030_154806'),('A44','20261030_154923')]:
  ws=[json.loads(l) for l in open(f'results/lme/{a}/{r}/writer.jsonl')]
  print(a, Counter((w.get('method'),w.get('finish_reason'),w.get('cached')) for w in ws),
        json.load(open(f'results/lme/{a}/{r}/metrics.json')).get('writer_truncated'))
"
```
Refuted only if those runs show `writer_truncated=0` and no `finish_reason=length`.

**Fix direction.** Named harness before re-canary: raise CRUD-specific max tokens, reduce CRUD input (T30 window), or fail the run when any write `finish_reason=length` even if other units parsed. Then cold re-canary A18/A19/A43/A44 only.

### #2 Audit/run order inverted vs orchestration and the written next-queue - MAJOR
**What's wrong.** Orchestration requires, per group: canary → canary gate → (fulls held by human) → experiment audit → **trajectory** → dispositions → next group. `fix_plan.md` still lists `[ ] G7 trajectory → G8 canary gate + experiment audit → G9 canaries`, but on disk G8 canaries (`154126`–`154433`), G8 gate `154756`, and all G9 canaries (`154800`–`155117`) already exist **before** this G7 trajectory report. Process lock also says never skip trajectory and not start later groups until the current group’s audit loop is finished (human canary-only override still keeps the audit/trajectory sequencing).

**Evidence.**
```text
G7 canaries ~13:40; G7 gate 13:55; G7 experiment audit file mtime ~15:47
G8 canaries 15:41–15:44; G8 gate 15:47
G9 A42 15:48 … A46 15:51
fix_plan.md line ~54 still open: "G7 trajectory → G8 canary gate + experiment audit → G9…"
No audits/2026-10-30-audit-experiment-results-G8.md
No results/lme/_gate/G9*
```

**Why it matters for the goal.** Trajectory exists to catch exactly this: burning the next writer family while the previous group’s “pause and look” is unpaid. Here the unpaid look would have seen #1 before G9 CRUD canaries (A43/A44) spent more truncated calls.

**How it arises.** Anti-stall / “keep going” process lock plus human “canaries G7→G8→G9” read as permission to pipeline API canaries without waiting for trajectory/experiment-audit barriers.

**Confidence.** High on chronology from run ids and mtimes.

**How to verify or refute.** Compare run timestamps to audit file mtimes; if a G8 experiment audit and G7 trajectory existed *before* `A18/20261030_154126`, this finding is wrong.

**Fix direction.** Stop launching further real calls until G7 trajectory dispositions are written; run G8 experiment audit on the existing canaries (with #1 as BLOCKING for “CRUD smoke”); do not start new groups’ canaries ahead of unpaid audits again. G9 canaries already spent can feed that G8/G9 audit once CRUD is classified.

### #3 `check_gate.py` does not enforce the brief’s truncation invariant (and canary denominators assume n=8) - MAJOR
**What's wrong.** Orchestration invariant 6 and brief G7/G8 stop triggers require `finish_reason=length` count = 0. `scripts/check_gate.py` checks writer parse_fail ratio and `writer_items==0`, but never reads `writer_truncated` or `finish_reason`. G8 gate `ok:false` lists abstain/parent/D-TIME issues only — **not** the truncations that metrics already recorded. Separately, A26 canary is flagged `query plans non-null on 1/8` and `D-TIME date_range null on 370a8ff4` even though the canary set is only `3d86fd0a` (n=1); the `/8` thresholds are wrong in `--canary` mode.

**Evidence.**
```text
# scripts/check_gate.py ~191–196: w_calls/w_fail/w_items only; no writer_truncated
# G8-20261030_154756.json issues: abstain / identical parent / A26 query 1/8 — no truncation
# A18 metrics.writer_truncated=1 while gate silent on it
# A26 canary question_ids=['3d86fd0a'] but gate uses /8
```

**Why it matters for the goal.** A green or “only attribution-red” canary gate can hide the exact writer failure the stage was reopened to catch. That makes CONTINUE decisions from gate tables unsafe.

**How it arises.** Gate tightened for G4–G6 attribution carve-outs; truncation check from T32/orchestration never landed in the script path used today.

**Confidence.** High (code + gate JSON + metrics disagree).

**How to verify or refute.** Add a temporary assert in `check_gate` for `metrics.writer_truncated` or scan `writer.jsonl` for `finish_reason=="length"`; if current G8 gate then gains A18/A19 truncation issues, finding stands. For canary denominators, run `check_gate --group G8 --canary` and confirm A26 `/8` text.

**Fix direction.** Implement invariant 6 in `check_gate.py`; scale query/abstain thresholds by `n_questions` when `--canary`.

### #4 A20≡A15 and A21≡A15 on canary — attribution debt carried into G8 - MAJOR (for later pin/log; not for stopping canary mapping after #1)
**What's wrong.** A20 YAML `methods` are byte-identical to A15 (already CONFIRMED in G7 experiment audit). A21 has `reflect:true` and **different** writer texts from A15, but the canary prediction is fully identical to A15 (`answer`, `retrieved_item_ids`, `retrieved_session_ids`, `reader_raw`). G8 gate: `A21: answer+retrieval identical to parent A15`.

**Evidence.**
```text
diff A15.yaml methods A20.yaml → empty
A15 vs A21 writer-text sha differs (22a6861ce46a vs 08bdf7af3999) but:
  answer/retrieval/reader_raw all equal on 3d86fd0a
```

**Why it matters.** Stage goal is attributable results. A20 cannot be logged as a distinct Keep. A21’s reflect path may be null on this qid or not affecting retrieval — fine as canary NOTE if debug8 later differs; BLOCKING for G8 pin if debug8 stays identical in answer+retrieval+prompts.

**How it arises.** A20: both cards got `batch:true`/`batch_n:3`. A21: reflect write runs but ranking/context on this IE item matches A15.

**Confidence.** High for A20. Medium that A21 is a true harness no-op vs n=1 null effect.

**How to verify or refute.** On any future debug8, diff A21 vs A15 `prompts.md` / retrieval / answers across 8 qids.

**Fix direction.** Placeholder or restore A15↔A20 delta before G7 fulls; treat A21 reflect as unproven until n=8.

### #5 G7 canary smoke itself is healthy under the human runbook - NOTE
**What's wrong.** Nothing — recorded as coverage. G7 six canaries: `setting=s`, qid `3d86fd0a`, pinned reader/judge, `fallback_used=false`, non-empty stores (55/265/575/575/575/110), `writer_truncated=0`, PROXY `dense=hash256` labelled, cold A13 `real_calls=21=est`, warm others `2–3` with write cache hits. Gate reds (A13 abstain, A16 ans≡A14, A20≡A15) match the experiment audit’s reading. Shared extract writer texts across A14–A20 are expected (cache keyed by messages, not arch); unit transforms still differ (`#r` vs `#f` vs tree `#sum`).

**Evidence.** Manifests/metrics cited in snapshot; G7 gate JSON; experiment audit dispositions already CONFIRMED in `fix_plan.md`.

**Why it matters.** Supports not STEPPING BACK; G7 portion of the trajectory answered “canary smoke OK.”

**Confidence.** High.

**How to verify or refute.** Re-read the six G7 canary metrics for `writer_truncated` and `writer_items`.

**Fix direction.** None for G7 canaries; hold debug8 fulls until human asks (already in runbook).

### #6 Dense/CRUD retrieval pathology on A18/A19 (and G8 abstains) - NOTE rising to MAJOR if repeated on debug8
**What's wrong.** A18 predictions list `retrieved_session_ids` as ten copies of raw `sharegpt_4L5LmyO_3` while `items/3d86fd0a.jsonl` lists remapped `s054` ×10; A19 retrieves only `s054`×10; both abstained. That is a bad dense top-k collapse / id-surface bug worth watching, distinct from truncation.

**Evidence.** A18/A19 predictions + items JSONL as quoted in the inspection commands above; gate abstain issues.

**Why it matters.** Brief forbids answer-leak session ids in the reader path; even if these are “original id” projections of `s054`, ten identical sessions means the CRUD/dense store is not attributably retrieving evidence on the canary.

**Confidence.** Medium on leak vs display; high on collapsed retrieval.

**How to verify or refute.** Inspect reader `prompts.md` memory ids for A18; if `sharegpt_` or `answer_` appear in the reader prompt, upgrade to BLOCKING.

**Fix direction.** After CRUD truncation fix, re-canary and confirm diverse remapped session ids in both items and prompts.

## What I could not check
- **G8/G9 experiment-results audit depth** (raw sample of every G9 prediction vs parents). Why: those audits are not saved yet; this agent is trajectory, not a second experiment audit. Risk: more null ablations than #4. Check: run `audit-experiment-results` for G8 (and G9) after (a).
- **Whether CRUD would truncate on every debug8 qid or only long sessions.** Why: canary is 1 qid. Risk: under/over estimating fix scope. Check: after harness change, one cold CRUD canary then optional second qid.
- **Live OpenRouter billing vs `budget_day.count=271`.** Why: only local counter. Risk: small drift. Check: OpenRouter usage for 2026-10-30.
- **HANDOFF T-ID file freshness vs code.** Why: trajectory used code + runs; full HANDOFF re-read was not re-validated line-by-line. Risk: stale “open” labels. Check: spot T01–T04 against `writer_max_tokens=8000` in manifests (present).

## Ambiguities and questions
1. **Does the human canary-only runbook override orchestration’s “trajectory before next group” barrier?**  
   Reading A: yes for skipping debug8 fulls only; audits/trajectory still serialize. Reading B: canary pipeline may run G7→G9 API calls first, audits later. A implies ADJUST #2 stands; B weakens #2 to MINOR. **Who decides:** human / executor in `fix_plan.md`.
2. **Is A21 reflect a null method or n=1 noise?**  
   Affects whether G8 canary gate’s A21 issue blocks G8 logging. Executor should decide after debug8 or a second canary qid — not from this 1-qid alone.

## Outside the inventory
- Full G9 canary set `A42–A46/20261030_154*` already on disk (inventory handoff said G8 finished; G9 was further ahead).
- `results/lme/_gate/G7-20261030_133141.json` (`ok:true`, `canary:false`) — pre-canary fake/full-shaped gate, not the real canary gate.
- Unpinned older Oct-28 writer runs still under `results/lme/A13…A46/` (known superseded; do not treat as gate pins).
- `fix_plan.md` is dirty in git status (executor edits in flight); read as deviation log only.

## What I checked and found clean
- `plan.md` content freeze holds (`diff b7a7a41` empty).
- G1–G6 remain pinned in `gate_s02.json`; no G7–G9 pins (correct under canary-only hold).
- G7 canaries: models pinned, `setting=s`, `fallback_used=false`, `writer_truncated=0`, writer.jsonl + items present, PROXY labelled.
- Write cache keyed by prompt messages (not arch) — explains shared A14–A20 extract texts without cross-arch config bleed; unit indexing still differs.
- Budget arithmetic: day count 271 with remaining 679; far above any remaining canary-only need; still far below honest G7 debug8 1.5× headroom (prior G6 trajectory math).
- Human hold “no debug8 fulls until asked” is reflected in commits `986072b` / `714df8a` and matches budget reality.
- G7 experiment-audit MAJOR A20≡A15 independently reproduced (`methods` diff empty; predictions identical).

---

**Verdict: ADJUST** — keep canary-only runbook; do not treat G8/G9 as cleared; fix CRUD `finish_reason=length` and gate invariant 6 before relying on those canaries (recommend alternative **a**).

Blocking list: None that force STEP BACK. ADJUST drivers: #1 CRUD truncation stop trigger; #2 audit/run order inverted; #3 gate missing truncation / bad canary denominators.

Report path: return in full as final message (executor saves verbatim to `spec/stages/s02-debug-gate-s/audits/2026-10-30-audit-trajectory-G7.md` with sha256 header).
