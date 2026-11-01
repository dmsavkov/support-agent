# Wave-2

Justified by reference EN shared-index val80 classes: FC4=25, FC2=24, FC5=8, FC6=6, FC9=15 (flag), FC3=0.
B5/B6 → FC4; D5/E2 → FC2; F1 → FC5/FC6; B4/G2/G3/G4 → FC9. D5 is English-only. 0 LLM calls.

Reference EN all = 33.5; RU all = 48.0. Columns are per-benchmark indexes; `all` is the shared mini index.

## Why

**B5-parent** is the only English wave-2 arm clearly above the reference (33.5 → 54.0). Indexing sentences and returning a ~500-char parent window recovers PrivacyQA (86.3) without D6 routing. It does not beat B1-2000 (67.6) or either D6 arm. Russian 56.1 also beats the RU reference.

**B4-sent** is a small English gain (39.1) and a large Russian gain (67.2). Shorter chunks help RU CUAD/ContractNLI more than EN. FC9-targeted; precision path, not a recall champion on EN.

**D5-minilm** and **F1-xref** match the reference English all-set (33.5) on this split — rerank and xref expand did not move mean recall@64. F1 still targets remaining FC5/FC6 after D6; D5 did not fix FC2 at n=80.

**E2-template** hurts badly (13.7 EN / 30.3 RU). Hand expansions dilute BM25. Keep the arm as a negative result; do not stack.

**G2-budget (2k tokens), G3-mmr, G4-trim, B6-semantic** all sit at or below the reference on English all. They trade coverage for diversity/precision; none is a confirm200 recall winner. B6 uses lexical adjacent-sentence cuts (deviation: not embedding-based).

## Recall@64

| Arm | Lang | privacy | contractnli | maud | cuad | all |
|---|---|---|---|---|---|---|
| B4-sent | en | 34.0 | 62.8 | 14.5 | 66.6 | 39.1 |
| B5-parent | en | 86.3 | 63.7 | 13.2 | 67.4 | 54.0 |
| E2-template | en | 30.2 | 42.0 | 19.4 | 32.6 | 13.7 |
| F1-xref | en | 30.2 | 63.0 | 5.9 | 62.8 | 33.5 |
| G2-budget | en | 18.5 | 40.9 | 5.0 | 26.4 | 23.5 |
| G3-mmr | en | 31.0 | 58.1 | 5.9 | 56.7 | 30.1 |
| G4-trim | en | 13.0 | 45.9 | 0.9 | 45.2 | 21.2 |
| D5-minilm | en | 30.2 | 63.0 | 5.9 | 62.8 | 33.5 |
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

Combined with wave-1: D6-short, D6-route, B1-2000 remain the top three on EN all (already scored on confirm200). Wave-2 adds **B5-parent** (best new EN arm) and **B4-sent** (best new RU arm) for a one-shot confirm200.
