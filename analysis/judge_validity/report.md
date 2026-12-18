> **Cleanup note (2026 cleanup PR):** item-level files (`items.jsonl`/`key.jsonl`/`verdicts.jsonl`) were removed from HEAD (retained in git history). Per-check `report.md` + `agreement.json` + `manifest.json` aggregates below are canonical; the full `s14-v11/` bundle is retained.

# Judge Validity Evidence

Persistent registry of agreement/validity checks. **Entry point**: `analysis/judge_validity/index.csv`.

## Agreement kinds (taxonomy)

- `judge_vs_blind_rater` — LLM judge label vs blind rater (human/agent) on anonymized items. Primary judge-validity signal.
- `batch_judge_vs_saved_single_labels` — batched judge vs saved single-judge labels (s06 validation). Judge-mode agreement, not human ground truth.
- `run_rerun_stability` — same method rerun label stability; measures run variance, not judge correctness.
- Other possible kinds (not yet imported): `judge_vs_smart_judge` / Cursor-second-pass adjudication, full human adjudication.

## judge_vs_blind_rater

| Check | n | Agree | Disagree | Rate | 95% CI | Judge model | Rater/Baseline | Source runs / evidence | Notes |
|---|---:|---:|---:|---:|---:|---|---|---|---|
| `s12-s6-blind-combined` | 34 | 33 | 1 | 97.1% | [85.1%, 99.5%] | nvidia/nemotron-3-ultra-550b-a55b:free | s12-blind-combined-rater | results/lme/* (see s12 reader-fix-report.md / pool120 summaries) | S12 combined gains+losses. Overlaps component checks. |
| `s12-s6-blind-losses` | 9 | 8 | 1 | 88.9% | [56.5%, 98.0%] | nvidia/nemotron-3-ultra-550b-a55b:free | s12-blind-losses-rater | results/lme/* (see s12 reader-fix-report.md / pool120 summaries) | S12 blind losses. |
| `s12-s6-blind25-gains` | 25 | 25 | 0 | 100.0% | [86.7%, 100.0%] | nvidia/nemotron-3-ultra-550b-a55b:free | generalPurpose:bc-f150d46a-2b0d-5792-b584-7c0e81b1d9b3 | results/lme/* (see s12 reader-fix-report.md / pool120 summaries) | S12 blind25 gains. Judge=Nemotron 3 Ultra free per s12 report. Rater verdicts... |
| `s13-c1-blind` | 30 | 30 | 0 | 100.0% | [88.6%, 100.0%] | nvidia/nemotron-3-ultra-550b-a55b:free | s13-c1-blind-rater |  | S13 C1 blind agreement. |
| `s13-fresh-v1-blind` | 34 | 29 | 5 | 85.3% | [69.9%, 93.6%] | nvidia/nemotron-3-ultra-550b-a55b:free | s13-fresh-v1-blind-rater | results/lme/S13-CUR-RERUN__fresh_v1/20261128_105053; results/lme/S13-CUR-RERU... | S13 fresh-v1 blind judge-vs-rater. Reader Nemotron 3.5 Super VL free; judge s... |
| `s13-s4-blind2` | 12 | 10 | 2 | 83.3% | [55.2%, 95.3%] | nvidia/nemotron-3-ultra-550b-a55b:free | s13-s4-blind2-rater |  | S13 S4 blind2 agreement. |
| `s13-s5-blind` | 74 | 73 | 1 | 98.6% | [92.7%, 99.8%] | nvidia/nemotron-3-ultra-550b-a55b:free | s13-s5-blind-rater |  | S13 S5 blind agreement. |

## batch_judge_vs_saved_single_labels

| Check | n | Agree | Disagree | Rate | 95% CI | Judge model | Rater/Baseline | Source runs / evidence | Notes |
|---|---:|---:|---:|---:|---:|---|---|---|---|
| `s06-batch-vs-single-ultra-size16` | 80 | 76 | 4 | 95.0% | [87.8%, 98.0%] | nvidia/nemotron-3-ultra-550b-a55b:free | saved laguna_label (single-judge reference in inputs) | spec/stages/s06-performance/checks/validation/ultra/inputs.json | size 8 and 4 both failed named-qid shuffle; keep 8 (78/80=0.975 vs Laguna) as... |
| `s06-batch-vs-single-ultra-size4` | 80 | 78 | 2 | 97.5% | [91.3%, 99.3%] | nvidia/nemotron-3-ultra-550b-a55b:free | saved laguna_label (single-judge reference in inputs) | spec/stages/s06-performance/checks/validation/ultra/inputs.json | size 8 and 4 both failed named-qid shuffle; keep 8 (78/80=0.975 vs Laguna) as... |
| `s06-batch-vs-single-ultra-size8` | 80 | 78 | 2 | 97.5% | [91.3%, 99.3%] | nvidia/nemotron-3-ultra-550b-a55b:free | saved laguna_label (single-judge reference in inputs) | spec/stages/s06-performance/checks/validation/ultra/inputs.json | size 8 and 4 both failed named-qid shuffle; keep 8 (78/80=0.975 vs Laguna) as... |
| `s06-batch-vs-single-vl-size16` | 80 | 80 | 0 | 100.0% |  | nvidia/nemotron-3.5-super-vl:free | saved laguna_label (single-judge reference in inputs) | spec/stages/s06-performance/checks/validation/vl/inputs.json | SC7 D8: size 16 agreement 80/80; shuffle failed only named-qid 370a8ff4 flip ... |
| `s06-batch-vs-single-vl-size8` | 80 | 77 | 3 | 96.2% | [89.5%, 98.7%] | nvidia/nemotron-3.5-super-vl:free | saved laguna_label (single-judge reference in inputs) | spec/stages/s06-performance/checks/validation/vl/inputs.json | SC7 D8: size 16 agreement 80/80; shuffle failed only named-qid 370a8ff4 flip ... |

## run_rerun_stability

| Check | n | Agree | Disagree | Rate | 95% CI | Judge model | Rater/Baseline | Source runs / evidence | Notes |
|---|---:|---:|---:|---:|---:|---|---|---|---|
| `s13-fresh-v1-rerun-stability` | 80 | 78 | 2 | 97.5% | [91.3%, 99.3%] | nvidia/nemotron-3-ultra-550b-a55b:free |  | results/lme/S13-CUR-RERUN__fresh_v1/20261128_105053; results/lme/S13-CUR-RERU... | Run-to-run stability, not judge-vs-human. CUR identical labels 40/40; TEMP 38... |

## Key findings

- **Judge-vs-blind-rater evidence exists** (7 checks, 218 scored rows including overlapping combined; 184 excluding `s12-s6-blind-combined` overlap). Naive non-overlapping sum: 175 agree / 9 disagree = 95.1%, but samples are not IID.
- **Main warning**: `s13-fresh-v1-blind` is 29/34 (85.3%, CI [69.9%, 93.6%], 5 disagreements) on discordant questions. Needs adjudication.
- **Batch-vs-single (s06)**: Ultra batch sizes 16/8/4 all >=95% agreement vs saved laguna_label (80-row study), but shuffle had named-qid position issues; SC7 chose Ultra size 8 with caveat. VL size 16 80/80, size 8 failed named-qid lenient. This is judge-mode agreement, not human validity.
- **Run rerun stability (s13 fresh-v1)**: CUR 40/40 identical labels; TEMP 38/40 same labels (2 flips all40, 1 primary). Single replicate pair per arm, same day/judge.

## Provenance gaps (still open)

- Some rater identities are `agent_or_human` because legacy files did not record them explicitly.
- S12/S13 judge model is documented in stage reports/briefs as Nemotron 3 Ultra free; manifests record that provenance, but legacy raw files lacked it.
- Run IDs/dirs are captured for fresh-v1 and s06 validation inputs; other s12/s13 blind checks still need explicit run-dir mapping from stage summaries.
- No explicit "judge executed, then Cursor/smart-judge executed, then matched" artifact is indexed yet beyond agent blind-rater checks; if such runs exist, import them as `judge_vs_smart_judge` with prompts/models/rater identity.

## Legacy artifacts

- 7 legacy agreement files remain indexed in `index.csv` with `location=legacy`; 6 marked `legacy_normalized`, 1 (`s6-blind-combined`) normalized as component/combined canonical checks.

## Tooling

- `python scripts/judge_validity.py index` — rebuild index.
- `python scripts/judge_validity.py normalize-legacy` — normalize known legacy bundles.
- `python scripts/judge_validity.py new-packet --check-id ... --predictions <predictions.jsonl> [--n N --seed S]` — create blinded packet.
- `python scripts/judge_validity.py score --check-dir analysis/judge_validity/checks/<id>` — score verdicts.

Schema: `analysis/judge_validity/README.md`. Raw legacy files remain in place under `spec/stages/*/checks/`.
