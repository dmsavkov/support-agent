# V12 context-limit check (s14 S1j)

Metadata only (`GET https://openrouter.ai/api/v1/models`), 0 completions, no API key.
Fetch status: OK

| key | id | ctx | max completion | `reasoning` | `reasoning_effort` | price prompt / completion | modality | source |
|---|---|---:|---:|---|---|---|---|---|
| ERN | `baidu/ernie-5.5-flash-preview:free` | 1024000 | 921600 | True | True | 0 / 0 | text->text | openrouter /api/v1/models |
| NEM | `nvidia/nemotron-3.5-super-vl:free` | 1000000 | 131072 | True | False | 0 / 0 | text+image+video->text | openrouter /api/v1/models |
| ULTRA-JUDGE | `nvidia/nemotron-3-ultra-550b-a55b:free` | 1000000 | 65536 | True | True | 0 / 0 | text->text | openrouter /api/v1/models |
| ULTRA-PAID | `nvidia/nemotron-3-ultra-550b-a55b` | 262144 | 235929 | True | True | 0.0000005 / 0.00000215 | text->text | openrouter /api/v1/models |

Free ids priced 0: yes.

## Derived limits

Usable input = ctx x (1 - 10%) - 2000 prompt overhead - 1200 output tokens. The margin covers that our token counts are not the serving tokenizer (OpenRouter lists `Other`). Measured reader tokens per packed session (saved A75 M run, 61 rows): 2852.

| key | usable input tokens | 100k chunk below ctx | sessions per call (X5 ceiling) | 1M noise point fits (with margin) | 1M strictly below ctx (no margin) |
|---|---:|---|---:|---|---|
| ERN | 918400 | yes (10% of ctx) | 322 | NO | yes |
| NEM | 896800 | yes (10% of ctx) | 314 | NO | NO |
| ULTRA-JUDGE | 896800 | yes (10% of ctx) | 314 | NO | NO |
| ULTRA-PAID | 232729 | yes (38% of ctx) | 81 | NO | NO |

## Reading

- **X5 batch size:** context never limits it. A whole A75 pack (10 sessions) and even a 100k-token batch fit every listed window; the ceiling above is far beyond the 1 / 5 / whole-pack arms. The binding limits are output room and quota.
- **G1b / C1 chunk size:** a 100k-token chunk is below the usable input of every model listed (ERN 10% of ctx, NEM 10% of ctx, ULTRA-JUDGE 10% of ctx, ULTRA-PAID 38% of ctx).
- **1M noise point:** a nominal 1,000,000-token reader context does not fit NEM-free (ctx = 1,000,000: no room for prompt and answer) and fits ERN (ctx 1,024,000) only without a tokenizer margin. With the margin neither fits, so cap such a point near the usable-input figure above. This is stricter than plan.md S1j ("not context-blocked"); the point stays tier 3 and is otherwise bound by quota and latency.
- **Reasoning:** `reasoning_effort` is listed for ERN and the Ultra judge, not for NEM-free (plan S1j agrees). R4 effort levels apply to ERN only.
