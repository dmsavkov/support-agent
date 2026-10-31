sha256: 7eca64d981134e38ec1af3ad8b24bd39524ad1a4158babefe41f53aa4ff2fd6b

# audit-experiment-results audit - s05-robustness - 2026-10-31

Snapshot: commit `7c027b3d98b0dd39a18da45e2f46d911aef8070a` on branch `cursor/s05-robustness-trial-f28d` (working tree dirty: modified `lme/mutate.py`, `lme/setsbuild.py`, `results/lme/_budget/budget_day.json`, `fix_plan.md`, plus many untracked s05 artifacts); runs FakeLLM `results/lme/A72B__deletion_smoke3/20261031_123442`, EVREC proxy `…/20261031_123443`, canary `results/lme/A72__deletion_smoke3/20261031_123755`; key artifacts `data/bench/deletion_smoke3.json` (sha256 `35077a494333de7cc60ba3d4a5ce2d9e8a87222898be9432127d9c5245f48999`, mtime 2026-10-31T12:33:08Z), `data/bench/clean_smoke3.json` (`c17cd1a4…`), `data/bench/deletion_smoke3.log.json` / `checks/deletion_smoke3.log.json` (identical, `73dba7da…`), `checks/evrec/deletion_smoke3.json` (`8290df2d…`), `checks/original-hashes.json` (`3f55ff8e…`), `checks/mutation-diff-smoke3.html` (`91a51acc…`). Model: inherit.

Purpose: Can these results be trusted as evidence for the stage's goal? | Decision it feeds: is deletion_smoke3 valid enough to enter the bench?

Handoff note: prerequisites (“acceptance offline passed; FakeLLM+proxy EVREC recall_at_k=0; A72 canary abstained correctly”) were treated as claims to falsify, not as evidence. Scope is deletion on smoke3 only; other variants were not judged.

## Verdict
**TRUSTWORTHY WITH CAVEATS** - deletion_smoke3 is label-valid for bench entry (3/3 kept, no `_abs`, gold = abstention, source answers absent from remaining history, EVREC/recall_at_k = 0.0, originals untouched, canary abstained and judged correct); two harness/tooling bugs weaken secondary signals and must not be read as variant failures.

n per arm: **deletion_smoke3 3 in / 3 out / 0 excluded**; clean_smoke3 comparison n=3; canary n=1 (qid `3d86fd0a`) of the 3-item set by design (A12). Headline free signal: clean EVREC `evidence_recall=1.0` → deletion `0.0` (Δ −1.0); independent mean `recall_at_k` over all 3 items = 0.0. Components: FakeLLM (`mode=fake`, `real_calls=0`) and EVREC (`mode=proxy`, `source_tag=EVREC`, `real_calls=0`) are PROXY; canary is real (`proxies=[]`, 2 HTTP calls: read+judge). Confidence high on label/EVREC/A1 checks (full re-read of all 3 items + in-memory regen); medium on canary failure-taxonomy caveats (clear code path, does not flip accuracy).

Blocking, in order of impact:
None.

## Issues

### #1 Correct deletion abstention misclassified as `abstention_error` - MAJOR
**What's wrong.** On the A72 canary, the reader abstained with the exact harness abstention string, the judge labeled `yes`, and `metrics.json` reports `accuracy=1.0` / `n_correct=1` — but `failure_class` is `abstention_error` and `retrieval_fail=1`. `_abstention_mismatch` still treats “abstained on a non-`_abs` id” as an error, ignoring `expect_abstain` / `deletion_abstention`. That contradicts the approved s05 rule that deletion ids stay unchanged (no `_abs`) while gold becomes abstention.

