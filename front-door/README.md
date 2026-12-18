# Front door — start here (whole project, clean pack)

**You need nothing else open. This folder is the project, in reading order. Outdated numbers are removed or explicitly flagged invalid/superseded — never presented as current evidence.** (One exception to 'nothing else': verification commands at the bottom run canonical scripts in `audit/recompute/` against the full repo.) Canonical originals live in `audit/`, `analysis/`, `paper/`, `spec/stages/`; `MANIFEST.md` proves each copy here matches its source (regenerate with `python audit/recompute/build_front_door_pack.py`).

## 30-second version

We gave a cheap AI model a person's entire chat history (hundreds of conversations), asked questions whose answers hide in there, and measured where it fails: **finding** the right conversations vs **reading** them once shown. Findings: short-history failures are mostly reading failures (10 of 14 had all answer-bearing sessions in front of the model); long-history failures are mixed. Listing dated events before answering is the one pooled-confirmed improvement (+23 pooled on the final exam — current reader +11, historical reader +12; retired pilot +1 noise; per-cell effects noise-sized; ~5× output tokens; abstention safety **not cleared**). Bigger packs, reordering, query rewrites: no gain. Per-session extraction (540 calls) and self-navigating agents: worse than plain reading. Full evidence below.

> **Claim-ID warning (two numbering systems collide):** audit claims C1–C9 in `claims/` vs S16 stage-internal C1–C9 (e.g., S16-C7 = reasoning in `checks/p4-reasoning.md`; audit-C7 = agents/navigation in `claims/C7.md`). Always prefix which system you mean. Closeout claims use F1–F4.
>
> **Code legend:** token = unit of model text • LLM = large language model • pooled = cells summed into one pre-declared total (read per-cell too) • oracle pack = gold-only sessions • dose0/gold_fill/dose10 = gold + 0/5/10 random fillers • A72 = top-5 pack, A75 = top-10 pack • union61 = 61-question dev set, fresh_v1 = pilot, fresh_v2 = confirmation set • CUR = direct prompt, TEMP = structured listing, SCRATCH = generic scratchpad, FREE-COT = brief step-by-step • NEM = `nvidia/nemotron-3.5-super-vl:free` (current reader), ERN = `baidu/ernie-5.5-flash-preview:free` (historical, route gone) • harness = our retrieval/prompt/scoring plumbing • SSOT = single source of truth (`evidence/numbers.json`).

## Read in this order

| # | File | Time | What you get |
|---|---|---|---|
| 1 | **`01-story.md`** | 15 min | The whole execution for a newcomer: setup analogy, 5-step pipeline, 4 question sets, paired-comparison + noise rule, S11→S16 timeline, results R1–R13, defensible conclusions, limits, hostile Q&A, glossary |
| 2 | **`02-results-table.md`** | 5 min | Auditable one-row-per-family table: exact paired baseline, split/n, Δ + interval + win/loss flips, cost scope, status, strongest rival |
| 3 | **`03-paper-draft.md`** | optional | The actual paper draft (abstract = compressed story; §3 results; §6 limitations) |
| 4 | **`claims/`** (C1–C9 + validity) | as needed | One file per paper-core claim: what supports it, what rejects/limits it, with evidence pointers |
| 5 | **`evidence/`** | as needed | Machine-readable proof: 910-run findings ledger, 396-run method inventory, 119 configuration inventory, registry insights/artifacts (34/36 rows: cite / caveat / do-not-cite), `numbers.json` SSOT, verified citations (17 refs) |
| 6 | **`checks/` + `figures/`** | as needed | Load-bearing stage checks: fixed-pack controls (dose0 44.0 gate PASS), length-matched FREECOTLONG (34.0), abstention (original + wrap-up + reconciliation in `evidence/`), reasoning P4 (off 31.0 / low 38.0 / high 39.5), agent relabel, presentation/chrono, SCRATCH-vs-FREE confirm, agents/anatomy + paper figures fig1–fig4 |

## How conclusions map to evidence (the short version)

| Conclusion | Strength | Supports | Limits/rejects |
|---|---|---|---|
| Short-history failures = reading, not finding | Confirmed (final exam) | 10/14 ALL-gold failures (`01-story` R1, `evidence/numbers.json` F1) | Long histories mixed (R1b) |
| Structured listing helps | Confirmed pooled only | +23 [+13,+33] pooled, 6 cells (NEM +11 / ERN-historical +12; `02` R5) | Per-cell noise; pilot +1; ~5× tokens; abstention **not cleared** (R11, `evidence/abstention-reconciliation.md`) |
| It's not just longer output | Tested null for length rival | FREECOTLONG 34.0 @ same tokens (`checks/p3-freecot-long.md`) | Playground n=61, inside noise floor |
| Low reasoning helps this reader | Exploratory, replicated ×2 | off 31.0 → low 38.0 → high 39.5 (`checks/p4-reasoning.md`) | No final-exam confirmation yet |
| Oracle headroom is inflated | Fixed slim controls | gold-only 45 → fixed fillers 41.0/40.5, dose0 44.0 PASS (`checks/p2-controls-fixed.md`) | Pre-fix scores invalid (builder bug); full curve `[TBD]` |
| Reorder / bigger packs / rewrites / extraction / agents (as tested) | Null or negative | `02` R2/R4/R8/R9/R10 | Scoped to tested variants only |
| Benchmark/judge trustworthy enough | Bounded | No-context 0/52; blind judge agreement 48/50 (`evidence/judge-validity-readme.md`) | Human spot-check unfinished; synthetic benchmark |

## Rules of this folder

- **Outdated = flagged, never evidence.** Pre-fix oracle/dose scores survive only as labeled retraction exhibits (claims banners, `evidence/numbers.json` `_superseded`); brief-CoT is superseded by length-matched FREECOTLONG; the pilot +1 is reported side-by-side, never pooled into the headline.
- **Held-out 110:** sealed, never opened — only its existence is documented. No contents anywhere in this pack.
- **Numbers need provenance:** every figure traces `numbers.json` → findings ledger (frozen 910 runs, VALID/LEGACY/INVALID/EXCLUDED) + `evidence/ledger-supplement.md` (14 post-freeze scored runs, #41/#43) → raw `results/lme/` predictions. Verify with 0 model calls:
  ```powershell
  python audit/recompute/build_front_door_pack.py   # refresh copies + manifest
  python audit/recompute/minimal_gates.py            # rendered-pack gate PASS
  python audit/recompute/check_tables.py             # bad 0
  python paper/scripts/audit_paper.py                # PASS incl. 17/17 citations
  ```
- **Scope math** (why this folder is small): full repo pack ≈ 1,330 tracked files/42.8 MB; story tier = 12 files, story+evidence ≈ 170. See `audit/CLEAN-PACK.md`. This front door is the distilled subset of that (41 copied files per MANIFEST.md + this README + MANIFEST.md + .gitattributes = 44 files).
