# Minimal audit gates — fill the missing sub-agent checks

Purpose: every future executor phase and every retroactive check must pass these gates **before** scores are used for claims. Gates are 0-LLM-call and read-only unless a rerun is separately approved.

Canonical implementation lives in stage `orchestration.md` files, not in the generic `.cursor` submodule:

- `spec/stages/s14-closeout/orchestration.md` §8.1
- `spec/stages/s15-confirmation/orchestration.md`
- `spec/stages/s16-presentation/orchestration.md`

`.cursor/agents/` is intentionally left as generic agent text; stage triggers, inventories, and gate wiring belong in `spec/stages/<stage>/orchestration.md` (the S10 pattern).

Run the pack gate:

```bash
python audit/recompute/minimal_gates.py
python audit/recompute/check_s16_packbug.py
python audit/recompute/check_tables.py
```

## Gate list

| Gate | Check | Pass rule | Fail severity | Retroactive result |
|---|---|---|---|---|
| G0 Rendered pack | Parse `prompts.md`; count empty session bodies; join chosen ids to store keys exactly | 0 empty bodies; every gold id renders a non-empty body | BLOCKING | S15 gold_fill FAIL (30 empty); S16 dose/factorial FAIL (31 empty); S14 method/gold-only PASS |
| G1 Negative control | Dose0 vs gold-only; token band vs method; FREE-COT length vs TEMP; no-context non-_abs | Within pre-registered tolerance, else arm INVALID | BLOCKING | S16 dose0 FAIL (31.0 vs gold-only 45); P1 token band FAIL (~20% short); FREE-COT length FAIL (45.9 vs 159.9 tok_out) |
| G2 Provenance | Reader/judge served model, prompt sha, pack sha, judge rule/mode, set status from manifest/log | All compared runs match on intended variables | BLOCKING if mismatch touches treatment | S14 repairs generally PASS; old REASON runs FAIL logging |
| G3 Artifact consistency | metrics `n` = notes rows = predictions rows; check title matches pack_mode; status tables generated from artifacts | No stale/partial metrics file | MAJOR | X2 FAIL (`extract-metrics.json` n=8 vs notes 30); Q3 label FAIL in one check |
| G4 Label validity | Recompute buckets from raw steps/files, never trust bucket names | Bucket definition matches raw events | MAJOR/BLOCKING for causal wording | Agent `evidence_not_opened` FAIL |
| G5 Fresh exposure | Count fresh-touching sessions before confirmation | Budget/decision recorded before peeking | MAJOR | Fresh_v2: 66 sessions; clean but multiply exposed |
| G6 Cost scope | State usable vs attempts vs 429 vs cached/discarded; per-run vs per-arm | One scope per number | MAJOR | Historical token totals often `not found`; do not sum scopes |

## When to run

- **After building any new pack:** G0+G1 before reader calls.
- **After first smoke of a new code path:** G0-G3 + audit-base.
- **After each scored phase:** G2-G6 appended to the arm check.
- **Before citing a number:** G2+G3 for that run id.

## Required action on FAIL

Mark the affected arm/pack **INVALID for claim use** (cost may remain valid), fix the builder/prompt/label, rebuild, and rerun only the minimal cells needed to restore the control. Do not apply pre-registered verdict rules to scores from a failed gate.

## Retroactive stage addenda

- `spec/stages/s15-confirmation/checks/posthoc-validity-gates.md`
- `spec/stages/s16-presentation/checks/posthoc-validity-gates.md`

These apply G0-G6 after the fact and record which S15/S16 scores must not be cited until rebuilt.
