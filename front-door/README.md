# Front door — start here (whole project, clean pack)

**You need nothing else open. This folder is the project, in reading order, with no frozen history and no outdated numbers.** Canonical originals live in `audit/`, `analysis/`, `paper/`, `spec/stages/`; `MANIFEST.md` proves each copy here matches its source (regenerate with `python audit/recompute/build_front_door_pack.py`).

## 30-second version

We gave a cheap AI model a person's entire chat history (hundreds of conversations), asked questions whose answers hide in there, and measured where it fails: **finding** the right conversations vs **reading** them once shown. Findings: short-history failures are mostly reading failures (10 of 14 had all answer-bearing sessions in front of the model); long-history failures are mixed. Listing dated events before answering is the one pooled-confirmed improvement (+23 on the final exam, ~5× output tokens, abstention risk open). Bigger packs, reordering, query rewrites: no gain. Per-session extraction (540 calls) and self-navigating agents: worse than plain reading. Full evidence below.

## Read in this order

| # | File | Time | What you get |
|---|---|---|---|
| 1 | **`01-story.md`** | 15 min | The whole execution for a newcomer: setup analogy, 5-step pipeline, 4 question sets, paired-comparison + noise rule, S11→S16 timeline, results R1–R13, defensible conclusions, limits, hostile Q&A, glossary |
| 2 | **`02-results-table.md`** | 5 min | Auditable one-row-per-family table: exact paired baseline, split/n, Δ + interval + win/loss flips, cost scope, status, strongest rival |
| 3 | **`03-paper-draft.md`** | optional | The actual paper draft (abstract = compressed story; §3 results; §6 limitations) |
| 4 | **`claims/`** (C1–C9 + validity) | as needed | One file per paper-core claim: what supports it, what rejects/limits it, with evidence pointers |
| 5 | **`evidence/`** | as needed | Machine-readable proof: 910-run findings ledger, 396-run method inventory, 119 configuration inventory, registry insights/artifacts (34/36 rows: cite / caveat / do-not-cite), `numbers.json` SSOT, verified citations (17 refs) |
| 6 | **`checks/`** | as needed | The four load-bearing stage checks: fixed-pack controls (dose0 44.0 gate PASS), length-matched FREECOTLONG (34.0), partial abstention pool, reasoning P4 (off 31.0 / low 38.0 / high 39.5) |

## How conclusions map to evidence (the short version)

| Conclusion | Strength | Supports | Limits/rejects |
|---|---|---|---|
| Short-history failures = reading, not finding | Confirmed (final exam) | 10/14 ALL-gold failures (`01-story` R1, `evidence/numbers.json` F1) | Long histories mixed (R1b) |
| Structured listing helps | Confirmed pooled only | +23 [+13,+33] pooled, 6 cells (`02` R5) | Per-cell noise; pilot +1; ~5× tokens; abstention open (R11, `checks/p3-abs-wrapup.md`) |
| It's not just longer output | Tested null for length rival | FREECOTLONG 34.0 @ same tokens (`checks/p3-freecot-long.md`) | Playground n=61, inside noise floor |
| Low reasoning helps this reader | Exploratory, replicated ×2 | off 31.0 → low 38.0 → high 39.5 (`checks/p4-reasoning.md`) | No final-exam confirmation yet |
| Oracle headroom is inflated | Fixed slim controls | gold-only 45 → fixed fillers 41.0/40.5, dose0 44.0 PASS (`checks/p2-controls-fixed.md`) | Pre-fix scores invalid (builder bug); full curve `[TBD]` |
| Reorder / bigger packs / rewrites / extraction / agents (as tested) | Null or negative | `02` R2/R4/R8/R9/R10 | Scoped to tested variants only |
| Benchmark/judge trustworthy enough | Bounded | No-context 0/52; blind judge agreement 48/50 (`evidence/judge-validity-readme.md`) | Human spot-check unfinished; synthetic benchmark |

## Rules of this folder

- **Outdated = absent.** Pre-fix oracle/dose absolute scores, brief-CoT as final word, and retired pilot headlines are not in this pack; where they matter they are named as retracted (`01-story` §8, `02`).
- **Held-out 110:** sealed, never opened — only its existence is documented. No contents anywhere in this pack.
- **Numbers need provenance:** every figure traces `numbers.json` → findings ledger (910 runs classified VALID/LEGACY/INVALID/EXCLUDED) → raw `results/lme/` predictions. Verify with 0 model calls:
  ```powershell
  python audit/recompute/build_front_door_pack.py   # refresh copies + manifest
  python audit/recompute/minimal_gates.py            # rendered-pack gate PASS
  python audit/recompute/check_tables.py             # bad 0
  python paper/scripts/audit_paper.py                # PASS incl. 17/17 citations
  ```
- **Scope math** (why this folder is small): full repo pack = 1,328 tracked files/42.8 MB; story tier = 12 files, story+evidence = 166. See `audit/CLEAN-PACK.md`. This front door is the distilled subset of that (26 files + this README + manifest).
