sha256: 56f778025538825cc8e9d1b9cac23d8a71a99728bd5e9cc5937963da00f6181b

# audit-base audit - s11-m-eval - 2026-11-21

Snapshot: executor HEAD `ddea82e196fb0e97a277aa0832463391fab6ba7c`; runs `results/lme/A72__m_smoke3/20261121_170905` (`git_sha` `16019d8…`), `results/lme/A82__m_smoke3/20261121_170944` (`git_sha` `8f2653f…`); ledger `budget_day.json` day=2026-11-21 count=119; approvals 1000. Round: mechanics r2 of 3.
Auditor: [audit-base](bc-aec58e9c-e59e-5605-be95-93650405d73d)
Purpose: standing audit-base mechanics check | Decision it feeds: may we trust resume, ids, caps, cache, parse, and saved contexts enough to go on?
Prerequisites: planted-bug TRUSTWORTHY at `audits/2026-11-21-planted-bug-test.md`.

## Verdict
**TRUSTWORTHY** — A72/A82 real `m_smoke3` runs are infra-clean (ids, caps, cache keys, parse, saved contexts); resume shows no double-calls on these folders. S2 debug8 for these arms may proceed.

Blocking, in order of impact:
None.

## Issues

### #1 Mid-run resume not exercised on real smoke3 - NOTE
These smoke folders are clean first passes. Runner opens a new timestamp directory; folder-level resume is not the production path. No double-call evidence. Reading A accepted for S2.

### #2 A72 and A82 smoke3 report different `git_sha` - MINOR
A72 `16019d8…`, A82 `8f2653f…` — commit between fires. Not an infra failure.

### #3 `spec/ARCHITECTURE.md` hard cap still 950 - NOTE
Live configs use 1000; Architecture update deferred to Log/Close (fix_plan D3/SC3).

### #4 Brief A7 “tagged s11” has no ledger field - NOTE
Ledger stays `{day,count}` per fix_plan A7-tag.

## What I could not check
Ask-mode blocked shell hashing at auditor time; executor attestation below.
Full held-out 110 grep sampled only; checks file reports `held_out_leaks: 0`.

## Ambiguities
Packed context = prompts.md + reader_raw (accepted A4-ctx). Resume Reading A for S2.

## Outside the inventory
Fake smoke3/debug8 folders; planted suite; older canaries.

## What I checked and found clean
- 3 predictions / 6 calls (1 read + 1 judge per qid) both arms; n_errors=0; parse_fallback=false; finish_reason=stop
- free models; fallback_used=false; setting=m in cache_key_prefix
- prompts.md sections + reader_raw for all qids; remapped ids match
- day count 119 under approved 1000; max_calls=20 ≥ 1.5×6
- held-out samples absent; lock_clean_ids position-based
- no pre/native mislabel

---

**TRUSTWORTHY**
**Blocking:** None
**Report path:** `spec/stages/s11-m-eval/audits/2026-11-21-audit-base-mechanics-r2.md`

## Executor attestation

HEAD: `ddea82e196fb0e97a277aa0832463391fab6ba7c`

Run file sha256:

- `results/lme/A72__m_smoke3/20261121_170905/manifest.json`: `64af088ac7376f04b5a26f950ded6cfd59bca128f6eabd8b653430c68cbdccf7`
- `results/lme/A72__m_smoke3/20261121_170905/predictions.jsonl`: `9b7c7bd78f27e2ff443d720b2aa599662f379bea9945bdf7e1e72275c5880368`
- `results/lme/A72__m_smoke3/20261121_170905/calls.jsonl`: `81e32ed7ddaf0b7bc3ccbf8746561deedf3464f59e1e869b5670a96797027768`
- `results/lme/A72__m_smoke3/20261121_170905/prompts.md`: `16dbcba60a21ad21f3345a4e7569b2da7bf63a09728b987d134bfbed9d60b975`
- `results/lme/A72__m_smoke3/20261121_170905/metrics.json`: `c856879b36f486ed43f79015d9a4d96cfee0f30a64b3f18dcfeb3d971f219c9c`
- `results/lme/A82__m_smoke3/20261121_170944/manifest.json`: `72a26c0f64a3f9bbb3b1c2c0cac941fe674f0520da72bf5e876dedd047cf64e5`
- `results/lme/A82__m_smoke3/20261121_170944/predictions.jsonl`: `69a27b73ddabeb580c85d59038402e7778f5514aecc42150b33c3658ef26d9f2`
- `results/lme/A82__m_smoke3/20261121_170944/calls.jsonl`: `6730cebe707f2c9e8c55e9a1e5c83ac110ce23f3e1ebcea546a658bc7bb8ac46`
- `results/lme/A82__m_smoke3/20261121_170944/prompts.md`: `8f5c747f91676091ce50c7b1d7df979fa0b102f54c93e8ce33cb2ec4e244ed1c`
- `results/lme/A82__m_smoke3/20261121_170944/metrics.json`: `49c56c8eb5bed2d4f2c8c0300fd51e90c8b521ec2ddae384c1b4e233e13b6d44`
