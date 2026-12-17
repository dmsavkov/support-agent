# Lens: statistics, noise, and forking paths

## Findings

- Paired flips are the right unit for most arm comparisons; pooled TEMP CI must cluster by qid because reader×pack rows share questions.
- Recomputed pooled TEMP: fresh_v2 +23 CI [+13,+33]; v1+v2 +24 CI [+14,+35]. Matches checks.
- Per-cell TEMP effects are all within replicate noise. Significance is pooled-only.
- Replicates share questions and often packs/seeds. They measure reader stochasticity, not independent sampling. Gold_fill reps share the same pack seed.
- Forking paths: ledger search found 97 distinct archs with real calls on dev sets. S14 methods inventory has 54 entries. TEMP selection history plus pooled/subgroup choices require caution.
- Noise rule ≤3/35 or ≤5/61 is operational. Planned `floor(n)=0.082n` gives floor(35)=2.87, so net ≥3 is just above that floor; the operational ±3 rule treats +3 as noise. State which rule is used.

## Implication

Report per-cell, pooled, and replicate results together. Do not upgrade a pooled result into per-condition claims.
