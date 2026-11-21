sha256: e4a7e251205aa13181339853d82e256dacb1a90ce146edd73a499cfbca383a3a

# results audit — errors-report-full — 2026-11-21

Snapshot: branch `cursor/s10-errors-report-full-48ac`; artifacts from s10 close + both-fail sample seed 47.
Lens: new numbers and quotes in `errors-report-full.md` (0 OpenRouter for expansion).

## Verdict
**TRUSTWORTHY** — report may stand. Quote sample **0/10 unsupported** (seed 49). Both-fail 30/30 in existing 9-category taxonomy.

## Checks
- Short report embedded as summary: present.
- Both-fail counts in report match `artifacts/coded/bothfail/status.json`: {'OVER-ABS': 3, 'STALE': 3, 'ASM': 10, 'AGG': 10, 'OVER-ANS': 1, 'TEMP': 2, 'Q-MISREAD': 1}.
- Matrices file present: `artifacts/report-full-matrices.json`.
- Quote audit (`checks/errors-report-full-quote-audit.json`): n=10, unsupported=0, pass_rule_le_2=True.
- Sampled card_ids: hard30__A01__67e0d0f2, hard30__A82__gpt4_fe651585_abs, hard30__A63__5d3d2817, val40__A72__0a995998, hard30__A02__gpt4_fe651585_abs, hard30__A03__3a704032, hard30__A61__gpt4_fe651585_abs, hard30__A48__c18a7dc8, pool120__A72__c9f37c46, hard30__A77__gpt4_a56e767c.
- 0 OpenRouter calls for this expansion; no recoding of wave1/wave2 rows.

## Blocking
None.

## Notes
- Subtype labels are heuristic from code-hints/failing steps (documented in assembler).
- hard30 labelled screen throughout.
