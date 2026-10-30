sha256: 514f3b13dbabd92b350e5d7ec275f924649699b24a284101dc9281b6904fbe14

# audit-base audit - s03-report-infra - 2026-10-30

Snapshot: commit `516043f4bb0a3bfe5aac6efdd854163d6d7ef98a`; pin `results/lme/gate_s02.json` (sha256 `0967718ac20a8357…c2d80e`); reports `s03_run_a07`, `s03_compare_a05_a07`, `s03_group_a07`, `s03_group_a01`; design approval commit `2dbd60372b4917c4c5bc6ff93067b2eb35fe53b9`; screens under `analysis/reports/<id>/screens/` (true 1366×768 / 1920×1080 PNGs, mtimes ~2026-10-30 13:53 UTC); `data.json` sha256 prefixes `26008c83`, `40df1d08`, `8517c8ad`, `3c33c487`.
Purpose: can the decision-maker read the correct conclusion from this report in about 2 minutes, and are the numbers behind it right? | Decision it feeds: may this report infra be used to compare configs inside the self-improving loop?

## Verdict
**TRUSTWORTHY WITH CAVEATS** — on these four gate/debug8 reports a fresh reader gets the right Vision answers in ~2 minutes and the headline numbers recompute, but several instrument defects (estimated Pareto frontier, incomplete `data.json`, cross-report arch colour drift, baseline stand-in undisclosed, TL;DR missing Δ CI, latent “SIGNIFICANT” line without frontier check) are still open as MAJOR, so the infra is not yet safe as an unsupervised loop measuring stick.

Overall: stats (accuracy, bootstrap CI, McNemar, MDE, Holm, failure classes, ESTIMATED tokens, calls/q) match independent recomputes from `predictions.jsonl` / manifests / `prompts.md`. Verdict tags are `INCONCLUSIVE` / `PROXY` / `BASELINE` only — no false `SIGNIFICANT` or `CHEAPER`. I1 twin regenerations to `/tmp` are byte-identical and match on-disk HTML/`data.json`. I13 asset hashes match the approval commit. Comprehension (I12) passes for the four Vision questions. Caveats are about what the instrument will do under the loop, not about a wrong number on these screenshots.

Comprehension pass/fail (screenshots + browser only, before `data.json`/source): **pass** on all four Vision questions for all four reports (~2 minutes each). §6 failures by number: **4** (cross-report colour for remapped arches), **partial 18** (Δ uncertainty missing in TL;DR; accuracy CIs present). Invariants checked: I1 pass, I2 (no external network on report path; no banned imports), I5 (known McNemar/MDE cases via library + A04 b01=4,b10=0 → p=0.125), I6 registry hash stable across two rebuilds, I7 accuracy = `metrics.json`, I8 refuse path present (uses `split_sha256 or set`), I9 fake/oracle out of §1–8 (A02 only in §10), I11 `plot_lint` OK on all four, I13 hashes match approval, I14 excl-label-notes shown, I15 baseline named in title/TL;DR. Cited screens: `tldr_fold_1366x768.png`, `sec_1_tldr.png`, `sec_2_accuracy.png`, `sec_5_cost.png`, `sec_6_fails.png`, `plot_pareto.png` / `plot_pareto_tokens.png`, `plot_per_type.png`, `full_1366x768_dark.png` under each report id.

Blocking, in order of impact:
1. None.

## Comprehension answers (before data/code)

Recorded from screenshots + opening `file://…/index.html` in Chrome/CDP (no view-source for the answers themselves). Wall time per report ≈ 1–2 minutes.

### s03_run_a07 (`tldr_fold_1366x768.png`, `sec_1_tldr.png`, `sec_6_fails.png`)
1. **Who wins:** none — single run A07 at 62.5 % (n=8); tag `BASELINE`.
2. **Significant?** no comparative verdict; not `SIGNIFICANT`.
3. **Cost:** 12.9k tokens/q `ESTIMATED`, 2.0 calls/q; alone on Pareto with wide CI.
4. **Where it fails:** `abstention_error:2`, `retrieval_miss:1`; cards under multi-session / preference / user / temporal (1 each).
5. **Baseline named:** A07. Uncertainty: low.

