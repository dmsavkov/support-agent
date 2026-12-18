# Clean pack — maximum clarity at full signal

**Method:** measured, not guessed (`python audit/recompute/clean_pack_measure.py`, 0 model calls, tracked files in `audit/ analysis/ paper/ spec/stages/`). Snapshot: master `b8eaca00` (1,326 files); this cleanup adds 2 files (this doc + the measurement script, both T0/T1) — ratios unchanged. **Nothing was deleted from git history.** Scope is reduced by *tiering the reading path* — frozen provenance stays in the repo but leaves the newcomer's way.

## The measurement (1,326 tracked files, 42.8 MB)

| Tier | Files | Share of files | Bytes | Share of bytes | Contains |
|---|---:|---:|---:|---:|---|
| **T0 — Story (read this)** | **11** | **0.8%** | 0.17 MB | 0.4% | Newcomer guide, stress table, registry (md+2 CSVs), paper draft, `numbers.json`, refs+citations, audit summary |
| **T1 — Evidence (verify any number)** | 153 | 11.5% | 3.13 MB | 7.3% | Claims C1–C9, recompute scripts, evidence/method/config inventories, findings ledger, S16 key checks, judge-validity, results inventory, figures+paper scripts, repo-report |
| **T2 — Frozen history / derivable** | 1,162 | 87.6% | 39.49 MB | 92.3% | S00–S13 stage dirs, planted-test stores (largest single files ~5 MB), superseded checks, derivable views |

## Ratio verdict: 0.8 / 0.5 / 0.3 — all three are the wrong shape

| Candidate keep-ratio | Files kept | Reading signal kept | Auditability | Verdict |
|---|---:|---|---|---|
| 0.8 (cut 20%) | ~1,061 | 100% | Provenance randomly amputated; still unreadable as a whole | Useless cut |
| 0.5 (cut 50%) | ~663 | 100% | Half the frozen evidence gone for zero clarity gain | Pointless harm |
| 0.3 (cut 70%) | ~398 | 100% | Still arbitrary — why these 398? | Better, still unprincipled |
| **Tiered (chosen): T0+T1 = 0.12 of files / 0.08 of bytes** | **164** | **100%** | **Full — every number recomputes; T2 remains in git as provenance** | **Best ratio: clarity ↑ ~8×, signal loss = 0** |

Why: signal is not spread evenly. **T0 alone (0.8% of files) carries 100% of the story signal** — conclusions, numbers, caveats. T1 adds 100% of *verification* signal (any number → raw predictions in ≤2 hops). Everything in T2 is either frozen stage history (provenance value only, already summarized by T0/T1), superseded (table below), or derivable by script. Any flat percentage cut either leaves the haystack intact (0.8) or destroys provenance for no gain (0.5/0.3). The tier cut is the only one that is both maximal and lossless.

**Effective newcomer scope reduction: 1,326 → 11 files (99.2% fewer files, 99.6% fewer bytes) to read; 1,326 → 164 (87.6% fewer) to fully verify.** That is the clearest this pack can honestly get: below T0 you start deleting conclusions; below T0+T1 you start deleting the ability to check them.

## The clean pack (exact paths — this is the whole reading+verify set)

**T0 Story (11):** `audit/START-HERE-newcomer.md` · `audit/TOTAL-PACK-INDEX.md` · `audit/master-stress-table.md` · `audit/registry.md` · `audit/registry-insights.csv` · `audit/registry-artifacts.csv` · `audit/00-summary.md` · `paper/draft-v1.md` · `paper/data/numbers.json` · `paper/refs.bib` · `paper/data/citations-registry.csv`

