sha256: db8185c532e305f2346256ea96d66c5f588b56b60a886d9ae3021e35c48a8256

# audit-base audit - s03-report-infra - 2026-10-30

Snapshot: commit `951e61b1a77e4c4b062d0f9bc224245076e50754`; pin `results/lme/gate_s02.json` sha256 `0967718ac20a8357567b98b4c1b0a6c921bdd533a3aa383facd711de44c2d80e`; design approval `4f10ab6aa5d5cd9fdbcfcf8d92b70d3babf5b05f`; reports `s03_run_a07`, `s03_compare_a05_a07`, `s03_group_a07`, `s03_group_a01` (HTML/data mtime ~2026-10-30T14:11Z; index sha256 prefixes `dd0a23fe`, `9f3a1f73`, `2d57b040`, `013c3a16`); screens dirs hashed `36613dcc` / `e8cd5349` / `0e2b57d5` / `a463a812` (21 PNGs each, true 1366×768 / 1920×1080 folds). Round r4 of 4.

Purpose: can the decision-maker read the correct conclusion from this report in about 2 minutes, and are the numbers behind it right? | Decision it feeds: may this report infra be used to compare configs inside the self-improving loop?

## Verdict

**NOT TRUSTWORTHY** — Vision Q1–Q3 and the statistical/cost headline machinery are readable and recompute cleanly on these four reports, but Vision Q4 (“where it fails”) is systematically wrong on real s02 runs, so the instrument must not yet drive the self-improving loop.

Accuracy, McNemar, MDE, Holm, ESTIMATED cost tags, baselines, PROXY/oracle gating, I1 byte-identity, and I13 design freeze all hold under independent checks. What breaks trust for the handoff decision is that `failure_class` compares `evidence_ids` (original answer-session ids such as `answer_afa9873b_*`) to `reader_context_ids` / `retrieved_session_ids` (remapped `sXXX` ids). On gate runs that intersection is almost always empty, so non-abstention failures are labelled `retrieval_miss` even when `recall_at_k == 1.0` (evidence was retrieved) and even on F-FULL runs with dozens of context sessions. Section 6 and the cards therefore teach the loop the wrong failure mode. Confidence: **high** on the failure-class bug (row-level evidence + runner write path); **high** that stats/I12-vs-data.json otherwise pass.

Comprehension (screenshots + headless Chrome on `file://` pages, **before** `data.json`/HTML source/code/runs): **pass** on Vision Q1–Q3 and baseline name for all four reports in ~2 minutes; Q4 answers **matched the on-screen failure tables** but those tables are later shown to be semantically false (I12 vs `data.json` still passes; truth vs brief failure rules fails). §6: **15** pass (TL;DR fully in `tldr_fold_1366x768.png`); **16** pass; **17–18** pass on sampled tables; **19** pass (group scrollHeight ≈5.4–5.7×768); **20** pass (nav anchors resolve; no horizontal overflow); **21** pass (theme toggle + dark contrast ≥4.5 on sampled text); **22** pass (no CDN/script fetches; SVG xmlns only). Plot rules 1–6,8–11 look satisfied; `plot_lint` OK but does **not** implement brief rule-7 bbox overlap. Invariants: I1 pass (double regen to `/tmp` byte-identical and matches workspace for all four), I2 pass (no banned analysis imports), I5/I7 pass, I8 ok via `set` fallback, I9 pass (A02 only in `#proxy`), I11 partial, I12 pass vs `data.json`, I13 pass (asset hashes = approval commit), I14/I15 pass. Extension items 5,6,9,13,16,17,18 applied after comprehension (see Issues / clean / could-not-check).

