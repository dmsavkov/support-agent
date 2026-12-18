# Lessons and LaTeX workflow — persistent rules for paper iterations

Owner file for workflow knowledge. Reviewer D (`ses_d7c5cca28ffdY0nMhUDW4YPykW`) designed
the target workflow in the enhancement round; this file is the adopted, repo-adapted version.
When this file and a frozen stage report disagree, this file + `audit/registry.md` win for
*paper* work; stage reports are never edited to fix status.

## Current layout (v1, Markdown) and target layout (v2, LaTeX)

v1 today: `paper/draft-v1.md` (hand-written prose + hand-typed tables), tracking files in
`paper/` (see `paper/README.md` for the single-source index), `paper/scripts/gen_numbers.py` →
`paper/data/numbers.json` (generated cells/flags/meta), `paper/scripts/make_figures.py` →
`paper/figures/fig*.{png,pdf}`, `paper/scripts/audit_paper.py` (scripted gates).

v2 target when typesetting starts (do not restructure before a bundle lands):
`paper/main.tex` + `paper/sections/*.tex` (prose only), `paper/generated/` (never hand-edited:
`numbers.tex` macros/flags, `table*.tex`, `fig*.pdf`, `cases.tex`),
`paper/data/{numbers.json,cases.json}` (generated) + hand-owned
`claims-annotations.csv`, `citations-registry.csv`, `tbd-registry.csv`,
`paper/refs.bib` (verified entries only), `paper/audits/` (generated gate logs + human verdicts).
Freeze versions by **git tag** (`paper-v1`, then per-bundle tags), not by copying files —
copies duplicate and drift; the tag + committed `numbers.json` snapshot is the freeze.

Migration checklist (v1 → v2, one sitting, numbers frozen first):
1. Run `gen_numbers.py` + `make_figures.py` + `audit_paper.py`; commit `numbers.json`.
2. Generate `numbers.tex`: one macro per cell + `\newif` flags from `numbers.json:flags`;
   prose numerals become macros (whitelist: section numbers, caps 800/3000 and 512 via
   protocol macros). `check_paper.py` fails any prose numeral that resolves to no macro.
3. Generate tables from `numbers.json` cells (never retype); embed PDFs from `figures/`.
4. Replace literal `[TBD: …]` with `\tbd{slot}` and `[CITE: …]` with `\citepending{slot}`;
   literal brackets outside generated registry comments = build fail.
5. References section generated from `refs.bib` only (the v1 Markdown placeholder
   paragraph becomes a `% TODO` comment, never a `\section*`).

## Generation pipeline — run in order on any new evidence; stop at first FAIL

```powershell
python scripts/s14_build_ledger.py            # findings ledger refresh (meta stamp)
python audit/recompute/minimal_gates.py       # G0 rendered-pack gate on EXACT stamps used
python audit/recompute/stress_recompute.py    # extend with new cells -> stress_results.json
python paper/scripts/gen_numbers.py                   # -> paper/data/numbers.json (G1-G6 flags)
python paper/scripts/make_figures.py                  # -> paper/figures/fig*.{png,pdf}
python paper/scripts/build_paper.py                   # numbers+figures -> build/paper-v1.{html,tex}
python paper/scripts/audit_paper.py                   # Q-gates on draft; FAIL stops the iteration
# LaTeX stage only:
# pdflatex main.tex; bibtex main; pdflatex main.tex; pdflatex main.tex
```

`audit/recompute/check_s16_packbug.py` is **historical-only** (it inspects the oldest
pre-fix stamps by construction): never a release gate, never cited as current PASS/FAIL.
Every glob-based checker must print/assert the exact stamp it inspected (lesson L3 below).

`numbers.json` schema (one entry per contrast cell): treatment run/pack/prompt/reader/
reasoning/judge, baseline cell, `n_qid`, `n_reps`, per-rep correct counts, delta, CI90 +
method, wins/losses, token means, cost {scope, denominator, judge included}, registry
status, tag, source artifact; plus `meta` (commit, ledger counts/stamp), `flags`
(`dose0_pass`, `filler_pass`, `factorial_pass`, `p4_official_check`, `high_rep2`,
`abstention23_complete`, `lengthcot_matched`, `forcedopen_done`, `anatomy_scored`,
`human_spotcheck_done`), splits/protocol blocks. Human-owned annotation lives in
`claim-evidence-map.md` (v1) / `claims-annotations.csv` (v2): status/tag/rationale only.

## Bundle protocols (when new results arrive — do these in order, gates before prose)