**Evidence.**
- Canary prediction (`results/lme/A72__deletion_smoke3/20261031_123755/predictions.jsonl`): `question_id=3d86fd0a`, `deletion_abstention=true`, `abstained=true`, `gold`/`answer` = `I don't have enough information in our past conversations to answer this.`, `judge_label=true`, `recall_at_k=0.0`, `failure_class="abstention_error"`.
- `metrics.json`: `accuracy=1.0`, `n_abstained=1`, `failure_class_counts.abstention_error=1`, `retrieval_fail=1`.
- Recompute: `lme.metrics.failure_class(row)` → `abstention_error`; `_abstention_mismatch` source:
  ```python
  is_abs = qid.endswith("_abs")
  if (not is_abs) and did_abstain: return True
  ```
- Brief decision log / A6: deletion ids must not gain `_abs`; gold is abstention; reports say “deletion abstention.” Runner already passes `abstention=… or gold.expect_abstain` into the judge prompt and sets `deletion_abstention` on the row — only the failure-class helper is stale.
- `summarize` also treats `abstained` as `wrong` for the retrieval/reading fail split even when `judge_label` is True, which is why `retrieval_fail=1` appears next to a perfect accuracy.

**Why it matters for the goal.** Does not invalidate the variant or the canary accuracy number, so it is not BLOCKING for “enter the bench.” It is MAJOR because a later agent reading `failure_class_counts` / `retrieval_fail` will think the canary failed abstention when it succeeded — exactly the overclaim/mislabelling risk the Vision warns against. Severity stayed MAJOR (not BLOCKING) because the decision is variant validity, and the primary canary signal (`judge_label` / accuracy) is still correct.

**How it arises.** Pre-s05 abstention polarity was id-suffix `_abs` only. s05 moved deletion to `expect_abstain` without updating `_abstention_mismatch` / the abstained→wrong branch in `summarize`.

**Confidence.** High. Refuted only if a different code path set `failure_class` after `summarize`, or if `deletion_abstention` were false on this row (it is true).

**How to verify or refute.**
```bash
python3 -c "import json; from lme.metrics import failure_class,_abstention_mismatch; r=json.loads(open('results/lme/A72__deletion_smoke3/20261031_123755/predictions.jsonl').readline()); print(r['judge_label'], r['abstained'], r.get('deletion_abstention'), _abstention_mismatch(r), failure_class(r))"
```
Expect `True True True True abstention_error` today. After a fix that honors `deletion_abstention`/`expect_abstain`, expect mismatch False and `failure_class` None.

**Fix direction.** Teach `_abstention_mismatch` (and the retrieval_fail “wrong” test) that expected abstention is `qid.endswith("_abs") or row.get("deletion_abstention") or gold.expect_abstain`. Do not rename deletion ids to `_abs` (that would flip EVREC polarity — forbidden by A6).

### #2 Offline acceptance `_abs` guard is a no-op - MAJOR
**What's wrong.** `scripts/check_variant_acceptance.py` is supposed to enforce A6 “deletion question ids do not gain `_abs`,” but the condition is tautologically false, so a hypothetical `*_abs` id would never be recorded as a failure. The saved `acceptance-offline.json` also only persists `A1: true` (plus empty `failures`), not per-rule A2–A11 flags — even though the script printed “A2-A11 offline checks ok.”

**Evidence.**
```52:53:scripts/check_variant_acceptance.py
                    if row["question_id"].endswith("_abs") and not str(row["question_id"]).endswith("_abs"):
                        failures.append(f"{name}/{split}/{row['question_id']} gained _abs")
```
`X and not X` never fires. Independently on this variant: all three ids are `3d86fd0a`, `70b3e69b`, `a89d7624` — none end with `_abs`, and regen from `apply_deletion(clean_smoke3, seed=42)` is byte-identical to `data/bench/deletion_smoke3.json` (sha256 `35077a49…` matches log). So the variant is fine; the checker is not trustworthy for that clause.

**Why it matters for the goal.** Must-have 2 / A6 relies on checks to prove labels. A silent no-op means “acceptance passed” does not prove the `_abs` half of A6. For this round the auditor covered it by hand, so bench entry for smoke3 deletion still holds; severity is MAJOR for process/tooling (decision moved it off BLOCKING because the artifact itself is clean).

**How it arises.** Likely a botched edit of “must not end with `_abs`” into a contradictory conjunction.

