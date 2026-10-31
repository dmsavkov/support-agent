# Coverage A47–A72

Coverage complete. budget_day=207/700. primary=`nemotron-3.5-super-vl:free` backup=`ultra:free`. No new debug8.

| arch | card | fake | EVREC | tag | canary (qid 3d86fd0a) | prior debug8 | note |
|---|---|---|---:|---|---|---|---|
| A47 | yes | 20261030_211728 | 1.0 | EVREC | 20261030_230155 acc=1.0 calls=2 | 20261030_231155 acc=0.75 (no new) |  |
| A48 | yes | 20261030_211737 | 0.875 | EVREC | 20261031_102750 acc=1.0 calls=2 | — |  |
| A49 | yes | 20261030_211758 | 0.875 | EVREC | 20261031_102807 acc=1.0 calls=2 | — |  |
| A50 | yes | 20261030_211802 | 0.875 | EVREC | 20261031_102816 acc=1.0 calls=2 | — |  |
| A51 | yes | 20261030_211806 | 0.875 | EVREC-degraded | 20261031_102930 acc=1.0 calls=3 | — |  |
| A52 | yes | 20261030_213239 | 0.875 | EVREC | 20261031_103155 acc=1.0 calls=2 | — |  |
| A53 | yes | 20261031_102319 | 0.875 | EVREC | 20261031_103204 acc=1.0 calls=2 | — |  |
| A54 | yes | 20261031_102322 | 0.875 | EVREC-degraded | 20261031_103212 acc=1.0 calls=3 | — |  |
| A55 | no | — | — | — | SKIP_NO_CARD | — | METHODS delayed stub |
| A56 | yes | 20261031_102326 | 0.375 | EVREC-degraded | 20261031_103330 acc=1.0 calls=3 | — |  |
| A57 | no | — | — | — | SKIP_NO_CARD | — | METHODS delayed stub |
| A58 | no | — | — | — | SKIP_NO_CARD | — | METHODS delayed stub |
| A59 | yes | 20261031_102619 | 0.375 | EVREC-degraded | 20261031_103547 acc=1.0 calls=16 | 20261031_005434 acc=0.75 (no new) | CONSOL+FACTSFIRST; A7 SPEC-CHANGE |
| A60 | yes | 20261031_102330 | 0.375 | EVREC-degraded | SKIP_USER | — | fake+EVREC only |
| A61 | yes | 20261031_114235 | 1.0 | EVREC-degraded | 20261031_104404 acc=0.0 calls=9 | 20261030_231906 acc=0.75 (no new) | C-TREE L2 collapsed-fix (fake/EVREC 1.0; old canary stale) |
| A62 | yes | 20261030_213214 | 0.875 | EVREC | 20261031_103344 acc=1.0 calls=2 | 20261031_030703 acc=0.75 (no new) |  |
| A63 | yes | 20261030_213217 | 0.875 | EVREC | 20261031_103353 acc=1.0 calls=2 | 20261031_001524 acc=0.75 (no new) |  |
| A64 | yes | 20261030_213221 | 0.875 | EVREC | 20261031_103510 acc=1.0 calls=2 | 20261031_002550 acc=0.75 (no new) |  |
| A65 | no | — | — | — | SKIP_NO_CARD | — | METHODS delayed stub |
| A66 | no | — | — | — | SKIP_NO_CARD | — | METHODS delayed stub |
| A67 | no | — | — | — | SKIP_NO_CARD | — | METHODS delayed stub |
| A68 | no | — | — | — | SKIP_NO_CARD | — | METHODS delayed stub |
| A69 | no | — | — | — | SKIP_NO_CARD | — | METHODS delayed stub |
| A70 | no | — | — | — | SKIP_NO_CARD | — | METHODS delayed stub |
| A71 | yes | 20261030_213312 | 0.875 | ORACLE | 20261031_103519 acc=1.0 calls=2 | — |  |
| A72 | yes | 20261030_213226 | 0.875 | EVREC | 20261031_103532 acc=1.0 calls=2 | 20261030_230800 acc=0.75 (no new) |  |

SKIP_NO_CARD = METHODS §7 delayed/medium stubs (A55/A57/A58/A65–A70). SKIP_USER = A60 canary skipped by user. EVREC-degraded = FakeLLM write/query path (not for ranking).

See also `canary_estimates.md`.

See `debug_A61_A59_A56.md` for A61 retrieve fix, A59 16>12 estimate pad, A56/A60 EVREC-degraded artefacts.
