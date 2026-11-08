# Legal explore 0-call (twinB-fb compositions)

Honest stack parent: `D6-short-twinB-fb` (E10 τ). Corpus: val80 docs for hard splits.
D3/D4 use routed dense/hybrid (BM25 route → e5 within picked docs).

| Arm | Split | R@4 | R@16 | R@64 |
|---|---|---:|---:|---:|
| `D6-short-twinB-fb` | val80 | 32.1 | 57.6 | 78.5 |
| `B3-2000-twinB-fb` | val80 | 47.0 | 76.1 | 89.2 |
| `B4-sent-twinB-fb` | val80 | 38.3 | 60.8 | 85.0 |
| `B5-parent-twinB-fb` | val80 | 53.2 | 72.4 | 84.4 |
| `G3-mmr-twinB-fb` | val80 | 30.4 | 57.2 | 77.7 |
| `F1-xref-twinB-fb` | val80 | 32.1 | 57.6 | 78.5 |
| `E2-template-twinB-fb` | val80 | 15.4 | 44.0 | 74.9 |
| `D5-minilm-twinB-fb` | val80 | 47.0 | 63.1 | 81.4 |
| `D6-short-twinB-fb` | legal-hard40 | 13.4 | 38.2 | 67.5 |
| `B3-2000-twinB-fb` | legal-hard40 | 28.3 | 64.4 | 88.1 |
| `B4-sent-twinB-fb` | legal-hard40 | 20.9 | 43.8 | 80.6 |
| `B5-parent-twinB-fb` | legal-hard40 | 31.9 | 64.0 | 86.9 |
| `G3-mmr-twinB-fb` | legal-hard40 | 14.5 | 38.1 | 65.9 |
| `F1-xref-twinB-fb` | legal-hard40 | 13.4 | 38.2 | 67.5 |
| `E2-template-twinB-fb` | legal-hard40 | 5.6 | 26.9 | 59.3 |
| `D5-minilm-twinB-fb` | legal-hard40 | 27.0 | 47.3 | 73.7 |
| `D6-short-twinB-fb` | legal-route-miss9 | 0.0 | 11.1 | 17.8 |
| `B3-2000-twinB-fb` | legal-route-miss9 | 0.0 | 13.9 | 44.1 |
| `B4-sent-twinB-fb` | legal-route-miss9 | 11.1 | 12.4 | 42.6 |
| `B5-parent-twinB-fb` | legal-route-miss9 | 22.2 | 22.2 | 22.2 |
| `G3-mmr-twinB-fb` | legal-route-miss9 | 0.0 | 11.1 | 21.0 |
| `F1-xref-twinB-fb` | legal-route-miss9 | 0.0 | 11.1 | 17.8 |
| `E2-template-twinB-fb` | legal-route-miss9 | 2.8 | 14.2 | 21.4 |
| `D5-minilm-twinB-fb` | legal-route-miss9 | 9.7 | 15.0 | 21.4 |
| `D3-e5-twinB-fb` | legal-hard40 | 27.4 | 46.0 | 74.2 |
| `D4-rrf-twinB-fb` | legal-hard40 | 21.6 | 47.6 | 72.3 |
| `D3-e5-twinB-fb` | legal-route-miss9 | 0.0 | 11.1 | 17.8 |
| `D4-rrf-twinB-fb` | legal-route-miss9 | 0.0 | 11.1 | 17.8 |

