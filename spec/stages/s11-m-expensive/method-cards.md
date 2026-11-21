# Method theory — s11-m-eval

Reference file for stage `spec/stages/s11-m-eval/`. Owner: Dmitry. Written 2026-11-21 against master `c804742`.
This file does two things: (1) points at existing method definitions so s11 does not rewrite them; (2) defines the new retrieve-then-write (`pre`) variant in the s10 card shape.

Text marked **EXPECTATION** is a guess before the M runs. It is not a measured fact. S numbers cited as **Observed (S)** are from s09 / s10 / `spec/EXPERIMENTS.md`, not from M.

## 1. Where existing methods are already defined

Cite these paths. Do not paste the method text into the brief, the plan, or the report.

Primary sources, in this order when they disagree on *intent*: `context/v3/method-cards.md` (expectation cards written for s10, including arms added after METHODS-v0.2), then `context/v2/METHODS-v0.2.md` (method IDs and the A01–A64/A59–A61 catalogue), then `configs/archs/<id>.yaml` (what actually runs). `context/v1/METHODS.md` is the earlier catalogue (A01–A46) and is still valid for those ids. Run history, not intent: `spec/EXPERIMENTS.md`.

| Arm / family | In scope here | Defined in | Gap |
|---|---|---|---|
| A72 baseline | Tier A, frozen M baseline | `context/v3/method-cards.md` §1; `context/v2/METHODS-v0.2.md` C-HYBRID, E-RRF, catalogue A07 (A72 is the real-embedder child); `configs/archs/A72.yaml` | none |
| A05 BM25 only | Tier A | METHODS-v0.2 catalogue A05; `configs/archs/A05.yaml`; inventory | no dedicated s10 card (low S priority). Intent is still clear: BM25-only probe. |
| A47 dense only | Tier A | method-cards §7; METHODS-v0.2 A47; `configs/archs/A47.yaml` | none |
| A48 cross-encoder | Tier A | method-cards §8; METHODS-v0.2 E-RERANK, A48; `configs/archs/A48.yaml` | none |
| A74 session pieces | Tier A | method-cards §13; `configs/archs/A74.yaml` | **not** in METHODS-v0.2 or v1. Intent lives in the s10 card + YAML only. Do not invent a METHODS rewrite. |
| A75 k=10 | Tier A | method-cards §6; `configs/archs/A75.yaml` | **not** in METHODS-v0.2 or v1. Same as A74. s10: REFUTED on the S screen; still eligible on M. |
| A81 rounds k=10 | Tier A | method-cards §12; `configs/archs/A81.yaml` | **not** in METHODS-v0.2 or v1. v0.2 has parent A11 (round + hybrid). |
| A82 turns k=10 | Tier A | method-cards §11; `configs/archs/A82.yaml` | **not** in METHODS-v0.2 or v1. v0.2 has parent A12 (turn + hybrid). Best S arm (18/30). |
| A62 temporal prompt | Tier A | method-cards §15; METHODS-v0.2 G-TEMPORAL, A62; `configs/archs/A62.yaml` | none. s10: CONFIRMED for TEMP on S. |
| A63 list-then-count | Tier A | method-cards §16; METHODS-v0.2 G-AGG, A63; `configs/archs/A63.yaml` | none. s10: REFUTED for AGG on the S screen. |
| A64 calibrated abstention | Tier A | method-cards §18; METHODS-v0.2 G-CALIB, A64; `configs/archs/A64.yaml` | none. S direction was negative; still a cheap M probe. |
| A30 decomposition | Tier A | method-cards §14 (with A76/A78); METHODS-v0.2 D-DECOMP, A30; `configs/archs/A30.yaml` | none |
| A77 HyDE | Tier A | method-cards §14; METHODS-v0.2 D-HYDE (catalogue A29 is the parent); `configs/archs/A77.yaml` | **A77** itself is not a v0.2 catalogue row; HyDE is. |
| A50, A78, A76 | Tier B reserve | method-cards §§9, 14; METHODS-v0.2 E-MMR / D-MULTI / D-DECOMP; configs | A76/A78 not in the v0.2 catalogue; intent is in the s10 card + YAML. |
| A59 dated fact ladder | expensive, smoke1 + pre | method-cards §21; METHODS-v0.2 A-FACT, B-EXTRACT, B-BATCH, B-CONSOL, B-FACTSFIRST, catalogue A59; `configs/archs/A59.yaml`; EXPERIMENTS s04-phase3, s05 canaries | none for *native* A59. **pre is new.** Observed (S): hard30 17/30 (+1), 358 calls. |
| A61 two-layer tree | expensive, smoke1 + pre | method-cards §23; METHODS-v0.2 C-TREE v0.2, catalogue A61; `configs/archs/A61.yaml`; EXPERIMENTS s04-phase3 (early run was L1 only, not C-TREE v0.2) | none for *native* A61. **pre is new.** Observed (S): hard30 13/30 (−3), 218 calls. |
| A22 entity graph | expensive, smoke1; pre only if trivial | method-cards §24; METHODS-v0.2 C-GRAPH v0.2 walk, catalogue A22; `configs/archs/A22.yaml`; EXPERIMENTS s02-G8 canary, s04 EVREC (A22 degraded, not ranked) | Native intent is defined; **no scored S hard30 run** (NOT RUN in s10). **pre is new.** |
| A18 CRUD memory | expensive, `pre` only (native infeasible) | method-cards §24; METHODS-v0.2 B-CRUD, catalogue A18; `configs/archs/A18.yaml`; EXPERIMENTS s02-G8 canary (abstain, recall 1.0; no debug8 or pin) | Native intent is defined; **no scored S hard30 run**. **pre is new.** Native ~520/q on M is out of scope as an eval. |
| A16 fact+date keys | not scheduled | method-cards §22; METHODS-v0.2 A-KVTIME, catalogue A16; `configs/archs/A16.yaml`; EXPERIMENTS s02-G7 canary only | Intent defined; **NOT RUN** on hard30. No A16-pre card; not in this window (brief Option 15). |
| A19 validity, A23 PPR, A14 fact keys | not scheduled | method-cards §§22, 24; METHODS-v0.2 catalogue; configs | Intent defined; not in the scheduled list. A19 is the validity sibling of A18; A23 is marked "later" in v0.2. |
| A01 / A03 / A02 / A04 | out | method-cards §§2–5; METHODS-v0.2 F-FULL / F-ORACLE | A01/A03 cannot run on M. A02/A04 are S bounds, not re-run here. |
| A72B EVREC screen | 0-request screen | inventory; `scripts/s08_evidence_recall_screen.py`; `spec/ARCHITECTURE.md` (EVREC tag) | Infra, not an accuracy arm. |
| **pre (all families)** | new | **this file, §2–§5** | No prior definition in METHODS, method-cards, configs, or EXPERIMENTS. |

