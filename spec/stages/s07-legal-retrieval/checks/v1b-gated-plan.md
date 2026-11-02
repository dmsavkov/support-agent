# v1b gated scoring plan (hold lifted)

Human 2026-11-02 ~00:45 Europe/Moscow: s06 batched judge (Ultra, size 8) validated; mid-v1b hold lifted. Stack arms: **D6-short, D6-route, B1-2000**. No A17 waiver. Scoring starts on the **next UTC day** (after 00:00 UTC).

## Settings
| Knob | Value |
|---|---|
| Stack base for LLM methods | `D6-short` |
| Executor | `nvidia/nemotron-3.5-super-vl:free` (Ultra free fallback) |
| Judge | `nvidia/nemotron-3-ultra-550b-a55b:free`, **batched size 8** |
| Stage cap | **500** (`results/legal/_budget/v1b_gated_calls.json`) |
| Day cap | soft 750 / hard 950 (`budget_day.json`) |
| Stop | >10% parse/infra errors; reference guards fail |

## Gate
1. **smoke4** FakeLLM then real — C2, E3, E4, F2, H1 on D6-short. Stop on any infra/parse error.
2. **debug16 EN** — all five. Promote to val80 only if recall@64 beats D6-short **or** fixes a named target FC without >5 pp recall loss. H1 promotes if smoke+debug16 complete without stop.
3. **val80 EN+RU** — promoted methods only; H1 uses batched Ultra@8.
4. **confirm200** — once for top **1–2** (A17; no waiver).

## Driver
```
python -m legal.v1b_score --phase smoke4 --mode fake --lang en
python -m legal.v1b_score --phase smoke4 --mode real --lang en
python -m legal.v1b_score --phase debug16 --mode real --lang en
# then val80 / confirm200 for promotions only
```

## Prep done before UTC day
- D6-short smoke4 EN/RU baselines scored (0 LLM).
- FakeLLM smoke4 for all five methods: 0 calls, no stop (`checks/v1b-gated-smoke4-en-fake.json`).
- Timer: one-shot after 00:05 UTC to start real smoke4.

## Audits
- `audit-experiment-results` after val80
- `audit-trajectory` at close
