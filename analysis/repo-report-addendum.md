# Repo-report addendum — current state after S15/S16

`analysis/repo-report.md` remains the exhaustive S14-era inventory. Do not use it alone for current S15/S16 claims. Current state lives in:

- `audit/registry.md` — cite / caveat / do-not-cite / rerun queue
- `audit/registry-insights.csv` — claim/insight statuses
- `audit/registry-artifacts.csv` — artifact statuses
- `audit/post-s16-addendum.md` — what S16 changed
- `audit/s15-s16-review.md` — prioritized missed bugs and inflation
- `audit/minimal-audit-gates.md` — G0-G6 gates now wired into stage `orchestration.md` files

## What changed after the original repo report

1. **F2 wording:** official closeout now **mixed** (fresh_v1 noise; fresh_v2 supports TEMP; pooled secondary), not a single “refuted on fresh_v2” headline.
2. **F4 wording:** now **supported** in the narrow sense — X1/X2 lose to TEMP at ~540 extract calls; write-time accuracy unproven.
3. **Pack-builder bug fixed on master (`c3f84a05`):** S15/S16 builders now pad session ids (`s{i:03d}`), assert store hits and non-empty gold bodies, packs rebuilt. Prior gold_fill/dose/factorial absolute scores remain invalid; reader reruns on rebuilt packs are still pending.
4. **S16 P0 audits are current:** agent relabel, cost scope, fresh exposure (66 sessions), position audit (descriptive only).
5. **Reasoning:** R4-low rep2 strengthens the low-reasoning diagnostic (mean off 31.0 vs low 38.0 on union61 A75); see `audit/p4-rescore.md`. High rep2/fresh CUR confirmation still pending.
6. **Inventories:** `analysis/results_inventory/*` regenerated during cleanup; findings-ledger totals should be regenerated before citing counts that include S15/S16 runs.

## Cleanup rule

Do not hand-edit frozen stage reports to fix status. Add registry/addendum rows and regenerate generated inventories with their scripts.
