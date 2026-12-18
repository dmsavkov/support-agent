# Cleanup plan — independent adversarial review

**Reviewer stance:** independent, fresh context, read-only (`git ls-files`, `grep`, `read`, read-only python runs). No file edited except this report. 0 LLM calls made by reviewer.

**Scope update applied (overrides original plan):** `results/lme/` and `spec/stages/` are **protected frozen evidence — KEEP ENTIRELY**. No deletion/move of their contents is proposed anywhere below. Their original-plan counts were still verified arithmetically (see §5) and those deletions are treated as superseded, not as clutter. Adjustments flow into post-cleanup estimates (§5): the 12.7 GB under `results/` and 39 MB under `spec/stages/` stay in HEAD.

**Baseline (HEAD `0b53352f`, branch `master`, 24,291 tracked files):**

```
$ python audit/recompute/minimal_gates.py        -> RESULT: PASS (7/7 packs, exit 0)
$ python audit/recompute/check_tables.py         -> bad 0 (exit 0)
$ python paper/scripts/audit_paper.py            -> RESULT: PASS (exit 0)
$ python -m pytest tests/test_pack_sid_padding.py -q -> 3 passed
$ python audit/recompute/abstention_reconcile.py  -> exit 0 (prior-14 CUR 4.0/TEMP 6.0/SCRATCH 6.0/FREE 4.0)
$ git status --porcelain                          -> clean
```

Canonical CI (`.github/workflows/paper-ci.yml:16-18`) runs exactly `audit_paper.py`, `minimal_gates.py`, `test_pack_sid_padding.py` — three of the scripts the plan as written breaks (B1/B2/B4).

## Verdict

**SAFE-WITH-FIXES** under the scope update. As written (even with `results/lme/` + `spec/stages/` protected), the plan **breaks 2 of the 7 canonical verification scripts outright** (`audit_paper.py`, `test_pack_sid_padding.py`), breaks a kept paper build script (`build_paper.py`), and makes `build_registry.py` regenerate dangling pointers. With the blocker fixes in §3 and the delta in §7, all seven canonical scripts read only kept/protected inputs and pass; the front-door/analysis/audit/paper deletions are then endorsable.

---

## 1. KEEP-SET SUFFICIENCY — trace of every remaining canonical script

### 1.1 `audit/recompute/minimal_gates.py` — PASS, no fix needed (under scope update)

Reads (all protected): `PACKS` globs at `minimal_gates.py:14-22` — S14-PACK-A72, S14-PACK-A75-gold, **S15-PACK-A72 gold_fill, S16-PACK dose0/pres_first/pres_last/a72_chrono** prompts + sibling `predictions.jsonl` (`:59-67`). All under `results/lme/` → kept entirely. Caveat for the record: under the *original* S14-only plan this was a blocker (5 of 7 gates are non-S14 PACK families, only 44 files/≈40 MB); the scope update resolves it. No path fix required.

### 1.2 `audit/recompute/check_tables.py` — PASS

Reads `Path('audit').rglob('*.md')` only (`check_tables.py:3`). Deleting audit `.md` files can only shrink the scan. Residual risk: edits folding TOTAL-PACK/CLEAN-PACK into START-HERE §11 (plan) must keep table column counts consistent or this gate fails (`bad>0`, exit still 0 — it prints, never exits 1; treat output as the gate).

### 1.3 `audit/recompute/sync_master_bundle.py` — PASS (read side)

Reads: `paper/data/numbers.json` (`:13,33`, kept), `spec/stages/s16-presentation/checks/p2-controls-fixed.json` (`:37`), `p4-reasoning.json` (`:56`), `p3-abs-wrapup.json` (`:76`) — all protected spec — and 14 `rp()` prediction globs (`:45-69`). Reviewer glob-checked every `rp()` target: all 14 exist and all are `S14-NEM-*` families (e.g. `S14-NEM-CURpfixd0__union61_dose0_random__rep1`, `…CURr4high…rep2`, `…FREECOTLONGp3long…rep1/2`, `…TEMPb3…`). Writes `numbers.json` (`:98`) — not run by reviewer (read-only constraint); read-side inputs all survive. Note it *preserves* pre-existing `numbers.json` cells it does not recompute (F1/F2/C2/extraction/table_cis inherited) — see B3.

