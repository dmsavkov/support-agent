# Legal explore real + 0-call highlights (hard40)

Corpus: val80. Stack for E3/F2: `D6-short-twinB-fb`. Day count after batch: **739/750**.

## H1 reading
- H1 on **B1-2000**: **62.5%** yes (vs twinB-fb base H1 75%, E4 H1 75%)

## Query expansions (retrieval)
- **baseline twinB-fb**: R@4/16/64 = **13.4 / 38.2 / 67.5** → `results/legal/D6-short-twinB-fb/en/legal-hard40/20261107_133057`
- **E3-decomp**: R@4/16/64 = **20.5 / 45.0 / 72.1** → `results/legal/v1b/E3-decomp/en/legal-hard40/20261107_145442`
- **F2-iter**: R@4/16/64 = **26.3 / 40.7 / 78.2** → `results/legal/v1b/F2-iter/en/legal-hard40/20261107_152338`
- **B3-2000-twinB-fb**: R@4/16/64 = **28.3 / 64.4 / 88.1** → `results/legal/B3-2000-twinB-fb/en/legal-hard40/20261107_133118`

## Deferred (next UTC day / nudge)
- D3/D4 e5-large within routed docs (`EXPLORE_LEGAL_DENSE=1`)
- HyDE-cached G3/F1/E2 compositions (0 LLM)
- C2 contextual prefixes
- Expensive main families A14/A16/A22/A23/A18/A19; A55 missing

