sha256: 3bd1b5c27c237cab6ea77042b0fc3f7f43af27462ec6c097e0140d291412c0cf

# audit-experiment-results audit - s07-legal-retrieval - 2026-11-01

Snapshot: commit **fad83c6** (handoff); working tree advanced to **b1b89ff** which rewrote `predictions.jsonl` to one `index=all` row per query (metrics unchanged). Runs: reference/B1-2000/D6-route/D6-short `debug16` `20261101_161622`…`161824`; D6-route/D6-short `val80` `20261101_161913`…`161955`; prior reference/B1-2000 val80 `20261031_*`. Key artifacts: `checks/debug16-inspect.md` sha256 `d03fde4f…dfd71`; `debug16-inspect.json` `2d10d929…310e210b`; `checks/gate.md` `3e63d3d7…1a64ce41`.
Auditor model: Cursor cloud agent, `run-info.originalModelName=null` (inherit / Composer).
Purpose: Can these results be trusted as evidence for the stage goal? | Decision it feeds: are debug16 win/loss claims and the D6-route vs D6-short split trustworthy enough to pick 2–3 arms for confirm200?

## Verdict
**TRUSTWORTHY WITH CAVEATS** — the quantitative shared-index numbers, one-factor D6 split, 0 LLM calls, and “no confirm200 yet” hold; confirm200 on **D6-short, D6-route, B1-2000** is justified, but the debug16 side-by-side **top-chunk / why** text is not reliable evidence of those scores.

n / out / excluded: debug16 EN 16/16/0 (RU 8/8/0); val80 EN 80/80/0; val80 RU predictions 40, headline `all` n=39 after short-doc drop (1 excluded). PROXY: none. Headline delta: D6-short − D6-route on EN val80 MAUD **+14.0 pt** (bootstrap 95% CI **[+4.3, +25.8]**, n=20); on EN all **+3.7 pt** CI **[−0.3, +8.3]** (crosses 0); RU all (drop short) route − short **+3.7 pt** for route, CI **[−0.2, +10.2]** (barely crosses 0). Confidence in the *ranking for confirm200* is high; confidence in inspect *narratives* is low until tops are regenerated on the full mini corpus.

Blocking, in order of impact:
1. None for the confirm200 arm-pick decision itself.

## Issues

### #1 Inspect write-up mixes full-corpus scores with split-corpus top chunks - MAJOR
**What's wrong.** In `legal/inspect.py`, WIN/LOSS and recall come from `_score_arm` → `score_all`, which indexes documents for **all** language queries (EN 72 docs). Displayed top chunks and `_why(...)` use `_ranked_for` on **debug16 queries only** (EN 15 docs). Those are different retrievals. On EN, mean recall under the small corpus is inflated (e.g. D6-route 64.5 → 77.0; reference 27.8 → 48.0). Several LOSS rows show a gold file in top1 with high overlap while the scored class is FC1 / recall 0.

**Evidence.** Recompute for `legalbench-rag-27e81751-…` / D6-route EN: ALL_DOCS R@64=0.0 (wrong doc); SEL_DOCS R@64=1.0 (gold doc). Inspect.md for that row: `LOSS … class FC1` with top1 `contractnli/AGProjects-NDA.txt` and why `top-1 overlap 0.80` — incoherent with FC1. Disagreement counts ALL vs SEL: reference 5/16, D6-route 2/16, D6-short 2/16 (EN); RU D6 arms 0/8.

**Why it matters for the goal.** Brief intent is understanding *why* a method helped. Contaminated tops/whys can invent or hide FC1 stories. Severity is MAJOR (not BLOCKING for confirm200) because **markers and recall tables still come from the correct full-corpus path** and match `predictions.jsonl`.

**How it arises.** `write_report` scores with `loaded.queries[lang]` (full) then re-retrieves with `_select(...)` only.

**Confidence.** High. Refute by regenerating tops with `_docs_for(loaded.queries[lang], …)` and checking the ContractNLI FC1 row.

**Fix direction.** Pass the same `docs` used by `score_all` into `_ranked_for`; regenerate `debug16-inspect.md`.

### #2 EN overall D6-short vs D6-route gap is weak; MAUD gap is the real split signal - MAJOR (for overclaiming “short wins”)
**What's wrong.** Executor claims short beats route on EN (86.5 vs 82.8; MAUD 57.8 vs 43.8). MAUD is solid; overall EN is not clearly separated.

**Evidence.** Paired bootstrap on val80 per-query recall: MAUD short−route +14.02 pt CI [4.25, 25.80]; EN all +3.69 CI [−0.30, 8.32]. Only 10/80 EN queries differ; 7 of 8 large |Δ|≥0.2 favoring short are MAUD (5) or CUAD (3), and two CUAD rows favor **route**. RU headline favors **route** (95.0 vs 91.2); CI for route−short [−0.2, 10.2] barely includes 0.

**Why it matters.** Picking only D6-short would drop the RU-preferred and CUAD-sometimes-better route factor. Keeping both D6 arms for confirm200 matches the evidence; declaring a single D6 winner does not.

**How it arises.** Short query helps clause match inside a correctly routed long MAUD doc; full query can still win when the after-`;` text is weaker.

**Confidence.** High on MAUD; medium on RU (n=39).

**Fix direction.** Treat confirm200 as comparing both D6 arms (and B1) with per-sub and EN/RU breakdowns; do not collapse to “short wins.”

### #3 Debug16 n=16 win counts are directional only - NOTE (raised toward MAJOR if used alone to pick winners)
**What's wrong.** Claimed EN wins 4/16, 8/16, 9/16, 11/16 are exact, but n is tiny; one routing miss flips a win.

**Evidence.** Recomputed from `index=all` predictions; matches inspect EN section. Val80 independently preserves order D6-short ≥ D6-route > B1-2000 on EN all (86.5 / 82.8 / 67.6).