**A. Fixed-pack reruns (oracle+filler ~400 reader+judge calls; dose 0/2/10 ~330).**
(1) G0: expand the rendered-pack gate to every exact pack stamp used. (2) Score readers;
extend stress recompute with gold-fill/dose/factorial cells. (3) **G1 negative control
first:** dose-0 vs oracle 45/61 within pre-registered ≤5/61 tolerance, recorded before
scoring; factorial token band vs method pack. FAIL ⇒ cells stay `[TBD]`, stop, no
interpretation (stop S-1). (4) Only then regenerate Fig. 2 dose points / Fig. 1 filler link
and fill Table 2 from cells — never typed. Budget sums (400+330) belong in registry/budget
lines with scope stated, never as result numbers.

**B. Official P4 check + high rep2.** Write the official scored check JSON (same schema as
the Phase-3 checks) from raw predictions including reasoning-token verification per rep
(requested on/off, nonzero tokens, body-dropped count, failed attempts itemised for cost).
The audit rescore (`audit/p4-rescore.md`) becomes a cross-check input, not the source.
Keep flags separate: `p4_official_check` (scoring existing runs, 0 calls) vs fresh
reasoning-alone confirmation (new runs; also recounts confirmation-set exposure, G5).
High rep2 updates the reasoning cell + Figure 3 point via generation only.

**C. 23-question abstention pool.** Pre-register pool IDs + overlap with the reused 11 in
the check JSON before running; per-arm per-rep raw $k/n$ in the artifact, means/verdicts
generated (rule: unsafe iff mean $\Delta>3$ or CI excludes 0 on the harm side). Replace
“set-dependent” cost with the exact pre-run count: 23 × arms × reps × (reader+judge scope).
Caveat sentence A11 and the §6 recommendation flip only on `abstention23_complete`.

**D. Length-matched brief CoT.** Add the new prompt's paper name to `notation-and-names.md`
*before* runs (it is a different arm from brief step-by-step). Pre-register the output-token
band anchored to listing cells (development 159.9; confirmation 147–177 range). G1
length-band check in generation; pass ⇒ mechanism claim may upgrade from “beats *brief*
CoT” to the matched wording; fail ⇒ claim stays capped. Optional bundles (forced-open
agent ~54 calls, typed anatomy judge labels, human spot-check) follow the same
register-then-gate-then-generate order; none is a prerequisite for v1/v2 sign-off.

After any bundle: regenerate ledger → G0/G1 → provenance G2/G3 → stress → numbers →
figures/tables → draft prose (Results first, Abstract/Intro/Discussion last) → audit script
→ audit log. Discussion/conclusion numerals must already exist in Results (Q2).

## `[TBD]` / `[CITE]` replacement protocol

- A `[TBD]` closes **only** when its trigger artifact exists and its flag flips in generated
  `numbers.json` — never by deleting text. v1 Markdown keeps literals inventoried in
  `draft-v1-audit.md`; v2 uses `\tbd{slot}` with `tbd-registry.csv` (trigger, est. calls +
  scope, unblock condition). Release build fails on literal `[TBD:` in sources or on
  inventory mismatch vs the registry's expected-open set.
- A `[CITE]` becomes `\cite{key}` only when `citations-registry.csv` has DOI/arXiv ID +
  checked-by/date and a matching `refs.bib` entry exists. `\citepending` remaining at
  release = fail. Slot counts live in generated audit headers, never in prose.

Never hand-edit: `paper/data/numbers.json`, generated tables/figures, findings ledger,
`stress_results.json`, frozen release tags. Hand-edit only: prose interpretation,
annotation status/tag/rationale, notation definitions, registry human columns.

## Persistent lessons (rule → enforcement point)

*Packs and gates.*
L1 No reader calls on a pack until the rendered-pack gate passes on that exact stamp
(builder `s{i}` vs `s{i:03d}` dropped gold for 28/61; fix tested in
`tests/test_pack_sid_padding.py`) — G0 pre-run. L2 Pack-build PASS never licenses a score;
cells need prediction artifacts — flags in generation. L3 Every glob checker prints/asserts
its stamp; oldest-first scripts are labelled historical and excluded from release gates.
L4 Dose-0 negative control + token band gate their whole families — FAIL = INVALID, stop.

*Provenance and baselines.*
L5 Every cell carries run ID, pack stamp, prompt, reader, reasoning, judge rule/mode, set
status, validity class at registration — incomplete row = generation FAIL (S-6).
L6 Never mix paired baselines (oracle-vs-10-pack ≠ oracle+filler-vs-5-pack; 1-rep vs 2-rep
baselines printed per bar/row; cross-date baselines flagged). L7 Cite costs only after
n-lint: metrics n = notes n = predictions n (stale $n=8$ metrics file discarded for $n=30$
notes). L8 Bucket names are never evidence (agent bucket mislabel) — recompute from raw
steps/files (G4). L9 Cases/prompts are verbatim-or-generated (paraphrased Case B fixed
post-hoc) — Q13 provenance per case.

