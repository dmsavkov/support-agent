# Judge validity evidence

Persistent, auditable artifacts for checking whether LLM judges agree with human/agent raters (and, where applicable, batch vs single judge).

## Why

Judge labels drive accuracy metrics. If the judge is biased/wrong, metrics are misleading. This folder makes judge-validity checks **discoverable, versioned, and reproducible**.

## Layout

```
analysis/judge_validity/
  README.md
  index.csv                  # registry of all known checks (legacy + new)
  checks/                    # new canonical check bundles
    <check_id>/
      manifest.json          # provenance: what, when, which judge, sample rule, rater
      items.jsonl            # blinded items shown to rater (no judge labels, no arm labels)
      key.jsonl              # hidden mapping: item_id -> qid/run/arm/original_judge_label/source
      verdicts.jsonl         # rater labels: item_id, rater_label, rater_id, timestamp, note
      agreement.json         # computed summary: n, agree, disagree, rate, CI, disagreements
      report.md              # human-readable summary
  legacy/                    # optional normalized copies/adapters (not required)
```

Legacy stage artifacts remain in place under `spec/stages/*/checks/*blind*` and are indexed in `index.csv` with `location=legacy`.

## Check types

- `judge_vs_human` — LLM judge label vs human/agent rater on blinded items. Primary validity check.
- `batch_vs_single` — batched judge vs single-item judge on same saved answers (CHEAP-EVAL/s06 style).
- `judge_vs_saved` — new judge vs saved/older judge labels (rejudge sanity check).

## Canonical schema (v1)

### manifest.json
```json
{
  "schema": "judge_validity.v1",
  "check_id": "2026-11-28_fresh-v1-judge-vs-human",
  "type": "judge_vs_human",
  "created_at": "2026-11-28T...",
  "status": "complete|draft|in_progress",
  "judge": {"model": "...", "prompt_id": "...", "mode": "single|batch"},
  "baseline_judge": {"model": "...", "prompt_id": "..."} ,
  "sample": {"source_runs": [], "set_id": "", "selection_rule": "", "seed": 0, "n_items": 34},
  "blinding": {"hide_arm_labels": true, "hide_judge_labels": true, "hide_other_model_answers": true},
  "rater": {"kind": "human|agent|model", "id": "..."},
  "files": {"items": "items.jsonl", "key": "key.jsonl", "verdicts": "verdicts.jsonl", "agreement": "agreement.json", "report": "report.md"},
  "notes": ""
}
```

### items.jsonl (shown to rater)
```json
{"item_id":"F001","qid":"...","question":"...","gold":"...","answer":"...","question_type":"..."}
```

### key.jsonl (hidden until scoring)
```json
{"item_id":"F001","qid":"...","arm":"CUR-RERUN","run_id":"...","source_path":"...","original_judge_label":true}
```

### verdicts.jsonl (rater fills)
```json
{"item_id":"F001","rater_label":true,"rater_id":"human:dmitry","timestamp":"...","note":""}
```
`rater_label`: `true|false|null` (null=skip/unclear).

### agreement.json (computed)
Contains n, agree, disagree, agreement_rate, wilson_ci95, disagreements, per_arm/per_qid breakdown, and provenance copy.

## Tooling

`scripts/judge_validity.py`:

```bash
# Rebuild index (canonical + legacy)
python scripts/judge_validity.py index

# Non-destructively normalize known legacy blind bundles into canonical checks
python scripts/judge_validity.py normalize-legacy

# Create a new blinded packet from predictions
python scripts/judge_validity.py new-packet --check-id ... --predictions <path> --n 20 --seed 42

# Compute agreement after verdicts are filled
python scripts/judge_validity.py score --check-dir analysis/judge_validity/checks/<id>
```

## Rules

- Never edit legacy artifacts in place; index them or normalize copies.
- Keep blinding: rater sees `items.jsonl` only. `key.jsonl` is for scoring.
- Report limits: sample size, selection rule, rater type, and whether disagreements were adjudicated.
- Agreement alone is not enough for small n; include Wilson CI and disagreement examples.
