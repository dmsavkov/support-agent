sha256: f9c48ab9398461adca15c9093d10a7873398a444b48ef3008b6a7109bd1ecdd9

# results audit r1 — s10-error-analysis — 2026-11-21

Snapshot: commit `f06c591`; mapping `26f7937`; baseline A72 `20261106_100918`.
Auditor: bc-9019f0f6-9efe-5899-9bae-34fedc83f4a5.

## Verdict
**NOT TRUSTWORTHY** — W/L numbers sound, but verdict words for A61/A76/A77 bend the brief rule; errors-report inherits them.

## Blocking
### #1 A61 → should be REFUTED (loss_tgt ≥ win_tgt)
### A76/A77 → should be NO SIGNAL (failed 2/3 is not MIXED)
### A80 ambiguous MIXED vs NO SIGNAL — pick explicitly

## Major
#2 no committed verdicts.py
#3 A6 question-level counts incomplete
#4 A41/A64 quotes empty

## Clean
mapping-before-verdicts; taxonomy n; κ 0.72; spot 6.1%; budget 107; CONFIRMED A02/A59/A62/A81 recompute OK.
