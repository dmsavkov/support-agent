# fix_plan — s04-advanced

## Open items
- [ ] Known debt from s02 G7/G8: answers identical across arches (A16≡A14, A20≡A15, A19≡A18, A21≡A15, A22≡A19). A22 is fixed by plan 1.6 (graph walk); the rest stay out of s04 scope and must not be cited as distinct results.
- [ ] Record the start commit (master merge sha) here once merged.
- [done] Phase 1 code: emb/retrieve backends, EVREC `mode=proxy`, A47–A51/A72 configs, A22 `graph_walk`.
- [done] EVREC debug8 table at `results/lme/_evrec/table.md` (0 API calls). A47=1.0 vs A06=0.5; A72=0.875 vs A07=0.75.
- [partial] A22 EVREC-degraded under FakeLLM extracts — walk tested in unit tests; real write cache needed for a fair EVREC score (phase 3 / replay).
- [ ] Planted-bug test for the s04 auditors (orchestration.md "Before trusting the auditors") before the phase-1 audit.

## Deviations
- (none yet)

## Audit verdicts
- (none yet)

## Approvals
- 2026-10-31 · Dmitry: phase 1 excludes the 2-layer tree (moved to phase 3).
- 2026-10-31 · Dmitry: real debug8 runs only for the EVREC top 2–3 per phase.
- 2026-10-31 · Dmitry: A23 and A25 stay labelled stand-ins this stage.
- 2026-10-31 · Dmitry: SPEC-CHANGE 1 and 2 below approved (review fixes 1 and 2).

## SPEC-CHANGE
1. **Oracle-proxy tag renamed `PROXY` → `EVREC` / `EVREC-degraded`** in `brief.md`, `orchestration.md`, `context/v2/METHODS-v0.2.md`, `context/v2/spec-v3.html`. Reason: `PROXY` already labels stand-in components in code (`lme/pipeline.py::proxies_for`) and reports; one name for two meanings would mix "stand-in ran" with "evidence recall". Mode id `P-PROXY` / `mode=proxy` unchanged. Status: approved.
2. **A72 = real A07 hybrid, new baseline.** A07 ran with the hash256 dense stand-in; renaming it would rewrite history. A47 = real dense (A06), A48 = A72 + real rerank. Status: approved.


## Phase 1 progress
- Code + tests landed on `cursor/s04-phase1-d1-evrec-823a`.
- Fake + proxy runs for A05–A08, A47–A51, A72, A22 (0 real calls).
- Next: phase-1 `audit-experiment-results`, then **STOP for human review** before phase 2.
