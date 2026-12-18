# PAPER-CONTEXT — compact spec for sending instead of the PDF (read this first)

Purpose: everything needed to discuss/revise the paper in a fresh context without the
520 KB HTML/PDF. Full text: `paper/draft-v1.md` (53 KB, ~7.3k words — the single source
all renderings are built from). Machine numbers SSOT: `paper/data/numbers.json`
(generated, 13 cells). Audit trail: `paper/docs/draft-v1-audit.md`. Workflow/lessons:
`paper/docs/lessons-and-latex-workflow.md`. Frozen state: master `c02f9203`, 2026-12-17.

## Identity

- Title: *Where Long-Conversation Memory Pipelines Fail: An Error-Budget Decomposition on LongMemEval*
- Type: empirical diagnostic paper (NOT SOTA method). Engine: Variant A (Peyton Jones).
- One-ping thesis: memory failure budgeted stage-by-stage under matched controls
  (retrieval ceiling → clean oracle reading → distraction/presentation tax → reader-side
  recovery), each vs its own paired baseline. Scope: budget/free-tier readers, LongMemEval
  short-history (S, 38–55 sessions histories) + medium/long-history (M, 460–490).

## Structure map (section → claim → key numbers)

- §1 Intro: thesis + 4 enumerated contributions, forward-refs to §4/5 evidence.
- §5 Related work: 4 mechanism buckets + gap; 17 verified refs (`paper/refs.bib`).
- §2 Setup: splits (dev61 M exploratory / pilot40 S / confirmation70 = 35S+35M,
  leak-clean TVD 0.026 but 66 sessions exposed, held-out110 never opened); packs
  5-session (method) / 10-session hybrid (pool50 RRF); prompts (direct / structured
  listing / generic scratchpad / wording-only / brief step-by-step); readers primary
  `nemotron-3.5-super-vl:free`, secondary-historical `ernie-5.5-flash-preview:free`
  (route gone); judge `nemotron-3-ultra:free` answer-only + abstention rule, κ≈0.92
  blind-agent 48/50 (not human); stats = 90% qid-clustered bootstrap, flips W/L,
  noise floors ≤3/35, ≤5/61, ≤3/30, tags Confirmed/Exploratory/Inconclusive/[TBD];
  builder-bug disclosure (pre-fix gold-fill/dose/factorial packs dropped gold).
- §3.1 Decomposition: S failures ALL-gold 10/14 (prim), 7/12 (sec-hist); M failures
  ALL 10/20 (5-pack), 11/20 (10-pack) prim ⇒ reading dominates S, M mixed.
  Ranked expansion 2×/4×: coverage 47→52→58, accuracy flat 37→38→37 (sec-hist, dev).
  Oracle vs 10-pack: prim +13 (13/0; temporal+7 multi+3 KU+3), sec-hist +11 (12/1);
  oracle+filler ceiling [TBD pending fixed rerun].
- §3.2 Presentation: chrono reorder of identical pack = null (direct −3.0: reps 1 vs 2,
  flips 3/6; listing +1.0: reps 2v2, flips 3/2). Dose/position [TBD] (dose-0 gate first).
- §3.3 Reader levers: listing vs direct — pilot +1 [−3,+5] 3/2 (n=40, inconclusive);
  confirmation cells prim +3/+4/+4, sec-hist +6/+4/+2 (n=35 ea; four of six above the ≤3/35 floor, single-replicate cells not individually decisive),
  pooled +23 [+13,+33] 30W/7L [Confirmed pooled]; by type temporal +13, multi +5 of +23.
  Ablation dev means direct 35.0 (1 old rep) / listing 36.5 / scratchpad 37.0 /
  wording 33.5 (temporal/16: 4.0/6.5/7.0/3.5). Brief CoT 32.5 (Δ−2.5, 45.9 tok vs
  listing 159.9 — length rival untested [TBD]). Fresh scratch-vs-brief: short +5.0
  [+1,+9] flips 6/1×2 [Confirmed], M +3.0 [−1,+7] flips 5/3,5/1 [Inconclusive].
  Abstention (11 probes, reused): means direct 3.0, listing 5.0 (Δ+2 [0,+4] ok),
  scratchpad 5.0 (Δ+2 [+0.5,+4] unsafe), brief 3.0; full 23-pool [TBD].
  Reasoning (prim, dev 10-pack): off reps 32/30 (31.0), low 37/39 (38.0; flips 7/2, 11/2;
  tokens verified 61/61), high 40 1-rep flips 10/2 [TBD rep2]; listing+low add-on
  +0.5/+3.5/+2.5 in noise; gain overlap Jaccard 0.625.
