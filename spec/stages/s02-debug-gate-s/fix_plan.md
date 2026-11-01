- **Burn 2026-10-31 ~23:06Z (human):** ≤**300** real calls from baseline count (now 259 → stop at ≤559). Merged master (Gemma judge, soft_cap/approvals). Keep ultra reader/writer. Priority: A15→A16 ultra debug8 fulls, then A13 re-full if room (parse fix attempt). Skip A20. Fire now till UTC 00:00.
- [done] **Burn300 closed at UTC midnight:** A15 ultra partial `20261031_234145` — **3/8** judged (T/T/F abstain), no manifest (killed mid-run). Lightning judge primary (arch-only). A16/A13/V2 not completed. Day file still count=259 (add_calls only on success end; ~79 cache LLM writes across 23:07–00:00 window understate/overcount risk). **No post-00:00 spend** until new human cap. Gate/pin deferred. Skip A20.
- **UTC midnight wind-down 2026-11-01:** killed in-flight runners at 00:00Z. Burn300 stop_at 559 not reached in day file (updates on run end). Next: inventory A15 partial; no auto post-00:00 spend without new human cap.
- **Lightning judge primary on A15/A16 (~23:41Z):** Gemma 31B 429×3 before every judge (~195s/q). Arch-only D6 emergency (`nemotron-3.5-lightning:free` primary); base AP5 unchanged. A15 solo; A16 after.
- **Judge 429 serialize (~23:30Z):** parked A16+A13; A15 alone. Arch-only D6 lightning judge fb on A15/A16 (base stays Gemma/AP5). Restart A15 (write cache warm); A16 after A15 moves. V2 still parked.
- **Park V2 (~23:20Z):** killed A72/A47–A51/A62–A64/A71 mid-run — free-tier judge 429 storm froze spend at 259; keep A15+A16+A13. Relaunch V2 if headroom after G7 progress.
- **Burn parallel (human ask ~23:15Z):** yes — A15+A16 ultra debug8 + cheap V2 A72/A47–A51/A62–A64/A71 in parallel with in-flight A13; shared stop_at **559**; fastembed in `.venv` (0.9.1). Skip A20. Judge 429s expected under parallel load.
# fix_plan — s02-debug-gate-s

Stage 2 only. Spec: `context/v1/spec.html`. Decision: `context/v1/DECISION-001-dataset-settings.md`. Issues: `context/v1/HANDOFF-technical-issues-stage2.md`. Brief/orchestration: this folder (human commit `c1926d7`).

## Process lock (human confirmed) — do not idle mid-stage
- **Keep going until Stage 2 is done properly.** Listen to audits; diagnose/fix blockers; finish each group’s full loop; then immediately start the next. Do **not** stop between groups because a turn ended, a subagent is “in flight,” or the day still has budget headroom.
- **Anti-stall hooks (mandatory):** keep a short `s02-progress-nudge` timer (~20–30 min, recurring or once-renewed). On every nudge: if a group is mid-loop or audits are owed, resume immediately — never wait for a human “are you stuck?”. After launching a long run or audit, the next concrete step must already be queued in this file.
- **Never skip** `audit-experiment-results` or `audit-trajectory` because of budget pressure.
- Finish a group only when: full debug8 + `check_gate` + both audits saved + every blocking issue has CONFIRMED/REFUTED here. **Only then** start the next group — and **then start it** (no waiting for a human nudge).
- Goal: all G1–G9 with audits saying we are good to go. Non-attributable / incorrect runs are **invalid** as method evidence (do not log as Keep).
- When an audit flags a **severe/blocking** issue: **diagnose → verify → decide** (fix harness / re-run arch / re-run group / hold with human). Do **not** start later groups until that decision is executed or explicitly deferred here.
- Remaining ≥ 1.5× group estimate before starting a group; rerun cap ≤2 unless this file names a harness fix first. OpenRouter daily headroom is for **continuing** the ladder, not for pausing.

## Audit-blocker board (diagnose → decide) — 2026-10-30
| Issue | Verified? | Decision | Scope to re-run |
|---|---|---|---|
| **A28** D-TIME retrieval ≡ A07 (G4 BLOCKING) | **YES** 8/8 identical. Root causes: (1) `retrieve.py` **silent no-op** when date filter matches 0 items (`if len(filtered)>=1`); on `370a8ff4` zero S sessions fall in 120d of qdate. (2) 120d window left A07 top-5 intact on 7/8 qids; **28d would drop 4/5 on `26bdc477`** → enough to move retrieval if filter always applied. | **FIX harness** (always apply date filter; keep ≤28d clamp) → **cold re-run A28 only** (≤2). Not whole G4. Success: retrieval ≠ A07 on ≥1 q + gate green. Then re-audit G4. | A28 |
| **A03** `json:true` inert on F-FULL (G1 BLOCKING) | **YES**. CoN instructions present and answers ≠ A01; memory is plain `[id=s000|…]`, not JSON. Cause: F-FULL short-circuit used `render_memory`, never `assemble_memory`. | **FIX harness** (F-FULL/F-ORACLE → items + `assemble_memory`) → **re-run A03 only**. Prior pin stays CoN-only evidence; new pin required before any JSON claim. Re-gate G1 + refresh G1 experiment audit notes. | A03 |
| **A25** empty PROXY | **YES** (was []). Relabeled `dense=hash256`. Positional `s000#r0..r2` core = `items[:3]` chrono head — real current method, not preference-aware. | **No re-run.** Keep pin + PROXY + core note. Group G3 stays attribution-OK. | — |
| **A01–A04** false `dense=hash256` PROXY | **YES** (stale manifests; code fixed). | **Relabel manifests to `[]`** (0 calls). No G1 re-run for labels alone. | manifests only |
| G5 race started before blockers closed | Canaries A34–A37 OK (9 calls); full A34 aborted incomplete (no manifest). | **Stop G5** until A28+A03 decisions executed and G1/G4 re-audited as needed. | — |

