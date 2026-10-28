# Experiments Log

Append one entry per experiment batch or meaningful configuration change.

## Template

```
### YYYY-MM-DD — <short title>
- Goal:
- Setup:
- Metrics:
- Delta vs previous:
- Notes:
```

## Debug gate

| ID | Date | Goal / Hypothesis | Set | Key Config | Main Metric | Delta | Verdict | Notes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A02-debug8 | 2026-10-28 | Oracle context is an upper bound; abstention item refused | debug8 | reader nemotron-3.5-super-vl:free, judge laguna-s-2.1 | acc 0.75 (6/8) | — | Promising | TR 11 vs 15 weeks; MS clothing 2 vs 3. Run `results/lme/A02/20261028_165357` |