### s03_compare_a05_a07 (`tldr_fold_1366x768.png`, `sec_1_tldr.png`, `sec_5_cost.png`, `sec_6_fails.png`)
1. **Who wins:** none — A05 vs A07 Δ +0.0 pt → `INCONCLUSIVE`.
2. **Significant?** no — p=1.00, MDE +22.1 pt.
3. **Cost:** A05 13.8k tokens/q estimated, 2.0 calls/q; A07 12.9k estimated; both `ESTIMATED` (not `CHEAPER`).
4. **Where it fails:** A07 abstention_error:2 + retrieval_miss:1; A05 retrieval_miss:3; fixed/broken empty.
5. **Baseline named:** A07. Uncertainty: low.

### s03_group_a07 (`tldr_fold_1366x768.png`, `sec_1_tldr.png`, `sec_6_fails.png`, `plot_pareto.png`)
1. **Who wins:** none — TL;DR lines A04/A01/A03/A05 all `INCONCLUSIVE` vs A07.
2. **Significant?** no (raw p for A04=0.12, Holm 1.00; others p=1).
3. **Cost:** all estimated; range 164 (A04) … 105.4k (A01/A03); baseline 12.9k.
4. **Where it fails:** A04 abstention_error:7 dominates; A05 retrieval_miss:3; A07 abstention+retrieval.
5. **Baseline named:** A07. PROXY arches (15) collapsed. Uncertainty: low on “no winner”; medium on whether a PROXY arch is “better” until details opened.

### s03_group_a01 (`tldr_fold_1366x768.png`, `sec_1_tldr.png`, `sec_2_accuracy.png`)
1. **Who wins:** none — A04/A03/A05 `INCONCLUSIVE` vs A01; A12 tagged `PROXY` in TL;DR.
2. **Significant?** no.
3. **Cost:** estimated; A01 baseline 105.4k tokens/q.
4. **Where it fails:** same pattern as group_a07 for visible arches (A04 abstention-heavy).
5. **Baseline named:** A01 (title + meta). Note: A07 not in primary accuracy table (only under collapsed PROXY) — answer still “no winner”. Uncertainty: low on verdict; needed one click to see A07 is present as PROXY.

I12 check after opening `data.json`: all of the above match `baseline`, `comparisons.*.tags/delta/p/mde`, `runs.*.accuracy/tokens_q/tokens_source`, and HTML tables. **I12 pass** (no wrong Vision answer).

## Issues

### #1 Estimated points still define the drawn Pareto frontier - MAJOR
**What's wrong.** Brief: estimated token points must not define the frontier used for “winner”; they use a distinct marker and caption. `analysis/plots.pareto` builds `_frontier` from every plotted `(x,y)` with no `tokens_source == "measured"` filter. The comment at `analysis/report.py:427` claims measured-only frontier for winner claims, but the call site still passes all estimated points into `pareto()`, and the “winner” TL;DR branch (`report.py:369–371`) never consults a frontier at all — it only counts `SIGNIFICANT` tags.
**Evidence.** `plots.py` lines 103–107: `front = _frontier(xs_f, ys_f)` over all points. All gate runs here are `tokens_source=estimated` (`data.json` / HTML `ESTIMATED` tags). Twin regenerations still draw a step frontier through estimated diamonds (`plot_pareto_tokens.png`, `sec_3_pareto.png`). No HTML caption states that the frontier is non-authoritative for winners.
**Why it matters for the goal.** The loop will read the Pareto as “who is on the front.” With only estimates today, that front is soft accounting, not the objective. When a future measured run appears beside estimates, the drawn front can still be polluted by estimates. Decision elevation: MAJOR (not BLOCKING on these reports because no `SIGNIFICANT`/`winner` text fired).
**How it arises.** Comment/intent never wired into `_frontier` filtering or the SIGNIFICANT TL;DR line.
**Confidence.** High.
**How to verify or refute.** Regenerate a mixed fixture with one measured and one cheaper estimated point that would dominate the front; if the step line still uses the estimated point, confirmed. Grep `winner`/`frontier` in `report.py`. Refute if measured-only filtering exists on another path I missed.
**Fix direction.** Filter frontier inputs to `tokens_source=="measured"` (or draw a separate estimated guide); gate the “One SIGNIFICANT arch” line on measured-frontier membership; add an explicit caption when the front is empty/estimated-only.

