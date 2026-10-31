# plan — s04-advanced

Frozen at stage start. Changes go to `fix_plan.md` as `SPEC-CHANGE` and need a human approval line there.
Goal, Vision, acceptance rules A1–A11, expected values and done test: [`brief.md`](brief.md). Agents and audit loop: [`orchestration.md`](orchestration.md). Mechanisms: [`context/v2/METHODS-v0.2.md`](../../../context/v2/METHODS-v0.2.md).

## Conclusion
- Three phases, cheapest first: **phase 1 = D1 real retrieval + EVREC mode (0 API calls) → human stop**; phase 2 = D5 routing + D4 reasoning; phase 3 = D3 write ladder.
- Real debug8 runs only for the EVREC top 2–3 of each phase (user-confirmed 2026-10-31).
- Phase 1 excludes the 2-layer tree (C-TREE v0.2): it needs batched write calls, so it moves to phase 3 with the other write-side work (user-confirmed).
- A23 and A25 stay labelled stand-ins this stage (user-confirmed).
- **A72 = real A07 (fastembed + BM25 hybrid, RRF k=60) and the new baseline.** A07 keeps its id and its hash256 history; it is never relabelled as real.
- Code extends the existing `lme/` modules; no parallel package.

## Start state
- Start commit: the s04 groundwork merge on `master` (recorded in `fix_plan.md` → Approvals once merged).
- s02 closed as G1–G6 on debug8 plus G7–G9 1-qid canaries only (`spec/EXPERIMENTS.md` row `s02-closeout`).
- Budget guard in code: `lme/budget_day.py` (soft cap 750, hard cap 950, approvals file, per-run cap = max(20, ⌈1.5 × estimate⌉)).
- Known debts carried in: G7/G8 answer duplicates (A16≡A14, A20≡A15, A19≡A18, A21≡A15, A22≡A19), see `fix_plan.md` → Open items.

## Tag names
| Tag | Meaning | Where it may appear |
|---|---|---|
| `PROXY` (existing) | a stand-in component ran (`dense=hash256`, `rerank=overlap`, `graph=no-walk`) | manifest `proxies`, report caveat column |
| `EVREC` | evidence recall at context from P-PROXY mode (metrics side reads gold session ids) | EVREC tables only |
| `EVREC-degraded` | EVREC with an LLM step replaced by its rule fallback | EVREC tables only |
| `ORACLE` | routing label from gold `question_type`, upper bound only | routing step-1 table only |

## Phase 1 — D1 real retrieval + EVREC (0 API calls)
| # | Task | Files | Verify |
|---|---|---|---|
| 1.0 | Prereq: per-role **real** call counts in the manifest (`real_calls_by_role`), next to existing `cache_hits`; check canary qid `3d86fd0a` with `--mode replay` (0 calls) | `lme/llm.py`, `lme/runner.py` | A3; test: fake run manifest has 4 roles |
| 1.1 | Pin deps: `fastembed`, `networkx`, `spacy` + `en_core_web_sm`; model files under `cache/models/` | `pyproject.toml` | versions logged in manifest (A4) |
| 1.2 | C-DENSE real: bge-small-en-v1.5, vectors cached per chunk hash in `cache/emb/` → **A47** (real A06) | `lme/retrieve.py` | test: no `hash256` label when `dense=fastembed` |
| 1.3 | C-HYBRID real: bm25s + 1.2, RRF k=60 → **A72** (real A07, baseline) | `lme/retrieve.py`, `configs/archs/A72.yaml` | recall@5 ≥ max(A05, A47) on debug8 EVREC |
| 1.4 | E-RERANK real: fastembed TextCrossEncoder MiniLM-L-6-v2, top-50 → k → **A48** = A72 + rerank | `lme/retrieve.py` | test: no `rerank=overlap` label |
| 1.5 | A49–A51 per METHODS-v0.2 cards, parent A72 | `lme/pipeline.py`, configs | fake run per config |
| 1.6 | C-GRAPH v0.2: 1-hop entity walk (networkx, spacy entities) → A22 fix | `lme/pipeline.py` | test: walk adds a neighbour item; no `graph=no-walk` |
| 1.7 | P-PROXY mode: `--mode proxy`; reader answers gold iff a gold session is in the assembled context; LLM steps → replay cache else rule fallback (`EVREC-degraded`) | `lme/llm.py`, `lme/runner.py`, `lme/metrics.py` | A5 sanity (oracle → 1.0 non-ABS; closed book → 0.0 non-ABS, 1.0 ABS); leak test A1 |
| 1.8 | `proxies_for` reads the actual component, not the method id, so real components lose the `PROXY` label | `lme/pipeline.py` | A4 test |
| 1.9 | EVREC table for all phase-1 configs on debug8 (+ val40 if cheap); report section | `analysis/report.py` | EVREC never in an accuracy table (A2) |
| 1.10 | Phase end: fresh `audit-experiment-results` → verdicts in `fix_plan.md` → **STOP, human review** | `audits/` | approval line in `fix_plan.md` |