## 2. Shared card — retrieve-then-write (`pre`)

### pre — write memory only over top-P retrieved sessions

- **Changes:** at write time, run the 0-request hybrid index (same family as A72: BM25 + bge-small, RRF) and build memory only over the top-P sessions (P ≈ 50), not over the full ~500. The family writer (facts, tree, CRUD, or graph) then runs unchanged on that slice. At read time the family is unchanged.
- **Mechanism:** write cost stays close to S-sized (~50 sessions, not ~500), so construction methods can run on M at all. If the gold sessions already sit in the top-P, the writer sees almost the evidence it would have seen on S. The filter is measurable with EVREC at P, before any write call.
- **Why it should help on M (EXPECTATION):** native write on M is ~10× S and does not fit a 61-question set (A59 ~116/q, A61 ~66/q, A22 ~201/q, A18 ~520/q). M is also the first setting where retrieval is expected to hurt (s10: on S, ASM was secondary). `pre` makes that retrieval bottleneck explicit and still lets the writer run.
- **What it trades away:**
  1. **Question-aware write.** Memory is no longer a question-independent store of the history. It cannot be reused across questions. This is a different method from native A59 / A61 / A18 / A22 and must be labelled `*-pre`.
  2. **Recall ceiling = top-P retrieval recall** of the hybrid index. If a gold session is ranked below P, the writer cannot recover it. Measure this with EVREC at P (0 requests). EVREC is not accuracy.
  3. **The "compress the whole history" story is weaker.** Period summaries, graphs, and CRUD no longer see the long tail of sessions.
