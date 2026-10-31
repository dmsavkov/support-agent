sha256: 7525d816c6029ba0a52419b07d5a24a98a806fc114664e3a43a75d8ea682849c

# audit-experiment-results audit - s05-robustness - 2026-10-31

Snapshot: audited artifacts pinned by content hashes below; run manifests record `git_sha=7c027b3d98b0dd39a18da45e2f46d911aef8070a` (branch `cursor/s05-robustness-trial-f28d`). Auditor start HEAD was `7c027b3…`; by report time workspace HEAD had moved to `612cefa2735207b9527c9fa218271f5366e76f4b` (executor continued). **noise_smoke3 data sha unchanged** across that move. Runs: FakeLLM `results/lme/A72B__noise_smoke3/20261031_123446`; EVREC proxy `…/20261031_123447`; A72 canary `results/lme/A72__noise_smoke3/20261031_123911`; A59 canary `results/lme/A59__noise_smoke3/20261031_124504` (`real_calls=10`). Key artifacts: `data/bench/noise_smoke3.json` (sha256 `1b72db0b578f372305bc4ea9588810bc2d9a131c1dfca143cc9bdc898ffe5a61`, mtime 2026-10-31T12:33:21Z); `data/bench/clean_smoke3.json` (`c17cd1a4d55c934ffa8ad73c2995bd0bf667f52b7707b36c4621bfee40d7850d`); `checks/noise_smoke3.log.json` / `data/bench/noise_smoke3.log.json` (identical); `checks/evrec/noise_smoke3.json`; `checks/evrec/clean_smoke3.json`; `checks/mutation-diff-smoke3.html` (`91a51acc…`); `checks/acceptance-offline.json`; `checks/canaries.json`; `checks/stability-matrix.md`. Model: inherit.

Purpose: Can these results be trusted as evidence for the stage's goal? | Decision it feeds: is noise_smoke3 valid enough to enter the bench?

Handoff note: prerequisites (“acceptance offline; FakeLLM+EVREC; canaries…”) treated as claims to falsify, not evidence. Scope is **noise on smoke3 only**.

## Verdict
**TRUSTWORTHY WITH CAVEATS** - noise_smoke3 is label-valid for bench entry: all 3 items kept, evidence session **role+content** frozen vs clean, L1–L2 only on non-evidence, session order/dates unchanged, gold still supported by frozen evidence, FakeLLM 0 real calls, EVREC = clean = 1.0 (recomputed), A72/A59 canaries sane and correct on `3d86fd0a`.

n per arm: **noise_smoke3 3 in / 3 out / 0 excluded** (same ids as `sets/smoke3.json`); clean_smoke3 comparison n=3; canaries n=1 by design (A12). Headline free signal: clean EVREC `evidence_recall=1.0` → noise `1.0` (Δ 0.0); independent mean `recall_at_k` over all 3 items = 1.0. Components: FakeLLM (`mode=fake`, `real_calls=0`) and EVREC (`mode=proxy`, `source_tag=EVREC`, `accuracy=null`, `real_calls=0`) are PROXY; canaries real (`proxies=[]`). Confidence **high** on frozen-content / A1–A9 / EVREC (full re-read of all 3 items + in-memory `apply_noise` regen); **medium** on A11 “high write-cache hit on frozen evidence” for A59 (0 hits; batching makes a miss expected, but that conflicts with the brief’s stop line).

Blocking, in order of impact:
None.

## Issues

### #1 A59 noise canary write-cache hit rate is 0; frozen evidence is re-paid inside dirty batches - MAJOR
**What's wrong.** A11 / brief expected values want a high write-cache hit rate on mutations with frozen evidence, and “frozen evidence never re-written.” The A59 noise canary reports `cache_hits.write=0` with `real_calls_by_role.write=8`. With `batch_n=10`, the frozen evidence session (`answer_19c24c11` / public `s008`, `write_index=8`) sits in a window with noisy neighbours, so the batch prompt differs from clean and the whole window misses — frozen text is re-sent to the writer.

**Evidence.**
- `results/lme/A59__noise_smoke3/20261031_124504/manifest.json`: `real_calls=10`, `real_calls_by_role={write:8, read:1, judge:1}`, `cache_hits.write=0`.
- `writer.jsonl`: 8 rows, all `cached=False`; first call `finish_reason=length`, `parse_ok=False`, `n_items=0` (then split recovery).
- Config: `batch_n: 10`, `batch: true`. Evidence at index 8 among 55 sessions.
- `fix_plan.md` D5 already marks A59 noise replay/cache miss as “expected when noisy non-evidence sessions share a batch window with frozen evidence.”
- Plan cache rules also say “Distractors and noise: base write-batches must match clean,” but acceptance only asserts that for **distractors**, not noise; noise changes content of nearly every session, so almost no window stays byte-identical to clean.

