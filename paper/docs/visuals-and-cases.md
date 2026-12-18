# Visuals and cases (Stage 3 gate: numbers locked, cases real)

All values below trace to `paper/docs/claim-evidence-map.md` rows and, for figures, are generated
from `paper/data/numbers.json` (see `paper/scripts/gen_numbers.py`); literals here are v1 locked
values for spec reading. Captions are self-contained
(split, n, baseline, CI method, one-sentence takeaway). No figure may plot a pre-fix
gold-fill/dose/factorial score; `[TBD]` panels stay empty until reruns exist.
Gate runs for this stage: `python audit/recompute/minimal_gates.py` (latest packs PASS,
0 empty) and per-case pack checks below. Delta unit everywhere: correct-count on stated n.

## Table 1 (§2 Setup) — protocol at a glance
Columns: item | paper definition | n / scope.
Rows: development set 61 (medium/long); confirmation set 70 = 35 short (histories
38–55 sessions, median 48) + 35 medium/long (460–490, median ~475); pilot 40 (short);
held-out 110 reserved/never opened. Packs: 5-session and 10-session hybrid (pool 50, RRF).
Readers: primary `nvidia/nemotron-3.5-super-vl:free`; secondary historical
`baidu/ernie-5.5-flash-preview:free` (route discontinued). Judge: LLM on parsed answer
only + abstention rule (judge calls counted). Statistics: 90% question-clustered bootstrap;
noise floors ≤3/35, ≤5/61, ≤3/30. Tags: Confirmed/Exploratory/Inconclusive/[TBD].

## Table 2 (§3.1) — retrieval vs reading controls (paired baselines never mixed)
| Contrast (exact baseline) | n | Result | Note |
|---|---|---|---|
| Confirmation failures with ALL gold in pack — short, primary reader, direct, 5-pack | 35 | wrong 14, ALL 10/14 (71%) | decomposition, rep1 |
| Same — medium/long, primary, 5-pack / 10-pack | 35 each | ALL 10/20 (50%) / 11/20 (55%) | split-by-setting row, mandatory |
| Ranked expansion 1×→2×→4× (development; secondary historical reader, 10-pack base) | 61 | ALL-gold 47→52→58; accuracy 37→38→37 | within ≤5/61 noise |
| Oracle sessions-only vs **10-session pack** (development, rep1) | 61 | +13 primary (13W/0L), +11 secondary (12W/1L); multi-session+temporal share 77%/82% | tokens 9,301 vs 28,520 — not token-matched |
| Oracle+random-filler vs 5-session pack | 61 | `[TBD: pending fixed rerun]` (~400 calls incl. judge) | pre-fix cells invalid (builder bug) |
| Chronological reorder vs normal 5-pack | 61 | direct Δ −3.0; listing Δ +1.0 | clean pack, 0 empty; within noise |

## Table 3 (§3.3–3.4) — reader-side levers, ablations, reasoning, cost scope
Grouped rows (each: paired baseline, n, delta + CI or noise label, mean output tokens):
1. Pilot listing vs direct: +1 [−3,+5], n=40 short, 26.0→157.7 tok_out.
2. Confirmation listing vs direct per cell (+3/+4/+4 primary; +6/+4/+2 secondary, n=35
   each, all ≤3/35 noise) and pooled +23 [+13,+33] — pooled labelled secondary to cells.
3. Development ablation means (n=61): direct 35.0 (single older rep — date caveat),
   listing 36.5 (159.9 tok_out), generic scratchpad 37.0 (115.8), wording-only 33.5 (36.3);
   temporal slice /16: 4.0 / 6.5 / 7.0 / 3.5. All within noise.
4. Brief step-by-step vs direct (development): Δ −2.5 CI [−5.0,−0.5] but ≤5 noise gate not
   met; 45.9 vs 159.9 tok_out (length rival untested, caveat A10).
5. Confirmation scratchpad vs brief: short Δ +5.0 [+1.0,+9.0] (threshold met, short only);
   medium/long Δ +3.0 [−1.0,+7.0] (inconclusive), n=35 each.
6. Abstention probe safety (pooled reused, n=11 probes, raw means): direct 3.0/11 over-answers,
   listing 5.0/11 (Δ+2.0 [0.0,+4.0] ok-by-rule), scratchpad 5.0/11 (Δ+2.0 [+0.5,+4.0] unsafe-by-rule),
   brief 3.0/11. Full 23-probe pool `[TBD: pending 23-question abstention pool]`.