## Named harness — before cold A28 / A03
- [done] D-TIME clamp ≤28d (`lme/query.py`).
- [done] Log `hyde_texts` in `query.jsonl`.
- [done] **Date filter always applied** when `date_range` set (`lme/retrieve.py`) — removes A28 silent no-op.
- [done] **F-FULL/F-ORACLE use `assemble_memory`** (`lme/pipeline.py`) — makes `json`/`order` real.
- [done] Cold **A28** `20261030_101258`: retrieval ≠ A07 on **2/8** (`26bdc477` moved; `370a8ff4` empty window — honest). Also always-on D-TIME window when LLM nulls (no keyword gate). Gate G4 green after allowing ≤1 D-TIME `retrieval_empty`. Query cache hits=8 (clamp/filter still applied post-cache).
- [done] Real **A03** `20261030_101354`: JSON memory confirmed in prompts; acc 0.75; ≠ A01 on 4/8; proxies []. Gate G1 green.
- [done] Relabel A01–A04 manifest `proxies: []`.
- [done] Re-audit G4 experiment: [G4 audit-experiment-results](bc-f74a9273-1aeb-58b3-b8b6-ce88e1173d21) → **TRUSTWORTHY WITH CAVEATS**, blocking none.
- [done] G4 `audit-trajectory`: [G4 audit-trajectory](bc-747dcfe7-ebd0-5b25-bf50-bc0d6d79c630) → `audits/2026-10-30-audit-trajectory-G4.md` — **CONTINUE**.
- [done] Re-audit G1 experiment: [G1 audit-experiment-results](bc-57b0e868-93a3-579b-a9b0-4d9c1b0a2b0e) → **TRUSTWORTHY WITH CAVEATS** (clears trajectory #4 debt).
- [done] G1 `audit-trajectory`: [G1 audit-trajectory](bc-26e90302-454b-5dc3-9d5a-04a162c8ca33) → **CONTINUE**.
- [done] G5 full A34–A37: `103617`/`103723`/`103748`/`103839` (keep A32/A33). Budget day count 122 after fulls.
- [done] Diagnose A35≡A07: **JSON live** in prompts (`"id":` ×40); retrieval same by design; `reader_raw` byte-identical 8/8 → null effect, not harness no-op. Gate was too strict for prompt-format ablations.
- [done] Named harness: `check_gate` allows prompt-format ablations (`json`/`con`/`compact`/`recite:false`) when `prompts.md` ≠ parent even if answers+retrieval ≡ parent.
- [done] Re-gate G5 `G5-20261030_112331.json` ok.
- [done] G5 experiment audit: [G5 audit-experiment-results](bc-b001d6ca-8156-505d-a8e3-a8032b88f41d) → **TRUSTWORTHY WITH CAVEATS**, blocking none.
- [done] G5 trajectory: [G5 audit-trajectory](bc-09401a92-08bf-524e-92fb-f2b43455b24e) → **CONTINUE**.
- [done] G6 canaries `113706`/`113715`/`113721`/`113732`: T11 A41 conf≈0.98>0.05; T12 A40 n_samples=3 real_calls=4 (unit seeds distinct; canary texts tied on easy qid).
- [done] G6 full A38=`120641` A39=`120742` A40=`120835` A41=`120937` (budget 212).
- [done] Diagnose gate A38/A39/A41≡A07: **CoT/verbal prompts live** (A38/A39); A40 answers≠ on 2/8 + sample diversity 4/8; A41 **score conf live** (0.94–1.0) but thr=0.05 never fires → answers≡A07. Not harness no-ops.
- [done] Named harness: gate Reading B also covers `G-COT`/`G-VERBAL`/`verbal` (prompts≠parent) and `G-SCORE` when `confidence` populated.
- [done] Re-gate G6 `G6-20261030_132448.json` ok.
- [done] G6 experiment audit: [G6 audit-experiment-results](bc-43a01475-5ac6-528b-b223-f48cc4ccef57) → **TRUSTWORTHY WITH CAVEATS**, blocking none.
- [done] G6 trajectory: [G6 audit-trajectory](bc-092c6294-c8b0-5a80-818f-d7c05650c7dd) → **ADJUST** → choose **(b)**.
- [done] Named harness: `ensure_room` always uses full `estimated` (no v2/write dir shrink) — G6 traj #2.
- [done] G7 fake gate green (`G7-20261030_133141.json`).
- [done] **Post-UTC ≤200 spend closed at 131:** A14 ultra debug8 `20261031_000100` real=122 success; canaries A15/A16/A20/A24 real≈2–3 each. Gate G7 `G7-20261031_021250` **ok=false**: (1) A13 parse_fail 19/132>10%; (2) A20≡A15 (known). Ultra fulls landed: A13+A14+A24. Remaining 69 calls — not enough to re-full A13. Next: experiment audit on landed ultra runs; no G8.

### Audit dispositions — G7 ultra partial 2026-10-31 ([G7 ultra partial experiment audit](bc-fca50b96-487c-5033-a160-320cc0aa8650))
| ID | Severity | Verdict | Disposition |
|---|---|---|---|
| #1 A13 parse_fail 19/132 >10% | BLOCKING (pin) | **CONFIRMED** | No pin/Keep A13 until parse ≤10% + re-full; OK to log partial caveat. |
| #2 A15/A16 (A20) canary-only | BLOCKING (complete) | **CONFIRMED** | Need ultra debug8 fulls before pin/Keep; canary smoke only. |
| #3 A20≡A15 methods+canary | MAJOR | **CONFIRMED** | Do not Keep A20 as distinct; YAML/SPEC debt. |
| #4 A24 warm write cache (real≪est) | MAJOR | **CONFIRMED** | Log tree attribution + warm caveat; optional cold re-pin. |
| #5 Parent deltas cross-model (VL vs ultra) | MAJOR | **CONFIRMED** | No method effect-size claims vs VL parents. |
| #6 A15/A16 canary 100% write-cache | NOTE | **CONFIRMED** | Expected; not cold extract proof. |
| #7 A13 abstain/retrieval misses | NOTE | **CONFIRMED** | Attribution ≠ quality; no ranking. |
| #8 Heterogeneous dirty git_sha | MINOR | **CONFIRMED** | Cite run shas in ledger. |
| Overall | — | **TRUSTWORTHY WITH CAVEATS** | Log partial ultra batch; **no pin / no group Keep / no debug8-complete**. |

- [done] **UTC midnight wind-down:** burn killed incomplete parallel runs (guard kept finished A24 by mistake; budget file lagged day). **A13**+**A24** ultra debug8 success only. Post-00:00: reset day count=0; **≤200** — started **A14 full**, then canaries for A15/A16/A20 if room. No G8.
- **Burn plan (human 2026-10-30 ~23:40Z):** Until **00:00 UTC** burn remaining day hard (~20 calls/min; parallel G7 fulls A14–A16/A20/A24). **After 00:00 UTC: ≤200 real calls total** on the new day (finish last in-flight only). Local `daily_cap` temporarily raised for parallel `ensure_room`; restore 950 after midnight (do not commit 5000).
- **Spend cap (human leave 2026-10-30 ~23:37Z):** ≤**200** real calls until further notice (UTC day reset 00:00 does **not** lift this). A13 ultra debug8 `230249` = **148** success. Killed A14 full start. Remainder: **canaries only** A14→A15→A16→A24 (skip A20≡A15); stop at 200. No G8/G9.
- [done] **Reader/writer model switch (human):** `nvidia/nemotron-3.5-super-vl:free` down → `nvidia/nemotron-3-ultra-550b-a55b:free` (paid fallback same id without `:free`). Judge unchanged. A13 `20261030_224413` aborted (VL TypeError on every qid); restart G7 debug8 on ultra. Cache keys change with model → expect cold writers.
- **HUMAN GATE lifted for G7 debug8 only (2026-10-30 ~22:40Z):** with ~410 calls left (~540 used) and another bot sharing the cap, run **G7 debug8 fulls** (A13→A14→A15→A16→A20→A24). **Skip G8/G9 tonight** (CRUD cold A18 alone ≈432+; does not fit with headroom). Leave ≥100 calls for the other bot. A20 methods≡A15 — run for gate completeness but do **not** log as distinct Keep. After gate: experiment audit → trajectory. No val40.
- [done] G7 debug8 A13 ultra `230249` real=148
- [done] G7 debug8 A14 ultra `000100` real=122
- [done] G7 A15 ultra canary only `021159` (no full under 200)
- [done] G7 A16 ultra canary only `021207`
- [done] G7 A20 ultra canary `021215` (≡A15; gate debt)
- [done] G7 debug8 A24 ultra `234049` real=35
- [partial] G7 check_gate ok=false (A13 parse + A20≡A15); no pin
- [done] G7 ultra-partial experiment audit saved; trajectory deferred until A15/A16 fulls / A13 parse fix

- **Canaries-only for unfinished groups (human):** 1-qid canaries G7→G8→G9 (+ canary gate + experiment audit + trajectory) — **no debug8 fulls / no val40** until asked. Merge PR only after G7–G9 canary loops complete.
- **Writer canary cost accepted:** cold ≈21 real; warm cache OK.
- [done] G7 canaries + experiment audit: [G7 canary audit](bc-b6c6c9a9-fb5a-507c-9771-e1e227f791bd) → **TRUSTWORTHY WITH CAVEATS**.
- [done] G8 canaries: A18=`154126`(3), A19=`154253`(3), A21=`154406`(3), A22=`154419`(2), A23=`154425`(2), A26=`154433`(2). Budget 259.
- [done] G9 canaries (ahead of unpaid audits): A42=`154800`, A43=`154806`, A44=`154923`, A45=`155106`, A46=`155117`. Budget 271.
- [done] G7 trajectory: [G7 audit-trajectory](bc-80ce404b-4b7b-5bba-94c8-b2e9c735dba8) → **ADJUST → (a)**.
- [done] G8 experiment audit: [G8 canary audit](bc-b8ccac24-82ce-51f7-a092-2a3749e1007f) → **NOT TRUSTWORTHY** (CRUD `finish_reason=length`).
- [done] Named harness (ADJUST a): `check_gate` fails on `writer_truncated` / `finish_reason=length`; runner `writer_failed` on any truncation; canary denominators use `n_q`.
- [done] B-CRUD **per-session** (one-shot/chunked consolidate under `sessions[-1]` clobbered `#fN` → store size 1). Estimator = extract + n_sessions.
- [done] Re-canary CRUD: A18=`160736`(55, items=61, trunc=0), A19=`161253`(3,61,0), A43=`161308`(46,53,0), A44=`161818`(2,53,0). Budget 408.
- [done] Re-gate G8 `G8-20261030_161831.json` — **no truncation lines** (remaining: n=1 abstain/parent/A21≡A15).
- [done] G9 canary gate `G9-20261030_161831.json` (n=1 abstain + A44≡A43 D-TIME).
- [done] G8 post-fix experiment audit: [G8 post-fix canary audit](bc-47e2b093-431f-5273-907c-ff0a70e8036d) → **TRUSTWORTHY WITH CAVEATS** (saved; prior truncated audit kept as `…-G8-pre-crud-fix.md`).
- [done] G8 trajectory: [G8 canary audit-trajectory](bc-45a6bc8d-de46-52b5-9207-7a08e9bff011) → **ADJUST → (a)** (`#f0` overwrite).
- [done] Named harness: `facts_to_items(..., start_index=)` + `apply_crud` `_next_fact_suffix`; runner dumps `store_item_ids` + `items/<qid>.store.jsonl`.
- [done] Re-canary after `#f0` fix: A18=`163623`(54, items=574, Sophia in store, recall=1.0, still abstain), A19=`164240`(6,575), A43=`164305`(3,575, **correct**), A44=`164318`(2,575, **correct**). Budget 473.
- [done] Re-gate G8 `G8-20261030_164338.json` / G9 `G9-20261030_164339.json`.
- [done] G8 post-`#f0` experiment audit: [G8 experiment audit #f0](bc-e8b60dc5-2625-5c40-b400-ea3609cb0be5) → **TRUSTWORTHY WITH CAVEATS**.
- [done] G9 experiment audit: [G9 canary experiment audit](bc-2fcd730f-cb1a-5ae4-86f0-7d58b634fa41) → **TRUSTWORTHY WITH CAVEATS**.
- [done] G9 trajectory: [G9 canary audit-trajectory](bc-8a92f4ef-8714-584d-a978-4b058d478895) → **CONTINUE** (canaries-only closeout; not stage done-test).
- [done] EXPERIMENTS canary notes (G7–G9 Canary OK rows; no Keep/pin).
- [done] **PR #11 merge conflicts resolved** vs `master` (kept `store_items` + `ranked_session_ids`, HEAD canary gate/docs, master `LME_REPLAY`); push for mergeability. No debug8 fulls.
- Anti-stall: 25‑min `s02-progress-nudge` kept until PR mergeable / merged.

### Trajectory dispositions — G7 canaries 2026-10-30 ([G7 audit-trajectory](bc-80ce404b-4b7b-5bba-94c8-b2e9c735dba8))
| ID | Severity | Verdict | Disposition |
|---|---|---|---|
| #1 CRUD `finish_reason=length` on A18/A19/A43/A44 | MAJOR | **CONFIRMED** | **ADJUST (a):** chunk CRUD + gate truncation; re-canary those four. |
| #2 Audit/run order inverted | MAJOR | **CONFIRMED** | Save unpaid audits; do not pipeline new groups ahead of trajectory again. |
| #3 Gate missing truncation / `/8` on canary | MAJOR | **CONFIRMED** | Fixed in `check_gate.py`. |
| #4 A20≡A15; A21≡A15 on canary | MAJOR | **CONFIRMED** | Pin/log debt; not blocking re-canary. |
| #5 G7 canary smoke healthy | NOTE | **CONFIRMED** | Hold debug8 fulls. |
| #6 Dense/CRUD retrieval collapse A18/A19 | NOTE | **CONFIRMED** | Re-check after CRUD fix. |
| Overall | — | **ADJUST → (a)** | Fix CRUD; re-canary red arches; then G8/G9 audit loops. |

### Audit dispositions — G8 canaries (truncated) 2026-10-30 ([G8 canary audit](bc-b8ccac24-82ce-51f7-a092-2a3749e1007f))
| ID | Severity | Verdict | Disposition |
|---|---|---|---|
| #1 A18/A19 CRUD truncated | BLOCKING | **CONFIRMED** | Fixed via per-session CRUD; re-canaried. |
| #2 Gate ignores truncation | BLOCKING | **CONFIRMED** | Fixed. |
| #3–#7 | — | **CONFIRMED** | Superseded by post-fix audit below. |
| Overall | — | **NOT TRUSTWORTHY** | Historical; see post-fix. |

### Audit dispositions — G8 canaries (post-fix) 2026-10-30 ([G8 post-fix canary audit](bc-47e2b093-431f-5273-907c-ff0a70e8036d))
| ID | Severity | Verdict | Disposition |
|---|---|---|---|
| #1 A18/A19 dense miss / abstain despite Sophia ADD | MAJOR | **CONFIRMED → superseded** | Root cause = `#f0` overwrite (traj #1), not only dense. |
| #2 A21 reflect parse fail → ≡A15 | MAJOR | **CONFIRMED** | Pin/log debt; fix reflect before G8 pin. |
| #3 CRUD JSON fail with finish_reason=stop | MINOR | **CONFIRMED** | Within 10% parse bar; optional gate later. |
| #4 A19 CRUD cache≡A18; validity inert on ADD-only | NOTE | **CONFIRMED** | Expected; judge A19 on debug8. |
| #5 A19 s000… retrieval | NOTE | **CONFIRMED** | Re-check on debug8; not smoke block. |
| Overall | — | **TRUSTWORTHY WITH CAVEATS** | Truncation smoke OK; traj found remaining store bug. |

### Trajectory dispositions — G8 canaries 2026-10-30 ([G8 canary audit-trajectory](bc-45a6bc8d-de46-52b5-9207-7a08e9bff011))
| ID | Severity | Verdict | Disposition |
|---|---|---|---|
| #1 CRUD `#f0` overwrite drops multi-fact sessions | MAJOR (BLOCKING for CONTINUE→G9) | **CONFIRMED** | **ADJUST (a):** fixed + re-canaried; stores multi-`#fN`. |
| #2 A21 reflect + A22–A26 not on post-CRUD HEAD | MAJOR | **CONFIRMED** | Pin/log debt; optional before debug8. |
| #3 `items/` logs assembled top-k not store | MAJOR | **CONFIRMED** | Fixed: `store_item_ids` + `.store.jsonl`. |
| #4 G9 CRUD shows same failure; don’t CONTINUE blindly | MAJOR | **CONFIRMED → CLEARED** | Post-`#f0` A43/A44 correct; G9 audit TRUSTWORTHY WITH CAVEATS. |
| #5 Three A18 canaries / spend | MINOR | **CONFIRMED** | Stop further A18 burn without new harness. |
| #6 Assumptions under strain | NOTE | **CONFIRMED** | Stricter writer smoke bar after mechanism known. |
| Overall | — | **ADJUST → (a)** | Executed; G8/G9 post-`#f0` experiment audits green w/ caveats. |

### Audit dispositions — G8 canaries (post-`#f0`) 2026-10-30 ([G8 experiment audit #f0](bc-e8b60dc5-2625-5c40-b400-ea3609cb0be5))
| ID | Severity | Verdict | Disposition |
|---|---|---|---|
| #1 A18/A19 abstain w/ recall=1.0 (wrong Sophia fact in top-k) | MAJOR | **CONFIRMED** | Store OK; dense ranking debt; no accuracy claim. |
| #2 A21 reflect ≡ A15 | MAJOR | **CONFIRMED** | Pin/log debt. |
| #3 Gate red n=1 abstain literacy | NOTE | **CONFIRMED** | Expected. |
| #4 A22–A26 not on post-`#f0` HEAD | MINOR | **CONFIRMED** | Optional re-canary before pin. |
| #5 Parse fails within 10%; trunc=0 | NOTE | **CONFIRMED** | OK. |
| Overall | — | **TRUSTWORTHY WITH CAVEATS** | Accept `#f0` smoke; no pin/debug8. |

### Audit dispositions — G9 canaries 2026-10-30 ([G9 canary experiment audit](bc-2fcd730f-cb1a-5ae4-86f0-7d58b634fa41))
| ID | Severity | Verdict | Disposition |
|---|---|---|---|
| #1 A44 D-TIME≡A43 gate false-positive (verbal delta) | MAJOR | **CONFIRMED** | Gate carve-out later; not smoke block (Reading A). |
| #2 A46 abstain / graph miss | NOTE | **CONFIRMED** | n=1 PROXY; watch debug8. |
| #3 Heterogeneous git_sha | NOTE | **CONFIRMED** | CRUD arms on `#f0` HEAD; OK for smoke. |
| #4 n=1 ≠ G9 expected-value bar | NOTE | **CONFIRMED** | Hold fulls/Keep. |
| Overall | — | **TRUSTWORTHY WITH CAVEATS** | Accept G9 canary smoke; continue to G9 trajectory. |

### Trajectory dispositions — G9 canaries 2026-10-30 ([G9 canary audit-trajectory](bc-8a92f4ef-8714-584d-a978-4b058d478895))
| ID | Severity | Verdict | Disposition |
|---|---|---|---|
| #1 A44 D-TIME gate FP | MAJOR | **CONFIRMED** | Fix before G9 pin; OK for canary merge. |
| #2 A21/A18–A19/A46 pin debts | MAJOR/NOTE | **CONFIRMED** | Record in EXPERIMENTS; no more A18 burns. |
| #3 PR #11 CONFLICTING | MAJOR | **CONFIRMED** | Rebase/resolve vs master before merge. |
| #4 A43/A44 `#f0` smoke trend | NOTE | **CONFIRMED** | Cite `164305`/`164318` as smoke ids. |
| #5 Not stage done-test CONTINUE | NOTE | **CONFIRMED** | Canaries-only closeout only. |
| #6 Budget / stop CRUD thrash | NOTE | **CONFIRMED** | Paperwork + conflict resolve. |
| Overall | — | **CONTINUE** | EXPERIMENTS notes + resolve PR #11; no debug8/pin/Keep. |

### Audit dispositions — G7 canaries 2026-10-30 ([G7 canary audit](bc-b6c6c9a9-fb5a-507c-9771-e1e227f791bd))
| ID | Severity | Verdict | Disposition |
|---|---|---|---|
| #1 A20≡A15 methods | MAJOR | **CONFIRMED** | Do **not** log A20 as distinct; fix YAML/SPEC before any G7 debug8 pin. Canary smoke OK. |
| #2 A13 abstain + 1 parse fail | NOTE | **CONFIRMED** | n=1 noise; writer non-empty; watch on future debug8. |
| #3 A16 ans≡A14, KVTIME live | NOTE | **CONFIRMED** | Retrieval/prompts differ; OK for canary. |
| #4 Shared write-cache | NOTE | **CONFIRMED** | Expected; units still differ. |
| Overall | — | **TRUSTWORTHY WITH CAVEATS** | Continue G8/G9 canaries. |

### Trajectory dispositions — G6 2026-10-30 ([G6 audit-trajectory](bc-092c6294-c8b0-5a80-818f-d7c05650c7dd))
| ID | Severity | Verdict | Disposition |
|---|---|---|---|
| #1 No headroom for G7 fulls | MAJOR | **CONFIRMED** | No fulls today; ADJUST (b) canaries only. |
| #2 ensure_room under-reserves | MAJOR | **CONFIRMED** | Fixed: always full estimate. |
| #3 Brief G7 est 536 stale | MAJOR | **CONFIRMED** | Plan from live ~888–1008 / canary×8. |
| #4 G6 answers≡A07 | NOTE | **CONFIRMED** | Ledger already notes nulls. |
| #5 Pre-v2 write cache on disk | NOTE | **CONFIRMED** | Leave; runner uses v2. |
| #6 A28 thrash history | NOTE | **CONFIRMED** | Keep 1 canary→1 full on G7. |
| #7 HANDOFF stale open | MINOR | **CONFIRMED** | Refresh later; don’t block. |
| #8 Estimator first-qid only | MINOR | **CONFIRMED** | Prefer runner prints (conservative). |
| Overall | — | **ADJUST → (b)** | Canaries today; fulls after UTC reset. |

### Audit dispositions — G6 2026-10-30 ([G6 audit-experiment-results](bc-43a01475-5ac6-528b-b223-f48cc4ccef57))
| ID | Severity | Verdict | Disposition |
|---|---|---|---|
| #1 A38 CoT prompt live, raw≡A07 | MAJOR | **CONFIRMED** | Log null effect; no CoT accuracy claim. |
| #2 A41 score conf live, thr never fires | MAJOR | **CONFIRMED** | Log T11 fixed; no coverage-win claim. |
| #3 A39 evidence_cited + CONFIDENCE | MINOR | **CONFIRMED** | Fix parser later; no rerun. |
| #4 A40 samples omit seed | MINOR | **CONFIRMED** | Persist seed later; SC diversity OK. |
| #5 Brief All vs Reading B | NOTE | **CONFIRMED** | Ledger notes answers≡A07 where so. |
| Overall | — | **TRUSTWORTHY WITH CAVEATS** | Log G6; continue after trajectory. |

### Trajectory dispositions — G5 2026-10-30 ([G5 audit-trajectory](bc-09401a92-08bf-524e-92fb-f2b43455b24e))
| ID | Severity | Verdict | Disposition |
|---|---|---|---|
| #1 Unpinned G6 → Oct-28 latest | MAJOR | **CONFIRMED** | Fresh canary→full→pin only. |
| #2 T11/T12 need live canary | MAJOR | **CONFIRMED** | Unit tests green; verify on A40/A41 canaries before full. |
| #3 Gate Reading B after A35 | MINOR | **CONFIRMED** | Keep; audit-noted. |
| #4 No A28 thrash on G6 | MAJOR | **CONFIRMED** | 1 canary→1 full discipline. |
| #5 Flat G5 metrics | NOTE | **CONFIRMED** | No G5 re-sweep. |
| #6 Budget healthy | NOTE | **CONFIRMED** | Start G6 (828≫120). |
| Overall | — | **CONTINUE** | G6 next. |

### Audit dispositions — G5 2026-10-30 ([G5 audit-experiment-results](bc-b001d6ca-8156-505d-a8e3-a8032b88f41d))
| ID | Severity | Verdict | Disposition |
|---|---|---|---|
| #1 A35 JSON null vs A07 | MAJOR | **CONFIRMED** | Log JSON live; **no** accuracy claim. |
| #2 A33 k=10+position compound | MAJOR | **CONFIRMED** | Log as compound; no clean “position” claim. No re-run required to continue. |
| #3 A33 +1 on dubious `a89d7624` | MAJOR | **CONFIRMED** | Do not treat +1/8 as method evidence. |
| #4 debug8 barely discriminates | MAJOR | **CONFIRMED** | Attribution only; no ranking. |
| #5 A37 nested `<memory>` | MINOR | **CONFIRMED** | Log caveat; optional later strip. |
| #6 Mixed git_sha A32/A33 vs A34–A37 | MINOR | **CONFIRMED** | Ledger note; no re-run. |
| #7 ARCHITECTURE vs Reading B | NOTE | **CONFIRMED** | Stage rule = brief+gate; ARCHITECTURE one-liner later. |
| Overall | — | **TRUSTWORTHY WITH CAVEATS** | Log G5; continue to G6 after trajectory. |

### Trajectory dispositions — G1 2026-10-30 ([G1 audit-trajectory](bc-26e90302-454b-5dc3-9d5a-04a162c8ca33))
| ID | Severity | Verdict | Disposition |
|---|---|---|---|
| #1 G1/G4 blockers cleared | NOTE | **CONFIRMED** | Ladder unblocked. |
| #2 A28 canary thrash | MAJOR | **CONFIRMED** | Enforce 1 canary→1 full going forward. |
| #3 G5 canaries raced early | MAJOR | **CONFIRMED** | Mitigated; no full until now. |
| #4 CoN truncation watch A34 | MAJOR | **CONFIRMED** | Run G5; if A34 truncates ≥1/8, named harness bump before re-pin. |
| #5 Mixed git_sha / warm A28 | MINOR | **CONFIRMED** | Accept; cite sha. |
| #6 Stale G5 canary gate | NOTE | **CONFIRMED** | Prefer `100659`; pin only post-gate fulls. |
| Overall | — | **CONTINUE** | G5 remainder next. |

### Audit dispositions — G4 re-audit 2026-10-30
| ID | Severity | Verdict | Disposition |
|---|---|---|---|
| #1 A29 omits `hyde_texts` | MAJOR | **CONFIRMED** | Attribution via calls+retrieval OK; optional A29 re-pin for plan logging later — **not required** to close G4 / start G5. |
| #2 A28 warm query cache | MINOR | **CONFIRMED** | Accept pin; note warm cache in EXPERIMENTS. No cold re-pin required for attribution. |
| #3 A27 answers ≡ A07 | NOTE | **CONFIRMED** | Follow gate Reading B (retrieval move enough). Log “answers≡A07; retrieval differs”. |
| #4 A28 effect narrow / TR empty | NOTE | **CONFIRMED** | Log attributable D-TIME; **no TR accuracy claim** on debug8. |
| #5 `answer_*` in stored ids | NOTE | **CONFIRMED** | T28 later; no G4 rerun. |
| Overall | — | **TRUSTWORTHY WITH CAVEATS** | Log G4; continue to G1 re-audit then G5. |

### Audit dispositions — G1 re-audit 2026-10-30
| ID | Severity | Verdict | Disposition |
|---|---|---|---|
| #1 A03 `a89d7624` truncated under CoN | MAJOR | **CONFIRMED** | Log CoN+JSON **attribution**; do **not** claim clean +1/8 accuracy (Reading A). Watch G5 CoN token pressure; optional later `finish_reason` logging. No A03 rerun required to continue. |
| #2 `finish_reason` not on predictions | MINOR | **CONFIRMED** | Add later for G5+; not blocking. |
| #3 `answer_*` in history ids | MINOR | **CONFIRMED** | T28 later. |
| #4 config `prompts.reader` vs effective CoN | MINOR | **CONFIRMED** | Behavior OK; improve resolve/manifest later. |
| #5 `writer_items` on F-FULL | NOTE | **CONFIRMED** | Naming only. |
| #6 Mixed git_sha A03 vs A01 | NOTE | **CONFIRMED** | Ledger note: comparison var = CoN+JSON. |
| Overall | — | **TRUSTWORTHY WITH CAVEATS** | Log G1 incl. A03 CoN+JSON; continue to G5 after trajectories. |

### Trajectory dispositions — G4 2026-10-30 ([G4 audit-trajectory](bc-747dcfe7-ebd0-5b25-bf50-bc0d6d79c630))
| ID | Severity | Verdict | Disposition |
|---|---|---|---|
| #1 A28≡A07 cleared | NOTE | **CONFIRMED** | Clearance; G4 CONTINUE. |
| #2 A28 canary thrash >≤2 | MAJOR | **CONFIRMED** | Enforce **1 canary → 1 full → gate** after named harness; no A28 cold re-pin for cache hygiene. |
| #3 G5 canaries raced early | MAJOR | **CONFIRMED** | Mitigated (no full G5). Keep lock; optional re-canary on HEAD before full. |
| #4 G1 experiment owed | MAJOR | **CONFIRMED then CLEARED** | `2026-10-30-audit-experiment-results-G1.md` now saved TRUSTWORTHY WITH CAVEATS. |
| #5 Warm A28 query cache | MINOR | **CONFIRMED** | Accept; no re-burn. |
| #6 Stale W2 runbook | MINOR | **CONFIRMED** | Struck obsolete G5-first/A28-after line above. |
| #7 Flat metrics | NOTE | **CONFIRMED** | No action. |
| Overall | — | **CONTINUE** | After G1 trajectory: G5 full under process lock. | 

## Next runbook (after blockers closed)
1. Finish **G5** (A34–A37; A32–A33 pinned) → gate → experiment audit → trajectory → EXPERIMENTS.
2. **G6** same loop.
3. **G7→G8→G9** same loop (writers; 2× estimate headroom).
4. Merge to `master` when each audited slice is ready (default).

## Prior Gate 1 (INVALID as method evidence)
1. [done] Phase A–D historically (S setting, Gate0/1, story, reorg, B-CRUD batch).
2. [superseded] Those real runs are **not attributable** (HANDOFF T01–T11). Correction row `stage2-S-debug8-INVALID` written.

SPEC-CHANGE? open, accepted for this stage pending human confirm (T33):
- A03 on S (catalogue: oracle).
- A45 on S (catalogue: M).
- T30 CRUD related-fact retrieval (not first-40 only) — recorded here.

## Prep
- [done] P1–P5 plan freeze, spec.mdc patch, flat audits, ARCHITECTURE (merged via #6).

## W1 code prerequisites
- [done] T32 invariants + `scripts/check_gate.py` (fails on pre-fix results; planted-bug note in audits/).
- [done] T19/T03 v2 cache validity + schema in key.
- [done] T18 no 429 fallback; T16 HTTP `real_calls`; T17 estimator improved.
- [done] T01 writer block 8000 tokens; T02 WriteStats; T04 writer.jsonl; T30 related-fact CRUD; T31 no gold into writer.
- [done] T05 no positional fallback; T11 RRF norm; T12 G-SC seeds.
- [done] T06 A09 k=10; T07 A36 recite:false; T08 A24 tree; T09 D-TIME heuristic window; T10 follows writer fix.
- [done] T13 PROXY labels; T20/T21 metrics; T34 pin file.
- [done] Gate0 fake A01–A46; `check_gate.py --fake` exits 0.
- [done] Writer `batch_n=3` after canary truncation at batch_n=5 / 4000 tokens.
- [done] `proxies_for`: skip F-FULL/F-ORACLE/F-NONE; include C-TIERS/C-TREE. Pre-fix G1 pins still list stale `dense=hash256` on A01–A04 manifests — remanifest/rerun after budget (labels only; answers unchanged).

## W2 group loop (2026-10-29 UTC day, budget ended at 937/950)
- [done] Canaries A15/A18/A13/A22/A41/A40 (writers ok after batch_n=3; A41 confidence works).
- [done] G1–G4 full real debug8 pinned in `results/lme/gate_s02.json`.
- [partial] G5 started A32–A33; remaining A34–A37 + G6–G9 blocked on daily cap.
- [done] G1–G2 `audit-experiment-results` saved. Source: [Audit G1–G2 pinned runs](bc-06ed8156-66d5-584a-9e57-399bed5c6151). Verdict TRUSTWORTHY WITH CAVEATS.
- [done] G3–G4 `audit-experiment-results` saved. Source: [Audit G3–G4 pinned runs](bc-38b87837-be9e-5e07-82e7-45849fcaa56f). Verdict **NOT TRUSTWORTHY** (A25 PROXY, A28=A07).
- [done] G1–G2 `audit-trajectory` saved. Source: [G1-G2 audit-trajectory](bc-b128a9b0-15c5-5ba3-9ddb-dbbc88f742c1). **ADJUST→(a)**.
- [done] G3 `audit-trajectory` saved. Source: [G3-G4 audit-trajectory](bc-f0873925-0c4d-50f1-a184-ea6ef1648fe3). **CONTINUE** — G3 attribution-OK post-A25 relabel; leave pins; no G3 rerun. Experiment-audit file still says NOT TRUSTWORTHY (joint G3–G4) — hygiene debt until final/all or G3-only re-check (0 calls); not a spend reason.
- ~~[obsolete] G4 ADJUST→(a) G5-first / A28 after G5~~ — **superseded** by blocker board + 2026-10-30 G4 trajectory CONTINUE (A28/A03 fixed first).
- [partial] EXPERIMENTS: G1–G4 Keep (caveats) on 2026-10-30 re-audits; G5+ pending.

### Audit dispositions — G1–G2 (from experiment audit)
| ID | Severity | Verdict | Disposition |
|---|---|---|---|
| #1 A03 `json:true` inert on F-FULL | BLOCKING | **CONFIRMED** | **(A)** Log A03 pin as **CoN-only**; JSON no-op on F-FULL. No JSON attribution from this pin. Defer path fix+rerun (~16 calls) until claiming JSON-on-full; not required to continue. |
| #2 G1 manifests false `dense=hash256` | MAJOR | **CONFIRMED** | Code `proxies_for` fixed; ledger PROXY empty for A01–A04. Stale pin manifests noted. |
| #3 `answer_*` in stored id fields | MINOR | **CONFIRMED** | Do not block logging; remap later (T28). |
| #4 A10 λ pin 0.7 ≠ YAML 0.35 | MAJOR | **CONFIRMED** | Log λ=**0.7**; aligned `configs/archs/A10.yaml` to 0.7 to match pin. |
| #5 G2 PROXY must stay in ledger | MAJOR if omitted | **CONFIRMED** | Keep PROXY labels on A06–A10 rows. |
| #6 Answer vectors close; retrieval is signal | NOTE | **CONFIRMED** | No ranking claims from 1/8 on n=8. |
| #7 pin git_sha ≠ later handoff | NOTE | **CONFIRMED** | Reproduce from run commit + resolved config. |
| #8 Pending-audit draft rows | NOTE | **CONFIRMED** | Promote G1–G2 now with caveats above. |

### Audit dispositions — G3–G4 (from experiment audit)
| ID | Severity | Verdict | Disposition |
|---|---|---|---|
| #1 A25 `proxies: []` with C-TIERS/hash dense | BLOCKING | **CONFIRMED** | Relabeled pin manifest to `dense=hash256` + note. Tightened `check_gate` for C-TIERS/C-TREE and empty proxy lists. Positional core `s000#r0..r2` noted (NOTE #2); not preference-aware. |
| #2 A28 retrieval identical to A07 | BLOCKING | **CONFIRMED** | **Do not log A28 as D-TIME success.** Attribution-failed / T09 open. Gate now fails D-TIME when retrieval==parent. Cold rerun+tighter window after budget before any positive claim. |
| #3 A28 warm query cache pin | MAJOR | **CONFIRMED** | Prefer cold pin after cache bump when re-running A28. |
| #4 HyDE texts omitted from query.jsonl | MINOR | **CONFIRMED** | Log `hyde_texts` later; A29 still attributable via calls+retrieval move. |
| #5 Gate missed A25/A28; brief/gate diverge | MAJOR | **CONFIRMED** | Gate tightened (above). Group gate JSONs present after re-check: G3=0, G4=1 (A28). |
| #6 pin git_sha ≠ handoff | MINOR | **CONFIRMED** | Cite run `git_sha` in ledger. |
| Partial log OK? | — | **CONFIRMED** | Log A11/A12/A17 and A27/A29/A30/A31; hold A28; A25 only with PROXY+core note. Group verdict remains NOT TRUSTWORTHY until A28 fixed. |

### Trajectory dispositions — G1–G2 ([G1-G2 audit-trajectory](bc-b128a9b0-15c5-5ba3-9ddb-dbbc88f742c1))
| ID | Severity | Verdict | Disposition |
|---|---|---|---|
| #1 Batched past audit gate | MAJOR | **CONFIRMED** | Error (not waived). Catch-up audits kept pins (alt **a**). Going forward: no next group without saved experiment+trajectory audits. |
| #2 A43 `validation_failed` 400 calls | MAJOR | **CONFIRMED** | Superseded waste; not next-day priority. Reserve ≥1.5× group estimate before starting a group. |
| #3 A28 thrice | MAJOR | **CONFIRMED** | Rerun cap ≤2; A28 held from experiment audit; no further A28 until cold fix plan. |
| #4 Identical G1/G2 experiment files | MINOR | **CONFIRMED** | Accepted debt; later groups get separate files. |
| #5 EXPERIMENTS pending rows early | MINOR | **CONFIRMED** | G3–G4 rows now partial-keep / A28 hold after experiment audit. |
| #6 `all` gate mixes old/fake | NOTE | **CONFIRMED** | Trust pinned group gates only before G7. |
| Overall | — | **ADJUST → (a)** | No more real runs today; G3–G4 trajectory catch-up; ordered resume after UTC reset. |

### Trajectory dispositions — G3 ([G3-G4 audit-trajectory](bc-f0873925-0c4d-50f1-a184-ea6ef1648fe3))
| ID | Severity | Verdict | Disposition |
|---|---|---|---|
| #1 Experiment verdict string still NOT TRUSTWORTHY | MINOR | **CONFIRMED** | G3 scientifically OK post-relabel; keep partial-keep + note until final audit / optional 0-call G3-only re-check. Do not rerun G3 (~64). |
| #2 A25 positional core | NOTE | **CONFIRMED** | Ledger note only. |
| #3 Batch-past-audit | NOTE | **CONFIRMED** | Catch-up closed for G3. |
| Overall | — | **CONTINUE** | Leave G3; resume ladder after UTC reset without re-opening G3. |

### Trajectory dispositions — G4 (same source)
| ID | Severity | Verdict | Disposition |
|---|---|---|---|
| #1 A28 ≡ A07 / gate red | BLOCKING for G4-complete | **CONFIRMED** | Hold A28; G4 not closed; G5-with-hold OK. |
| #2 A28 thrice + warm pin | MAJOR | **CONFIRMED** | Cold-only next; ≤2 after harness note; invalidate query cache. |
| #3 hyde_texts omitted | MINOR | **CONFIRMED** | Log later; no A29 rerun. |
| #4 Prefer post-tighten gate | NOTE | **CONFIRMED** | Use `G4-20261029_202515.json`. |
| #5 G5 partial before trajectory | MAJOR | **CONFIRMED** | Restored loop next day. |
| Overall | — | **ADJUST → (a)** | G5 rem first; then cold A28 after named window/filter change. |

## W3 closeout
- [done] T25 correction row `stage2-S-debug8-INVALID`.
- [done] T26 `sets/label_notes.json`.
- [partial] `analysis/leaderboard_latest.csv` for current pins; story rebuilt (still mixes old board until all pins).
- [done] T22 A02 rerun with free judge (EXPERIMENTS row `A02-rejudge-free`).
- [done] T24 pre-G9 A42 runs (`20261028_*`, `20261029_152711`) moved to `results/lme/_orphan/A42/`; `analysis/leaderboard.csv` and `orchestration.md` paths updated. T37 deletes still wait for a human.
- [done] Duplicate 2026-10-29 audits removed (identical md5): kept `audit-experiment-results-G1-G2.md`, `-G3-G4.md`; `audit-trajectory-G1.md` renamed `-G1-G2.md` (G2 copy removed). EXPERIMENTS rows s02-G2/G3 now point at the combined files.
- [done] EXPERIMENTS table repaired: blank line before s02-G7 removed; 12 rows with 10 cells got the missing Run ID cell (`see Key Config`). Row content unchanged otherwise.
- [done] `check_gate.py`: A44 D-TIME false positive fixed (identical-retrieval check only when the parent's query is not D-TIME); 1-qid canary with 100 % abstain is a WARN. G9 regated ok (`G9-20261030_210326.json`). G7/G8 stay red on known answer-duplicate debts, carried into s04 `fix_plan.md`.
- [done] Final all-groups audit → `audits/2026-10-31-audit-experiment-results-all-groups.md` (sha256 c37debae…); verdict TRUSTWORTHY WITH CAVEATS. Dispositions below.

## Defaults used (ask if wrong)
- A24: real tree implementation (not placeholder).
- A09: k=10.
- T14: proxies only (no new embedder dependency).
- T37: not deleted yet.


## Final all-groups audit dispositions (2026-10-31)
Source: `audits/2026-10-31-audit-experiment-results-all-groups.md`.

| # | Severity | Disposition | Notes |
|---|---|---|---|
| #1 scoped closure vs brief done-test | MAJOR | **CONFIRMED** | Close s02 as scoped: G1–G6 attribution on debug8; G7–G9 canary-only. Not "stage done" under the unamended brief. **Needs human sign-off** (Approvals below). |
| #2 G3 audit trail | MAJOR | **CONFIRMED** | Cause fixed (A25 PROXY label); ledger row `s02-G3-units-v2` cites this report. |
| #3 open fix_plan items | MAJOR | **CONFIRMED** | T22/T24/final audit done this pass; T33/T37 still need human. |
| #4 G7/G8 answer duplicates | MAJOR | **CONFIRMED** | Copied into s04 `fix_plan.md` as not-attributable (A20 structural; A21 reflect fail; A19 null on ADD-only; A16 weak; A22 re-parented + graph walk in s04). |
| #5 Ledger pin/metric match; A02 labelling | MINOR | **CONFIRMED** | Metrics match pins. Correction row `s02-G1-A02-oracle-note` marks A02 as oracle in the G1-v2 cell. |
| #6 Gate JSON lacks run ids; fake folders beside real | MINOR | **CONFIRMED** | Carry to s04: `check_gate` should record checked run ids; fake folders are filtered by `mode` but easy to misread. |
| #7 Error-analysis note (abstain-with-recall) | NOTE | **CONFIRMED** | s04 D3 should count abstain-with-recall-hit as its own failure type. |
| Overall | — | **TRUSTWORTHY WITH CAVEATS** | May start s04 on the scoped claim. |

### Approvals pending human
- [ ] Scoped closure of s02 (G1–G6 attribution; G7–G9 canary-only) — required by audit #1.
- [ ] T33 SPEC-CHANGE (A03/A45 on S) — confirm or reject.
- [ ] T37 delete orphan A42 folders after confirm.
