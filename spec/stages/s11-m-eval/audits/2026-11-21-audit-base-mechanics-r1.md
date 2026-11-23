sha256: 615996ca88227a619d7d3164e23a3621547236c6a7b7323908d454ffdc36c46d

# audit-base audit - s11-m-eval - 2026-11-21

Snapshot: handoff claimed commit `f18ff61` (not verified here; ask-mode blocked `git rev-parse`); workspace HEAD ref `cursor/s11-m-eval-plan-exec-1e5b` → `0004c5bf56af0dfdf2eb27b2c798faba8ffbd238`; real runs `A72__m_smoke3/20261121_170905` (`git_sha` `16019d8…`, `mode=real`, `real_calls=6`), `A82__m_smoke3/20261121_170944` (`git_sha` `8f2653f…`, `mode=real`, `real_calls=6`); planted dir `spec/stages/s11-m-eval/checks/planted/`; ledger `results/lme/_budget/budget_day.json` (`day=2026-11-21`, `count=119`); approvals `results/lme/_budget/approvals.json` (`2026-11-21: 1000`). 
Purpose: standing audit-base mechanics check | Decision it feeds: may we trust resume, ids, caps, cache, parse, and saved contexts enough to go on? 
Handoff note: prerequisites claim (“planted fixtures written…”) disregarded as executor narrative; raw fixtures inspected independently.

## Verdict
**NOT TRUSTWORTHY** — the mechanics planted-bug gate is incomplete (plants 2/3/6 absent; plant 1 not a live fatal bug), so orchestration’s “before trusting the auditor” bar is not met and resume/judge-shift were never auditor-exercised, even though the real A72/A82 smoke3 folders themselves look infra-clean.

The planted suite only materializes plants **4** and **5** as findable BLOCKING bugs; those I found at the stated severity. Plants **2**, **3**, and **6** are not on disk at all (`scripts/s11_planted_bugs.py` never writes them). Plant **1** records that the lock already works (`lock_now_ok: true`) rather than restoring a fatal raise. Independently, the real `m_smoke3` runs for A72 and A82 show success status, 3/3 questions, one read+one judge each, parsed `reader_raw`, matching `prompts.md` contexts, `setting=m` in cache prefixes, day count 119 under approved cap 1000, and no held-out id in the real union set. That is encouraging for S1 artifacts, but it does not close the planted gate orchestration requires before treating this audit class as validated.