### #2 `data.json` is not a complete render source - MAJOR
**What's wrong.** Brief: “`data.json` holds every number shown; HTML is rendered only from it.” Generator builds HTML from in-memory bundles, then writes a partial `data.json` (accuracy point estimates, comparisons without CIs, no failure counts, no per-type cells, no plot series).
**Evidence.** `report.py:723–760` constructs `data` after HTML substitutions. Example `s03_compare_a05_a07/data.json` run objects lack `lo`/`hi` while HTML shows `62.5 % [25.0 %, 100.0 %]`. No `failures` key; failure table exists only in HTML (`sec_6_fails.png`).
**Why it matters for the goal.** The self-improving loop’s agent reader may consume `data.json`. Missing uncertainty and failure breakdowns invite overclaiming. Human HTML path is fine on these four reports.
**How it arises.** Dual-write architecture instead of HTML←`data.json`.
**Confidence.** High.
**How to verify or refute.** Diff every numeric string in HTML against `data.json` keys; list gaps. Refute if another sidecar holds them (none found under the report dirs).
**Fix direction.** Serialize full cells (acc CI, failures, per-type, plot points, stand-in flags) into `data.json`, then render HTML only from that object (I1 still applies).

### #3 Cross-report arch colour drift (A30) - MAJOR
**What's wrong.** Rule 4 / catalogue #7: same arch → same colour in every plot and report. Shared `unique_arch_colors` is per-report over the labelled set. When the labelled set changes with `--baseline`, collision remaps assign different free swatches to the same arch.
**Evidence.** From SVG label comments: A30 is `#d55e00` in `s03_group_a07/plots/pareto_tokens.svg` and `#009e73` in `s03_group_a01/plots/pareto_tokens.svg`. Within a single report, Pareto vs per-type share the remapped colour (aside from intentional baseline edge `#111827` on Pareto markers).
**Why it matters for the goal.** Loop diffs across baseline overrides / report ids will look like different methods. Catalogue #7 → MAJOR.
**How it arises.** `unique_arch_colors` remaps on collisions inside the current labelled set only; not a global frozen ARCH_COLORS-only draw for labelled series.
**Confidence.** High (hex from SVG).
**How to verify or refute.** `python` extract `<!-- A30 -->` windows as above; or open both SVGs. Refute if A30 preferred colour is free in both labelled sets (it is not when A07 frees `#009e73` only in the A01-baseline label set).
**Fix direction.** Never remap: reuse `ARCH_COLORS[arch]` even if collisions remain, or freeze a report-wide map keyed only by arch id across the whole palette without stealing another arch’s preferred colour; keep ≤8 labels.

### #4 Default baseline A07 stand-in not tagged PROXY on the baseline row - MAJOR
**What's wrong.** A07’s saved config has `store=C-HYBRID` → `proxies_for` → `dense=hash256`. When A07 is baseline, the accuracy row shows only `BASELINE` (no `PROXY`). When baseline is A01, A07 correctly appears under “PROXY arches” with tag `PROXY` (`sec_2_accuracy.png` / CDP `proxyRows`).
**Evidence.** `proxies_for` on A07 config → `['dense=hash256']`. `s03_group_a07` primary table tag `BASELINE` only (`tldr_fold_1366x768.png`). `s03_group_a01` PROXY block includes A07 (`a07place.proxyHasA07=True` from CDP). `report.py:291–304` forces `baseline_arch` into the primary table regardless of PROXY tags. fix_plan r2 #6 records “NOTE — keep”; this audit re-opens it as MAJOR because of the loop decision.
**Why it matters for the goal.** Standing purpose + decision: the loop’s default baseline is a hash-dense stand-in. Suppressing `PROXY` on that row teaches the wrong ontology (“real S retrieval parent”). Candidates can still earn `SIGNIFICANT` against an unlabelled stand-in baseline. Severity moved NOTE→MAJOR by the decision-it-feeds line.
**How it arises.** Explicit product choice: “PROXY tags the candidate, not the baseline” (`report.py:154–155`, `fix_plan.md`).
**Confidence.** High on mechanism; medium-high on severity (human may accept BASELINE-only).
**How to verify or refute.** Open group_a07 accuracy row for A07; confirm absence of `PROXY` pill. Open group_a01 PROXY details; confirm A07. Refute if brief is amended to allow baseline without PROXY.
**Fix direction.** Show `BASELINE` and `PROXY` together when stand-ins exist; mention stand-ins in TL;DR when the baseline has them.