## Phase 2 — D5 routing + D4 reasoning (after approval)
| # | Task | Verify |
|---|---|---|
| 2.1 | Oracle routing (A71): harness passes `route_label` only when `routing.oracle=true`; tag `ORACLE` | A2 test |
| 2.2 | D4 branches A62–A64 (temporal, aggregation, calibrated abstention); EVREC + oracle step-1 table per type vs A72 | A6: branch kept only if it beats parent on its type |
| 2.3 | Rules classifier on all 500 (0 calls), confusion matrix; LLM classifier on ~40 Q only if a branch wins | expected: rules ≫ chance; < 50 % → fix before step 2 |
| 2.4 | Real debug8 for EVREC top 2–3 (~22 calls/Q × 8 ≈ 176 per config) | A8 budget; per-role cost in rows (A9) |
| 2.5 | Phase end: `audit-trajectory`, then `audit-experiment-results`; EXPERIMENTS rows after TRUSTWORTHY | — |

## Phase 3 — D3 write ladder + tree
| # | Task | Verify |
|---|---|---|
| 3.1 | A59 batch ladder: b10 real first (~5 write calls/Q, ~56 calls on the canary estimate), shared write cache | A7 ±30 %; per-run cap covers it via the 1.5 × estimate rule |
| 3.2 | b3 / b1 only on the top 1–2 after b10 is read | brief stop rule |
| 3.3 | C-TREE v0.2 (2-layer, batched summaries) → A24 fix | write calls/Q logged |
| 3.4 | Real debug8 for EVREC top 2–3; phase-end audits as 2.5 | — |

## Tests mapped to acceptance rules
| Rule | Test (in `tests/`) |
|---|---|
| A1 | `test_no_leaks.py`: method modules never read gold fields (AST scan + runtime sentinel) |
| A2 | `test_tags.py`: `route_label` absent unless oracle; EVREC/ORACLE rows rejected by the claim-table builder |
| A3 | `test_manifest_roles.py`: fake run manifest has `real_calls_by_role` for 4 roles |
| A4 | `test_proxies_for.py`: real components carry no stand-in label; versions in manifest |
| A5 | `test_proxy_mode.py`: oracle / closed-book sanity on fixture questions |
| A7 | `test_d3_ladder.py`: fake b10 issues ⌈sessions/10⌉ write calls |
| A8 | `test_budget_day.py` (exists) |
| A9–A11 | `scripts/check_gate.py` + report lint; judge prompt hash test |

## Budget
- 0 real calls in phase 1. Phases 2–3: ≤ 750/UTC day self-approved; > 750 needs a line in `fix_plan.md` → Approvals plus `{date: cap}` in `results/lme/_budget/approvals.json`; never > 950.
- Rough spend: phase 2 ≈ 3 × 176 ≈ 530; phase 3 ≈ 3 × 176 + b10 writes ≈ 600. Each phase fits in one day.
