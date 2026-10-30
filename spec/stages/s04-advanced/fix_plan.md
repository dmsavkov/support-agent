# fix_plan — s04-advanced

## Open items
- [ ] **s02 G7/G8 writer debts (not attributable — from final all-groups audit #4):**
  1. **A20 ≡ A15 structural:** identical `methods` in YAML; fix definition (distinct batch/SPEC merge) or mark placeholder before any A20 claim.
  2. **A21 ≡ A15:** reflect parse failed; fix reflect parsing and require `writer_parse_fail` ≤ 10% on reflect before any A21 claim.
  3. **A19 ≡ A18:** validity null on ADD-only canary; judge validity only on KU items with UPDATE/DELETE; log op counts.
  4. **A16 ≡ A14:** plausible true null on 1 easy SSU; weak evidence either way — do not cite as distinct.
  5. **A22 ≡ A19:** ill-posed (two variables + abstain identity); graph walk landed in phase 1; re-parent/re-run writers on post-`#f0` HEAD before citing.
- [ ] Record the start commit (master merge sha) here once merged.
- [done] Phase 1 code: emb/retrieve backends, EVREC `mode=proxy`, A47–A51/A72 configs, A22 `graph_walk`.
- [done] EVREC debug8 table at `results/lme/_evrec/table.md` (0 API calls). A47=1.0 vs A06=0.5; A72=0.875 vs A07=0.75.
- [partial] A22 EVREC-degraded under FakeLLM extracts — walk tested in unit tests; real write cache needed for a fair EVREC score (phase 3 / replay).
- [partial] Planted-bug checklist at `audits/2026-10-31-planted-bug-checklist.md`; automated A1/A2/A4 tests cover the planted cases for r1.
- [done] `check_gate` payload includes `checked_runs` {arch: timestamp}.
- [ ] D3 failure class: abstain-with-recall-hit (s02 audit #7).

## Deviations
- BM25 path still uses the in-repo Okapi scorer in `lme/retrieve.py`, not the `bm25s` package named in METHODS-v0.2. Dense/rerank are fastembed as planned. Switch to bm25s only if an EVREC ablation shows a gap.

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
