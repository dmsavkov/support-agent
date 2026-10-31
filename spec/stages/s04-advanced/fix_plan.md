# fix_plan — s04-advanced

## Open items
- [done] **A61 C-TREE L2:** wire `layers`/`fanout` + period summaries; retrieve = collapsed dense + mild period boost (hard top-p gating zeroed canary; fixed 2026-10-31, fake/EVREC→1.0; old real canary stale — no new real yet).
- [done] **A59 A7 / trunc:** SPEC-CHANGE — accept free-ultra/VL write≈9/Q (A7 band miss) as stage expected under free verbosity (user 2026-10-31).
- [done] **A59 card fidelity:** B-CONSOL + B-FACTSFIRST wired on A59/A60.
- [done] **A59 canary 16>12:** estimate padded ×2 for B-EXTRACT batch trunc-splits; future canary est≈14 → SKIP under &lt;12 gate. See `_evrec/debug_A61_A59_A56.md`.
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
- Reader/writer free id → primary `nvidia/nemotron-3.5-super-vl:free`; backup `nvidia/nemotron-3-ultra-550b-a55b:free` on timeout/connection/empty only (user 2026-10-31).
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


### 2026-10-31 · audit-trajectory r1
Source: `audits/2026-10-31-audit-trajectory-r1.md` (sha256 21e543a5…). Verdict **ADJUST**.
Agent: [Phase2 trajectory audit](bc-05e233dc-2392-57d4-a05a-306cc983c14c).

| # | Severity | Disposition | Notes |
|---|---|---|---|
| #1 D3 before phase-2 audits | MAJOR | **CONFIRMED** | 0-call A59/A61 prep during outage kept (Reading B). **Also CONFIRMED early D3 real:** A61/`20261030_231906` and A59 canary ran before this audit closed — process miss. Hold further A59 full; A61 kept as free screen only (no EXPERIMENTS claim until phase-3 audit). |
| #2 A59 FakeLLM EVREC-degraded | MAJOR | **CONFIRMED** | Do not rank A59 from `20261030_225623`. Need write-cache replay or real extracts; canary `20261031_000400` hit write truncation. |
| #3 A53 skip | NOTE | **CONFIRMED** | Documented in `results/lme/_evrec/phase2_a53_skip.md`. |
| #4 paid contamination | MAJOR | **CONFIRMED (handled)** | Free-only gate + discarded paid runs; keep asserting `:free` on scored rows. |
| #5 rules 0.54 | MINOR | **CONFIRMED** | Matrix logged; do not reopen A53 on score alone. |
| #6 A62 calls 17 vs 16 | MINOR | **CONFIRMED** | Cost accounting caveat only. |
| #7 flat 0.75 | NOTE | **CONFIRMED** | n=8 cannot separate arms. |

### 2026-10-31 · audit-experiment-results phase2
Source: `audits/2026-10-31-audit-experiment-results-phase2.md` (sha256 c5647813…). Verdict **TRUSTWORTHY WITH CAVEATS**. Blocking: none for screen logging.
Agent: [Phase2 experiment audit](bc-1f64c825-950f-5d54-8986-a5dfdaf78b64).

| # | Severity | Disposition | Notes |
|---|---|---|---|
| #1 EVREC blind to D4 answers | MAJOR | **CONFIRMED** | Skip wording: EVREC = retrieval screen only; answer-side needs real. |
| #2 max_tokens 600 vs 1200 | MAJOR | **CONFIRMED** | Noted on ledger. **Partial follow-up:** A63/A64 free debug8 at 1200 post-reset both 0.75 (`20261031_001524`, `20261031_002550`). A62@1200 re-run deferred (room in +200 if needed). |
| #3 n=8 zero delta | MAJOR/NOTE | **CONFIRMED** | Screen only / no ranking. |
| #4 A62 call mismatch | MINOR | **CONFIRMED** | Same as trajectory #6. |
| Overall | — | **TRUSTWORTHY WITH CAVEATS** | EXPERIMENTS row `s04-phase2-free-ultra-screen` allowed. |

### Post-audit executor actions (2026-10-31)
- Saved both audits + sha256 sidecars.
- Appended EXPERIMENTS screen row for A47/A72/A62.
- A53 skip note written.
- **No new D3 real** under remaining +200 until A59 truncation fix + write-cache EVREC replay (trajectory ADJUST). Remaining day count: see `budget_day.json` (cap 200).



### A59 trunc fix + free debug8 (2026-10-31)
- Code: `batch_extract_facts` splits on `finish_reason=length`; runner hard-fails only on empty store.
- Canary `20261031_005140` success (cache warm). Full `20261031_005434` success acc=0.75 real_calls=88 (write=72) free ultra+laguna.
- Day count after run: 137/200. A61 earlier 0.75; no accuracy lift vs A72 on n=8 screen.


### 2026-10-31 · audit-trajectory phase3
Source: `audits/2026-10-31-audit-trajectory-phase3.md` (sha256 14d427ba…). Verdict **ADJUST**.
Agent: [Phase3 trajectory audit](bc-0ec031aa-4226-5bcf-a2e9-df86e75a6265).