- §3.4 Stronger/extraction/agents: sec-hist vs prim direct +2/+5/+6 (S/M5/M10;
  flips 4/2, 5/0, 7/1) historical only. Extraction (n=30 subset, read-time only):
  A 19/30 (541 extract-only calls, flips 1/5, net −4), B 20/30 (535, 1/4, net −3)
  vs listing baseline 23/30; write-time accuracy invalid/unproven. Agents basic 7/30,
  extended 9/30; failures recomputed basic never10/not-cited3/cited-wrong10,
  extended 8/4/9 (opened-gold failures 26/44); forced-open [TBD not tested],
  typed anatomy [TBD not scored].
- §3.5 Scoped negatives: tested query rewrites no reader-verified gain (screen ALL
  47→50, reader nets 0/+2; 3 variants unrun); no long-history degradation claim.
- §4 Cases (illustrative): A jewelry count 2→3 fixed by listing; B 1-week interval
  3wk→1wk fixed; C 140h aggregation stays wrong (175 direct / 135 listing, ALL gold);
  D agent opened+cited gold still “I don't know” (gold 8 plants).
- §6 Guidance (6 numbered) + limitations by claim + broader-impacts scope-out.
- §7 Conclusion: synthesis + next steps (reruns first, not new arms).
- Appendix A–F: repo-ID map, exact prompts+judge templates, ledger snapshot
  (910 = VALID390/LEGACY88/INVALID49/EXCLUDED383), pilot detail + reweighting note,
  cost scopes, reproducibility + AI-use disclosure.

## Figures/tables (generated, in `paper/figures/` + `paper/build/`)

Fig1 decomposition+oracle-by-type · Fig2 reorder null (single panel) · Fig3 cost–accuracy
(scopes labelled, hollow = extract-only/agent-steps) · Fig4 anatomy (recomputed labels).
Tables 1 protocol · 2 retrieval controls · 3 levers/extraction/agents (Δ/CI/W-L/Tag cols).

## Pending ([TBD] — do not cite numbers for these)

1. Fixed-pack reruns: oracle+filler CUR/TEMP×2 (~400 calls) + dose0/2/10 CUR×2 (~330);
   dose-0 must reproduce oracle 45/61 ≤5/61 first (stop S-1).
2. Official P4 check (0 calls, from `audit/p4-rescore.md`) + high-rep2 (61 reader+judge);
   fresh reasoning-alone confirmation.
3. 23-question abstention pool (dedicated packs; exact count pre-registered).
4. Length-matched brief CoT (~250 calls) only if mechanism claimed.
5. Optional: forced-open agent (~54), typed anatomy labelling, human judge spot-check.

## Hard constraints (violating = invalid)

Never cite pre-fix gold-fill/dose/factorial scores · never call confirmation set untouched
(66-session reuse) · ERN historical-only, no substitute · write-time accuracy invalid ·
≤3/35, ≤5/61, ≤3/30 = noise unless pooled/pre-registered · judge 48/50 blind-agent ≠ human ·
n = questions never replicates · cost scopes never summed, judge calls counted ·
held-out 110 never opened · main body §§1–7 uses paper names only (repo IDs in Appendix) ·
zero LLM calls for paper work; numbers only via `gen_numbers.py` from artifacts.

## Citations (17 keys in `paper/refs.bib`, slots in `paper/data/citations-registry.csv`)

wu2025longmemeval · maharana2024locomo · liu2023lostmiddle · shi2023distracted ·
cuconasu2024noise · lewis2020rag · wei2022cot · nye2021scratchpad · snell2024testtime ·
wen2025abstention · yu2024chainofnote · packer2023memgpt · zhong2023memorybank ·
zheng2023judging · cameron2015cluster · miller2024errorbars · simmons2011falsepositive

## Files & commands

- Full paper source: `paper/draft-v1.md` · reading copies: `paper/build/paper-v1.html`
  (browser tab) + `paper/build/paper-v1.pdf` (Typst interim English PDF) ·
  LaTeX fallback source: `paper/build/paper-v1.tex` (biblatex, PDF figs; compile from
  `paper/build/` — Typst is primary per 2026-12-18 spec, pdflatex route deprecated)
- Russian submission build (Phase C, after numbers freeze): `paper/ru/report-ru.typ` +
  locked glossary `paper/ru-glossary.md` · defense deck: `paper/slides/presentation.typ`
  → `presentation.pdf` (16:9, 9+3) · checklist: `paper/docs/submission-checklist.md`
- Build all: `python paper/scripts/build_paper.py` · numbers: `python paper/scripts/gen_numbers.py`
- Verify: `python paper/scripts/audit_paper.py` (Q-gates, FAIL-level) +
  `python audit/recompute/minimal_gates.py` + `check_tables.py`
- Evidence roots: `audit/registry.md` (cite/do-not-cite) · `audit/claims/C1–C9.md` ·
  `spec/stages/s14-closeout/findings-ledger.json` (910-run SSOT) · `results/lme/<run>/`
- Workflow/lessons/gates: `paper/docs/lessons-and-latex-workflow.md` ·
  `paper/docs/paper-quality-gates.md` · verdicts: `paper/docs/draft-v1-audit.md`