*Statistics and judge.*
L10 $n$ is questions, never replicate-rows; CIs are question-clustered; pooled resampling
draws IDs jointly across cells. L11 Noise floors (≤3/35, ≤5/61, ≤3/30) override CI
exclusion; cells at/inside floor are labelled inconclusive, thin cells raw $k/n$.
L12 Judge agreement is not human truth (blind-agent 48/50; judge sees parsed answer only);
forbidden-phrase grep FAILs; differential-bias check stays explicitly open until run.
L13 Reasoning claims need per-rep log verification (tokens nonzero, body not dropped,
attempts itemised); unverified legacy reasoning runs are never cited; rescore ≠ official check.
L14 Every cost states scope + denominator + judge inclusion; scopes never summed;
“0 tokens” = `not found`. Budget sums only in registries with scope.

*Staleness and scope.*
L15 Summaries/claims files go stale against registry/ledger (798-run snapshot, EXCLUDED
340 vs 383): JSON artifacts are truth, summaries generated, literal totals banned from
builder scripts (grep `798|340` in regenerated outputs = FAIL). L16 Regenerate
ledger/inventory after every scored run; stamp `meta` in every generated artifact.
L17 Internal IDs (A1–A18, stage codes, repo arm codes) never enter paper main text —
Q10/Q11 greps over §§1–7 incl. trap words; appendix mapping only. L18 Discontinued readers
are historical at every mention (macro/lint); no substitute claims. L19 Read-time results
never generalise to write-time (invalid family stays cost-only). L20 Mechanism rivals travel
with the claim: length-matched-untested and abstention-cost sentences render together with
any listing recommendation (conditional templates in v2). L21 Held-out/parallel leakage:
single reserved-never-opened statement; every cell's run must resolve in the frozen ledger
snapshot. L22 Citations from memory are fabrication: verified registry row first, cite second.

*Figures and files.*
L23 Figure/table values are generated from `numbers.json` cells — literals in figure/table
scripts fail review; label strings are formatted from data, never typed counts.
L24 Scripts assert, never merely print: every Q-check FAILs with cell/artifact named;
INFO-only checks are banned (either a gate or an explicitly manual audit-log line).
L25 One fact, one home (`paper/README.md` index): fix the source cell/sentence, regenerate
or re-paste; copies become pointers. Frozen versions live in git tags, not file copies.

## Spec update 2026-12-18 — Typst adopted (supersedes pdflatex route above)

Per `paper-formatting-spec.md` (SPbU practice deliverable): **Typst is the primary PDF
engine** (`winget install Typst.Typst`, installed 0.15.1); MiKTeX/TeX Live and the
`matmex-diploma-template` are explicitly NOT used; submission is PDF-only. Language
workflow is dual-phase: English `draft-v1.md` remains SSOT while `[TBD]` numbers move
(Phase A), glossary locked in `paper/ru-glossary.md` (Phase B), then one-shot Russian
Typst build `paper/ru/report-ru.typ` (Phase C, title page per the .docx template,
margins L25/R15/T20/B20, ≤10 pp main body) — after Phase C starts, English draft freezes.
Interim English PDF now builds via pandoc `--pdf-engine=typst` inside `build_paper.py`
(also compiles `paper/slides/presentation.typ` with `--root paper`); the pdflatex/.tex
route above is retained only as a legacy fallback. Defense deck is plain Typst 16:9
(9 content + 3 backup, conclusion titles) rather than the Beamer template file (kept as
structure reference in the spec folder). Submission checklist: `paper/docs/submission-checklist.md`.

## Enhancement-round content decisions (main-agent C-pass, 2026-12-17)

Included (0-call, artifact-backed): pooled-confirmation TEMP net by type (temporal +13 of
+23; generated into `numbers.json:F2_TEMP_by_type`, stated in §3.3); type-reweighting
sensitivity sentence (Appendix D, from `audit/claims/M-validity.md`: no winner flips).
Rejected/deferred with reasons: judge paired-flip bias *test* (no human labels exist to
test against — remains an open limitation, §6); truncation gold-offset measurement
(unmeasured upstream — stays gated/TBD); per-cell CIs in Table 3 (exist in stage checks;
pooled CI headlined per pre-declared rule — recorded in audit Q4); secondary-historical
Fig. 1b series (text/Table 2 keep the numbers; single-series panel retained for legibility).
Reviewers B/C (hostile methods, include/exclude) errored on free-quota in the swarm round;
their scopes were executed by the main agent (recomputes in `gen_numbers.py` + §4 edits)
and a final independent verification subagent is attempted before sign-off (outcome logged
in `draft-v1-audit.md`).