**T1 Evidence (153), by group:** `audit/claims/` (10) · `audit/recompute/` (9 scripts incl. this measurement) · `audit/evidence-inventory.md`, `evidence-index.csv`, `method-results-inventory.csv` (396 runs), `configuration-inventory.csv` (119), `minimal-audit-gates.md`, `s15-s16-review.md`, `post-s16-addendum.md` · `spec/stages/s14-closeout/findings-ledger.json` · S16 checks `p2-controls-fixed*`, `p3-*`, `p4-reasoning*` · `analysis/results_inventory/` (5) · `analysis/judge_validity/` · `analysis/repo-report.md` · `paper/figures/` (8) · `paper/scripts/` (8)

**T2 Frozen (1,162):** everything else tracked under the four roots. Retained in git for provenance; do not read unless auditing a specific historical claim. Largest items are S11 planted-test session stores (~5 MB each) — pure frozen inputs, zero reading value.

## Outdated stuff — handling table (superseded → canonical; frozen originals untouched)

| Outdated / superseded | Canonical replacement (read this instead) | Action |
|---|---|---|
| Pre-fix dose/gold-fill/factorial scores (S15/S16) | Fixed slim controls: dose0 44.0 / gold_fill 41.0 / dose10 40.5 (`p2-controls-fixed`) | Invalid/do-not-cite in registry; history kept |
| `p3-freecot.md` (brief CoT, length target missed) | `p3-freecot-long.md` (length-matched null, 34.0 @159.6 tok) | Registry marks brief arm caveat-only |
| `p4-remainder.md` (stage note) | `p4-reasoning.md` (+`audit/p4-rescore.md`) | Superseded_by_checks |
| `analysis/repo-report.md` (pre-S15/S16) | `audit/registry.md` + `post-s16-addendum.md` (+ repo-report-addendum) | Historical; pointer added |
| `analysis/reasoning_and_formatters_diagnosis.md` (pre-P4) | S14 R3/R4 + `p4-reasoning.md` verified runs | Partially outdated; scoped in registry |
| `analysis/leaderboard_latest.csv` | `analysis/leaderboard.csv` — **byte-identical** (SHA-256 equal) | Exact duplicate; kept (frozen refs by name in S02 plans), classified derivable — safe to delete in a future history-touching cleanup |
| `analysis/results_inventory/evaluations.csv` vs `evaluations_real.csv` | Both generated by `scripts/build_results_inventory.py` | Derivable views; regenerate, never hand-edit |
| `paper/build/`, `*.typst-cache/`, `__pycache__/`, `analysis/_scratch/` | Regenerated by `paper/scripts/*` / recompute scripts | Untracked/ignored; **local scratch + pycache deleted in this cleanup** |

Exact-duplicate groups overall: 14 (mostly legitimately identical frozen inputs across runs, `.gitkeep`, READY markers — provenance, left alone) + the one headline duplicate above.

## What was actually cleaned in this pass

1. **Reading scope cut 1,326 → 11 (T0) / 164 (T0+T1) files** via this tiering — the pack now has an explicit minimal path (above) instead of an implicit everything-is-equal sprawl.
2. **Local noise deleted:** `analysis/_scratch/` (temp scripts) and all `__pycache__/` under audit/analysis/paper (untracked/ignored, zero signal).
3. **Outdated items given canonical replacements** (table above) — no frozen file edited, per repo rule "never edit frozen stage reports to fix status."
4. **Measurement persisted** as `audit/recompute/clean_pack_measure.py` so the ratio stays honest after future runs; re-run it after any big addition.

**Trade-off stated plainly:** T2 remains in the repo (42.8 MB total on disk, ~92% frozen mass). Deleting it would make `git clone` smaller but would break provenance for the 910-run ledger and the retraction record — signal loss for zero reading gain. If disk/clone size ever matters more than provenance, T2 is the *only* safe deletion block, and T0+T1 (3.3 MB) is the extraction if a standalone bundle is needed.

## Verify (0 calls)

```powershell
python audit/recompute/clean_pack_measure.py   # tier table above
python audit/recompute/minimal_gates.py        # PASS
python audit/recompute/check_tables.py         # bad 0
python paper/scripts/audit_paper.py            # PASS, 17/17 citations
```