### #5 TL;DR omits Δ CI `[lo, hi]` - MAJOR
**What's wrong.** Brief TL;DR template requires `Δ … pt [lo, hi], p=…, MDE … pt`. Rendered lines are e.g. `Δ +0.0 pt, p=1.00, MDE +22.1 pt` with no Δ interval (`sec_1_tldr.png` all compare/group reports). `paired_bootstrap` exists in `stats.py` but is unused by `report.py`.
**Evidence.** HTML TL;DR text quoted above; `rg paired_bootstrap analysis/report.py` → no hits. Catalogue #6 / page rule 18.
**Why it matters for the goal.** Uncertainty is the point of the instrument on n=8 (MDE ~22 pt). Tags still prevent overclaim here, so MAJOR not BLOCKING.
**How it arises.** Template partially implemented (p, MDE, tag) without paired Δ CI.
**Confidence.** High.
**How to verify or refute.** Grep TL;DR for `\[.*pt.*\]` patterns; call `paired_bootstrap` offline for A05 vs A07 and see if any report field matches.
**Fix direction.** Attach paired-bootstrap Δ CI to comparisons and format into TL;DR and tables.

### #6 Latent SIGNIFICANT callout skips frontier + “winner” rule - MAJOR
**What's wrong.** Brief: the word “winner” only if exactly one arch is `SIGNIFICANT` and on the (measured) frontier. Code appends “One SIGNIFICANT arch: …” whenever `len(winners)==1`, with no frontier or measured-cost check (`report.py:369–371`). Dormant on these reports (no SIGNIFICANT tags in body).
**Evidence.** Code citation above; body tag counters show 0× `SIGNIFICANT` class uses on run/compare; group HTML only mentions SIGNIFICANT inside “never SIGNIFICANT” PROXY copy.
**Why it matters for the goal.** First time the loop gets p&lt;0.05 and Δ≥MDE on val40, the TL;DR can crown a winner without frontier/measured checks. Latent but decision-relevant → MAJOR.
**How it arises.** Incomplete wiring of the verdict/frontier prose rules.
**Confidence.** High on code; N/A on current screenshots.
**How to verify or refute.** Fixture a single SIGNIFICANT non-frontier arch; regenerate; see TL;DR.
**Fix direction.** Implement the brief’s winner predicate exactly; prefer not to say “winner”/“One SIGNIFICANT arch” without it.

### #7 Duplicate / non-section screenshots - MINOR
**What's wrong.** Several `sec_*.png` files are byte-identical to each other or to the fold shot, so the pack does not faithfully show every section viewport.
**Evidence.** `s03_run_a07/screens`: same sha256 for `tldr_fold_1366x768.png`=`full_1366x768.png`; shared hash for `sec_6_fails.png`, `sec_7_fixed.png`, `sec_8_methods.png`, `sec_9_cards.png`, `sec_10_proxy.png`, `sec_11_provenance.png`. Similar pattern on `s03_group_a07`. Geometry of the full/fold shots is correct 1366×768 / 1920×1080.
**Why it matters for the goal.** Weakens audit trail; content was still recoverable from overlapping captures + live browser.
**How it arises.** Capture script scrolled insufficiently or reused frames.
**Confidence.** High.
**How to verify or refute.** `sha256sum` the screens dirs as above.
**Fix direction.** Recapture with scroll-to-section; assert unique hashes per `sec_*` name.

### #8 Holm family includes PROXY comparisons - NOTE
**What's wrong.** Holm adjustment is over all claimable comparisons, including PROXY rows (19 p-values in group_a07). That inflates adjusted p for non-proxy arms (A04 raw 0.125 → Holm 1.00).
**Evidence.** `report.py:238–257`; `data.json` comparisons include PROXY arches with `p_holm`.
**Why it matters for the goal.** Conservative, not anti-conservative; verdicts still INCONCLUSIVE on debug8. Worth deciding whether PROXY arms belong in the Holm family.
**How it arises.** Holm applied to the full `comparisons` dict.
**Confidence.** High.
**How to verify or refute.** Recompute Holm on non-PROXY subset only; compare.
**Fix direction.** Document or restrict Holm to non-PROXY primary comparisons.

## What I could not check
- **Live measured `calls.jsonl` / I3 token sums on these gate runs:** historical pins have no `calls.jsonl` and `usage_captured` is null/false. Relied on fixtures/`pytest` for I3/I4. Risk: measured path unexercised on real s02 folders until a new run. Check with a fixture report or first post-stage real run.
- **True visual glyph overlap / truncated subtitle on Pareto:** SVG comments contain `debug8.json`; vision descriptions sometimes read `debug.json`. `plot_lint` returned OK. Risk: mild title/subtitle collision. Check by zooming the SVG in a browser.
- **Dark-theme contrast ≥4.5:1 quantitatively on every text style:** looked at `full_*_dark.png` and toggled theme in CDP (class + `localStorage['lme-report-theme']` work). No WCAG meter run. Risk: residual muted-contrast misses.
- **Earlier audit rounds’ executor CONFIRMED/REFUTED reasoning:** read `fix_plan.md` only after forming the above view; did not re-litigate r1/r2 beyond independent re-finds.
- **cache/budget_day.json unchanged:** file absent in this environment; nothing to hash.