### 1.4 `audit/recompute/build_registry.py` — exits 0 but regenerates dangling pointers (B5)

Reads **nothing** external; hardcodes `insights`/`artifacts` (`:9-83`) and a markdown template (`:90-176`), writes `registry.md` + 2 CSVs (`:85-88,177`). Several hardcoded rows/templates point at files the plan deletes (exact lines in B5). Re-running it after cleanup silently overwrites any hand-fixed `registry.md` with pointers to deleted files. Exit-code PASS ≠ content PASS.

### 1.5 `audit/recompute/abstention_reconcile.py` — PASS

Reads: `spec/stages/s16-presentation/checks/p3-abs.json` (`:46`, protected; its 23 `reused_run_ids` were glob-verified — all `S14-NEM-*` predictions exist), wrap runs `S14-NEM-CURabs12…/TEMPabs12…` (`:66-67`, protected), sample run `S14-NEM-CUR__union61_A72__rep1` (`:43-44`, protected; `next(iter(...))` would crash if absent — it is present), `spec/stages/s14-closeout/findings-ledger.json` (`:75`, protected). Pre-existing minor bug (not plan-caused): ledger rows keyed by `run`, extractor reads `run_id|id` (`:85-88`) → `ids` empty → prints "922 prediction dirs not in ledger" while exiting 0. Optional fix: `r.get('run')`.

### 1.6 `paper/scripts/audit_paper.py` — **FAIL as planned (B1, B2)**

Reads: `paper/draft-v1.md` (`:24`, kept), `paper/refs.bib` (`:64`, kept), `spec/stages/s14-closeout/findings-ledger.json` (`:84`, protected), reasoning predictions `S14-NEM-CUR/CURr4low…` (`:107-110`, protected), `paper/data/numbers.json` (`:125`, kept) — **plus two deleted inputs**: `audit/recompute/outputs/stress_results.json` (`:94`, uncaught load → crash before Q5/Q13/RESULT) and `paper/docs/visuals-and-cases.md` (`:26` def, `:133` read → `FileNotFoundError`). `TODO = …/citations-todo.md` (`:25`) is defined but **never read** (grep: only `:25-26,133` match) — deleting `citations-todo.md` alone would not crash it. Figures are not read by this script at all.

### 1.7 `tests/test_pack_sid_padding.py` — **FAIL as planned (B4)**

Loads `scripts/s15_build_dev_packs.py` + `scripts/s16_build_presentation_packs.py` (`:21-22`). Both import at top level: `from analysis.s10.prompts_extract import load_memories` (`s15…:23`, `s16…:23`). Plan deletes `analysis/s10/` + all `analysis/*.py` → `ModuleNotFoundError` on exec. `prompts_extract.py` is 45 lines, stdlib-only (`re`, `Path`), self-contained.

## 2. RESULTS KEEP-SET (under scope update: moot for deletion, recorded for traceability)

`results/lme/` and `spec/stages/` kept entirely, so every glob above resolves. For the record, reviewer verified: S14-* = 913 files/162.0 MB, non-S14 `results/lme` = 21,138 files/12,572 MB (`git ls-files` + `os.path.getsize`); S15/S16 PACK families needed by `minimal_gates.py` = 44 files.

**What `stress_recompute.py` (plan: delete) uniquely covers** — sole recompute behind `stress_results.json`, consumed by `audit_paper.py:94-99` (Q9 C2/C3 flips) and `gen_numbers.py:34,46-65,129,133,215` (F1/F2/C2/C5/extraction/TVD/judge-meta cells of `numbers.json`):
C1 older A72/A75/A82 hardcoded runs (`stress_recompute.py:93-99`); S15 gold_fill pack sample (`:152`); C3 fresh_v1 S13 cells (`:165`); C4 verification incl. S12/S13 REASON negatives (`:286`); C6 attempts from `spec/stages/s14-closeout/checks/attempts-*.jsonl` (`:324-329`); C8 query fallback A29/A30/A31 `__m_union61` runs (`:366-369`); TVD via `data/longmemeval_s_cleaned.json` + s13/s14 qid artifacts (`:379-388`); judge V11 item-level (`:395-410`); truncation file (`:433`). All raw inputs survive under the scope update (protected tree + judge V11 bundle per M2), so the chain is regenerable *if the script is kept* (B1 fix).

