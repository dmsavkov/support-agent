"""Run one architecture. Stage 1 implements A02 only."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
from datetime import datetime, timezone
from pathlib import Path

from lme.artifacts import find_fake_success
from lme.config import ConfigError, dump_config, load_run_config
from lme.data import load_id_list, load_split
from lme.judge_prompts import JUDGE_PROMPT_V, get_anscheck_prompt
from lme.llm import Budget, BudgetExhausted, FakeLLM, OpenRouterLLM
from lme.metrics import recall, summarize
from lme.parse import abstained, judge_label, parse_reader
from lme.prompts import PROMPT_VERSIONS, SYSTEM_READER_V1, build_reader_messages

ROOT = Path(__file__).resolve().parents[1]


def _git_sha(root: Path) -> str:
    try:
        return subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=root, text=True).strip()
    except (subprocess.CalledProcessError, FileNotFoundError):
        return "unknown"


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _new_run_dir(root: Path, output_root: str, arch: str) -> Path:
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    path = root / output_root / arch / stamp
    if path.exists():
        stamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S") + "_b"
        path = root / output_root / arch / stamp
    path.mkdir(parents=True, exist_ok=False)
    return path


def execute(root: Path, arch: str, mode: str, *, llm=None) -> Path:
    if mode not in {"fake", "real"}:
        raise ConfigError("mode must be fake or real")
    cfg = load_run_config(root, arch)
    if cfg.get("methods", {}).get("context") != "F-ORACLE":
        raise ConfigError("this runner only implements A02 (F-ORACLE)")
    if mode == "real" and not str(cfg.get("prediction") or "").strip():
        raise ConfigError("real run refused: prediction is empty")
    if mode == "real" and find_fake_success(root, arch) is None:
        raise ConfigError("real run refused: no successful fake run for this architecture")

    set_path = root / cfg["set"]
    oracle_path = root / cfg["data"]["oracle_path"]
    ids = load_id_list(set_path)
    pairs = load_split(oracle_path, ids)
    budget = Budget(int(cfg["budget"]["max_calls"]))
    if llm is None:
        llm = FakeLLM() if mode == "fake" else OpenRouterLLM(
            api_key=os.environ.get("OPENROUTER_API_KEY", ""),
            budget=budget,
            temperature=float(cfg["budget"]["temperature"]),
        )
    out = _new_run_dir(root, cfg["output_root"], arch)
    (out / "config.yaml").write_text(dump_config(cfg), encoding="utf-8")

    prompt_chunks = ["# Reader prompts\n", "System prompt:\n", SYSTEM_READER_V1, ""]
    rows: list[dict] = []
    status = "success"
    reader_used = cfg["reader"]["model"] if mode == "real" else "fake-reader"
    judge_used = cfg["judge"]["model"] if mode == "real" else "fake-judge"

    for public, gold in pairs:
        messages = build_reader_messages(public)
        prompt_chunks.append(f"## {public.qid}\n\n{messages[1]['content']}\n")
        row = {
            "question_id": public.qid,
            "ability": gold.ability,
            "question_type": gold.question_type,
            "question_date": public.question_date_label,
            "question": public.question,
            "gold": gold.answer,
            "answer": None,
            "reader_raw": None,
            "evidence_cited": "",
            "parse_fallback": False,
            "judge_label": None,
            "judge_raw": None,
            "judge_model": None,
            "reader_model": None,
            "abstained": False,
            "evidence_ids": list(gold.answer_session_ids),
            "context_session_ids": list(gold.context_session_ids),
            "recall_at_k": recall(list(gold.answer_session_ids), list(gold.context_session_ids)),
            "error": None,
        }
        try:
            reader = llm.chat(
                messages,
                model=cfg["reader"]["model"],
                max_tokens=int(cfg["reader"]["max_tokens"]),
                role="read",
                temperature=float(cfg["budget"]["temperature"]),
                fallbacks=list(cfg["reader"].get("fallbacks") or []),
            )
            answer, cited, parse_fallback = parse_reader(reader.text)
            judge_prompt = get_anscheck_prompt(
                gold.question_type,
                public.question,
                gold.answer,
                answer,
                abstention=public.qid.endswith("_abs"),
            )
            judged = llm.chat(
                [{"role": "user", "content": judge_prompt}],
                model=cfg["judge"]["model"],
                max_tokens=int(cfg["judge"]["max_tokens"]),
                role="judge",
                temperature=float(cfg["budget"]["temperature"]),
                fallbacks=list(cfg["judge"].get("fallbacks") or []),
            )
            row.update(
                {
                    "answer": answer,
                    "reader_raw": reader.text,
                    "evidence_cited": cited,
                    "parse_fallback": parse_fallback,
                    "judge_label": judge_label(judged.text),
                    "judge_raw": judged.text,
                    "judge_model": judged.model,
                    "reader_model": reader.model,
                    "abstained": abstained(answer),
                }
            )
            reader_used = reader.model
            judge_used = judged.model
            print(f"{public.qid} judge={row['judge_label']} abstained={row['abstained']}", flush=True)
        except BudgetExhausted as exc:
            row["error"] = f"BudgetExhausted: {exc}"
            status = "validation_failed"
            rows.append(row)
            print(f"{public.qid} ERROR {row['error']}", flush=True)
            break
        except Exception as exc:  # a crashed question keeps the folder
            row["error"] = f"{type(exc).__name__}: {exc}"
            status = "validation_failed"
            rows.append(row)
            print(f"{public.qid} ERROR {row['error']}", flush=True)
            continue
        rows.append(row)

    (out / "prompts.md").write_text("\n".join(prompt_chunks), encoding="utf-8")
    with (out / "predictions.jsonl").open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")
    metrics = summarize(rows)
    metrics["real_calls"] = 0 if mode == "fake" else getattr(llm, "budget", budget).real_calls
    (out / "metrics.json").write_text(json.dumps(metrics, indent=2) + "\n", encoding="utf-8")
    manifest = {
        "status": status,
        "mode": mode,
        "arch": arch,
        "set": cfg["set"],
        "n_questions": len(rows),
        "prediction": cfg.get("prediction") or "",
        "git_sha": _git_sha(root),
        "data_version": cfg["data"]["version"],
        "data_sha256": _sha256(oracle_path),
        "created_at": datetime.now(timezone.utc).isoformat(),
        "reader_model_configured": cfg["reader"]["model"],
        "judge_model_configured": cfg["judge"]["model"],
        "reader_model": reader_used,
        "judge_model": judge_used,
        "real_calls": metrics["real_calls"],
        "prompt_versions": PROMPT_VERSIONS,
        "judge_prompt": JUDGE_PROMPT_V,
    }
    (out / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {out} status={status} real_calls={metrics['real_calls']}", flush=True)
    return out


def main() -> None:
    parser = argparse.ArgumentParser(description="Run one LongMemEval architecture")
    parser.add_argument("--arch", default="A02")
    parser.add_argument("--mode", choices=("fake", "real"), required=True)
    parser.add_argument("--root", type=Path, default=ROOT)
    args = parser.parse_args()
    try:
        execute(args.root, args.arch, args.mode)
    except ConfigError as exc:
        raise SystemExit(str(exc)) from exc


if __name__ == "__main__":
    main()