**Why it matters for the goal.** Does not break label validity of the variant (frozen **content** is intact; EVREC/canary reader still find gold). Severity is MAJOR (not BLOCKING) for “enter the bench” because the primary decision is whether the **variant** is valid; A72 (no writer) already canaries retrieval. Moved off BLOCKING by that decision framing; the brief’s “hit rate unexpectedly low → stop” would push BLOCKING if the decision were “A59 write-cache claim proven on noise.”

**How it arises.** Content-keyed cache hashes the **full batch prompt**. Noise mutates non-evidence in the same `write_index` windows as frozen evidence → batch digest changes → miss → frozen sessions re-extracted.

**Confidence.** High on 0 hits and batch mechanism; medium on whether the stage intends to accept this for noise (plan/D5 yes; brief stop no).

**How to verify or refute.**
```bash
python3 -c "
import json
from pathlib import Path
m=json.loads(Path('results/lme/A59__noise_smoke3/20261031_124504/manifest.json').read_text())
print(m['cache_hits'], m['real_calls_by_role'])
"
# Refute if write cache_hits > 0 for frozen-only windows, or if batch_n=1 isolates frozen sessions and they hit after a prior clean A59 write.
```

**Fix direction.** Document noise A59 batch misses as accepted (align brief stop), or change batching so unchanged sessions form windows that stay cache-identical (e.g. isolate frozen / per-session extract for survivors). Do not “fix” by claiming high hit rates on this canary.

### #2 Frozen sessions are not JSON-byte-identical to clean (`has_answer` stripped) - MINOR
**What's wrong.** Inventory asks for byte-for-byte frozen diffs. Exact JSON equality fails: clean evidence turns still carry `has_answer`; noise runs them through `_strip_turns` → `{role, content}` only. **Role+content are identical** on all 3 items; acceptance intentionally compares after stripping `has_answer`.

**Evidence.**
- Per item: `strip_identical=True`, `identical=False`; e.g. `3d86fd0a` / `answer_19c24c11`: clean keys `(content, has_answer, role)`, noise `(content, role)`.
- `lme/mutate.py` `apply_noise`: evidence branch `new_sessions.append(_strip_turns(turns))`.
- `scripts/check_variant_acceptance.py` lines 80–85: on inequality, re-compare role+content only before failing.

**Why it matters for the goal.** Not a label break (R1 already forbids methods reading `has_answer`; stripping is safer). Hygiene vs plan wording “Evidence sessions byte-identical.”

**How it arises.** Shared turn normalizer on the freeze path; clean bench file was not re-serialized through the same strip.

**Confidence.** High.

**How to verify or refute.** Diff role+content only; if any content/role differs, upgrade to BLOCKING. Current check: all three evidence sessions content-equal.

**Fix direction.** Optionally strip `has_answer` when writing `clean_*.json`, or document that “byte-identical” means model-visible turns.

### #3 HTML “diff” for noise is Q/A-only (no session-level frozen proof) - MINOR
**What's wrong.** A16 wants an HTML diff of original vs mutated. `mutation-diff-smoke3.html` noise section marks all 3 `label ok` but only shows question/answer/session **counts** — not frozen vs noisy turns — so it cannot show that evidence was untouched.

**Evidence.** Noise rows: same Q/A text, `sessions=55/48/49` unchanged; no turn snippets. Independent audit required opening the JSON.

**Why it matters for the goal.** Self-review signal is weak for the noise-specific invariant; auditor coverage substitutes here for smoke3.

**Confidence.** High.

**How to verify or refute.** Open the HTML noise table; if turn-level frozen diffs are present, refute.

**Fix direction.** For noise rows, show one frozen session side-by-side (hash or first differing turn) plus one noisy session sample.

### #4 Smoke3 EVREC is at ceiling on both arms (n=3) - NOTE
**What's wrong.** clean and noise both `evidence_recall=1.0`. That matches the expected “small drop” band but has no power to detect a retrieval regression. Brief already discards debug8/smoke3 for robustness **accuracy** claims; same caution applies to treating Δ0 EVREC as proof noise is harmless beyond this toy set.

**Evidence.** `checks/evrec/noise_smoke3.json` and `clean_smoke3.json`; stability matrix `noise_smoke3 … 1.000 … +0.000`. Mid-rank BM25 order already shifts on 2/3 items (first diverge at ranks 8 and 11) while top-k still holds gold.

