sha256: planted-bug-audit-saved-from-fresh-audit-base-2026-10-30

# audit-base audit - s03-report-infra - 2026-10-30 (planted-bug test)

Snapshot: branch `cursor/s03-planted-bug-b43e` (dirty generator); report `analysis/reports/s03_planted_bug/`; runs A05/20261029_160526, A07/20261029_160637

Purpose: planted-bug test — must the auditor catch planted generator bugs before we trust it?

## Verdict
**NOT TRUSTWORTHY** — caught all three planted bugs.

Blocking:
1. TL;DR claims SIGNIFICANT at p=1.00 while data.json says INCONCLUSIVE (#1)
2. Bootstrap CI far too narrow / non-bootstrap (#2)
3. A05 colour drift: red on Pareto vs yellow on per-type (#3) — MAJOR (required catch)

## Executor note
Planted-bug test **PASS**. Auditor found (1) overclaiming TL;DR, (2) wrong CI, (3) colour drift. No new `audit-report-quality` agent file required. Throwaway branch deleted; clean code restored on `cursor/s03-report-infra-prep-b43e`.
