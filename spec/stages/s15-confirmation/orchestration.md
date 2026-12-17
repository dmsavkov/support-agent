# orchestration — s15-confirmation (post-hoc addendum)

**Stage path:** `spec/stages/s15-confirmation/`. This file was added after execution to fill the missing sub-agent/audit implementation. It does not rewrite `brief.md`/`plan.md`; it records the gates that should have applied and their retroactive results. Generic agent text remains in `.cursor/agents/`; stage-specific triggers/inventories belong here.

## 1. Agent graph that should have applied

```text
Executor (one Cursor agent)
  ├─ Phase A (0 calls): v1-vs-v2 composition -> gate G5 fresh-exposure count
  ├─ B1 no-context -> gate G1 negative control (non-_abs ≈ 0)
  ├─ B2 gold_fill packs (NEW code path) -> audit-base BEFORE scored runs
  │     ├─ G0 rendered-pack gate: ids round-trip, store hits, non-empty gold bodies
  │     └─ G1 token/position control: state matched/unmatched; dose0 ≈ gold-only
  └─ B3 TEMP ablation (reuse s14 packs/prompts) -> audit-experiment-results after phase
```

## 2. Minimal gates (retroactive)

Canonical checklist: `audit/minimal-audit-gates.md`. Runnable G0: `python audit/recompute/minimal_gates.py`.

| Gate | Trigger in S15 | Retroactive result |
|---|---|---|
| G0 rendered pack | B2 `gold_fill` builder | **FAIL** — 30 empty bodies / 305 sessions; unpadded `s{i}` vs zero-padded store keys |
| G1 negative control | B2 dose/perfect-retrieval claim | **FAIL for ceiling use** — gold_fill cannot be cited as perfect retrieval until rebuilt |
| G2 provenance | B1/B2/B3 runs | PASS for checked NEM runs; ERN halted, no substitute |
| G3 artifact consistency | B3 reuse | PASS; B2 pack status (`ALL` by ids) diverged from rendered bodies |
| G4 label validity | B3 ablation labels | PASS directionally; mechanism still noise-limited |
| G5 fresh exposure | Phase A reuse | PASS as 0-call reuse; no new fresh scoring in B arms |
| G6 cost scope | B2/B3 tables | PASS when extract vs compose scopes are stated separately |

## 3. Citation rules after this addendum

- B1: citable for NEM contamination on union61.
- B3: citable directionally on union61 A72.
- B2 gold_fill absolute scores: **do not cite** as perfect-retrieval ceiling until packs are rebuilt with padded ids, asserted non-empty, and minimal cells rerun.

## 4. Handoff requirement for any rerun

Executor must attach: builder diff, `minimal_gates.py` output, one rendered `prompts.md` sample per pack (first + edge qids), token-band table vs method pack, and negative-control deltas. A fresh `audit-base` reviews raw packs before reader spend.