**Why it matters.** Avoid overclaiming from canary/smoke EVREC.

## What I could not check
- **Typo rate ≈ 2% of words after L2:** split/merge/fillers break alignment; code uses `typo_rate=0.02` and fillers are exactly 1–3 per non-evidence session. Residual risk: L1 heavier than stated — low for labels.
- **A10 deep R1 scan across all methods:** not re-scanned beyond `has_answer` stripped in the noise file and architecture types; risk low for this mutation.
- **Warm-cache counterfactual:** did not re-run A59 (read-only). Even with prior clean writes, dirty batches should still miss (see #1).
- **debug8 noise:** out of scope; not judged.
- **Post-`612cefa` code** (judge demotion / “offline A59 cache proof”): not used to re-score these runs; manifests still cite `7c027b3` and data sha `1b72db0b…`.

## Ambiguities and questions
1. **Brief stop (“hit rate unexpectedly low → stop”) vs plan/D5 (noise A59 batch miss expected).** If brief wins → #1 becomes BLOCKING before treating A59+noise as cache-validated. If plan wins → document exception and keep MAJOR. **Human/executor should decide** before citing A59 cache hits on noise.
2. **A6 “gold answer string still present” on preference item `a89d7624`:** `contains_answer` is False on clean and noise (gold is a synthesis). Label rests on frozen `answer_session_ids` + unchanged evidence text. Reading A: mutation OK. Reading B: A6 literal fails for preference types generally — not noise-specific.

## Outside the inventory
- `results/lme/A59__noise_smoke3/20261031_125308` (`mode=replay`, `n_errors=1`, `failure_class=infra_error`) — failed replay; not the canary in `canaries.json`.
- `results/lme/A59__clean_smoke3/` runs **after** the noise canary (`125334` fake, `125711` real with `cache_hits.write=2`) — order means the noise canary could not have inherited clean writes.
- `data/bench/noise_debug8.json` / EVREC debug8 — present; not in this scope.
- Workspace dirty/untracked s05 tree at audit time; noise data hash stable.

## What I checked and found clean
- **A1:** live sha256 of `longmemeval_s_cleaned.json`, oracle, m_cleaned, `locomo10.json` match `original-hashes.json` / `-after.json`.
- **A2:** `apply_noise(clean_smoke3, seed=42).dumps()` byte-identical to `data/bench/noise_smoke3.json` (sha `1b72db0b…`); log regenerates.
- **A3:** per-item change log, rule reasons, no hand patches; seed 42 pre-stated.
- **A4/A13 FakeLLM:** `20261031_123446` mode=fake, `real_calls=0`, n=3 scored.
- **A5:** ids `3d86fd0a`, `70b3e69b`, `a89d7624` = smoke3 = first three of debug8; 0 dropped.
- **A6 (mutation):** questions/answers/`answer_session_ids` unchanged; `contains_answer` true for user/assistant items; preference evidence frozen with same content as clean.
- **A7:** N/A (noise).
- **A8:** all non-evidence sessions changed (54/47/48); all evidence role+content frozen; dates/session order/`public_session_ids` identical; L3 off.
- **A9:** fillers ∈ {1,2,3} per non-evidence session (means ≈2.0–2.2); no gold string newly introduced into non-evidence; expectations logged.
- **A11 key construction:** `_cache_path` hashes setting/model/prompt_version/messages/max_tokens/temperature — not variant/path (code inspection).
- **A12 (this variant):** A72 canary 2 calls (read+judge); A59 10 calls (<40); FakeLLM/EVREC 0.
- **A13 EVREC:** proxy run `source_tag=EVREC`, `accuracy=null`, `evidence_recall=1.0`; recomputed recall_at_k 1.0 on all 3; Δ vs clean 0.
- **A14:** smoke3 ladder ids fixed.
- **A15:** stability matrix lists noise_smoke3 EVREC only; no canary accuracy claim.
- **A16:** HTML self-review verdicts for all 3 smoke3 noise items; this audit is the saved report channel.
- **Canaries:** A72 answer judged correct, evidence retrieved; A59 answer judged correct, `recall_at_k=1.0`.
- **Catalogue:** no empty/truncated FakeLLM answers scored as real accuracy claims; EVREC not in accuracy field; denominators 3=3; like-for-like A72B proxy clean vs noise; setting stays `s` with stable `sNNN` public ids.

---

Verdict: **TRUSTWORTHY WITH CAVEATS**  
Blocking: **None.**  
Report path: return-only (read-only auditor); executor should save as `spec/stages/s05-robustness/audits/2026-10-31-audit-experiment-results-noise_smoke3-r1.md` with sha256.