**Why it matters.** Decision cites debug16 *and* val80; with val80 present this stays NOTE. Without val80 it would be MAJOR/BLOCKING.

**Confidence.** High.

**Fix direction.** Use debug16 for mechanism inspection (after #1 fix); use val80/confirm200 for selection.

### #4 Dual-index predictions at fad83c6; rewrite landed in b1b89ff - NOTE
**What's wrong.** Handoff asked whether dual indexes were still unlabeled. At fad83c6, debug16/val80 D6 folders had *labeled* duplicates (`index=source` + `index=all`, EN debug16 n=32 / val80 n=160). Commit `b1b89ff` dropped source rows; current files are one `index=all` row per query. Metrics `summary.all` always used shared-index rows.

**Evidence.** `git show b1b89ff --stat`; current `D6-route/en/val80/.../predictions.jsonl` n=80 all `index=all`. `inspect.py` `_score_arm` now writes only `_tag(shared_rows, "all", arm)` (post-rewrite).

**Why it matters.** No metric bias found; inventory snapshot drifted under the auditor.

**Confidence.** High.

**Fix direction.** Freeze audit snapshots; cite b1b89ff as labeling hygiene, not a rescore.

### #5 D6 can regress reference wins via router FC1 - NOTE
**What's wrong.** On debug16 EN, reference wins ContractNLI `…27e81751…` (R=1); both D6 arms score R=0 FC1 on the **full** corpus (router picks another NDA). Not a measurement bug — a real cost of doc1 routing.

**Evidence.** Stored predictions + ALL_DOCS recompute R=0; SEL_DOCS (misleading inspect tops) R=1.

**Why it matters.** Supports keeping a non-routed arm (B1-2000) in confirm200, not only D6.

**Confidence.** High (on full-corpus path).

### #6 plan.md still describes monolithic D6-doc1 as ready - MINOR
**What's wrong.** `plan.md` wave table still lists `D6-doc1` as the combined route+short method “ready”; registry has D6-route / D6-short ready and D6-doc1 held (= short).

**Evidence.** `plan.md` ~line 78 vs `legal/arms.py` and `validate_arms()` OK.

**Why it matters.** Hygiene for later agents; does not change measured results.

## What I could not check
- Full offline re-score of all val80 rows through BM25 (only sampled queries; environment has bm25s in `.venv`). Residual risk: low given sample MATCH to stored recalls.
- Human agreement on FC labels beyond spot checks (rules in `failure.py` only). Risk: FC naming noise; ranking uses recall.
- Exact LLM call ledger beyond `metrics.json` / row fields / inspect `llm_calls: 0` (no separate cache counters for v1a). Risk: low — pipeline hardcodes `llm_calls: 0` and never calls a client.
- Auditor model id (platform returned null).

## Ambiguities and questions
1. **One D6 winner vs both on confirm200.** Evidence favors running **both** D6-route and D6-short (language/sub tradeoff). Executor’s three-arm list already does this — keep it.
2. **Harness baseline vs A10.** Human D4 accepts reference despite four cells outside ±1 (`gate.md`). Auditing against harness, not field-guide retune — correct per D4; A10 remains formally open for those cells.

## Outside the inventory
- Commit `b1b89ff` prediction rewrite after the fad83c6 snapshot.
- Historical `results/legal/D6-doc1/*/val80/` (metrics equal D6-short: EN 86.51, RU 91.25) — supports “held = short.”
- Other wave1 arms under `results/legal/` (not in scope).
- Dirty working tree: `checks/wave1.md` modified (not read for claims).

## What I checked and found clean
- A11 one-factor: `validate_arms()` OK; D6-route changes only `route`; D6-short vs D6-route changes only `query`; B1-2000 only `chunk`.
- Code path: router uses text before `;`; D6-route chunk query = full `query.text`; D6-short = after `;` (`pipeline._routed` / `_question_parts`); all sampled queries contain `;` and short≠full.
- Recomputed R@64 from raw docs for maud:1161, maud:0012, privacy_qa:0002, RU `…564e7e0b…` — matches stored for D6 arms (and reference/B1 where compared); gold slices match document text.
- EN debug16 win counts 4/8/9/11 and recalls 27.8 / 56.6 / 64.5 / 75.0 match predictions and inspect EN section.
- RU debug16 recalls 17.9 / 53.8 / 86.5 / 86.4 match.
- val80 D6-route/short EN all 82.8/86.5, MAUD 43.8/57.8; RU 95.0/91.2 match metrics.
- 8/8 sampled inspect WIN/LOSS markers, recalls, and classes match predictions (why/top reliability covered in #1).
- Ablation not identical: D6-route vs D6-short prediction hashes differ; per-qid deltas concentrated on MAUD.
- No confirm200 directories; A17 not violated for selection-by-confirm200.
- v1a `llm_calls=0` on all audited metrics/inspect JSON; no PROXY/stub arms in the compared set.
- Input/output counts reconcile (after b1b89ff: 1 row/query); RU headline drop_short n=39 documented.
- Reference harness baseline + four gate misses documented in `gate.md`; not retuned in these runs.
- D6-doc1 held config equals D6-short; prior val80 metrics match.

**confirm200 justification:** Yes — run **D6-short**, **D6-route**, and **B1-2000**. Do not treat debug16 top-chunk narratives as mechanistic proof until #1 is fixed; expect short to lead on EN MAUD, route to remain competitive on RU/some CUAD, and B1 to cover non-routed regressions.

---

Verdict: **TRUSTWORTHY WITH CAVEATS**
Blocking: **None** (for confirm200 arm pick)
Report path: return only (executor saves verbatim under `spec/stages/s07-legal-retrieval/audits/`)