| # | Severity | Disposition | Notes |
|---|---|---|---|
| #1 A59 write/Q fails A7 | MAJOR | **CONFIRMED** | ~9 HTTP write/Q; Screen-only; A7 open debt / human SPEC-CHANGE later. No more reals to “fix A7”. |
| #2 residual length trunc | MAJOR | **CONFIRMED** | 19 length events on full run; split recovers status≠writer_failed. |
| #3 flat 0.75 vs A72 | NOTE | **CONFIRMED** | Stop b3/b1; no accuracy reason to deepen ladder. |
| #4 process / EVREC | MAJOR | **CONFIRMED** | Early A61 already logged; A59 FakeLLM EVREC still not for ranking. |
| #5 budget/free-only | NOTE | **CONFIRMED** | Leave remaining day budget unspent (except already-done A62@1200 follow-up). |

### 2026-10-31 · audit-experiment-results phase3
Source: `audits/2026-10-31-audit-experiment-results-phase3.md` (sha256 f0fa329e…). Verdict **TRUSTWORTHY WITH CAVEATS**.
Agent: [Phase3 experiment audit](bc-7908ce85-03ed-5c73-a12e-bdc56e2b3fca).

| # | Severity | Disposition | Notes |
|---|---|---|---|
| #1 A61 ≠ C-TREE v0.2 | BLOCKING (claims) | **CONFIRMED** | Relabel prediction to L1-only; L2/fanout open debt before tree claims. |
| #2 A59 A7 band | MAJOR | **CONFIRMED** | Disclose ≈9 write/Q on screen row. |
| #3 missing B-CONSOL/FACTSFIRST | MAJOR | **CONFIRMED** | Narrowed A59.yaml prediction to EXTRACT+BATCH only. |
| #4 zero delta n=8 | MAJOR | **CONFIRMED** | Screen only / no claim. |
| #5 residual trunc ~24% | MAJOR | **CONFIRMED** | Caveat on ledger. |
| #6–#8 | NOTE | **CONFIRMED** | max_tokens / A11 / EVREC-degraded exclusions. |
| Overall | — | **WITH CAVEATS** | EXPERIMENTS `s04-phase3-free-ultra-screen` allowed with required notes. |

### Phase-3 close (executor)
- **Stop further D3 real spend** (trajectory ADJUST). Remaining ≈47/200 left unused unless human asks.
- No b3/b1. No merge-as-done until human dispositions A7 + C-TREE L2 debts.
- EXPERIMENTS screen row appended.



### Hold (2026-10-31 ~03:15 UTC)
- Phase 2+3 audits closed; screen EXPERIMENTS rows present.
- Hold lifted 2026-10-31: coverage A47–A72 fake+EVREC+canary&lt;12; day stop 700; no debug8.
- Waiting on human for: C-TREE L2, A59 A7/trunc SPEC vs fix, B-CONSOL/FACTSFIRST, merge-as-done.

## Approvals
- 2026-10-31 · Dmitry: phase 1 D1+EVREC approved; continue phases 2–3 and real runs as planned.
- 2026-10-31 · Dmitry: Okapi BM25 + fastembed OK for hybrid (bm25s deferred).
- 2026-10-31 · Dmitry: soft-cap override for UTC 2026-10-30 real spend up to hard cap 950 (continue all runs).
- 2026-10-31 · Dmitry: phase 1 excludes the 2-layer tree (moved to phase 3).
- 2026-10-31 · Dmitry: real debug8 runs only for the EVREC top 2–3 per phase.
- 2026-10-31 · Dmitry: A23 and A25 stay labelled stand-ins this stage.
- 2026-10-31 · Dmitry: SPEC-CHANGE 1 and 2 below approved (review fixes 1 and 2).

## SPEC-CHANGE

### SPEC-CHANGE 3 · A59 A7 cost under free ultra (2026-10-31 Dmitry via coverage order)
- Observation: A59 b10 free-ultra debug8 used ≈9 HTTP write/Q (trunc-split inflation), outside A7 ±30% of 5.
- Decision: **accept as stage SPEC-CHANGE** for free-ultra verbosity; keep Screen-only ledger caveat; do not burn more reals to “fix A7” on n=8. Engineering follow-up (smaller N / higher max_tokens / consol) remains open but not a canary blocker.
1. **Oracle-proxy tag renamed `PROXY` → `EVREC` / `EVREC-degraded`** in `brief.md`, `orchestration.md`, `context/v2/METHODS-v0.2.md`, `context/v2/spec-v3.html`. Reason: `PROXY` already labels stand-in components in code (`lme/pipeline.py::proxies_for`) and reports; one name for two meanings would mix "stand-in ran" with "evidence recall". Mode id `P-PROXY` / `mode=proxy` unchanged. Status: approved.
2. **A72 = real A07 hybrid, new baseline.** A07 ran with the hash256 dense stand-in; renaming it would rewrite history. A47 = real dense (A06), A48 = A72 + real rerank. Status: approved.


## Phase 1 progress
- Code + tests landed on `cursor/s04-phase1-d1-evrec-823a`.
- Fake + proxy runs for A05–A08, A47–A51, A72, A22 (0 real calls).
- Phase-1 audit r1 done (WITH CAVEATS); CONFIRMED fixes landed. **STOP — waiting for human review** before phase 2.