**Confidence.** High on the tautology; high that smoke3 deletion did not gain `_abs`.

**How to verify or refute.** Insert a temporary row id `3d86fd0a_abs` into a throwaway copy and re-run the script; if it still exits 0 without that failure string, the finding stands. Fix: `if name == "deletion" and row["question_id"].endswith("_abs"): failures.append(...)`.

**Fix direction.** Repair the predicate; persist structured A4–A11 results in `acceptance-offline.json`, not only A1.

### #3 Change-log `n_in` is null - MINOR
**What's wrong.** `deletion_smoke3.log.json` records `"n_in": null` while `n_kept=3` and `n_dropped=0`. Counts are recoverable (3 log entries, all `kept: true`) but the summary field is incomplete relative to the brief’s “items kept/dropped with reasons.”

**Evidence.** Log header: `"n_in": null, "n_kept": 3, "n_dropped": 0` with three `kept: true` entries and reasons `"evidence removed; answer absent from the rest"`.

**Why it matters for the goal.** Hygiene/reproducibility only; does not change validity.

**How it arises.** Generator writes kept/dropped from the result object but leaves `n_in` unset for deletion.

**Confidence.** High.

**How to verify or refute.** Re-read the log; if `n_in` is 3, refute.

**Fix direction.** Set `n_in = len(source rows)` when writing the mutation log.

### #4 Residual non-answer fragments in remaining history - NOTE
**What's wrong.** Nothing. Partial strings like `"coffee shop"` (4 sessions on `3d86fd0a`) and `"Denver"` / `"live music"` (unrelated Hawaii hotel / book-author contexts on `a89d7624`) remain, but the source gold strings do not, and the questions are no longer answerable from residual text (`Sophia`, `Manolo`/`García`, `Brandon Flowers` all have 0 hits).

**Evidence.** `deletion_leak(row, source_answer)` is False for all 3; exact and case-insensitive full-answer search over remaining haystack text: 0 hits; removed session content has no exact duplicate elsewhere; non-removed sessions are byte-identical to clean (role/content via JSON dump compare).

**Why it matters for the goal.** Documents that the A6 check is string-identity (as specified), not semantic residual-topic scrubbing — and that on smoke3 that is enough for these three items.

**Confidence.** High for string absence; medium for “no new valid answer” on the preference item (manual read of residual Denver/live-music contexts shows they are unrelated).

**How to verify or refute.** Re-run the fragment hunt in the audit commands above; if full `source_answer` appears in any remaining session, promote to BLOCKING.

**Fix direction.** None for smoke3; keep dropping on `deletion_leak` when scaling.

## What I could not check
- **A59 write-cache hit rate on deletion_smoke3.** A72 canary does not write (`write: 0`); no A59 deletion canary in `checks/canaries.json`. Risk: A11 “frozen evidence never re-written” for writer arches is only code-inspected (cache blob has no variant/path; `setting=s` retained). Plan already notes deletion batch windows that contained the removed session miss on A59 — expected, not a frozen-evidence miss. Checking would need an A59 deletion canary or cache-audit of survivor extract keys.
- **Human agreement with the LLM judge on the canary.** Single free judge call; abstention string match makes agreement likely but unverified by a second rater.
- **Whether `mutate.py` dirty working-tree edits differ from the bytes that produced the bench file.** In-memory `apply_deletion` on current code regenerates the file byte-identically, so current dirty code matches the artifact; I did not diff against `origin` or the pre-dirty blob.
- **deletion_debug8** (EVREC 0.25 in summary) — out of this handoff’s scope; flagged only under Outside the inventory.

