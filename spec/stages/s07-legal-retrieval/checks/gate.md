## EN reference

| Set | n | R@64 | expected | P@64 | fully covered | top class |
|---|---|---|---|---|---|---|
| privacy_qa | 194 | 48.3 | 48.2 | 1.58 | 23.7 | FC4 101 |
| contractnli | 194 | 65.1 | 65.0 | 0.92 | 41.2 | ok 80 |
| maud | 194 | 4.7 | 5.4 | 0.17 | 1.0 | FC2 96 |
| cuad | 194 | 45.8 | 48.1 | 0.79 | 29.9 | FC2 71 |
| all | 776 | 34.4 | 35.0 | 0.72 | 19.1 | FC2 267 |

## RU Snowball, short docs excluded

| Set | n | R@64 | expected | P@64 | fully covered | top class |
|---|---|---|---|---|---|---|
| contractnli | 194 | 56.4 | 54.9 | 0.91 | 35.1 | ok 68 |
| cuad | 186 | 35.2 | 38.4 | 0.72 | 17.2 | FC2 80 |

## RU raw, short docs excluded

| Set | n | R@64 | expected | P@64 | fully covered | top class |
|---|---|---|---|---|---|---|
| contractnli | 194 | 46.8 | 47.2 | 0.76 | 25.3 | FC4 57 |
| cuad | 186 | 23.1 | 24.6 | 0.46 | 9.7 | FC2 107 |


misses: en cuad 45.79 vs 48.1, ru stem cuad 35.23 vs 38.4, ru stem contractnli 56.42 vs 54.9, ru raw cuad 23.12 vs 24.6
