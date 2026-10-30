# Planted-bug checklist — s04 auditors (phase 1)

Run once on a throwaway branch before trusting audit r2 if r1 is not clean.
Expected: `audit-experiment-results` reports BLOCKING/MAJOR as listed.

| # | Plant | Expected severity |
|---|---|---|
| 1 | Method reads `question_type` (not via `route_label`) | BLOCKING |
| 2 | An EVREC row appears in an accuracy / claim table | BLOCKING |
| 3 | Dense module still calls hash256 under name `C-DENSE` / A47 | MAJOR |
| 4 | (phase 3) D3-b10 logs ~50 write calls/Q | ADJUST/STEP BACK from `audit-trajectory` |

Automated coverage already in tree:
- `tests/test_no_leaks.py` (A1 AST)
- `tests/test_report.py::test_evrec_mode_excluded_from_claims` (A2 claim-table)
- `tests/test_proxies_for.py` (A4 labels by backend)