Blocking, in order of impact:
1. Failure-class ID-space bug → false `retrieval_miss` on real runs (#1)
2. (none further at BLOCKING for the decision)

## Comprehension answers (screens + browser only; written before data/code)

### s03_run_a07 (`tldr_fold_1366x768.png`, `sec_1_tldr.png`, `sec_5_cost.png`, `sec_6_fails.png`, `sec_9_cards.png`)
1. **Wins:** no comparative winner — single run A07 at **62.5 %** (n=8).
2. **Significant:** no; tags **BASELINE** + **PROXY** (stand-in `dense=hash256`); no SIGNIFICANT.
3. **Cost:** **12.9k tokens/q ESTIMATED**, **2.0 calls/q**; not measured; frontier N/A for winner.
4. **Fails (as shown):** `abstention_error:2`, `retrieval_miss:1`; cards under multi-session / single-session-preference / single-session-user / temporal-reasoning.
**Baseline named:** A07. Uncertainty low on Q1–Q3; Q4 taken from section 6 at face value.

### s03_compare_a05_a07 (`tldr_fold_1366x768.png`, `sec_1_tldr.png`, `sec_6_fails.png`)
1. **Wins:** neither — both 62.5 %.
2. **Significant:** **INCONCLUSIVE**, Δ **+0.0 pt [+0.0, +0.0]**, p=**1.00**, MDE **+22.1 pt**.
3. **Cost:** **13.8k tokens/q (estimated)**, 2.0 calls/q; ESTIMATED; no CHEAPER.
4. **Fails (as shown):** A07 abstention_error:2 + retrieval_miss:1; A05 **retrieval_miss:3**.
**Baseline named:** A07.

### s03_group_a07 (`tldr_fold_1366x768.png`, `sec_1_tldr.png`, `sec_6_fails.png`, `plot_pareto.png`)
1. **Wins:** **none** — all shown lines INCONCLUSIVE.
2. **Significant:** no; largest swing A04 Δ **−50.0 pt** still INCONCLUSIVE (p=0.12, Holm 0.50, MDE +70.0).
3. **Cost:** all **estimated** (164–105.4k tokens/q); Pareto subtitle **frontier omitted (ESTIMATED only)**.
4. **Fails (as shown):** A04 **abstention_error:7**; A05 retrieval_miss:3; A07/A01 abstention+retrieval mix.
**Baseline named:** A07 (also PROXY).

### s03_group_a01 (`tldr_fold_1366x768.png`, `sec_1_tldr.png`, `sec_6_fails.png`)
1. **Wins:** **none**.
2. **Significant:** no; A04 INCONCLUSIVE −50 pt; A12 line tagged **PROXY**.
3. **Cost:** estimated; frontier omitted.
4. **Fails (as shown):** A04 abstention_error:7; A05 retrieval_miss:3; A01 abstention+retrieval.
**Baseline named:** A01 (title + header; not PROXY in primary table).

## Issues

### #1 Failure-class uses remapped session ids against original evidence ids — BLOCKING
**What's wrong.** On real gate runs, `failure_class` almost never sees a non-empty `evidence_ids ∩ reader_context_ids`, so wrong non-abstention rows are classified as `retrieval_miss` even when retrieval succeeded (`recall_at_k = 1.0`) or when the method is F-FULL (no retrieval cut). Section 6, methods-facing failure summaries, and question cards therefore answer Vision Q4 incorrectly. HTML/`data.json` agree with each other and with `failure_class(row)`, so I12-vs-data still passes while the physical claim is false.

**Evidence.**
- Runner stores different ID spaces (`lme/runner.py` ~341–367): `recall_at_k = recall(gold.answer_session_ids, retrieved_original)` but `evidence_ids = gold.answer_session_ids` while `reader_context_ids` / `retrieved_session_ids` = `retrieved_remapped` (`sXXX`).
- Example `A07` / `0a995998`: `evidence_ids=['answer_afa9873b_1',…]`, `reader_context_ids=['s030','s019',…]`, intersection empty, `recall_at_k=1.0`, `failure_class` → `retrieval_miss`. Same pattern on `A05` for all three failures (all recall 1.0 → all `retrieval_miss:3` in `sec_6_fails.png` / `data.json`).
- Across pin arches: **27** `retrieval_miss` rows; **21/27 (78%)** have `recall_at_k > 0` and should not be pure misses. `A01` (F-FULL, `n_ctx=49`) still labels `a89d7624` as `retrieval_miss` with `recall=None`.
- Fixtures use identical spaces (`ev=['s1']`, `ctx=['s1']`), so `tests/test_accounting.py` assembly_drop/evidence_present cases never catch the remap bug.
- Cards surface the contradiction when opened: compare report card for `0a995998` shows `class=retrieval_miss recall=1.0` (Chrome expand of `#cards`).

**Why it matters for the goal.** Brief Vision Q4 and must-have 7 exist so the loop knows whether to fix retrieval vs reading/abstention. A measuring stick that marks evidence-present errors as retrieval misses will send the loop after the wrong configs. Catalogue-adjacent to wrong metric semantics; severity **BLOCKING** for the decision-it-feeds line (loop use). Accuracy/verdict tags are not rescued by this: Q4 is in the standing purpose.

**How it arises.** Pipeline remaps session ids for the reader prompt; recall is computed in the original id space; failure_class later intersects original evidence with remapped context. Historical rows also lack usable `ranked_session_ids` in predictions, forcing the remapped-context branch. Current runner still writes remapped context beside original evidence/ranked, so new runs remain at risk (ranked-vs-context `assembly_drop` would also fire spuriously).

**Confidence.** High. Would lower only if `answer_session_ids` were shown to already be remapped on disk (they are not: `answer_*` vs `s*`) or if a parallel original-id context field were used by `failure_class` (it is not).

**How to verify or refute.**
```bash
python3 - <<'PY'
import json
from pathlib import Path
from lme.metrics import failure_class
pin=json.loads(Path('results/lme/gate_s02.json').read_text())
row=next(json.loads(l) for l in open(f"results/lme/A07/{pin['A07']}/predictions.jsonl") if '0a995998' in l)
print(row['evidence_ids'][:2], row['reader_context_ids'][:2], row['recall_at_k'], failure_class(row))
PY
```
If that prints `retrieval_miss` with `recall_at_k=1.0` and disjoint id namespaces, this finding stands. Refute if intersection is non-empty after a documented intentional remap of evidence ids, or if section 6 is fed a different classifier that uses `recall_at_k` / original-id context.

**Fix direction.** Classify in one id space end-to-end: either store `reader_context_ids` as `retrieved_original` (and keep remapped ids under another key), or map `evidence_ids` through the same `id_map` before `failure_class`. Prefer using `recall_at_k` / ranked-original as the retrieval signal when present. Add a fixture where evidence is original and context is remapped; assert not `retrieval_miss` when recall=1.0. Re-render group/compare reports and re-check section 6 + cards.

### #2 Provenance omits registry `split_sha256`; `config_hash` null on historical runs — MAJOR
**What's wrong.** Section 11 collapses to “Provenance JSON” whose per-run `split_sha256` and `config_hash` are `null` even though the derived registry already has `split_sha256` for the same run id. Config identity is not visible in the report surface the loop would skim.

**Evidence.** `s03_group_a07` `#provenance` JSON: `"run_id": "A07/20261029_160637", "config_hash": null, "split_sha256": null`. Registry row for that run_id: `split_sha256=74b522e2…`, `config_hash=null`. I8 currently falls back to `manifest.set` (`sets/debug8.json`), so these four reports still refuse correctly among claimable runs.

**Why it matters for the goal.** Reproducibility / unfair-comparison detection (extension items 13, 18) and brief provenance schema. Not BLOCKING here because all compared setting=`s` pins share one judge/split string and I8 did not need the hash. Becomes blocking if heterogeneous splits are ever mixed.

**How it arises.** Report provenance is copied from manifests (pre-stage fields) rather than from registry-derived hashes; runner does not yet write `config_hash` on these folders.

**Confidence.** High.

**How to verify or refute.** Diff provenance JSON vs `results/lme/registry.jsonl` for the same `run_id`. Refute if the HTML already inlines the registry hash outside the snippet inspected (`sec_11_provenance.png` shows only the collapsed summary).

**Fix direction.** Prefer registry (or recompute set-file sha) when filling provenance; backfill `config_hash` from saved `config.yaml` the same way stand-ins are recomputed.

### #3 `plot_lint` does not implement §6 rule 7 (bbox overlap) — MINOR
**What's wrong.** Brief I11 says plot-lint checks rules 1–14 including “no overlapping text (bbox intersection test via renderer).” `analysis/plot_lint.py` checks labels, units, n=, colours, whisker stroke counts, hashsalt — not bbox intersection. Group Pareto screens (`plot_pareto.png`) show crowded labels in the mid-token cluster; lint still prints `OK`.

**Evidence.** `lint_svg` / `lint_report_dir` source (no renderer/bbox). Crowding visible on `s03_group_a01/screens/plot_pareto.png` / `s03_group_a07/screens/plot_pareto.png`.

**Why it matters for the goal.** Unreadable plots (catalogue #8) can mis-assign series; mitigated today by legend + tables. MINOR while n=8 debug8 and tables carry the decision.

**How it arises.** Lint scope incomplete relative to the brief.

**Confidence.** High on missing check; medium that current SVGs would fail a real bbox test.

**How to verify or refute.** Run a matplotlib renderer bbox intersection on the Pareto SVGs; if zero intersections, downgrade to NOTE (lint gap only).

**Fix direction.** Add renderer-based overlap lint; reduce direct labels or jitter when >N points share a token band.

### #4 Bootstrap CI percentile depends on prediction row order at fixed seed — NOTE
**What's wrong.** `bootstrap_ci(..., seed=0)` indexes into the array; the same multiset of bits yields `hi=1.0` or `hi=0.875` under different permutations. Reports are consistent with file order (I1 holds), but a reordered `predictions.jsonl` would change displayed CIs without changing accuracy.

**Evidence.** `bootstrap_ci([1,1,0,1,1,0,1,0]) → (0.625,0.25,1.0)`; sorted reverse of the same bits → `(0.625,0.25,0.875)`.

**Why it matters for the goal.** Low for these frozen pins; relevant if anyone concatenates or sorts predictions before reporting.

**Confidence.** High.

**How to verify or refute.** Reorder a run’s predictions and regenerate; if CI unchanged, the implementation was hardened.

**Fix direction.** Sort by `question_id` inside `bootstrap_ci` / report `_acc_cell` before resampling.

## What I could not check
- **Cursor-browser screenshot authoring path.** Used existing `screens/` plus headless Chrome for toggle/nav/details; did not re-shoot into `analysis/reports/**` (read-only). Risk: screens could be stale relative to HTML — mitigated by I1 match of HTML to regen and by live DOM checks.
- **Measured-token / `calls.jsonl` path (I3/I4) on these pins.** Historical runs have `usage_captured` null/false and no `calls.jsonl`; only ESTIMATED from `prompts.md`. Fixture tests cover measured path (`pytest` green) but not re-audited line-by-line here.
- **True bbox overlap quantification** without implementing the missing lint (see #3).
- **Network-blocked offline load** beyond static asset inspection (no `src=`/`fetch` in template/toggle; file:// load succeeded).
- **Full open-coding of 20–30 raw model outputs** beyond failure-class and judge_label checks; risk of uncaught judge/format issues deferred to the separate judge-audit track per brief.

## Ambiguities and questions
1. **Failure-class repair scope.** Reading A: remap is a report-only bug → fix classifier inputs. Reading B: runner must persist original-id context for all consumers. A → stage fix in `failure_class`/`report`. B → harness change. Either way #1 stays BLOCKING until section 6 matches recall/evidence reality. **Executor** should pick A or B; **human** if it touches frozen design (it should not).
2. **Baseline A07 is PROXY.** Brief chooses A07 as default ablation baseline; report correctly tags PROXY and forbids SIGNIFICANT. Whether the loop should prefer `--baseline A01` for headline claims is a **human** policy choice, not an infra defect. Does not change NOT TRUSTWORTHY driven by #1.

## Outside the inventory
- Headless Chrome interactivity dumps under `/tmp/*_after_theme.png`, `/tmp/r4_group_a07_dark_check.png`, and I1 trees `/tmp/r4_i1_{a,b}/` — auditor scratch only.
- Prior audits `spec/stages/s03-report-infra/audits/2026-10-30-audit-base-r{1,2,3}.md` and planted-bug test (read **after** independent view). They matched `failure_class` to HTML without checking id-space vs `recall_at_k`; r3 MAJORs on estimated frontier / cross-report colour / TL;DR Δ CI appear **fixed** on this snapshot (frontier omitted; colours stable; Δ CIs in TL;DR). This round’s BLOCKING issue was not closed by those fixes.
- Accidental `python -m analysis.registry` during this audit rewrote `registry.jsonl` to an identical byte stream (idempotent); restored from pre-copy; `git status` clean for that path afterward.

## What I checked and found clean
- Comprehension Q1–Q3 + baseline name match `data.json`/HTML for all four reports (I12 procedure pass).
- Independent accuracy = `metrics.json` for every pin arch (stop trigger clean).
- McNemar/paired bootstrap/MDE/Holm/verdict for A05 vs A07 and group pairs A01/A03/A04/A05 vs A07 and vs A01 match `data.json` (A04 b01=4,b10=0 → p=0.125; Holm non-proxy 0.50 vs A07 / 0.375 vs A01).
- Label-notes excl. path: drop `370a8ff4`/`0a995998` → 83.3 % (n=6) shown (I14).
- No SIGNIFICANT / CHEAPER tags on estimated-only arms; CHEAPER only in CSS.
- A02 `setting=oracle` only in section 10 (`sec_10_proxy.png`); not in plots/comparisons (I9).
- Stand-ins recomputed via `proxies_for(config.yaml)` (stale F-FULL manifests not falsely PROXY on A01/A03/A04).
- I1: double generation to `/tmp` identical; matches workspace HTML/data for all four report ids.
- I13: `report.css` / `template.html` / `toggle.js` / `plot_style.py` sha256 match approval commit `4f10ab6`.
- Theme toggle, details collapsed-by-default, nav `#` targets, no horizontal scroll (Chrome).
- Dark theme text contrast ≥4.5:1 on sampled selectors.
- analysis/* imports no `lme.llm`, `lme.runner`, or `openai`.
- Same question_id set across all non-oracle pin arches; same judge_model/judge_prompt/setting among claimable runs (items 6, 17).
- Denominator n=8 = predictions lines; errors counted wrong; no silent drop (item 5).
- Small-n / wide CI / high MDE correctly force INCONCLUSIVE — no overclaim winner (item 9).
- `pytest` `tests/test_stats.py` `test_report.py` `test_plot_lint.py`: 16 passed.
- Judge call hard-coded `temperature=0` in `lme/runner.py` (~323).
- Within- and cross-report arch colours follow frozen `ARCH_COLORS` on these SVGs (r3 colour MAJOR cleared on this snapshot).

## Extension catalogue (items 5, 6, 9, 13, 16, 17, 18)
| Item | Result |
|---|---|
| 5 Errors dropped from denominator | Clean — n matches predictions; errors → wrong |
| 6 Judge/model drift | Clean — one judge_model + judge_prompt among setting=`s` pins |
| 9 Small n / variance | Clean for infra — n=8 surfaced via CI/MDE/INCONCLUSIVE; NOTE only that debug8 cannot choose a winner |
| 13 Unfair comparison / wrong baseline | Clean on naming (I15); PROXY baseline disclosed; see Ambiguity 2 |
| 16 Parsing / post-processing | **Fail → Issue #1** (failure_class id space) |
| 17 Data version / sampling drift | Clean — identical qid sets / `sets/debug8.json` |
| 18 Irreproducibility | Mostly clean (I1, pins, configs); weakened by #2 null provenance hashes |

n per arm (in/out/excluded): each pin arch **8 / 8 / 0** on all-ids; excl-label-notes **6 / 6** with 2 ids excluded. Headline deltas: compare A05−A07 **+0.0 pt [0,0] p=1.00**; group A04−A07 **−50.0 pt [−87.5,−12.5] p=0.125 Holm 0.50**. PROXY components: yes — many stand-ins + A02 oracle (section 10 only); default baseline A07 is PROXY.
