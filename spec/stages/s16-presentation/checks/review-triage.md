# Triage of `audit/s15-s16-review.md` (after #39/#40 + slim controls)

## Already fixed (do not re-litigate)

| Pri | Issue | Status |
|-----|--------|--------|
| P0-1 | Unpadded `s{i}` drops gold bodies | **Fixed** on master (#40): `s{i:03d}` + asserts + rebuilt packs (empty=0) |
| P0-2 | Hard fillers also empty | **Fixed** by same rebuild (pres_first_hard / dose10_hard empty=0) |
| P0-3 | dose0 ≠ gold-only negative control | **Cleared for fixed cells** — slim CUR re-runs: dose0 mean 44.0 vs gold-only 45; Δ=−1 within noise (`p2-controls-fixed.md` gate **PASS**) |

## Done this PR (paper-critical)

1. Slim reader re-runs on fixed packs: gold_fill CUR ×2; dose0+10 CUR ×2 → gate PASS.
2. Rescored fixed controls (`p2-controls-fixed.md`). Prior buggy absolute dose/gold_fill stay INVALID; fixed cells citable.
3. Scored P4 off/low (`p4-reasoning.md`); high/fresh still deferred.
4. P5 → **not_checked** (no G0-seeded harness; agent 30×2 ≈480 calls > remaining soft day). P0 relabel already shows mixed nav+reading.
5. P6 anatomy → `p6-anatomy.md` (0 LLM; C9 via typed hypotheses).
6. `s16-report.md` + wording caveats (FREE-COT = brief CoT; fresh_v2 = exposed; F2 stays mixed).

## Should do if budget remains (next day / next stage)

| Item | Why | Est. |
|------|-----|-----:|
| dose2 CUR ×2 on fixed packs | Completes slim curve mid-point | ~214 |
| gold_fill TEMP ×2 | Mechanism/control parity with s15 B2 | ~214 |
| P4 high rep2 + fresh M | Completes C7 gate | ~107+ |
| Length-matched FREE-COT ×2 | Closes length rival (P0-5) | ~122+ |
| G0-seeded ×2 | Closes C8 (P3-14) | ~480 |

## Defer / report-as-limit

- Full P1 factorial re-run + strict ±5% token band (P0-4) — chrono-reorder remains the clean position arm.
- Full 23-qid abs pool (P1-8) — keep SCRATCH unsafe caveat from n=11.
- fresh_v3 / held-out final (P1-6) — next stage.
- Same-day CUR rebaseline for B3 (P2-10) — caveat only.
- ERN / small-n / judge / construct — irreducible list in the review.

## Merge note

`audit/s15-s16-review.md` landed via squash `#39` → `master` (`c02f9203`). This branch is based on that commit; no separate merge needed for the audit file.
