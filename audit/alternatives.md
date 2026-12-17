# Rival explanations

| Claim | Strongest rival story | Status | Separating evidence |
|---|---|---|---|
| C1 | M bottleneck is presentation/order/token budget, not reader capacity | **Favoured for M** | Fresh wrong decomposition; P1 vs S2 position effect |
| C2 | Gold-only gain is partly real MS/TR retrieval headroom, partly leak | **Open** | Token/position factorial gold_fill |
| C3 | TEMP wins by longer search/specific answers, not listing mechanism | **Open** | Within-arm length quartiles not monotonic; flip samples show genuine facts; need fresh SCRATCH-only |
| C3 | TEMP wins by softer abstention | **Open** | _abs n too small; ERN over-ans worsens by 1 per cell |
| C4 | Reasoning and TEMP both just add tokens/search | **Open/favoured partial** | Overlap Jaccard .625; TEMP+R4 adds little; length controls missing |
| C5 | ERN lead is M-pack length/noise handling, not general stronger reading | **Favoured narrow** | Per-type concentration; gold-only +3 noise |
| C6 | Extraction fails at compose/judge, not recall | **Partly favoured** | X1/X2 taxonomy: dropped operand + wrong compose both present |
| C7 | Agents fail after opening evidence as much as before | **Favoured; bucket label rejected** | Opened-gold recompute: 26/44 failures opened gold |
| C8 | Queries fail because reader cannot convert recall, not because queries are useless | **Open** | Q3 recall gain without accuracy; Q2/Q6/Q8 missing |
| M judge | Judge credits specificity/length | **Open** | Judge sees parsed answer only; flip sample audit needed at scale |

## Ruled out

- Fake perfect runs as accuracy evidence: ruled out by `real_calls=0` + `mode=fake`.
- A59/A61 accuracy ranking: ruled out by parse/truncation invalidity.
- Old D-TIME accuracy: ruled out by forced window invalidity.
- Row-level pooled CI for TEMP: ruled out by shared qids across readers/packs.

## Expansion addendum (from `evidence-inventory.md` + `patterns.md`)

- **Evidence presentation rival:** M failures may be caused by position/token/salience, not recall or reader capacity alone. Status: favoured for M; needs turn-level usability audit.
- **Baseline-mixing rival:** gold_fill surviving fraction changes if A75 method is the baseline instead of A72 method. Status: open; must state pack k and token budget.
- **Label-validity rival:** several check titles/buckets/metrics are wrong enough to change claim wording. Status: favoured for agent bucket, Q3 label, X2 metrics file.
- **Cost-scope rival:** “expensive no gain” can flip or shrink if extract-only, compose-only, attempts, 429s, or per-arm totals are mixed. Status: open; always state scope.
- **Replicate non-independence rival:** reps share questions/packs/seeds; they do not multiply sample size. Status: favoured as statistical caveat for B2/B3/HL1 means.
- **Builder-bug rival (post-S16, favoured for gold_fill/dose):** unpadded `s{i}` ids miss zero-padded store keys, dropping gold bodies in S15 gold_fill and S16 factorial/dose packs. Status: favoured/proven by empty-body audit; filler/dose ceilings invalid pending rebuild.
- **Position rival after S16:** causal position effect on method packs is not supported (chrono-reorder null); observational deeper-gold association on M is likely difficulty confounding. Status: weakened.
- **Length rival after S16:** brief CoT does not explain TEMP, but length-matched CoT was not tested (FREE-COT 45.9 vs TEMP 159.9 tokens_out). Status: still open.