## Ambiguities and questions
1. **Canary “success” definition for deletion.** Accuracy/judge say success; `failure_class` says abstention_error. Reading (a): trust judge/accuracy → canary sane (handoff claim holds). Reading (b): trust failure_class → canary failed. This audit takes (a) for the bench-entry decision and files (b) as issue #1 for the executor to fix before citing failure-class tables. Executor should decide which signal the stability matrix / canary panel will show.
2. **FakeLLM as an abstention test.** FakeLLM returns `ANSWER: fake` with `judge_label=true` even when `deletion_abstention=true`, so A4 “FakeLLM runs end to end” passes without exercising abstention. If the stage intends FakeLLM to validate abstention labels, that is unmet; if A4 is only “harness parses and runs with 0 real calls,” it is met. Brief wording supports the latter; EVREC+canary cover the former.

## Outside the inventory
- `results/lme/A72B__deletion_smoke3/20261031_123442` (FakeLLM) alongside the EVREC folder the inventory’s EVREC file points at (`…123443`) — both needed; FakeLLM was implied by prerequisites but not named as a path in the handoff snapshot line.
- `sets/deletion_smoke3.json` identical to `sets/smoke3.json` (same three ids) — consistent with “ids unchanged,” worth knowing.
- `checks/evrec/summary.json` / stability matrix show **deletion_debug8 EVREC 0.25** with note “kept subset only (4/8); short-answer drops.” Out of scope here, but it is a stop-class smell for the next deletion audit (expected deletion EVREC = 0 on every kept item).
- Planted-bug fixtures under `tests/fixtures/robustness_planted/` — already audited separately; used only as contrast (same qid `3d86fd0a` leaks there, not in the real bench file).

## What I checked and found clean
- A1: live hashes of `longmemeval_s_cleaned.json`, `longmemeval_oracle.json`, `longmemeval_m_cleaned.json`, `locomo10.json` match `checks/original-hashes.json` and `original-hashes-after.json`.
- A2: `apply_deletion(clean_smoke3, seed=42).dumps()` byte-identical to `data/bench/deletion_smoke3.json`; log sha256 matches the file.
- A3/A5: per-item log only rule ops; ids = smoke3 base ids; 0 dropped on smoke3.
- A6 (data): all 3 items — no `_abs`; gold = `ABSTAIN_TEXT`; `expect_abstain=true`; `answer_session_ids` retained; gold sessions removed from haystack; `deletion_leak` false; full-answer grep 0 hits.
- A4/A13 (this variant): FakeLLM n=3, `real_calls=0`; EVREC proxy n=3, `source_tag=EVREC`, `evidence_recall=0.0`, `accuracy=null`, each `recall_at_k=0.0`; independent recall recompute 0.0/0.0/0.0; gold ids absent from history and from ranked lists.
- A10 (R1 surface): canary/FakeLLM/EVREC predictions do not show gold fields fed to the reader beyond normal harness use; canary retrieved sessions exclude removed evidence.
- A11 (code): LLM cache blob keys `setting`, `prompt_version`, `model`, `role`, `messages`, `max_tokens`, `temperature` — no variant/history_path; manifests keep `setting=s`.
- A12: canary real_calls=2 (read+judge), write=0, one qid, within caps; no other real deletion_smoke3 run required for this audit.
- A14: smoke3 ids fixed `["3d86fd0a","70b3e69b","a89d7624"]`.
- A15: stability matrix lists deletion_smoke3 EVREC 0.000 with note to use recall_at_k; no canary accuracy claimed as the EVREC cell.
- A16: HTML diff has deletion section for all 3 items with verdict `label ok`; planted-bug report already saved.
- Non-removed sessions / dates / questions / public ids / write_indexes unchanged vs clean for kept sessions.
- Catalogue modes 1–3, 5, 10–13, 16–17 for this variant: no blocking hits; PROXY components labeled by mode/`source_tag`; n reconciled; metric matches goal (EVREC=0).
- Error-analysis open coding on all 3 items: only findings are harness taxonomy (#1) and residual unrelated topic words (#4 NOTE); no leaked gold answers.

---

Verdict: **TRUSTWORTHY WITH CAVEATS** — deletion_smoke3 may enter the bench.
Blocking: None.
Report path (for executor save): `spec/stages/s05-robustness/audits/2026-10-31-audit-experiment-results-deletion_smoke3-r1.md`