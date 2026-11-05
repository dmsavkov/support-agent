# Audit — s08 stage 1 closing

**Verdict: CONTINUE** — Part A/B gates and checks landed; Part C spent **225** real calls (135 pool + 45 + 45 noise) under soft 750.

## Evidence

- Embedder fail-closed, class sum-to-n, dirty-tree refuse, strategy fixes: `tests/test_s08_stage1.py` + 137 pytest green; FakeLLM smokes in `checks/part-b.md`.
- s06 reclass: `checks/s06-reclass.json` (originals untouched).
- Legal twins: `checks/legal-k-token-twins.md` — D6-route twinA R@64 ≈ 7.5% vs with-hint ≈ 82.8%; route@1 7.5% vs 98.8%.
- Evidence recall (actual, not spec copy): A72 val40@k=5 any-gold **97.5%**, all-gold **92.5%**; A74 any **97.5%**, all **90.0%** (`checks/evidence-recall-ksweep.md`).
- Pool120 A72: **0.592** (71/120), any-gold 98.3%, all-gold 83.3%, 135 calls (`checks/pool120-summary.json`).
- Noise: n1/n2 both **0.75** (30/40); **0 flips** between the two new runs; one flip vs old `20261101_163235` on `gpt4_1e4a8aeb` (different git_sha — see `checks/noise-flips.json`). Dirty-tree gate forced a results commit between noise runs; harness code unchanged.

## Caveats

1. A74 session-piece twin did not lift all-gold on val40 (90% vs A72 92.5%).
2. Pool120 accuracy (0.59) is below val40 (0.75–0.78) — harder stratified mix; expected for hard-set mining next stage.
3. Old A62/A63/A41 results remain labelled strategy-inactive in `checks/strategy-status.json`.

## Calls

| Run | Calls |
|---|---:|
| A72 pool120 | 135 |
| A72 val40 noise ×2 | 90 |
| **Day total** | **225** |