- **Expected failure modes (EXPECTATION):**
  - `PRE-MISS`: gold session(s) ranked below P → writer never sees them → looks like ASM, but the cause is the pre filter.
  - `WRITE-DROP`: gold was in the top-P and the writer still dropped the fact or the summary (the native family's own risk).
  - `READ-SAME`: the fact is stored, and the reader still fails (TEMP / AGG / OVER-ABS) — the S reader ceiling, unchanged.
  - `STALE-PRE`: the old value ranks into the top-P and the later update does not, so the writer freezes a stale state.
  - Over-claim: a good `pre` score is treated as evidence for a question-agnostic memory store. It is not.
- **Falsified if:**
  - EVREC@P on `m_union61` is below the brief stop (default: any-gold < 0.90 or all-gold < 0.80) — do not spend more write budget on that family until P or the index changes (SPEC-CHANGE).
  - `pre` accuracy on debug8 is ≤ A72 on the same 8 questions — do not scale that `pre` family.
  - Wins vs A72 are only on questions where A72 already had gold in k=5, and the written store is not what fixed them — then this is a reader-side effect, cheaper to test later by replay, not a retrieval win.
  - A gold session is in the top-P and in the written store, and the reader fails the same way as A72 — the family did not fix the S reader errors (possible, and not by itself a reason to drop the family; do not claim a retrieval win).
- **Cost (EXPECTATION, inventory):** A61-pre ~6/q; A59-pre ~11/q; A18-pre ~50/q; A22-pre (if built) scales with the 50-session write, not the 500-session write. debug8 is about 8× those numbers plus one judge call. A18-pre debug8 is ~401 requests and probably does not fit Day 2 leftover.
- **What s11 must answer:** for each `pre` family, was the gold in the top-P (EVREC)? If yes, did the writer store it? If yes, did the reader use it? Those three layers must stay separate in the report.

## 3. Family cards

### A59-pre — dated fact ladder over top-P

- **Changes:** native A59 (dated facts, batch 10, newest-wins, facts first — see method-cards §21 and METHODS-v0.2 A59) runs only on the top-P sessions. Label `A59-pre`.
- **Mechanism:** short dated facts, plus the pre filter. Should still help counting, dating, and updates *when those sessions are in the top-P*, at ~11/q instead of ~116/q.
- **Should fix (EXPECTATION):** `STALE`, `TEMP`, `AGG` on M rows whose gold (including the later update) is in the top-P.
- **Should hurt (EXPECTATION):** `PRE-MISS` and `STALE-PRE` (update session ranked below P); preference / exact-wording questions (same as native A59); `WRITE-DROP`.
- **Predicted vs A72 on M (EXPECTATION):** small gain on KU / TR / MS when EVREC@P is high; no claim on rows the index misses.
- **Falsified if:** debug8 accuracy ≤ A72; most failures are `PRE-MISS`; or, when both the old value and the update were in the top-P, the store still keeps the stale value (`WRITE-DROP` / native STALE, not a pre-filter win).
- **Observed (S, native only):** 17/30, +1, 358 calls. Weak. There is no S observation of A59-pre.

### A61-pre — two-layer tree over top-P

- **Changes:** native A61 (session summaries + period summaries, top-down retrieve — see method-cards §23 and METHODS-v0.2 C-TREE v0.2) runs only on the top-P sessions. Label `A61-pre`.
- **Mechanism:** coarse-to-fine search on the retrieved slice, not on the full M history.
- **Trade specific to this family:** the period layer no longer summarises all ~500 sessions. A61-pre is closer to "summarise the top-50" than to "RAPTOR over M". The original "hierarchy meant for long histories" story is partly voided and must be said out loud.
- **Should fix (EXPECTATION):** only if summarising the retrieved slice beats sending raw top-k sessions to the reader (A72). That is a high bar: native A61 was −3 on S hard30.
- **Should hurt (EXPECTATION):** summaries that drop the gold detail (`WRITE-DROP`); `PRE-MISS`; extra cost with no recall gain vs A72.
- **Predicted vs A72 on M (EXPECTATION):** neutral or a loss unless the slice summaries clearly help MS over many in-slice sessions.
- **Falsified if:** debug8 accuracy ≤ A72; or losses come from summaries that omit gold text that was in the top-P raw sessions (the tree hurt).
- **Observed (S, native only):** 13/30, −3, 218 calls. No S observation of A61-pre.

### A18-pre — CRUD memory over top-P

- **Changes:** native A18 (extract + ADD/UPDATE/DELETE/NOOP over a fact store — see method-cards §24 and METHODS-v0.2 B-CRUD) runs only on the top-P sessions. Label `A18-pre`. Native A18 on M is not evaluated (infeasible).
- **Mechanism:** an editable current-value store, built on the retrieved slice, at ~50/q instead of ~520/q.
- **Should fix (EXPECTATION):** `STALE` / knowledge-update when the later update is in the top-P.
- **Should hurt (EXPECTATION):** a wrong DELETE on the slice; `PRE-MISS` or `STALE-PRE` of the update session; parse / truncation blow-ups (the reason A18 never got a scored S run).
- **Predicted vs A72 on M (EXPECTATION):** unknown. S has only a 1-question canary.
- **Falsified if:** smoke1 or debug8 accuracy ≤ A72; real cost > 1.5× the ~50/q estimate; or CRUD parse/truncation blows up (same stop as other expensive smokes). debug8 of A18-pre (~401 requests) is only run if the day's leftover can hold it plus a 100-request buffer.
- **Observed (S, native only):** s02-G8 canary; abstained with retrieval recall 1.0; no debug8, no pin, no hard30 score. No observation of A18-pre.

### A22-pre — entity graph over top-P (optional)

- **Changes:** native A22 (entity–session graph, 1-hop walk — see method-cards §24 and METHODS-v0.2 C-GRAPH v0.2) on the top-P sessions. Build **only if** the session-list hook is trivial (brief Option 16). Label `A22-pre`.
- **Mechanism:** connect sessions that share an entity, but only inside the slice. A 50-session graph may not show the M-scale connectivity the method is for.
- **Should fix (EXPECTATION):** entity-centred `ASM` / `AGG` when those sessions are in the top-P.
- **Should hurt (EXPECTATION):** entity-linking errors; `PRE-MISS`; a weak graph because the slice is already the retrieved set (little left for the walk to add).
- **Falsified if:** the hook is not trivial (then do not build); or debug8 (if run) ≤ A72; or the walk adds no session that was outside A72's top-k on the same questions.
- **Observed (S, native only):** canary + degraded EVREC; NOT RUN on hard30. No observation of A22-pre.

## 4. How s11 uses these cards
1. Coders of M failure cards do **not** read this file (same rule as s10).
2. EVREC@P and writer-store checks are measured by script, not by coder memory.
3. Verdicts for `pre` families use the falsification lines above and the s10 verdict rule, with `PRE-MISS` / `STALE-PRE` kept separate from native `ASM` / `STALE`.
4. Native families keep their existing cards in `context/v3/method-cards.md`. This file does not replace them.
