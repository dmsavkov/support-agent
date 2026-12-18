# Notation and names — repo ID → paper name (single source of truth)

Frozen evidence state: master `c02f9203` (PR #39 audit merge; includes builder fix
`c3f84a05`). Parallel runs/insights elsewhere are **skipped** in paper v1.
This file owns definitions/names only; numeric results embedded in some rows are pointers
to `paper/docs/claim-evidence-map.md` cells / `paper/data/numbers.json` (generated), not a
second source — on conflict the artifact-backed cell wins (see
`paper/docs/lessons-and-latex-workflow.md`).
Tracking files (`paper/docs/claim-evidence-map.md` etc.) may use repo IDs; **main body §§1–7
of `paper/draft-v1.md` must use only the Paper Name column** (gate Q10). Appendix maps back.

## Splits (3-tier framing; never call the confirmation set “untouched”)

| Repo ID | Paper name | n | Role / honest disclosure |
|---|---|---|---|
| `union61` | development set $\mathcal{D}_{dev}$ | 61 | Exploratory search, ablations, diagnostics. Medium/long-history setting (M). All results on it: `[Exploratory]`. Type-mix TVD 0.075 vs full 500-question mix. |
| `fresh_v2` | confirmation set $\mathcal{D}_{conf}$ | 70 (35 short-history + 35 medium/long-history) | Primary out-of-sample evaluation. Leak-guard clean (overlap 0) **but multiply reused: 66 fresh-touching run sessions recorded** — a shared evaluation split, not single-use. Type-mix TVD 0.026 vs full mix (near-natural). Never headline pooled across pilot+confirmation. |
| `fresh_v1` | pilot split $\mathcal{D}_{pilot}$ | 40 | Earlier short-history-only pilot. Shown side-by-side with the confirmation short-history cells for transparency; detail in Appendix. TVD 0.038. |
| held-out 110 | held-out set $\mathcal{D}_{heldout}$ | 110 | Reserved, **never opened/evaluated**. Only statement allowed anywhere: reserved and never opened. |
| `dev_x30` | 30-question development subset | 30 | Read-time extraction experiments only. |

Settings (operational, measured from pack predictions `history_session_ids` lengths):
**short-history (S)** — full histories of 38–55 sessions (median 48, confirmation packs);
**medium/long-history (M)** — 460–490 sessions (median ~475). Pack size is held fixed
(k=5 or k=10 sessions shown to the reader) across settings, so S-vs-M differences are
not a shown-context-size effect. S/M are never pooled without showing both components.

Question types (plain names): single-session user fact, single-session assistant fact,
single-session preference, multi-session, knowledge update, temporal reasoning.
Abstention-probe questions (`_abs` in repo IDs) = questions whose correct response is
that the records do not contain enough information. Always report thin cells as raw k/n.

## Packs (context shown to the reader)

| Repo ID | Paper name | Definition |
|---|---|---|
| `A72` pack | 5-session hybrid pack | Top-5 sessions by hybrid retrieval (in-repo BM25 + dense embeddings fused by reciprocal-rank fusion, pool 50), relevance order. |
| `A75` pack | 10-session hybrid pack | Same retrieval, top-10 sessions. |
| gold-only (`A75-M__union61-gold`) | oracle sessions-only pack | Only gold-evidence sessions shown. A diagnostic ceiling, **not** a deployable method; gain concentrated in multi-session+temporal rows (see claim map) and filler controls `[TBD: pending fixed rerun]`. |
| `gold_fill` | oracle + random-filler pack | Gold sessions + random non-gold fillers to the 5-session budget. **Pre-fix packs INVALID (builder bug); rebuilt packs pass render gate; reader rerun pending → `[TBD: pending fixed rerun]` everywhere.** |
| dose0/2/5/10/20 packs | oracle + 0/2/5/10/20 random fillers | Distraction-dose curve. Pre-fix curve INVALID (dose-0 negative control failed: 31.0 vs oracle 45/61, explained by dropped gold bodies). Rebuilt; rerun pending → `[TBD: pending fixed rerun]`. |
| pres_* factorial packs | position-factorial packs (gold first/chronological/last/shuffled × random/ranked fillers) | Pre-fix INVALID (builder bug + ~20% token shortfall vs method pack). Rebuilt packs pass render gate; reader rerun pending → `[TBD: pending fixed rerun]`. |
| `a72_chrono` reorder | chronologically reordered 5-session pack | Same sessions/tokens as the 5-session hybrid pack, order changed to chronological. 0 empty bodies pre-fix. **Usable null**: direct-answer Δ −3.0, structured-listing Δ +1.0 (within ≤5/61 noise). |
| pack2x / pack4x | expanded ranked packs (2×/4× sessions) | Ranked expansion beyond top-5. ALL-gold coverage 47→52→58/61 while accuracy flat 37→38→37 (development set; reader/pack provenance in claim map). |

Rendered-pack validity (gate G0): latest rebuilt packs (`20261217_1008*`) — 0 empty
session bodies, PASS via `python audit/recompute/minimal_gates.py`. Historical pre-fix
packs (`20261210/20261211`) — 30–31 empty bodies, 28/61 questions affected; their scores
must never be cited. Builder fix: zero-padded session IDs (`s{i:03d}`), render asserts,
`tests/test_pack_sid_padding.py` (3 passed). Rendered-pack PASS ≠ scores exist: no reader
rerun on rebuilt packs has happened yet.

