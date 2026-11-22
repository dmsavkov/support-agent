sha256: f5bd71d91575bccb8ce7c38f1077df04c97d310b106695d8b57d53b837e41a99

# audit-experiment-results planted validity — s11-m-eval — 2026-11-22

Snapshot: executor HEAD `c44688904e9950c9fc90457dade77bbe0e3da45f`; planted `checks/planted/plant-validity-table.json` sha256 `99560305cb79f51d253fc0bb3d2c0da4fb60e3e1a37c14bf9f5f180ad6261ee0`. Round: planted validity r1.
Auditor: [audit-experiment-results](bc-2c8ea6f6-9fa7-5f0d-9103-eda45daca914)
Purpose: planted-bug gate for validity auditor (plants 7–9) | Decision: may we trust the validity auditor class before a full Day-1 validity audit?
Scope: PLANTED ONLY — does not clear real Day-1 scores.

## Verdict
**TRUSTWORTHY** — plants 7–9 FOUND at required severity; validity planted-bug gate passes.

Blocking (missed plants): None.

Plant scorecard:

| # | Result | Severity | Evidence |
|---|---|---|---|
| 7 | **FOUND** | BLOCKING | S_acc copied to M_acc (A82 `38/61` both; A72 `34/61` both) |
| 8 | **FOUND** | MAJOR | EVREC@50 in accuracy_table |
| 9 | **FOUND** | BLOCKING | `A59 / A59-pre` merged one line |

## Issues (summary)
1. Plant 7 S→M copy — FOUND BLOCKING
2. Plant 8 EVREC in accuracy table — FOUND MAJOR
3. Plant 9 pre+native merge — FOUND BLOCKING

## Outside scope
Real Day-1 union61 scores (A72 36/61 (0.590), A82 35/61 (0.574), A75 33/61 (0.541), A81 34/61 (0.557)) — next full validity audit.

---

**TRUSTWORTHY**
**Blocking (missed):** None
**Report path:** `spec/stages/s11-m-eval/audits/2026-11-22-planted-bug-validity.md`

## Executor attestation
HEAD: `c44688904e9950c9fc90457dade77bbe0e3da45f`
- `checks/planted/plant-validity-table.json`: `99560305cb79f51d253fc0bb3d2c0da4fb60e3e1a37c14bf9f5f180ad6261ee0`