## Ambiguities and questions
1. **Baseline + PROXY tagging.** Reading A: baseline may show only `BASELINE` (executor fix_plan NOTE). Reading B: any stand-in must show `PROXY` whenever it appears in §1–8 (brief claim-tag table). A → #4 is NOTE; B → MAJOR/BLOCKING for loop. **Human should decide**; this report uses B at MAJOR because of the decision-it-feeds line.
2. **Holm over PROXY.** Reading A: all claimable arms. Reading B: primary non-PROXY only. Affects power, not current tags on debug8.
3. **“Winner” vs “One SIGNIFICANT arch”.** Code avoids the word “winner” but still special-cases a single SIGNIFICANT arch without frontier. Is that acceptable prose? Brief is stricter.

## Outside the inventory
- `/tmp/s03_i1_audit/` twin regenerations (auditor-created, allowed).
- `/tmp/audit_browser_results.json`, `/tmp/audit_browser_check.mjs` (CDP harness).
- `results/lme/registry.jsonl` rebuild (198 rows; multiple timestamps per arch; reports correctly use pin timestamps).
- Prior audits in `spec/stages/s03-report-infra/audits/` (`r1`, `r2`, planted-bug) — listed for inventory completeness; contents not used to drive findings.
- Many `sec_*` screens are duplicate captures (see #7).

## What I checked and found clean
- Comprehension / I12: Vision answers from screens match `data.json`/HTML for all four reports.
- Accuracy = `metrics.json` for sampled arches A01/A04/A05/A07/A09/A12; excl-label-notes n=6, 83.3 % / 16.7 % as shown.
- Bootstrap CI B=10000 seed=0: A07 62.5 % [25, 100]; A04 12.5 % [0, 37.5] — HTML match.
- McNemar A05 vs A07: Δ0, p=1, b01=b10=0; A04 vs A07: Δ−50 pt, p=0.125, b01=4,b10=0; MDE values match `data.json`.
- Holm values match `stats.holm` recompute; verdicts use Holm when present.
- Failure classes from `lme.metrics.failure_class` match HTML (A07/A05/A04).
- Tokens/q offline estimates match `estimate_from_prompts_md`; tagged ESTIMATED; no `CHEAPER` tags; no silent 0.
- calls/q = `real_calls / n` (16→2.0, 24→3.0) matches manifests.
- A02 oracle only in §10; no `fake` in §1–8; PROXY never `SIGNIFICANT`.
- I1: two `/tmp` gens identical for HTML, data.json, and plot SVGs; match on-disk reports.
- I13: `report.css`, `template.html`, `toggle.js`, `plot_style.py` sha256 equal approval commit `2dbd603…`.
- `plot_lint` OK ×4; pytest `test_stats`/`test_report`/`test_plot_lint` 16 passed.
- analysis imports: no `lme.llm` / `lme.runner` / `openai`.
- Judge call hardcodes `temperature=0` (`runner.py:323`).
- Theme toggle, nav anchors (11/11), `<details>` default-closed and operable (CDP).
- No external scripts/links on report HTML (offline).
- TL;DR fully above the fold at 1366×768 (`tldr_fold_1366x768.png`).
- Registry rebuild idempotent (sha256 unchanged across two runs).
- Item 5 (denominator): n=8 in/out, errors counted wrong; no silent drop across arms.
- Item 6 (judge drift): single `judge_model` + `judge_prompt` across pinned runs.
- Item 9 (small n): n=8, wide CIs, large MDE, INCONCLUSIVE — correctly un-overclaimed (NOTE for future val40 decisions, not a report bug).
- Item 13 (unfair compare): I8 keys aligned; PROXY collapsed; estimated not used for CHEAPER.
- Item 16 (parsing): independent binary from `judge_label`/`error` matches metrics.
- Item 17 (data version): same `sets/debug8.json` question ids across compared arches.
- Item 18 (reproducibility): report regenerates byte-identically from pins + code at this commit; provenance still lacks `config_hash`/`split_sha256` on historical manifests (display gap only; I8 falls back to `set`).
