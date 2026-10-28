"""Run one architecture through the config-driven pipeline."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
from datetime import datetime, timezone
from pathlib import Path

from lme.artifacts import find_fake_success
from lme.budget_day import add_calls, ensure_room
from lme.config import ConfigError, dump_config, history_path, load_run_config
from lme.data import load_id_list, load_split
from lme.judge_prompts import JUDGE_PROMPT_V, get_anscheck_prompt
from lme.llm import Budget, BudgetExhausted, FakeLLM, OpenRouterLLM
from lme.metrics import recall, summarize
from lme.parse import abstained, judge_label, parse_reader
from lme.pipeline import estimate_calls, parse_confidence, run_pipeline
from lme.prompts import ABSTAIN_TEXT, PROMPT_VERSIONS, SYSTEM_READER_V1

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


def cache_key_prefix(cfg: dict) -> str:
    """Setting is part of every cache key so oracle extractions cannot leak into S."""
    return f"setting={cfg['data']['setting']}|arch={cfg.get('arch')}|data={cfg['data']['version']}"


def execute(root: Path, arch: str, mode: str, *, llm=None) -> Path:
    if mode not in {"fake", "real"}:
        raise ConfigError("mode must be fake or real")
    cfg = load_run_config(root, arch)
    methods = dict(cfg.get("methods") or {})
    if mode == "real" and not str(cfg.get("prediction") or "").strip():
        raise ConfigError("real run refused: prediction is empty")
    if mode == "real" and find_fake_success(root, arch) is None:
        raise ConfigError("real run refused: no successful fake run for this architecture")
    if not cfg["data"].get("setting"):
        raise ConfigError("real/fake run refused: data.setting is missing")

    set_path = root / cfg["set"]
    hist_path = history_path(root, cfg)
    if not hist_path.exists():
        raise ConfigError(f"history file missing for setting={cfg['data']['setting']}: {hist_path}")
    ids = load_id_list(set_path)
    pairs = load_split(hist_path, ids)

    # Estimate from first instance's session count (S histories are similar).
    n_sessions = len(pairs[0][0].sessions) if pairs else 0
    estimated = estimate_calls(methods, n_sessions, n_questions=len(pairs))
    print(
        f"estimate_calls={estimated} setting={cfg['data']['setting']} sessions≈{n_sessions} "
        f"cache={cache_key_prefix(cfg)}",
        flush=True,
    )

    budget = Budget(int(cfg["budget"]["max_calls"]))
    day_path = root / cfg.get("cache_root", "cache") / "budget_day.json"
    daily_cap = int(cfg["budget"].get("daily_cap") or 950)
    cache_dir = root / cfg.get("cache_root", "cache") / "llm" / cfg["data"]["setting"]
    if mode == "real":
        # Daily guard uses a room estimate. When write/query disk cache is warm,
        # most write calls are free, so bound the check by reader+judge demand.
        room = estimated
        if (cache_dir / "write").exists():
            samples = 3 if methods.get("answer") == "G-SC" else 1
            room = min(estimated, (1 + samples) * len(pairs) + 4)
        ensure_room(day_path, daily_cap, room)

    if llm is None:
        llm = FakeLLM() if mode == "fake" else OpenRouterLLM(
            api_key=os.environ.get("OPENROUTER_API_KEY", ""),
            budget=budget,
            temperature=float(cfg["budget"]["temperature"]),
            cache_dir=root / cfg.get("cache_root", "cache") / "llm" / cfg["data"]["setting"],
        )

    out = _new_run_dir(root, cfg["output_root"], arch)
    (out / "config.yaml").write_text(dump_config(cfg), encoding="utf-8")

    prompt_chunks = ["# Reader prompts\n", "System prompt:\n", SYSTEM_READER_V1, ""]
    rows: list[dict] = []
    status = "success"
    reader_used = cfg["reader"]["model"] if mode == "real" else "fake-reader"
    judge_used = cfg["judge"]["model"] if mode == "real" else "fake-judge"
    abstain_threshold = float(methods.get("abstain_threshold") or 0.35)

    for public, gold in pairs:
        try:
            pipe = run_pipeline(
                llm,
                public,
                gold,
                methods,
                reader_model=cfg["reader"]["model"],
                write_model=cfg["reader"]["model"],
                max_tokens=int(cfg["reader"]["max_tokens"]),
                temperature=float(cfg["budget"]["temperature"]),
            )
            messages = pipe.messages
            prompt_chunks.append(f"## {public.qid}\n\n{messages[1]['content']}\n")

            answers = []
            reader_raw = ""
            reader_model = None
            n_samples = 3 if methods.get("answer") == "G-SC" else 1
            for _sample in range(n_samples):
                reader = llm.chat(
                    messages,
                    model=cfg["reader"]["model"],
                    max_tokens=int(cfg["reader"]["max_tokens"]),
                    role="read",
                    temperature=0.7 if n_samples > 1 else float(cfg["budget"]["temperature"]),
                    fallbacks=list(cfg["reader"].get("fallbacks") or []),
                )
                answer, cited, parse_fallback = parse_reader(reader.text)
                answers.append((answer, cited, parse_fallback, reader.text, reader.model))
                reader_raw = reader.text
                reader_model = reader.model

            if n_samples > 1:
                norms = [a[0].strip().lower() for a in answers]
                best = max(set(norms), key=norms.count)
                pick = next(a for a in answers if a[0].strip().lower() == best)
                answer, cited, parse_fallback, reader_raw, reader_model = pick
                conf = norms.count(best) / len(norms)
            else:
                answer, cited, parse_fallback, reader_raw, reader_model = answers[0]
                conf = parse_confidence(reader_raw)
                if conf is None:
                    conf = pipe.confidence

            if methods.get("abstain") and conf is not None and conf < abstain_threshold:
                answer = ABSTAIN_TEXT
                cited = "none"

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
            retrieved_original = list(pipe.assembled.original_session_ids)
            row = {
                "question_id": public.qid,
                "ability": gold.ability,
                "question_type": gold.question_type,
                "question_date": public.question_date_label,
                "question": public.question,
                "gold": gold.answer,
                "answer": answer,
                "reader_raw": reader_raw,
                "evidence_cited": cited,
                "parse_fallback": parse_fallback,
                "judge_label": judge_label(judged.text),
                "judge_raw": judged.text,
                "judge_model": judged.model,
                "reader_model": reader_model,
                "abstained": abstained(answer),
                "confidence": conf,
                "evidence_ids": list(gold.answer_session_ids),
                "context_session_ids": list(gold.context_session_ids),
                "retrieved_session_ids": retrieved_original,
                "retrieved_item_ids": list(pipe.assembled.item_ids),
                "recall_at_k": recall(list(gold.answer_session_ids), retrieved_original),
                "setting": cfg["data"]["setting"],
                "error": None,
            }
            reader_used = reader_model or reader_used
            judge_used = judged.model
            print(
                f"{public.qid} judge={row['judge_label']} abstained={row['abstained']} "
                f"recall={row['recall_at_k']}",
                flush=True,
            )
            rows.append(row)
        except BudgetExhausted as exc:
            row = {
                "question_id": public.qid,
                "ability": gold.ability,
                "question_type": gold.question_type,
                "question_date": public.question_date_label,
                "question": public.question,
                "gold": gold.answer,
                "answer": None,
                "error": f"BudgetExhausted: {exc}",
                "judge_label": None,
                "abstained": False,
                "parse_fallback": False,
                "recall_at_k": None,
                "setting": cfg["data"]["setting"],
            }
            status = "validation_failed"
            rows.append(row)
            print(f"{public.qid} ERROR {row['error']}", flush=True)
            break
        except Exception as exc:  # a crashed question keeps the folder
            row = {
                "question_id": public.qid,
                "ability": gold.ability,
                "question_type": gold.question_type,
                "question_date": public.question_date_label,
                "question": public.question,
                "gold": gold.answer,
                "answer": None,
                "error": f"{type(exc).__name__}: {exc}",
                "judge_label": None,
                "abstained": False,
                "parse_fallback": False,
                "recall_at_k": None,
                "setting": cfg["data"]["setting"],
            }
            status = "validation_failed"
            rows.append(row)
            print(f"{public.qid} ERROR {row['error']}", flush=True)
            continue

    (out / "prompts.md").write_text("\n".join(prompt_chunks), encoding="utf-8")
    with (out / "predictions.jsonl").open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")
    metrics = summarize(rows)
    real_calls = 0 if mode == "fake" else getattr(llm, "budget", budget).real_calls
    metrics["real_calls"] = real_calls
    metrics["estimated_calls"] = estimated
    (out / "metrics.json").write_text(json.dumps(metrics, indent=2) + "\n", encoding="utf-8")
    if mode == "real" and real_calls:
        add_calls(day_path, real_calls)
    manifest = {
        "status": status,
        "mode": mode,
        "arch": arch,
        "set": cfg["set"],
        "setting": cfg["data"]["setting"],
        "n_questions": len(rows),
        "prediction": cfg.get("prediction") or "",
        "git_sha": _git_sha(root),
        "data_version": cfg["data"]["version"],
        "data_sha256": _sha256(hist_path),
        "cache_key_prefix": cache_key_prefix(cfg),
        "estimated_calls": estimated,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "reader_model_configured": cfg["reader"]["model"],
        "judge_model_configured": cfg["judge"]["model"],
        "reader_model": reader_used,
        "judge_model": judge_used,
        "real_calls": real_calls,
        "prompt_versions": PROMPT_VERSIONS,
        "judge_prompt": JUDGE_PROMPT_V,
    }
    (out / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {out} status={status} real_calls={real_calls}", flush=True)
    return out


def main() -> None:
    parser = argparse.ArgumentParser(description="Run one LongMemEval architecture")
    parser.add_argument("--arch", default="A02")
    parser.add_argument("--mode", choices=("fake", "real"), required=True)
    parser.add_argument("--root", type=Path, default=ROOT)
    args = parser.parse_args()
    try:
        execute(args.root, args.arch, args.mode)
    except (ConfigError, RuntimeError) as exc:
        raise SystemExit(str(exc)) from exc


if __name__ == "__main__":
    main()
