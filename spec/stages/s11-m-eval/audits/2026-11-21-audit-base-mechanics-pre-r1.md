sha256: ff27ec9336f71041da792930c68432ee4f2b56052c13d7e327e1d14a0b8b6956

# audit-base audit - s11-m-eval - 2026-11-21

Snapshot: executor HEAD `c2dc12f92f78086a1db6e05682dc3626d6d3258b`; primary run `results/lme/A61__m_smoke1/20261121_173551` (`git_sha` `7d39187…`); contrast A59 failures; ledger count at auditor time 292 (now may be higher). Round: mechanics-pre r1 of 3.
Auditor: [audit-base](bc-3e8ebddd-2529-5360-bea2-f55f9bb6d236)
Purpose: writer/pre mechanics | Decision: may we trust resume, ids, caps, cache, parse, and saved contexts enough to go on?

## Verdict
**TRUSTWORTHY WITH CAVEATS** — A61 writer-path smoke1 is infra-viable; stage may continue on writer/`pre` and Day-1 retrieval scoring. Do **not** treat A61 as parse-clean for native scale-up.

Blocking: None.

## Executor reading (fix_plan)
- **Continue day / `pre` / Day-1 retrieval (A72/A82/A75/A81):** Reading A — accepted.
- **Native A61 debug8 / 61-q scale:** Reading B — **not** parse-clean (`writer_parse_fail=6`, `97` empty-summary stubs); cost evidence only.

## Issues (summary)
1. MAJOR — Writer parse/truncation / empty L1/L2 stubs (CONFIRMED; empty_summary=97, parse_ok_false=6)
2. NOTE — A59 native empty/refused ×2 (CONFIRMED operational)
3. MINOR — commit drift (CONFIRMED)
4. MINOR — inventory 67 vs harness 56 (CONFIRMED)
5. NOTE — writer multi-qid resume unexercised (CONFIRMED)
6. NOTE — remapped session ids vs retrieved item ids (CONFIRMED; match prompts to retrieved_item_ids)

## What I checked and found clean
lock_clean_ids under write; caps; setting=m cache; reader parse + reader_raw + prompts; call reconcile 56; free models; A61 not mislabelled as pre.

---

**TRUSTWORTHY WITH CAVEATS**
**Blocking:** None
**Report path:** `spec/stages/s11-m-eval/audits/2026-11-21-audit-base-mechanics-pre-r1.md`

## Executor attestation
HEAD: `c2dc12f92f78086a1db6e05682dc3626d6d3258b`

- `results/lme/A61__m_smoke1/20261121_173551/manifest.json`: `639acbffb9350358bfbf3041c4f045178c522d9d68e8381048638ecfe1a90424`
- `results/lme/A61__m_smoke1/20261121_173551/metrics.json`: `f0fd348302c7a6d68208cd3df4002e2853c0f9b0ced06f839f0f025df28a3386`
- `results/lme/A61__m_smoke1/20261121_173551/predictions.jsonl`: `70e611dced68111ca1b0d064888e443efb6ba4b9f6f2aa629578f71330a8200d`
- `results/lme/A61__m_smoke1/20261121_173551/calls.jsonl`: `c5da349a602519a2a874d8b5b3cc9952494785d47f358393d15cabd6035c6141`
- `results/lme/A61__m_smoke1/20261121_173551/writer.jsonl`: `8fdbebd1a2ae62b4011d1101f7de9902a9090c4f67364ff87140682d6745438d`
- `results/lme/A61__m_smoke1/20261121_173551/prompts.md`: `dcdaaccc63b42fb75cbb14c9060f02162b006a41100f648dd490b6d221f74fbe`
