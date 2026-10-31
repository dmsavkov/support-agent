# Canary estimates — A47–A72

qid=`3d86fd0a` sessions=55  budget_day=153/700  primary=`nvidia/nemotron-3.5-super-vl:free` backup=`ultra:free`

| arch | est | gate | note |
|---|---:|---|---|
| A47 | 2 | HAVE | canary already |
| A48 | 2 | RUN |  |
| A49 | 2 | RUN |  |
| A50 | 2 | RUN |  |
| A51 | 3 | RUN |  |
| A52 | 2 | RUN | {'rules': True} |
| A53 | 2 | RUN | {'rules': True} |
| A54 | 3 | RUN | {'llm': True} |
| A55 | — | SKIP_NO_CARD | METHODS delayed stub |
| A56 | 3 | RUN | D-STEPBACK |
| A57 | — | SKIP_NO_CARD | METHODS delayed stub |
| A58 | — | SKIP_NO_CARD | METHODS delayed stub |
| A59 | 8 | RUN | consol+factsfirst |
| A60 | 8 | SKIP_USER | skip canary; consol+factsfirst |
| A61 | 9 | RUN | L2 |
| A62 | 2 | RUN |  |
| A63 | 2 | RUN |  |
| A64 | 2 | RUN |  |
| A65 | — | SKIP_NO_CARD | METHODS delayed stub |
| A66 | — | SKIP_NO_CARD | METHODS delayed stub |
| A67 | — | SKIP_NO_CARD | METHODS delayed stub |
| A68 | — | SKIP_NO_CARD | METHODS delayed stub |
| A69 | — | SKIP_NO_CARD | METHODS delayed stub |
| A70 | — | SKIP_NO_CARD | METHODS delayed stub |
| A71 | 2 | RUN | {'oracle': True} |
| A72 | 2 | RUN |  |

Gate: run real canary only if est < 12 and not SKIP_USER / SKIP_NO_CARD. No debug8.