7. Reasoning (development 10-pack, primary): off reps 32/30 (mean 31.0); low 37/39 (mean 38.0;
   paired +5 rep1, +9 rep2; verified nonzero tokens 61/61); high 40/61 rep1 only
   `[TBD: pending high-rep2]` diagnostic. Listing+low add-on on confirmation:
   +0.5 / +3.5 / +2.5 (n=35 cells) — within noise, “adds ~nothing”.
8. Cost scope row (see Figure 3): direct run 106 calls/61 questions = 61 reader + 45 judge
   (16 abstention-rule rows need no judge call); extraction 541/535 usable extract-only calls
   on n=30 (compose+judge excluded from that scope); agents by tool steps (see cases).

## Table 4 (§4) — qualitative cases (summary; full cards below)
| Case | Failure mode | Direct answer | Listing/scratchpad answer | Gold |
|---|---|---|---|---|
| A (counting, fixed) | multi-session aggregation | 2 | 3 pieces of jewelry | 3 |
| B (temporal, fixed) | date interval | 3 weeks | 1 week | one week |
| C (stubborn, ALL-gold) | multi-session aggregation persists | 175 hours | 135 hours | 140 hours |
| D (agent, opened-gold) | post-open composition failure | agent: “I don't know” | — (agent arm) | 8 plants |

## Figure 1 (§3.1) — error-budget decomposition (two panels, no cross-baseline waterfall)
Values generated from `paper/data/numbers.json` (`F1_decomposition`, `C2_oracle`) by
`paper/scripts/make_figures.py`; literals below are the v1 locked values for spec reading only.
(a) Share of direct-prompt failures with ALL gold in pack, by setting×reader (confirmation,
first replicate, n=35/cell): short primary 10/14, short secondary-historical 7/12;
medium/long primary 10/20 (5-session pack) and 11/20 (10-session pack),
secondary-historical 5/15 and 6/14. Takeaway: reading dominates short-history failures;
medium/long failures remain mixed.
(b) Oracle-vs-10-session-pack paired gains by question type (development, n=61), primary
reader plotted: temporal net +7, multi-session +3, knowledge-update +3, others 0.
(Secondary-historical nets multi-session +5, temporal +4 are reported in §3.1 text/Table 2,
not plotted — spec corrected in enhancement round, reviewer D.) Takeaway: oracle gains
concentrate where distraction/ordering noise is removed, so the oracle overstates headroom.
Caption must include: “oracle+filler link pending fixed rerun — not plotted.”

## Figure 2 (§3.2) — presentation mechanics (single-panel clean null; no baked-in placeholder)
Bars (value-labelled, no noise band): normal vs chronologically reordered 5-pack means
(direct 35.0→32.0 Δ−3.0, reps 1 vs 2 flagged in §3.2 text; listing 36.5→37.5 Δ+1.0,
reps 2 vs 2; development, n=61). Dose/position cells are `[TBD: pending fixed rerun]` in
caption/text only — never inside the image (enhancement fix, reviewer A). Caption:
“Reordering identical sessions/tokens does not move accuracy beyond noise; dose/position
cells await rebuilt-pack reruns (pre-fix packs dropped gold bodies).”

## Figure 3 (§3.4) — cost–accuracy plane with explicit scopes (no summed scopes)
X = usable model calls per question (log scale); Y = accuracy on stated n. Solid points:
direct 5-pack development (106/61≈1.7 calls/q incl. judge; 35/61, n=61, 1 replicate);
structured listing (36.5/61 mean of 2 reps); generic scratchpad (37.0/61); wording-only
(33.5/61 — included in plotted figure, enhancement alignment); brief step-by-step (32.5/61);
native low reasoning (same call count as direct, +~547 reasoning tokens/q annotated;
38.0/61 mean). Hollow markers (different scope, not comparable x): extraction variants A/B
(extract-only 541/535 calls on n=30 → 18.0/17.8 per q, compose+judge excluded; 19/30,
20/30 vs listing baseline 23/30 on that subset); basic agent only (tool steps/q = 7.2,
judge excluded; 7/30). Extended agent (9/30) omitted from the plane: combined
head-plus-tail runs have no single locked per-question step scope (stated in caption).
Caption lists every scope; hollow points are labelled “lower-bound/different scope”.

## Figure 4 (§4) — failure anatomy (recomputed labels only)
Horizontal bars, legends below panels: (a) confirmation direct-prompt failures by gold
presence × setting (short primary: ALL 10/PARTIAL 3/ABSENT 1 of 14 wrong; medium/long
5-pack primary: ALL 10/PARTIAL 7/ABSENT 3 of 20 wrong; source
`stress_results.json:C1_wrong_decomposition.wrong_status` via `numbers.json`);
(b) agent failures (basic n=30 subset: correct 7, never-opened 10, opened-not-cited 3,
opened-cited-wrong 10; extended: correct 9, never 8, not-cited 4, cited-wrong 9).
Typed anatomy `[TBD: not scored]` in caption only (no empty panel). Caption: “Buckets
recomputed from raw steps/pack statuses; harness bucket names not used.”

