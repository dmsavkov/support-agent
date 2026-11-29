# method-cards — s13-reader-robustness

Lean cards for **new** s13 variants. s12 TEMP/CON/COMB/REASON-CUE reuse s12 cards/prompts unchanged.

## S13-SCRATCH-SOFT
- **Intent:** Soft abstention + generic scratchpad (list records with dates, scan whole context) **without** TEMP's temporal/arithmetic wording.
- **Falsifier:** Beats TEMP on val40 ALL-gold paired net → TEMP's lift was mostly scratchpad, not temporal framing. Loses to CUR-RERUN and to TEMP → scratchpad alone insufficient.
- **Stop:** `_abs` OVER-ANS > CUR-RERUN + 1.

## S13-CUR-RERUN
- **Intent:** Fresh direct-prompt reader on saved A72 val40 packs (noise control). Not saved-answer reuse.
- **Falsifier:** Large swing vs s12 CUR-reuse on same qids without prompt change → judge/run noise dominates.

## Phase B — E2 (extract-per-session then compose)
- **Intent:** On A75-M pack, extract relevant facts per packed session, then compose the answer.
- **Constraint:** Reads saved pack only; no retrieval.
- **Falsifier:** Conversion flat vs winner; or ASM rises.

## Phase B — D2 (per-session mini-read then merge)
- **Intent:** One small reader call per packed session on ~20 deep-gold A75 questions; merge; cap calls/qid.
- **Falsifier:** No conversion lift vs single-shot winner; or call cap breached.

## Phase C — H1 / S4 / R5 / R6
- **H1:** Read-time dated fact extraction then answer from facts (also on M).
- **S4:** Chain-of-Table; deterministic code for counts/date gaps; **never eval** model code.
- **R5:** Latest-wins / update table (KU / stale).
- **R6:** Preference-only prompt.
- Deferred: V3, H2, D1, global CoT, confidence gates, reordering.