## Reader prompts

| Repo ID | Paper name | Definition (exact text in Appendix; source `lme/prompts.py`) |
|---|---|---|
| `CUR` / direct | direct-answer prompt | Answer from records; abstain exactly if records do not contain the answer; newest fact wins on updates; short `ANSWER:` + `EVIDENCE:`. |
| `TEMP` / `temp_noabs` | structured-listing prompt | List relevant dated events/matching items (with dates) in a reasoning field, compute differences/counts, then short answer. Softened abstention: abstain only if nothing relevant; never on preference questions. Bundles listing + temporal wording + abstention wording — mechanism not isolated. |
| `SCRATCH` / `scratch_only` | generic scratchpad-listing prompt | Structured-listing prompt with temporal wording removed (“list relevant facts/records with dates, keep scanning”). Tests listing without date instruction. |
| `WORDS` / `temp_words_only` | temporal-wording-only prompt | Date/temporal wording kept, reasoning/listing field removed. |
| `FREE-COT` / `free_cot` | brief step-by-step prompt | “Think step by step briefly (a few sentences)” + direct-answer format. **Brief, not length-matched**: mean 45.9 output tokens vs 159.9 for structured listing (development M). Length rival untested. |
| reasoning off/low/high (`R4-low/-high`) | native reasoning off / low budget / high budget | Provider reasoning tokens, verified in call logs (requested on/off, nonzero tokens, body not dropped). Low = max reasoning tokens 800; high = 3000. |

## Readers, judge, extraction, agents

| Repo ID | Paper name | Served model / note |
|---|---|---|
| `NEM` | primary budget reader | `nvidia/nemotron-3.5-super-vl:free` (served == requested in cited runs). Free-tier route; quota/drift caveats apply. |
| `ERN` | secondary budget reader (historical) | `baidu/ernie-5.5-flash-preview:free`. **Free route discontinued mid-study; historical evidence only, no substitute run.** Every paper mention must carry the historical tag. |
| judge | LLM judge + abstention rule | `nvidia/nemotron-3-ultra-550b-a55b:free` on the parsed final answer only (judge never sees the listing/scratchpad); deterministic abstention rule for abstention probes. Calls counted in every cost number. |
| `X1` / extraction variant A | read-time fact extraction, variant A | Per-session question-conditioned fact extraction with verbatim quotes (secondary reader), then compose with structured-listing prompt over extracted facts. 30-question subset. |
| `X2` / extraction variant B | read-time fact extraction, variant B | Same design, variant extraction/compose handling. Truth source: `notes.jsonl` (n=30 rows, 535 usable calls); its `extract-metrics.json` (n=8) is stale — never cite it. Variant A usable calls 541. |
| `G0` agent | tool-use memory agent (basic) | Opens sessions by ID, then answers with cited evidence. Development subset n=30. |
| `G3` agent | tool-use memory agent (extended tools) | Basic agent + search/later-mention tools (rarely used). n=30. |
| `A59/A61` write-time variants | write-time memory variants | Accuracy **INVALID** (ledger); cost figures only. Write-time accuracy unproven — never ranked. |
| `B1` no-context | no-context control | Reader given no records. Primary reader: 0/52 correct on answerable questions, 9/9 correct abstentions. Scoped to primary reader on development set. |
| `V11` judge check | blind judge-agreement check | 48/50 agreement between judge and a blind subagent rater (κ reported 0.92 in check). **Not human ground truth**; human spot-check incomplete. |

## Metrics, statistics, epistemic tags

- Accuracy = judge-correct / n questions. Deltas always as **correct-count delta on stated n**
  (e.g. “+23 correct questions on n=70 pooled cells”), never bare points. Paired flips W/L
  (wins/losses vs baseline) accompany every paired delta; W−L must equal the delta.
- Intervals: question-clustered bootstrap (90% CIs in stage checks), resampling questions,
  not replicate-rows. Replicates (usually 2 per cell) estimate reader stochasticity only —
  **n is questions, never 2× questions**.
- Operational noise floor (guardrail from replicate recompute): |Δ| ≤3 on n=35, ≤5 on n=61,
  ≤3 on n=30 counts as **within noise / inconclusive** unless a pre-registered pooled
  contrast says otherwise. Pooled claims must say “pooled” and show components.
- Cost scope (gate G6): every cost number states usable vs attempts vs 429 vs cached,
  per-run vs per-arm vs per-question, and whether judge calls are included. Scopes are
  never summed. Missing historical token logs read `not found`, never zero/free.
- Tags: `[Confirmed]` = pre-declared confirmation cell/set with stated caveats;
  `[Exploratory]` = development-set/architecture-search evidence (97 dev architectures);
  `[Inconclusive]` = inside noise floor; `[TBD: …]` = pending rerun/check named in
  `paper/docs/draft-v1-audit.md`. Invalidated/superseded registry items are never cited as evidence.
- Claim-ID systems must be named: `F*` (closeout findings), `C*` (audit paper-core),
  `S16-C*` (stage-16 internal numbering). Paper text uses descriptive claims; IDs live in
  `paper/docs/claim-evidence-map.md` and Appendix mapping.