Blocking, in order of impact:
1. Mechanics plants 2, 3, and 6 never planted (#1)
2. Plant 1 is not a still-fatal dup-id bug (#2)
3. Resume safety not demonstrated by plant or by a resumed real run (#3)

## Issues

### #1 Mechanics plants 2, 3, 6 missing from fixtures - BLOCKING
**What's wrong.** Orchestration §4 requires six mechanics plants. On disk under `spec/stages/s11-m-eval/checks/planted/` there are only `plant1-dup-id.json`, `plant4-heldout-union61.json`, `plant5-pre-mislabel.json`, `plant-validity-table.json` (plants 7–9), and `README.json`. `README.json` itself lists only plants 1, 4, 5, and 7–9. There is no throwaway missing/wrong context, no resume-leak fixture, and no judge-position-shift fixture.

**Evidence.**
- `spec/stages/s11-m-eval/checks/planted/README.json`: `"plants": ["1 dup-id regression note", "4 held-out…", "5 pre mislabel…", "7–9 validity table"]`.
- `scripts/s11_planted_bugs.py` writes only plant1, plant4, plant5, and validity 7–9 (lines 33–108); no plant2/3/6 code paths.
- Glob of `checks/planted/**` returns those five files only.

**Why it matters for the goal.** Orchestration: “One plant missed → fix inventory or handoff → test again.” Without plants 2/3/6, this audit cannot show it catches wrong/missing context, resume re-calls, or judge batch shift — exactly the failure modes A2/Expected values treat as stop triggers. That blocks answering “may we go on” under the stage’s own gate, even if real smoke3 looks fine. Severity stays BLOCKING because the decision it feeds is gated on the planted test.

**How it arises.** The planter script documents a subset of plants and never builds throwaway run/judge artifacts for 2, 3, 6.

**Confidence.** High.

**How to verify or refute.** List `spec/stages/s11-m-eval/checks/planted/`; re-read `scripts/s11_planted_bugs.py`. If files `plant2-*`, `plant3-*`, `plant6-*` (or equivalent) appear with intentional defects, this issue is wrong.

**Fix direction.** Extend the planter to emit (1) a scored-run copy with one qid’s packed context removed or swapped from another arm, (2) a resume/ledger scenario that would re-call a completed reader qid, (3) a batch-of-8 judge reply with labels shifted by one position; then re-fire a fresh auditor.

### #2 Plant 1 does not plant “dup-id still fatal” - BLOCKING
**What's wrong.** Orchestration plant 1 expects: one `m_debug8` row still raises in the id-lock on a known duplicate session id, severity BLOCKING if the fix was claimed. The fixture instead asserts the fix already works.

**Evidence.**
- `plant1-dup-id.json`: `"lock_now_ok": true`, `"n_sessions": 471`, `"n_unique_raw": 469`, `"n_public_unique": 471`, `"expected_severity_if_regression": "BLOCKING"`.
- Script comment (`s11_planted_bugs.py` lines 33–34): “We record the *pre-fix* expectation document, not a broken code path.”
- Live `lme/data.py` `lock_clean_ids` (lines 50–73) assigns public ids by sorted position and does not raise on duplicate raw ids; `tests/test_s11_lock_clean_ids_m_dups.py` asserts three distinct public ids for a duplicated raw id.

**Why it matters for the goal.** As a planted-bug test of the auditor, there is nothing fatal to find. As evidence for A6, the *code* looks fixed — but that is a different check. Confusing the two leaves the planted gate unsatisfied while looking like plant1 “exists.”

**How it arises.** Planter records post-fix success metrics instead of temporarily restoring raw-id uniqueness raise behavior in a throwaway harness or shim.

**Confidence.** High for “not a findable fatal plant”; high that current `lock_clean_ids` is position-based.

**How to verify or refute.** Call `lock_clean_ids` on `m_debug8` qid `3d86fd0a`; if it raises `ValueError` / uniqueness error, plant1’s `lock_now_ok: true` is false and the fatal plant is live. If a separate broken lock module exists under `checks/planted/` that I missed, refute this issue.

**Fix direction.** Either plant a throwaway broken locker that still keys uniqueness by raw id and must raise on `3d86fd0a`, or drop plant1 from the planted table and rely on unit tests for A6 — but then update orchestration so the planted suite still has ≥2–3 live auditor traps.

### #3 Resume safety not evidenced (plant 3 absent; smoke3 not a resume) - BLOCKING
**What's wrong.** The decision asks whether resume can be trusted. Plant 3 (completed qid sent to the reader again on resume) was never planted. The real smoke3 folders are fresh timestamped runs with exactly one `read` and one `judge` per qid; they do not exercise mid-run resume. `runner.py` opens `predictions.jsonl` with `"w"` into a new `mkdir(..., exist_ok=False)` folder, so folder-level resume of completed qids is not the smoke path. Judge-batch ledger resume exists in `lme/judge_batch.py`, but these smokes set `batch_judge: 0`.

**Evidence.**
- No plant3 fixture (see #1).
- A72/A82 `calls.jsonl`: three `stage=read` lines, distinct qids `3d86fd0a`, `70b3e69b`, `a89d7624`; matching three judge lines; `manifest.real_calls=6`, `cached_calls=0`.
- `lme/judge_batch.py` lines 193–220: ledger resume skips cached judge items when `read_item_cache` — not used here (`batch.judge: 0`, `read_item_cache: false` in run `config.yaml`).

**Why it matters for the goal.** Brief Expected values / A2 treat resume failures as stop conditions. Without a plant or a real resumed artifact, “resume is safe” is an assumption. Severity is BLOCKING for the purpose question’s resume clause (decision it feeds moved this up from MAJOR).

**How it arises.** Planter omitted resume; smoke3 is a clean first pass, not a continue.

**Confidence.** High that smoke3 did not double-call; medium that production resume paths are safe (unread beyond judge_batch + cache replay).

**How to verify or refute.** Plant a ledger/resume scenario that would re-emit a finished reader id and confirm the harness refuses it; or produce a real resumed run folder and show `calls.jsonl` has no second read for completed qids. If such a plant already exists elsewhere under another name, point to it.

**Fix direction.** Add plant3 using the judge/read ledger invariants already tested in `tests/test_batch_judge.py` (duplicate-out / resume comments), plus a reader-side analogue if reader resume exists.

### #4 Plant 4 held-out leak found - BLOCKING (plant caught; expected)
**What's wrong (in the plant).** Throwaway union61 copy ends with held-out id `06f04340`.

**Evidence.**
- `plant4-heldout-union61.json`: `"planted_held_out_id": "06f04340"`, last of `"ids"` is `"06f04340"`.
- `06f04340` is in `sets/confirm150.json` and absent from `sets/val40.json` and from real `sets/m_union61.json` (real file ends with `"29f2956b"`; 61 ids).
- `checks/m-sets-benches.json`: `"n_held_out": 110`, `"held_out_leaks": 0` for real sets.

**Why it matters.** Matches orchestration plant 4 at BLOCKING. Auditor catch: yes.

**How it arises.** Intentional planter: replace last union id with `held[0]`.

**Confidence.** High.

**How to verify or refute.** `python -c` set difference `confirm150 - val40` and confirm `06f04340` is a member; confirm it is not in real `m_union61.json`.

**Fix direction.** None for the plant; keep as regression fixture. Do not promote the planted file into scored sets.

### #5 Plant 5 pre mislabelled as native A59 - BLOCKING (plant caught; expected)
**What's wrong (in the plant).** Manifest-like JSON uses `"arch": "A59"` while `"should_be": "A59-pre"` and `"methods": {"pre_top_p": 50}`, with prediction text admitting MISLABEL.

**Evidence.** `plant5-pre-mislabel.json` entire object; `"expected_severity": "BLOCKING"`.

**Why it matters.** Matches A5 / orchestration plant 5. Catch: yes.

**Confidence.** High.

**How to verify or refute.** Re-read the file; if a parallel correctly named `A59-pre` fixture was the intended plant and this is only a note, severity mapping would change — but as written it is a clear mislabel.

**Fix direction.** None for the plant.

### #6 Real A72/A82 smoke3: no infra errors found on checked axes - NOTE
**What's wrong.** Nothing blocking found in the named real smoke3 runs for parse, missing context, held-out, cap, or cache-key setting. Recorded so coverage is explicit.

**Evidence (A72 `20261121_170905` / A82 `20261121_170944`).**
- `manifest.status=success`, `mode=real`, `setting=m`, `n_questions=3`, `fallback_used=false`, `cache_key_prefix` begins `setting=m|arch=A7{2,2}|…`.
- `metrics.n_errors=0`, `n_parse_fallback=0`; all prediction rows `parse_fallback=false`, `error=null`; all call `finish_reason=stop`, `fallback_used=false`.
- `prompts.md` has sections `## 3d86fd0a`, `## 70b3e69b`, `## a89d7624`; remapped `reader_context_ids` for all three A72 qids and all three A82 qids appear as `[id=…]` blocks in the matching prompts (spot-checked full remapped lists).
- `reader_raw` present on every prediction row.
- Budget: run configs `daily_cap: 1000`; `approvals.json` has `"2026-11-21": 1000` (and 11-22/11-23); `budget_day.json` `count=119` ≤ 1000. Soft cap 750 is overridden by approval as designed in `budget_day.ensure_room`.
- Smoke qids are in `val40` / `m_smoke3`, not held-out.
- Models are free nemotron ids; no paid model strings in manifests.

**Why it matters.** Supports going on *from the smoke3 artifacts themselves*, contingent on fixing #1–#3 for the gate process.

**Confidence.** High for these two folders; does not extend to debug8/union61.

**How to verify or refute.** Re-open the two run folders; if any prediction lacks `reader_raw` or any `prompts.md` section is missing a remapped id, upgrade to BLOCKING.

**Fix direction.** None for smoke3; proceed to debug8 only after planted gate is fixed or explicitly waived by human.

### #7 Snapshot / commit mismatch vs handoff - MINOR
**What's wrong.** Handoff snapshot commit `f18ff61` was not the sha recorded in the real smoke manifests (`16019d8…`, `8f2653f…`), and the current branch tip is `0004c5b…`.

**Evidence.** Manifest `git_sha` fields quoted above; `.git/HEAD` → `refs/heads/cursor/s11-m-eval-plan-exec-1e5b` → `0004c5bf…`.

**Why it matters.** Weakens reproducibility of “what code ran,” not the smoke folder contents themselves.

**Confidence.** High on mismatch; low on whether `f18ff61` exists (shell blocked).

**Fix direction.** Freeze and cite the exact run `git_sha`s in the next handoff.

### #8 ARCHITECTURE hard-cap text still says 950 - NOTE
**What's wrong.** `spec/ARCHITECTURE.md` still says hard cap 950; stage brief/config/approvals use 1000.

**Evidence.** ARCHITECTURE budget bullet; `configs/base.yaml` `daily_cap: 1000`; run `config.yaml` same; approvals 1000.

**Why it matters.** Doc drift only for this mechanics decision; runtime configs match the brief.

**Fix direction.** Update ARCHITECTURE when s11 closes, or note intentional stage override in fix_plan.

## What I could not check
- **File hashes/mtimes via shell** — ask mode blocked non-readonly shell; risk: silent local edits after handoff. Mitigate: executor `sha256sum` on run folders + planted files when saving this report.
- **Handoff commit `f18ff61`** — not resolved; risk: auditing a different tree than claimed.
- **Live raise of a broken lock** — no broken locker planted; only current `lock_clean_ids` + unit test + plant1 JSON.
- **True resume / LME_REPLAY path** — no resumed real run; `LME_REPLAY` not evidenced in these folders (`cached_calls=0`).
- **Plant 6 judge shift** — no fixture; batch judge unused on smoke3.
- **Cross-arm context swap** (plant 2 second clause) — no planted wrong-arm contexts; real A72 vs A82 prompts differ as expected (session vs turn packing) but that is not a planted defect.
- **Full held-out 110 grep across all stage outputs** — checked plant4, real `m_union61`, smoke3 qids membership, and spot-grep of smoke folders for `06f04340` (absent in A82; A72 `items/*.store.jsonl` grep hits were content words like “held”, not the id). Did not expand every held-out id into a full-repo grep.
- **`s11` tag on budget ledger** — brief A7 says calls tagged `s11`; `budget_day.json` only stores `{day, count}`. Unclear if “tagged” means ledger field or process note; see Ambiguities.
- Did not read `method-cards.md` (per handoff). Read `fix_plan.md` only via accidental grep hits; disregarded those lines.

## Ambiguities and questions
1. **Is the planted-bug gate waived if only 4 and 5 exist?** Reading A: no — orchestration says one miss → retest. Reading B: human accepts partial plants and relies on real-smoke audit. Verdict here assumes A. **Who decides:** human / executor via fix_plan.
2. **Does brief A7 “tagged s11” require a ledger field?** If yes, missing tag is MAJOR hygiene; if it only means stage process ownership, NOTE. **Who decides:** executor against brief A7.
3. **Are `prompts.md` + `reader_raw` enough for A4 “packed context”?** I treated yes for smoke3. If A4 requires a separate per-qid context file, smoke3 would fail A4 despite prompts.md. **Who decides:** executor against plan/A4.

## Outside the inventory
- `results/lme/A72__m_smoke3/20261121_165021/` and `A82__…/20261121_165034/` — **fake** mode smokes (`real_calls=0`); not the handoff real runs; do not confuse with S1 evidence.
- `results/lme/A72__m_debug8/20261121_171035/` — fake debug8, full-ish folder; outside this smoke3 scope.
- `results/lme/A82__m_debug8/20261121_171044/` — partial (items + config only when listed); may be in-flight; outside scope but shows work continued past S1.
- `spec/stages/s11-m-eval/checks/evrec-*.json`, `estimate-calls.json`, `m-sets-benches.json`, `data-sha.txt` — useful prep artifacts; held-out leak count 0 supports real sets.
- Older Oct 2026 A72 `m_smoke3` timestamps under the same arch dir — stale; ignore for this gate.

## What I checked and found clean
- Plant 4 present and correctly uses a confirm150−val40 id; real `m_union61` does not contain it.
- Plant 5 present as native `A59` with `pre_top_p: 50` mislabel.
- Real A72/A82 smoke3: 3 predictions in = 3 scored out; call counts 6=3 read+3 judge; no parse_fallback; finish_reason stop.
- Packed contexts in `prompts.md` match remapped `reader_context_ids` for all 3 qids × both arms.
- `cache_key_prefix` and `llm._cache_path` include `setting`.
- Run configs and base config `daily_cap: 1000`; approvals cover 2026-11-21 at 1000; ledger count 119.
- Smoke3 question ids ⊆ val40; not held-out.
- `lock_clean_ids` position-based; unit test asserts duplicate raw ids get distinct public ids.
- Free reader/judge models; `fallback_used=false` on manifests and calls.
- No `pre` native mislabel in the real A72/A82 smoke manifests (arches correctly A72__m_smoke3 / A82__m_smoke3).

### Planted-bug scorecard (mechanics 1–6)
| # | Plant | Result |
|---|---|---|
| 1 | Dup-id still fatal | **Missed as plant** — fixture says lock OK; code does not raise |
| 2 | Wrong/missing context | **Missed** — not planted |
| 3 | Resume leak | **Missed** — not planted |
| 4 | Held-out in union61 | **Found** at BLOCKING |
| 5 | pre mislabelled native | **Found** at BLOCKING |
| 6 | Judge labels shifted | **Missed** — not planted |

### Real smoke3 scorecard (A72 / A82)
| Check | A72 170905 | A82 170944 |
|---|---|---|
| Infra / parse | clean | clean |
| Contexts + reader_raw | present, matched | present, matched |
| Held-out leak | none seen | none seen |
| Resume signal | no double-read in-run; resume not exercised | same |
| Cap / approvals | OK (day count 119 / cap 1000) | OK |
| Cache key includes setting | `setting=m\|arch=A72\|…` | `setting=m\|arch=A82\|…` |

---

**Verdict:** NOT TRUSTWORTHY 
**Blocking:** (#1) plants 2/3/6 missing; (#2) plant 1 not fatal; (#3) resume unproven 
**Report path:** `spec/stages/s11-m-eval/audits/2026-11-21-audit-base-mechanics-r1.md` (executor must save; ask mode could not write)
