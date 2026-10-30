"""Derived registry.jsonl from results/lme run folders."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

from analysis.stats import bootstrap_ci
from analysis.tokens_estimate import estimate_from_prompts_md
from lme.artifacts import list_run_dirs, load_run, read_jsonl

ROOT = Path(__file__).resolve().parents[1]


def _mean_tokens(rows: list[dict], key: str) -> float | None:
    vals = []
    for row in rows:
        blob = row.get(key)
        if isinstance(blob, dict):
            if any(v is None for v in blob.values()):
                return None
            vals.append(sum(int(v) for v in blob.values()))
        elif blob is not None:
            vals.append(float(blob))
    if not vals:
        return None
    return sum(vals) / len(vals)


def row_from_run(path: Path, root: Path) -> dict:
    run = load_run(path)
    manifest = run["manifest"]
    metrics = run["metrics"]
    rows = run["rows"]
    arch = run["arch"]
    timestamp = run["timestamp"]
    run_id = f"{arch}/{timestamp}"
    labels = [
        1 if (r.get("error") is None and r.get("judge_label") is True) else 0 for r in rows
    ]
    acc = metrics.get("accuracy")
    if labels:
        _mean, lo, hi = bootstrap_ci(labels, B=10000, seed=0)
        acc_ci = [lo, hi]
    else:
        acc_ci = None

    usage_captured = bool(manifest.get("usage_captured"))
    calls_path = path / "calls.jsonl"
    tokens_in = tokens_out = None
    calls_real = manifest.get("real_calls")
    calls_cached = None
    tokens_source = "none"
    if usage_captured and calls_path.exists():
        calls = read_jsonl(calls_path)
        tin = [c.get("tokens_in") for c in calls]
        tout = [c.get("tokens_out") for c in calls]
        if tin and all(v is not None for v in tin):
            tokens_in = int(sum(tin))
            tokens_out = int(sum(v or 0 for v in tout))
            tokens_source = "measured"
        calls_cached = sum(1 for c in calls if c.get("cached"))
    if tokens_source != "measured":
        est = estimate_from_prompts_md(path / "prompts.md")
        if est["tokens_source"] == "estimated":
            tokens_in = est["tokens_in_total"]
            tokens_source = "estimated"

    set_rel = manifest.get("set") or ""
    split_sha = manifest.get("split_sha256")
    if not split_sha and set_rel:
        set_path = root / set_rel
        if set_path.exists():
            split_sha = hashlib.sha256(set_path.read_bytes()).hexdigest()

    n = metrics.get("n") or manifest.get("n_questions") or len(rows)
    return {
        "run_id": run_id,
        "arch": arch,
        "mode": manifest.get("mode"),
        "status": manifest.get("status"),
        "setting": manifest.get("setting"),
        "set": set_rel,
        "split_sha256": split_sha,
        "data_sha256": manifest.get("data_sha256"),
        "data_version": manifest.get("data_version"),
        "config_hash": manifest.get("config_hash"),
        "git_sha": manifest.get("git_sha"),
        "git_dirty": manifest.get("git_dirty"),
        "reader_model": manifest.get("reader_model"),
        "reader_model_configured": manifest.get("reader_model_configured"),
        "judge_model": manifest.get("judge_model"),
        "judge_model_configured": manifest.get("judge_model_configured"),
        "writer_model": manifest.get("writer_model"),
        "writer_model_configured": manifest.get("writer_model_configured"),
        "prompt_versions": manifest.get("prompt_versions"),
        "judge_prompt": manifest.get("judge_prompt"),
        "created_at": manifest.get("created_at"),
        "n": n,
        "n_scored": metrics.get("n_scored"),
        "n_correct": metrics.get("n_correct"),
        "accuracy": acc,
        "acc_ci95": acc_ci,
        "calls_real": calls_real,
        "calls_cached": calls_cached,
        "tokens_in": tokens_in,
        "tokens_out": tokens_out,
        "tokens_in_mean_q": (tokens_in / n) if tokens_in is not None and n else None,
        "tokens_source": tokens_source,
        "usage_captured": usage_captured,
        "proxies": manifest.get("proxies") or [],
        "replay_of": manifest.get("replay_of"),
        "supersedes": manifest.get("supersedes"),
        "dimension": (manifest.get("dimension") or "none"),
        "dir": str(path.relative_to(root)),
    }


def rebuild(root: Path | None = None) -> Path:
    root = root or ROOT
    out = root / "results" / "lme" / "registry.jsonl"
    out.parent.mkdir(parents=True, exist_ok=True)
    rows = [row_from_run(path, root) for path in list_run_dirs(root)]
    rows.sort(key=lambda r: r["run_id"])
    text = "".join(json.dumps(r, sort_keys=True) + "\n" for r in rows)
    out.write_text(text, encoding="utf-8")
    return out


def main() -> None:
    parser = argparse.ArgumentParser(description="Rebuild results/lme/registry.jsonl")
    parser.add_argument("--root", type=Path, default=ROOT)
    args = parser.parse_args()
    path = rebuild(args.root)
    print(path)


if __name__ == "__main__":
    main()
