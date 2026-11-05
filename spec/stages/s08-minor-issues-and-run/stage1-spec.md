# Stage 1: fix gate, real issues, trusted baseline

## Goal
Make the pipeline trustworthy and produce one clean baseline before any method
is run or re-run. At the end of this stage every result is reproducible, no
method is silently inert, the legal track has no title leak, and A72 has fresh
results on a new question pool that the next stage uses to build hard sets.

Write `plan.md` first and do the full preparation as usual. This spec gives
intent and constraints only.

## Constraints
- Keep every existing result, run folder and log row. Add new rows and arms;
  don't rewrite or delete history. New arms get new ids.
- Each fix ships with a test or check that proves it changes behaviour.
- LLM calls: only the runs in part C and none elsewhere. Stay inside the daily
  cap (soft 750 / hard 950 per UTC day). Report calls per item.
- No method runs or re-runs in this stage except A72 as stated in part C.
- Don't touch the held-out test questions (confirm150 minus val40, 110 ids).

## Part A: fixes (code, 0 calls)

### Main track (LongMemEval)
1. **Embedder default (I-7).** The real embedder (bge-small) is the default,
   or a run fails loudly when none is set. The hash stand-in is used only when
   asked for explicitly and stays tagged.
2. **Abstention counting (I-3).** Accuracy and failure classes use one
   definition of correct, so classes sum to n. Judged-correct abstentions are
   flagged separately. Bare abstentions ("I don't know") are labelled as
   abstentions, not as parse fallbacks or infra errors. Re-compute existing
   s06 tables from saved predictions.
3. **Committed code per run (I-4).** A scored run can't start on uncommitted
   code (refuse, or commit automatically first). The manifest records the
   commit. Reports warn when compared arms ran on different commits.
4. **Dead strategies (I-11 and code check).** Make each one actually work,
   proven by a 0-call or fake-model check. Mark the old results "strategy
   inactive" in status.
   - A62 temporal and A63 aggregation: the prompt gets a reasoning slot before
     `ANSWER:` (today they reasoned in 0/40 and 1/40 replies). The temporal
     prompt applies to temporal questions only, unless the arm says otherwise.
   - A38 CoT: the CoT prompt is not empty.
   - A41: the abstention threshold is on a scale it can reach (confidence is
     normalised to >= 0.5, so 0.05 never fires).
   - A59: the raw-text fallback can reach the reader (fuse raw rounds into the
     ranking instead of appending after 50 facts and cutting to 50), and the
     threshold is on the normalised score scale.
   - A64: calibration can change answers (confidence today takes only two
     values). Fix the confidence signal or mark the arm as not testable.
   - Route settings `dates`, `dedupe_session`, `user_turns_only` are read and
     applied, or removed with an error if set.
5. **Reader context order.** Add an option to give sessions to the reader in
   chronological order, keeping the time of day in date headers. Keep the
   current relevance order as the A72 default, so A72 stays comparable. The
   chronological variant becomes a new arm for the next stage.
6. **Session embedding twin.** Add a variant that embeds each session in
   pieces (rounds or ~400-token windows) and scores a session by its best
   piece, still handing whole sessions to the reader. Reason: bge-small reads
   512 tokens, and 47% of val40 evidence turns start after token 512. Compare
   it with A72 on the 0-call evidence-recall screen (any-gold and all-gold
   hit rate) on val40 and on the part C pool. No reader calls.
7. **k sweep, retrieval only (0 calls).** Evidence recall for A72 and the
   embedding twin at k = 1, 3, 5, 10, with tokens per k. Note that A09 is a
   duplicate of A07.
8. **Logging.** Save `finish_reason` for every reader and judge call. Record
   cache hits so run cost shows actual and cold calls (A30: 45 actual, ~85 cold).
9. **Evidence-recall rule.** Report both any-gold and all-gold hit rates
   (A72 today: 96.9% vs 93.8%).

### Legal track
10. **Leak-free twins (I-1).** Benchmark questions name their contract, and
    the D6 router indexes the file title, so it picks the gold document 79/80.
    Keep current results as the "with hint" variant. Add twins for every arm
    built on D6 routing or on a title/path prefix that carries the document
    name (D6-route, D6-short, E4, F2, C2, H1, C1-path and any other):
    - twin A: the document hint is removed from the query;
    - twin B: routing uses body text only, no file name or title.
    Report routing accuracy at top-1 and top-3. Add a fallback to unrouted
    search when the router is unsure. Arms that don't depend on the hint are
    marked unaffected, with the reason.
11. **Metrics at several k and equal tokens (I-2).** All legal reports, tables
    and the leaderboard show recall at k = 1, 4, 16, 64 in that order, plus
    recall at an equal token budget. Re-score all existing legal runs from
    saved retrievals, and score the twins the same way. Arms that need LLM
    calls (E4, H1) are not re-run here; score their saved retrievals only.

### Hygiene (low priority)
12. Sync the legal budget numbers in brief and status (I-9). Update README and
    architecture notes (current stage, uv instead of pip/venv). Mark the
    duplicate s02 G7 Ultra row with an appended correction. Refresh the
    leaderboard to include s06 (I-10). Label or separate rows with different
    reader/judge setups in the results log and leaderboard (I-12). Make ids
    unambiguous across tracks in displays, without renaming stored runs (I-15).
    Locate or note the missing pinned A02 run (20261029_160450).

## Part B: checks (0 calls)
After part A, run the full test suite and a fake-model smoke run of every
fixed arm, showing each fixed strategy now changes the prompt or the output.

## Part C: baseline runs (the only LLM calls)
13. **A72 on a fresh pool.** About 120 questions from full500 outside
    confirm150 (so also outside val40), drawn with a fixed seed and stratified
    by question type, oversampling multi-session, temporal, knowledge-update,
    single-session-assistant and preference. Committed code, real embedder,
    current reader and judge. About 135 calls. Save everything needed to pick
    hard questions later: per-question correctness, abstention, evidence
    any/all hit, failure class, confidence if any.
14. **A72 re-run noise.** A72 on val40 twice more on the same commit (about
    90 calls), plus the existing run if it matches the commit. Report how many
    questions flip between identical runs. If outputs are fully cached,
    bypass the cache for the reader and the judge for these runs only.

## Out of scope (next stages)
- Building the main hard20 and the legal hard set (uses part C and part A
  item 11 outputs).
- Any method run or re-run, the reader swap, transfer and robustness runs,
  and legal LLM arms on the honest base.

## Already decided: no work
- I-5 judge shuffle flips (small, judge matches gold), I-6 answerer batching
  rejection, I-14 same-family judge, I-8 v1b scorer bugs (already fixed).
- The A11 4000-character cut on assistant turns (touches 0 of 54 evidence
  turns) and the oracle path (same format as A72, no bug).

## Done when
- Part A items have tests or checks, and the suite passes.
- s06 tables re-computed; failure classes sum to n.
- Legal tables show twins next to the originals at k = 1, 4, 16, 64 and at
  equal tokens, plus routing top-1/top-3 accuracy.
- The embedding twin and k-sweep evidence-recall tables exist.
- Part C results are saved, and the noise report gives the flip count.
- A short report lists per item: what changed, how it was checked, calls
  spent, and any result that moved.
