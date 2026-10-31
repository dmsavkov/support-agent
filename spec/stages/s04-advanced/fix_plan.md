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
### 2026-10-31 · audit-experiment-results r1
Source: `audits/2026-10-31-audit-experiment-results-r1.md` (sha256 530c9b89…). Verdict **TRUSTWORTHY WITH CAVEATS**. Blocking: none.

| # | Severity | Disposition | Notes |
|---|---|---|---|
| #1 package/model ids in manifest | MAJOR | **CONFIRMED → fixed** | `package_versions`, `dense_model_id`, `rerank_model_id` now written on every run. Re-proxy not required for human stop; next proxy run will show them. |
| #2 claim gate admits EVREC | MAJOR | **REFUTED (fixed post-snapshot)** | `_claim_ok` / `_is_evrec` reject `mode=proxy` and `source_tag` EVREC*; `test_evrec_mode_excluded_from_claims`. Auditor read HEAD before `fbf2bb7`. |
| #3 BM25 ≠ bm25s | MAJOR | **CONFIRMED** | Keep deviation: Okapi + fastembed. A72 prediction + EVREC table updated. **Human decides** whether bm25s is required before phase 2. |
| #4 metrics `accuracy` on EVREC | MAJOR | **CONFIRMED → fixed** | Proxy mode nulls `accuracy*` and keeps `evidence_recall`. |
| #5 EXPERIMENTS before audit | MAJOR | **CONFIRMED** | Correction row `s04-phase1-evrec-screen-v2` cites this audit; old row left (append-only). |
| #6 A22 FakeLLM not comparable | MAJOR | **CONFIRMED** | Separate “EVREC-degraded (not for ranking)” section in `table.md`. |
| #7 mean recall includes ABS | MINOR | **CONFIRMED → fixed** | Table uses `recall_mean_non_abs`. |
| #8 unused backend fields | MINOR | **CONFIRMED → fixed** | Manifest logs backends/model ids only when store/rank uses them (else null). |
| #9 leak scan omits pipeline | NOTE | **CONFIRMED → fixed** | `pipeline.py` added to AST SCAN. |
| Overall | — | **TRUSTWORTHY WITH CAVEATS** | Phase 1 ready for **human review stop**. Do not start phase 2 until approved. |

### Approvals pending human (phase-1 stop)
- [x] Approve D1 + EVREC screen for phase 2 — **2026-10-31 Dmitry** (chat: continue all phases / runs).
- [x] Decide #3: in-repo Okapi BM25 + fastembed accepted for this stage (**Reading B**); bm25s remains a deferred improvement, not a phase-2 gate.


### Free-only real runs (2026-10-31)
- User: no paid calls; 429s are likely OpenRouter free ~20 req/min, not daily quota.
- Client now defaults to `:free` only (`LME_ALLOW_PAID=1` required for paid). Free per-min 429 waits ~65s on the same model; free calls paced at ≥3.5s.
- Contaminated (paid reader) debug8: A72/`20261030_221842`, A62/`20261030_222746` — do not use for claims; re-run free-only.


### Free answerer outage (2026-10-31 ~01:40–01:55 Europe/Moscow)
- Target: reader=`nvidia/nemotron-3.5-super-vl:free`, judge=`poolside/laguna-s-2.1:free`.
- Observation: judge free OK (~0.6s); reader free times out (≥45–120s) on OpenRouter; paid path not used (`LME_ALLOW_PAID` unset).
- Action: stopped hung A47 free-only run; real debug8 paused until free answerer responds; phase 3 continues on fake/EVREC (0 calls).


### Answerer swap (2026-10-31 Dmitry)
- Reader/writer free id → `nvidia/nemotron-3-ultra-550b-a55b:free` (super-vl:free down).
- Judge unchanged: `poolside/laguna-s-2.1:free`. Still free-only (`LME_ALLOW_PAID` unset).


### Session call cap (2026-10-31 Dmitry leaving; clarified)
- **Until 00:00 UTC:** keep spending (work hard); use remaining day budget. Free-only ultra+laguna.
- **After 00:00 UTC reset:** max **+200** real calls from the new day baseline, **plus canaries** if needed.
- In flight: finish A61 debug8; then more free-only work until midnight; after reset stay ≤200 (+canaries).


### Free daily exhausted (2026-10-30 23:56 UTC)
- A59 canary hit `429 free-models-per-day-high-balance` after A61 full debug8 (54 calls, acc 0.75 free-only).
- Pause real calls until 00:00 UTC reset; then ≤+200 + canaries.


### A59 canary 2026-10-31 (post-reset)
- `A59/20261031_000400` status=`writer_failed` (write truncation on b10 extract with ultra:free, max_tokens=8000); judge still scored the Q.
- Hold A59 full debug8 until batch/truncation fix; spend remaining ≤200 on no-write arms / audits.

## Approvals
- 2026-10-31 · Dmitry: phase 1 D1+EVREC approved; continue phases 2–3 and real runs as planned.
- 2026-10-31 · Dmitry: Okapi BM25 + fastembed OK for hybrid (bm25s deferred).
- 2026-10-31 · Dmitry: soft-cap override for UTC 2026-10-30 real spend up to hard cap 950 (continue all runs).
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
- Phase-1 audit r1 done (WITH CAVEATS); CONFIRMED fixes landed. **STOP — waiting for human review** before phase 2.
