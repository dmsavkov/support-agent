# s12 follow-up report (cap 120; spent **109**)

## 1. Ernie + current prompt on A72 hard30 + val40

Saved A72 contexts; score with `_abs`-only abstention rule. Compare to re-scored A72 (same rule).

| Set | Ernie | A72 re-scored | Δ |
|---|---:|---:|---:|
| hard30 | **20/30 (0.667)** | 11/30 (0.367) | **+0.300** |
| val40 | **34/40 (0.850)** | 30/40 (0.750) | **+0.100** |
| pooled | **54/70 (0.771)** | 41/70 (0.586) | +0.186 |

### Per question type (pooled 70)

| Type | Ernie | A72 re-scored |
|---|---:|---:|
| knowledge-update | 13/14 (0.93) | 9/14 (0.64) |
| multi-session | 14/19 (0.74) | 10/19 (0.53) |
| single-session-assistant | 3/3 (1.00) | 3/3 (1.00) |
| single-session-preference | 2/4 (0.50) | 0/4 (0.00) |
| single-session-user | 7/8 (0.88) | 7/8 (0.88) |
| temporal-reasoning | 15/22 (0.68) | 12/22 (0.55) |

### `_abs` over-answers (n=9 abs in hard30∪val40)

- Correct abstain: **8**
- Over-answer: **1** — `6456829e_abs` (judge still marked correct on the over-answer)

## 2. Nemotron + current prompt noise re-run (23 OVER-ABS)

Vs first Part B R0 (saved A72 on same contexts):

| | R0 (saved) | Re-run |
|---|---:|---:|
| correct | 7 | 7 |
| wrong_answer | 1 | 4 |
| abstained | 15 | 12 |

- **Outcome flips: 3 / 23** (all abstained→wrong_answer): `60159905`, `cc6d1ec1`, `gpt4_21adecb5`
- Answer-text-only flip (same outcome): 1 (`59524333`)
- Noise estimate: **~13%** outcome flip rate on this set (3/23); re-run is slightly less abstention-prone, not a large reshuffle of corrects.

## 3. Blind re-judge (0 OpenRouter)

Packet: 107 prior-marked-correct Ernie answers. Results: `checks/followup-blind-judge.json`.

| | Count |
|---|---:|
| blind_correct | **106 / 107** |
| blind_incorrect | **1** |
| format: stub | 1 |
| format: reasoning_leak | 1 |
| format: any | 2 |

Sole disagreement: `partb-r2` `f685340e_abs` — stub `<short answer>` (should abstain). By source: followup 54/54, R2 26/27, R3 26/26.

Heuristic scan (`followup-format-failures.json`) also flags followup `gpt4_468eb063` stub (that row was **not** in the prior-correct packet).

## 4. R1 wrong conversions (s10 taxonomy)

| qid | primary | note |
|---|---|---|
| 60159905 | **AGG** | counted 2 dinner parties vs gold 3 |
| 9a707b81 | **TEMP** | 25 days vs 21/22 |
| cc6d1ec1 | **TEMP** | three months vs two |
| gpt4_21adecb5 | **TEMP** | 12 months vs 6 |
| gpt4_cd90e484 | **TEMP** | three weeks vs two |

**TEMP 4 / AGG 1**

## 5. Ernie ops metrics (followup hard30+val40, n=70)

| Metric | Value |
|---|---|
| Reasoning setting | OpenRouter `extra_body.reasoning.enabled: **false**` (harness disables hidden reasoning) |
| Mean tokens_out | **351** (median 279) |
| Mean latency | **2481 ms** |
| finish_reason | 69 stop / 1 length |
| Rate-limit (429) errors this follow-up | **0** |
| reasoning-only/length retries | several (same as Part B); eventually succeeded |

Stage ledger: `checks/budget-s12-followup.jsonl` — **109 / 120**.