## 3. BLOCKERS

### B1 — Deleting `stress_results.json` crashes `audit_paper.py` (severity: blocker)

Evidence: `audit_paper.py:94` `json.loads((ROOT / "audit/recompute/outputs/stress_results.json")…)` uncaught; Q9-C2/C3 at `:95-99`. Plan deletes the JSON + its generator `stress_recompute.py`. CI runs `audit_paper.py` (`.github/workflows/paper-ci.yml:16`) → red.
**Exact fix (adopted in §7):** keep `audit/recompute/stress_recompute.py` + `audit/recompute/outputs/stress_results.json` (124 KB + 26 KB). Alternative: rewrite Q9 `:93-99` to recompute C2/C3 flips from protected predictions (C2: S14 gold-only vs A75 method; C3: fv2 cells only — fv1 S13 cell coverage would shrink) and accept frozen `numbers.json` base cells. Keeping the chain is smaller and preserves coverage.

### B2 — Deleting `visuals-and-cases.md` crashes `audit_paper.py` Q13 (severity: blocker)

Evidence: `audit_paper.py:26` `CASES = …/visuals-and-cases.md`, `:133` `CASES.read_text(…)` uncaught; Q13 qids `9d25d4e0, gpt4_4cd9eba1, 28dc39ac, 6456829e` at `:134-135`. Plan deletes 9 of 12 `paper/docs` including this one. Also referenced by kept draft `draft-v1.md:224` and `paper/README.md:15`.
**Exact fix:** keep `paper/docs/visuals-and-cases.md` (12.5 KB). Alternative: move the 4 case cards into kept `claim-evidence-map.md` and repoint `CASES` — more editing, same coverage loss risk.

### B3 — Deleting `gen_numbers.py` breaks kept `build_paper.py` and orphans `numbers.json` (severity: blocker)

