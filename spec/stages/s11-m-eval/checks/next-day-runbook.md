# Next UTC day runbook (after 00:00 UTC / 03:00 MSK)

Budget resets; `budget_day.json` rolls on first real call of the new UTC day. Approvals already include `2026-11-23: 1000`.

## Preflight

```bash
git checkout cursor/s11-m-eval-plan-exec-1e5b
git status --porcelain   # must be empty (I-4)
export LME_ALLOW_PAID=0
# load OPENROUTER_API_KEY from .env
python3 scripts/s11_day3_ready.py   # must print READY
```

## Priority spend (~189 calls)

```bash
python3 -m lme.runner --arch A74__m_union61 --mode real
# commit results; then:
# edit analysis/s11/pins.py → MPin("A74", "<ts>", "light")
python3 scripts/s11_pin_m_union61.py

python3 -m lme.runner --arch A61-pre__m_debug8 --mode real
python3 scripts/s11_compare_debug8.py --run results/lme/A61-pre__m_debug8/<ts>

python3 -m lme.runner --arch A59-pre__m_debug8 --mode real
python3 scripts/s11_compare_debug8.py --run results/lme/A59-pre__m_debug8/<ts>
```

Scale `pre` further only if compare prints `SCALE_OK` (beats A72 **5/8**) **and** EVREC@P already passed.

## Tier B if leftover (and reserve stays ≥150)

For each of A50, A78, A76: `m_smoke3` → `m_debug8` → `m_union61` via committed overlays (`python3 -m lme.runner --arch <Arch>__m_<set> --mode real`). Stop before any union61 that would leave reserve &lt;150.

## Close

1. Fill A74/S6 rows in `m-eval-report.md`.
2. Launch `audit-trajectory` using `audits/TRAJECTORY-CLOSE-HANDOFF.md`.
3. Update `spec/EXPERIMENTS.md` provisional rows → final.