## Case cards (verbatim answers; repo IDs internal to this file)

### Case A — counting fixed by listing (multi-session aggregation)
- Qid `9d25d4e0` (Appendix provenance). Question: “How many pieces of jewelry did I acquire
  in the last two months?” Gold: **3**. Pack status: ALL (10-session pack).
- Evidence in pack (rendered, non-empty): silver necklace “just got … on the 15th of last
  month” (session 2023-05-20); engagement ring “I got my engagement ring a month ago”
  (2023-05-25); emerald earrings “just got a new pair … last weekend” (2023-05-26).
  Distractors: great-aunt's pearl earrings (owned), grandmother's diamond necklace tried on
  (not acquired), aquamarine ring on a repair list (not acquired).
- Direct answer: “2” (wrong). Structured-listing answer: “3 pieces of jewelry” (correct).
  Annotation: listing enumerates the three acquisition events and excludes tried-on/owned items.
- Provenance: direct run `S14-NEM-CUR__fresh_v2_m_A75__rep1/20261130_142938`;
  listing run `S14-NEM-TEMPp6hl1__fresh_v2_m_A75_temp__rep1/20261206_003827`;
  pack `S14-PACK-A75-M__fresh_v2_m/20261130_131256` (prompts.md §9d25d4e0).

### Case B — temporal interval fixed by listing
- Qid `gpt4_4cd9eba1`. Question: “How many weeks have I been accepted into the exchange
  program when I started attending the pre-departure orientation sessions?” Gold: **one week**.
  Pack status: ALL.
- Evidence: “got accepted on March 20th” (session 2023-04-19, `s463` header in pack);
  “attending pre-departure orientation sessions … every Friday since 3/27” (`s457`).
  March 20 → March 27 = 1 week.
- Direct answer: “3 weeks” (wrong; 10-pack cell). Structured-listing answer: “1 week” (correct).
- Provenance: same runs/pack as Case A (`prompts.md` §gpt4_4cd9eba1).

### Case C — stubborn ALL-gold aggregation failure (listing also wrong)
- Qid `28dc39ac` (confirmation, short-history, 5-pack). Question: “How many hours have I
  spent playing games in total?” Gold: **140 hours**. Pack status: ALL in both arms.
- Evidence addends across five sessions: Assassin's Creed Odyssey ~70h; The Last of Us
  Part II hard 30h (restated twice within its session — duplicate trap); Part II normal 25h;
  Celeste 10h; Hyper Light Drifter 5h. 70+30+25+10+5 = 140.
- Direct answer: “175 hours” (wrong — consistent with double-counting). Listing answer:
  “135 hours” (wrong — consistent with dropping the 5-hour addend). Both despite ALL gold present.
- Provenance: direct `S14-NEM-CUR__fresh_v2_s_A72__rep1/20261130_141934`;
  listing `S14-NEM-TEMPp6hl1__fresh_v2_s_A72_temp__rep1/20261206_002741`;
  pack `S14-PACK-A72-S__fresh_v2_s/20261130_130342` (prompts.md §58dc39ac).
  Annotation is a consistency reading of the two wrong totals vs the addend list, labelled as such.

### Case D — agent opened gold, cited it, still answered wrong
- Qid `6456829e` (development subset, basic tool-use agent). Question: “How many plants did
  I initially plant for tomatoes and cucumbers?” Gold: **8**.
- Agent opened store sessions s022, s093, s137, s142, s205 and cited s022, s093, s137;
  gold sessions are s137 and s375 — so it opened **and cited one gold session** yet answered
  “I don't know” (wrong). Harness bucket said `evidence_not_opened`; recomputed bucket:
  opened-cited-still-wrong (gate G4). Session text returned by the tool is not retained
  verbatim in the prediction row, so no evidence quotation is fabricated here.
- Provenance: predictions `S14-G0-NEM__union61_g0_full30__rep1/20261204_000606/predictions.jsonl`;
  relabel `spec/stages/s16-presentation/checks/p0-agent-relabel.json` (G0 detail §6456829e).

Stage-3 gate: cases A–D all from named development/confirmation packs with rendered gold
(A–C prompts checked directly above; D via recomputed opened/cited mapping). Prevalence
claims come from Tables 2–3/Figure 4, never from these anecdotes.