Evidence: `build_paper.py:3,29` pipeline step 1 runs `paper/scripts/gen_numbers.py` (kept script #1 of 6). `gen_numbers.py:34` reads `stress_results.json` (B1), `:35-39` reads protected s16 JSONs (`p1-presentation`, `p3-freecot`, `p3-confirm`, `p3-abs`, `p0-agent-relabel` — all survive under scope update), `:140-141` hardcoded S14-X notes paths (protected), `:33` ledger (protected). `sync_master_bundle.py` cannot recreate its base cells (F1/F2/C2_oracle/stronger/extraction/table_cis) — it only updates fixed-pack/reasoning/freecotlong/abstention cells on the loaded file (`sync_master_bundle.py:34,38-77`). `audit_paper.py:130` Q5 failure hint also names `gen_numbers.py`.
**Exact fix:** keep `paper/scripts/gen_numbers.py` (with B1). Then the full chain stress→numbers→figures/build/audit is regenerable in HEAD.

### B4 — Deleting `analysis/s10/prompts_extract.py` breaks `tests/test_pack_sid_padding.py` (severity: blocker)

Evidence: test loads builders (`tests/test_pack_sid_padding.py:21-22`); builders import `analysis.s10.prompts_extract.load_memories` at top level (`scripts/s15_build_dev_packs.py:23`, `scripts/s16_build_presentation_packs.py:23`); module is 45-line stdlib-only (`analysis/s10/prompts_extract.py:1-45`, verified read). CI runs this test (`paper-ci.yml:18`).
**Exact fix:** keep `analysis/__init__.py`, `analysis/s10/__init__.py`, `analysis/s10/prompts_extract.py` (3 files). Alternative: inline `load_memories` into both builders (and the ~10 other `scripts/s14_*` importers) — strictly more churn.

### B5 — `build_registry.py` rerun regenerates pointers to deleted files (severity: blocker, semantic)

Evidence: artifact rows `build_registry.py:47` (repo-report), `:48` (00-summary), `:49` (post-s16-addendum), `:51` (subagent-prompt-audit), `:55` (expand_evidence), `:79-81` (s13_closeout/query_extraction/reasoning diagnoses); template `:125` (repo-report), `:145-149` (00-summary/post-s16/evidence-inventory), `:156`, `:174` (repo-report-addendum). Written verbatim to `registry.md`/`registry-artifacts.csv` (`:85-88,177`) — current `audit/registry.md:36,56-60,67,85` and `audit/registry-artifacts.csv:2,3,4,6,34-36` show the same stale rows. Spec rows (`:59-76`) are safe under scope update.
**Exact fix:** before any rerun, delete/replace those rows+template lines in `build_registry.py` itself (not only in `registry.md`), then rerun once. Row `:54` (stress_recompute) becomes valid again under B1 keep.

## 4. MAJOR ISSUES

**M1 — `analysis/*.py` + `s10/s11/s12/dashboard` deletion breaks the non-canonical test suite and ~30 kept `scripts/` importers.** `grep "from analysis"` in `tests/`: 12 files (`test_stats.py:3`, `test_plot_overlap.py:3-4`, `test_plot_lint.py:3-5`, `test_report.py:11`, `test_dashboard.py:8-9`, `test_route.py:2`, `test_s14_loader.py:7`, `test_s14_extract_run.py:7`, `test_s14_packs.py:9`, `test_s12_reader_fix.py:11`, `test_s12_reader_abs.py:9`, `test_robustness_trial.py:425` lazy). In `scripts/`: 41 import matches incl. `s14_replay.py:38`, `s14_pack_builder.py:25-26`, `s12_replay.py:21-22`, `s11_pin_m_union61.py:13`. Plan keeps `scripts/`+`tests/` "untouched" — inconsistent. B4 fixes only the canonical test. **Decision required:** either keep the imported modules (`stats/plots/plot_*/report/registry/stability_matrix/leaderboard/dashboard.server/s12.json_calc/s10.gold_mark…`) or explicitly delete the paired tests/scripts and root-README commands (`README.md:41-44,52`). HEAD `pytest` collection is otherwise red. Not a canonical-7 blocker beyond B4.

**M2 — Judge-validity trim (87→5) contradicts kept `index.csv`/`report.md`.** `analysis/judge_validity/index.csv:2-14` lists 13 canonical check paths (s06×5, s13-rerun, s12×3, s13×4); `report.md:14-44` tabulates all of them; neither includes s14-v11 (verified: index rows are those 13 + 7 legacy spec rows, `index.csv:15-21`). Deleting 82 bundle files leaves the kept index/report pointing at missing bundles, and `scripts/judge_validity.py score` (`README.md:88`) unusable on s14-v11. Item-level loss is uneven: s06×5 + s13-rerun `items/key/verdicts.jsonl` are already 0-byte (verified sizes — hollow bundles, little lost), but s12/s13 blind bundles (3–37 KB each) and s14-v11 (items 19.7 KB, key 21.2 KB, verdicts 8.3 KB) are real; `agreement.json` retains aggregate + the 2 disagreements, but 48/50 recompute (used by `stress_recompute.py:395-410`, `expand_evidence.py:204-213`) is lost. **Fix:** keep full s14-v11 bundle (6 files, +4 vs plan); rewrite `index.csv`/`report.md` rows for deleted bundles to historical-only status (or keep all blind bundles — 87-file trim then mostly void). Plan must choose; silent trim is not acceptable.

**M3 — `evaluations.csv` deletion vs its generator.** Kept generator `scripts/build_results_inventory.py` writes `evaluations.csv` (`:663`) and an `inventory.md` listing it (`analysis/results_inventory/inventory.md:8`; generator `write_md:568`), and reads `results/lme/**` (`:206`, protected ✓), `results/legal/**` (`:291` — plan silent on `results/legal/`, 387 files; assume keep), `spec/EXPERIMENTS.md` (`:180` — spec top-level, plan silent; keep). Deleting the CSV while keeping the generator untouched recreates it on rerun and leaves kept `inventory.md` dangling. **Fix:** edit generator (`:663-666` write + `:568` list) or keep `evaluations.csv` (719 rows vs `_real` 254 — superset by mode, not a duplicate; verified line counts). Also declare kept CSVs frozen if `expand_evidence.py` stays deleted (M4).

**M4 — Deleted generators orphan kept outputs (freeze must be declared).** `expand_evidence.py` is sole generator of kept `method-results-inventory.csv`/`configuration-inventory.csv` (`expand_evidence.py:108-116`); `build_audit_pack.py` sole generator of kept `audit/claims/*` (templates `:110-565`) and kept `evidence-index.csv` (`:687`). `build_audit_pack` templates are already stale vs bannered claims (e.g. template M-validity embedded 798 totals, `build_audit_pack.py:538`; live `claims/M-validity.md` corrected to 910 — verified read) — deleting it is protective, but registry/START "regenerate" wording (`registry.md:35,67`, `START-HERE:154` for numbers.json) must be scoped to the surviving generators (ledger/inventory under protected tree; numbers via B3 chain; registry via B5-fixed builder).

**M5 — Unspecified files (plan silent; assign explicitly):** `audit/recompute/README.md` (lists deleted scripts as run commands `:8-11` — delete or rewrite), `paper/README.md` (rows `:14-24` point at deleted docs/scripts — update), `paper/ru-glossary.md`, `paper/titlepage.typ`, `paper/ru/report-ru.typ` (build input, `build_paper.py:73` — keep), `paper/slides/figures/fig*_slide.pdf` (build inputs, `presentation.typ:153,164,198` — keep, §7), `analysis/.gitkeep`, `docs/audit/paper-core.md` (exists ✓, 1 file; registry pointer `registry.md:34` valid — keep), `results/legal/` (keep), spec top-level `ARCHITECTURE/EXPERIMENTS/PROJECT/common-traps` (keep; `EXPERIMENTS.md` read by M3 generator).

**M6 — Folding TOTAL-PACK/CLEAN-PACK "essentials" into START-HERE §11 imports stale counts.** `audit/evidence-inventory.md` embeds the stale 798/321/340 snapshot (verified: `"n_runs": 798`); `CLEAN-PACK.md` tier counts (T1=153 etc.) and `TOTAL-PACK-INDEX.md` inventories are pre-cleanup numbers. **Fix:** replace `START-HERE:145` pointer with post-cleanup reading order only; do not fold counts. §11 also points at deleted `00-summary.md` (`:155`) — update that line too.

**M7 — Figure-PDF deletion vs generators/build.** `make_figures.py:20-23` saves PNG+PDF per figure; `build_paper.py:43` rewrites `.png}`→`.pdf}` for LaTeX. Deleting tracked `paper/figures/*.pdf` (4) is regenerable churn, not a canonical break — but say so, or gitignore. Slides PDFs are different: no PNG twins exist (`make_slide_figures.py:54,80,98` PDF-only) and `presentation.typ` embeds them — keep (§7) or regenerate-before-build must be documented. `check_slides.py:17` reads untracked `paper/slides/presentation.pdf` (build output) — unaffected.

## 5. COUNTS VERIFIED + POST-CLEANUP ESTIMATE (scope-update basis)

Commands: `git ls-files` counts + `os.path.getsize` sums (reviewer python). HEAD: **24,291 tracked files, 12.791 GB**.

| Plan claim | Verified | Status |
|---|---|---|
| front-door 44 copied files | 44 tracked, 1.32 MB; builder copies 41 + MANIFEST + hand README/`.gitattributes` (`build_front_door_pack.py:17-52`) | ✓ correct; sampled sha256 front-door↔canonical identical (01-story, C1, numbers, draft, judge-readme) |
| judge_validity 87→5 | 87 = 3 top + 14 checks×6; keep-5 arithmetic ✓ | ✓ counts; ✗ M2 semantics |
| s14 checks 247 / artifacts 19 / audits 8 | 247 / 19 / 8 exact | ✓ but **superseded** — spec protected, do not delete |
| spec s00–s13 ~758 | 758 exact (5+5+28+13+15+67+66+43+19+30+98+183+31+65+90) | ✓ arithmetic, superseded |
| results: S14-* 913 / 0.16 GB; non-S14 21,138 / 12.57 GB | 913 / 162.0 MB; 21,138 / 12,572 MB; lme total 22,051 | ✓ arithmetic, superseded — both kept entirely |
| leaderboard byte-duplicate | sha256 equal, 81,722 B, 450 lines each (`leaderboard.csv`≡`leaderboard_latest.csv`) | ✓ |
| evidence-inventory stale 798 | embedded `"n_runs": 798, VALID 321, EXCLUDED 340` | ✓ |
| paper/docs 12, keep 3 delete 9 | 12 tracked; names match plan lists | ✓ |

**Original plan restricted to non-protected areas:** deletions = front-door 44 (1.32 MB) + audit 27 (`TOTAL/CLEAN/00/evidence-inv/post-s16` 5 + meta 14 incl. `lenses/` 5 + recompute 6 scripts & 2 outputs) 0.41 MB + analysis 130 (incl. judge −82, `evaluations.csv`, s10 11/s11 3/s12 2/dashboard 3/groups 1/story 1/report_assets 4/reports 2/`*.py`) 1.65 MB + paper 16 (`PAPER-CONTEXT`, 9 docs, 4 figure PDFs, `gen_numbers`, `apply_citations`) 0.23 MB = **217 files, 3.60 MB → post-cleanup 24,074 tracked files, 12.787 GB** (−0.03% size; `results/` 12.73 GB + `spec/stages/` 39 MB untouched). Slides PDFs (3, 57 KB) excluded above (ambiguous in plan).

**With §7 amended keeps** (+stress 2, +visuals 1, +gen_numbers 1, +analysis.s10 trio 3, +judge s14-v11 extra 4, +slides PDFs 3; −recompute README 1): **≈24,087 tracked files, ≈12.788 GB**.

## 6. WRONGLY-DELETED LOAD-BEARING POINTERS (kept docs → planned deletions) + RISKS

Pointer fixes required (or keep target): `START-HERE-newcomer.md:145` (TOTAL-PACK), `:155` (00-summary); `claims/C1.md:45` + `claims/C2.md:35` (`assumptions.md`), `claims/C1.md:57` (`post-s16-addendum.md`); `audit/minimal-audit-gates.md:17` (commands deleted `check_s16_packbug.py`); `audit/registry.md`+artifacts (B5); `abstention-reconciliation.md:3` + `ledger-supplement.md:3` (cite deleted `front-door-independent-review.md` — reword to git-history/PR #48 provenance); root `README.md:3` (front-door banner — plan's noted fix), `:12,23` (`PAPER-CONTEXT.md`), `:41-44` (analysis module commands, M1); `paper/draft-v1.md:190` (`draft-v1-audit.md`, main-text limitations) + `:224` (Appendix F tracking list: assumptions/visuals/citations-todo/quality-gates/draft-audit/lessons/gen_numbers/check_s16_packbug); `paper/docs/claim-evidence-map.md:45`, `notation-and-names.md:8,96` (`draft-v1-audit`, `lessons-…`); `paper/README.md:14-24`; `judge_validity/index.csv+report.md` (M2); `results_inventory/inventory.md:8` (M3); `audit/recompute/README.md:8-26` (M5). Kept s16/s14 stage docs point only into protected `spec/stages/` — safe under scope update (verified: START `:159`, master `:7` evidence-index kept).

Risks understated by plan: (i) **numbers chain** — without B1/B3, `numbers.json` base cells (F1/F2/C2/TVD/judge-meta) become unregenerable from HEAD (raw protected runs remain; script resurrection from git history possible — the loss is HEAD reproducibility, which is the plan's own criterion). (ii) **judge auditability** — M2. (iii) **audit trail** — `draft-v1-audit.md` (43 KB sign-off record; `audit_paper.py:3` docstring gates on clearance recorded there) and `front-door-independent-review.md` (42 KB) leave HEAD; git history retains them per user premise. (iv) **ledger/inventory regeneration is SAFE under scope update** (all inputs protected: `s14_build_ledger.py:36,57-63,364,476-499` reads results/spec s12/s13 + sets — verified read) — original-plan risk is resolved, do not "fix" Q12 expectations.

Endorsed as safe (no kept pointer after §7 edits): front-door/ + `build_front_door_pack.py` (byte-duplicates verified); `clean_pack_measure.py`; `check_s16_packbug.py` (draft `:224` itself: "not a release gate… `minimal_gates` supersedes"); `expand_evidence.py`+`expanded_results.json`+`evidence-inventory.md` (stale 798, M4 freeze declared); `build_audit_pack.py` (stale templates, M4); audit meta cluster incl. `lenses/` (only deleted docs reference them; content overlaps claims/START §9); analysis `repo-report*`/diagnoses/`leaderboard*` (M1 tests caveat aside); `apply_citations.py` (one-shot, already applied — `apply_citations.py:36-50` asserts 0 remaining; update `paper/README.md:17` row); `PAPER-CONTEXT.md` after root-README pointer fix.

Missed clutter in kept set (hash scan `audit+analysis+paper`): only duplicate groups are empty files (`.gitkeep`s + hollow judge jsonl, M2) and the leaderboard pair (deleted). Root: `main.py` is a legitimate entrypoint (verified, keep); `spec-mdc-patch.md` (1.6 KB suggestion note for `.cursor/rules/spec.mdc` — target is submodule gitlink `.cursor`, applicability **not found** in HEAD tree) is a stale-clutter candidate (optional, §7). `docs/audit/paper-core.md` exists and is referenced — keep.

## 7. FINAL RECOMMENDED AMENDED DELETION LIST — DELTA ONLY (vs plan, scope-update basis)

**Remove from delete list (keep):**
1. `audit/recompute/stress_recompute.py`, `audit/recompute/outputs/stress_results.json` (B1/B3).
2. `paper/docs/visuals-and-cases.md` (B2).
3. `paper/scripts/gen_numbers.py` (B3).
4. `analysis/__init__.py`, `analysis/s10/__init__.py`, `analysis/s10/prompts_extract.py` (B4).
5. `analysis/judge_validity/checks/s14-v11/{manifest.json,items.jsonl,key.jsonl,verdicts.jsonl}` — judge keep becomes 9 files (M2).
6. `paper/slides/figures/fig{1,2,3}_slide.pdf` — explicit keep (M7).

**Add to delete list:**
7. `audit/recompute/README.md` (stale run list; or rewrite — deletion simpler).
8. Optional: `spec-mdc-patch.md` (verify `.cursor` rules first; not verified).

**Mandatory pointer/generator edits bundled with the deletions (not deletions themselves):** B5 registry rows+template in `build_registry.py`; §6 pointer lines (START-HERE, claims C1/C2, minimal-audit-gates, root README incl. M1 commands, draft `:190/:224`, paper README, claim-map/notation, abstention/ledger-supplement provenance wording); M1 decision (keep imported analysis modules **or** delete the 12 listed test files + dependent `scripts/s1*` importers — plan must pick one); M2 index/report rewrite; M3 `build_results_inventory.py` evaluations write+listing **or** keep `evaluations.csv`; M5 assignments (`results/legal`, spec top-level, `docs/audit/paper-core.md`, paper `ru/`/`titlepage` — keep).

Everything else in the plan's non-protected deletion lists (front-door 44; audit wrappers/meta/lenses + 4 recompute scripts + `expanded_results.json`; analysis stale/dupes/dirs per M1 decision; paper `PAPER-CONTEXT`, 8 remaining docs, 4 figure PDFs, `apply_citations.py`) is endorsed subject to those edits. **No changes to `results/lme/` or `spec/stages/`.**

**Not found (explicit):** no kept canonical script reads `paper/figures/*.pdf`, `analysis/leaderboard*`, or front-door copies; `audit_paper.py` TODO variable unused; s14-v11 row absent from `judge_validity/index.csv`; `.cursor/rules/spec.mdc` content not in HEAD (submodule gitlink) so `spec-mdc-patch.md` applicability unverifiable.
