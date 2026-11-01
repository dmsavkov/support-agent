# Wave-2

Justified by reference EN shared-index val80 classes: FC4=25, FC2=24, FC5=8, FC6=6, FC9=15 (flag), FC3=0.
B5/B6 → FC4; D5/E2 → FC2; F1 → FC5/FC6; B4/G2/G3/G4 → FC9. D5 is English-only. 0 LLM calls.

Reference EN all = 33.5; RU all = 48.0. Columns are per-benchmark indexes; `all` is the shared mini index.

## Why

**B5-parent** is the only English wave-2 arm clearly above the reference (33.5 → 54.0). Indexing sentences and returning a ~500-char parent window recovers PrivacyQA (86.3) without D6 routing. It does not beat B1-2000 (67.6) or either D6 arm. Russian 56.1 also beats the RU reference.

**B4-sent** is a small English gain (39.1) and a large Russian gain (67.2). Shorter chunks help RU CUAD/ContractNLI more than EN. FC9-targeted; precision path, not a recall champion on EN.

**D5-minilm** (after audit fix: rerank full pool=100, keep=64) moves EN all 33.5 → 36.9. First cut used candidates=50 so the top-64 *set* could not change; that run matched reference and is superseded. Still far below B5/B1/D6.

**F1-xref** (after audit fix: splice xref hits into the top-64 window) now differs from reference on EN (33.0). The first cut appended after the pool then cut at 64, so expand was a recall@64 no-op; that run is superseded. RU all stays 48.0 on this split. Not a confirm200 winner.

**E2-template** hurts badly (13.7 EN / 30.3 RU). Hand expansions dilute BM25. Keep the arm as a negative result; do not stack.

**G2-budget (2k tokens), G3-mmr, G4-trim, B6-semantic** all sit at or below the reference on English all. They trade coverage for diversity/precision; none is a confirm200 recall winner. B6 uses lexical adjacent-sentence cuts (deviation: not embedding-based).

## Recall@64

| Arm | Lang | privacy | contractnli | maud | cuad | all |
|---|---|---|---|---|---|---|
| B4-sent | en | 34.0 | 62.8 | 14.5 | 66.6 | 39.1 |
| B5-parent | en | 86.3 | 63.7 | 13.2 | 67.4 | 54.0 |
| E2-template | en | 30.2 | 42.0 | 19.4 | 32.6 | 13.7 |
| F1-xref | en | 30.2 | 63.0 | 8.8 | 62.8 | 33.0 |
| G2-budget | en | 18.5 | 40.9 | 5.0 | 26.4 | 23.5 |
| G3-mmr | en | 31.0 | 58.1 | 5.9 | 56.7 | 30.1 |
| G4-trim | en | 13.0 | 45.9 | 0.9 | 45.2 | 21.2 |
| D5-minilm | en | 37.9 | 72.1 | 9.3 | 70.3 | 36.9 |
| B6-semantic | en | 15.3 | 50.1 | 6.6 | 35.6 | 25.9 |
| B4-sent | ru |  | 87.3 |  | 54.5 | 67.2 |
| B5-parent | ru |  | 77.0 |  | 50.0 | 56.1 |
| E2-template | ru |  | 57.9 |  | 19.6 | 30.3 |
| F1-xref | ru |  | 55.1 |  | 47.1 | 48.0 |
| G2-budget | ru |  | 26.2 |  | 13.5 | 22.9 |
| G3-mmr | ru |  | 55.1 |  | 47.1 | 48.0 |
| G4-trim | ru |  | 38.2 |  | 32.8 | 32.6 |
| B6-semantic | ru |  | 62.0 |  | 24.2 | 38.0 |

## Winners for confirm200

Combined with wave-1: D6-short, D6-route, B1-2000 remain the top three on EN all (already scored on confirm200). Wave-2 adds **B5-parent** (best new EN arm) and **B4-sent** (best new RU arm) for a one-shot confirm200. D5’s post-fix +3.4 is real but not enough to displace B5.
