# Lens: judge behaviour and label validity

## Judge

- S14 scoring applies `_abs`-only rule before Ultra judge; judge prompt receives parsed answer only (`scripts/s14_replay.py`).
- Old vs `_abs`-only matters materially: A72 hard30 16/30 old vs 11/30 rescored in per-type report.
- V11 recomputed 48/50 agree. Both disagreements: judge incorrect, rater correct. Rater is blind subagent; human spot-check open.
- TEMP flips include genuine fact corrections and specificity wins. Length alone is not a sufficient rival explanation, but answer specificity can affect judge credit.

## Labels that failed recompute

- Agent bucket `evidence_not_opened`: many rows opened and cited gold but still wrong.
- Q3 title in one NEM check says query rewrite/token-drop; pack and arm card show entity sweep.
- X2 `extract-metrics.json`: n=8 partial/stale; `notes.jsonl` complete.
- Gold_fill pack: not all gold for `_abs` rows; one non-_abs row cannot fit 6 gold sessions in k=5.
- R5 status contradiction: methods says run; audits/fix_plan say pending; no complete artifact found.

## Implication

Do not inherit labels from checks without recomputing from steps/packs/raw logs.
