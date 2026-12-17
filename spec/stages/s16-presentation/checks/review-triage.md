# Triage of `audit/s15-s16-review.md` (after #39/#40)

## Already fixed (do not re-litigate)

| Pri | Issue | Status |
|-----|--------|--------|
| P0-1 | Unpadded `s{i}` drops gold bodies | **Fixed** on master (#40): `s{i:03d}` + asserts + rebuilt packs (empty=0) |
| P0-2 | Hard fillers also empty | **Fixed** by same rebuild (pres_first_hard / dose10_hard empty=0) |
| P0-3 (pack side) | dose0 ≠ gold-only negative control | Packs fixed; **reader re-run still required** before citing |

## Must do (tomorrow / this PR) — paper-critical

1. **Slim reader re-runs on fixed packs** (~790 obs): gold_fill CUR ×2; dose0+10 CUR ×2; then demand **dose0 ≈ gold-only within noise** before any C1/C2/dose wording.
2. **Rescore** P2 (and note P1 factorial still token-/rerun-gated).
3. **Score P4 off/low now** (rep2 exists; paired low−off looks +7/+9) — write `p4-reasoning.md` even without high; mark high/fresh **deferred**.
4. **P5 / P6 / `s16-report.md`** as planned.
5. **Wording (0 LLM):** FREE-COT = brief CoT only (P0-5); fresh_v2 = exposed not pristine (P1-6); F2 stays mixed (P1-9); prior absolute gold_fill/dose/factorial stay INVALID until (1) lands.

## Should do if budget remains

| Item | Why | Est. |
|------|-----|-----:|
| dose2 CUR ×2 | Completes slim curve mid-point | ~214 |
| gold_fill TEMP ×2 | Mechanism/control parity with s15 B2 | ~214 |
| P4 high rep2 | Completes C7 gate | ~107 |
| Length-matched FREE-COT ×2 | Closes length rival (P0-5) | ~122+ |

## Defer / report-as-limit

- Full P1 factorial re-run + strict ±5% token band (P0-4) — chrono-reorder remains the clean position arm; rebuilt factorial mem chars ~8.5% under A72 (better than old ~20%).
- Full 23-qid abs pool (P1-8) — keep SCRATCH unsafe caveat from n=11.
- fresh_v3 / held-out final (P1-6) — next stage.
- Same-day CUR rebaseline for B3 (P2-10) — caveat only.
- ERN / small-n / judge / construct — irreducible list in the review.

## One-day fit

Dropping P4 high + fresh M confirm **and** using slim controls → ~790 usable → fits ~950 soft day. Full review “required next actions” list does **not** fit one day.
