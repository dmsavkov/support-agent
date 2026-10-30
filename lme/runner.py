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
from lme.pipeline import estimate_calls, parse_confidence, proxies_for, run_pipeline
from lme.prompts import ABSTAIN_TEXT, PROMPT_VERSIONS, SYSTEM_READER_V1
from lme.write import WriteStats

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
    return f"setting={cfg['data']['setting']}|arch={cfg.get('arch')}|data={cfg['data']['version']}|v2"


def _session_id_map(public, gold) -> dict[str, str]:
    return {
        session.session_id: gold.context_session_ids[index]
        for index, session in enumerate(public.sessions)
        if index < len(gold.context_session_ids)
    }


def _map_ids(ids: list[str], mapping: dict[str, str]) -> list[str]:
    return [mapping.get(item, item) for item in ids]


def execute(root: Path, arch: str, mode: str, *, llm=None, question_ids: list[str] | None = None) -> Path:
    if mode not in {"fake", "real"}:
        raise ConfigError("mode must be fake or real")
    cfg = load_run_config(root, arch)
    methods = dict(cfg.get("methods") or {})
    if cfg.get("placeholder"):
        raise ConfigError(f"{arch} is placeholder; skip in gate")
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
    ids = question_ids if question_ids is not None else load_id_list(set_path)
    pairs = load_split(hist_path, ids)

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
    # T03: v2 cache root only.
    cache_dir = root / cfg.get("cache_root", "cache") / "llm" / cfg["data"]["setting"] / "v2"
    if mode == "real":
        # Always reserve the full estimate. Shrinking when v2/write/ merely
        # *exists* under-reserved cold writers (~168) down to ~20 (G6 traj #2).
        ensure_room(day_path, daily_cap, estimated)

    prompt_version = str((cfg.get("prompts") or {}).get("version") or "v1")
    if llm is None:
        llm = (
            FakeLLM()
            if mode == "fake"
            else OpenRouterLLM(
                api_key=os.environ.get("OPENROUTER_API_KEY", ""),
                budget=budget,
                temperature=float(cfg["budget"]["temperature"]),
                cache_dir=cache_dir,
                setting=cfg["data"]["setting"],
                prompt_version=prompt_version,
            )
        )

    out = _new_run_dir(root, cfg["output_root"], arch)
    (out / "config.yaml").write_text(dump_config(cfg), encoding="utf-8")
    (out / "items").mkdir(exist_ok=True)

    prompt_chunks = ["# Reader prompts\n", "System prompt:\n", SYSTEM_READER_V1, ""]
    rows: list[dict] = []
    writer_rows: list[dict] = []
    query_rows: list[dict] = []
    status = "success"
    reader_used = cfg["reader"]["model"] if mode == "real" else "fake-reader"
    judge_used = cfg["judge"]["model"] if mode == "real" else "fake-judge"
    writer_used = cfg["writer"]["model"] if mode == "real" else "fake-writer"
    abstain_threshold = float(methods.get("abstain_threshold") or 0.35)
    total_write = WriteStats()
    any_fallback = False
    base_seed = int(cfg.get("seed") or 42)

    for public, gold in pairs:
        try:
            id_map = _session_id_map(public, gold)
            pipe = run_pipeline(
                llm,
                public,
                gold,
                methods,
                reader_model=cfg["reader"]["model"],
                write_model=cfg["writer"]["model"],
                max_tokens=int(cfg["writer"]["max_tokens"]),
                query_max_tokens=int(cfg["query"]["max_tokens"]),
                temperature=float(cfg["budget"]["temperature"]),
            )
            total_write.calls += pipe.write_stats.calls
            total_write.parse_ok += pipe.write_stats.parse_ok
            total_write.parse_fail += pipe.write_stats.parse_fail
            total_write.items_out += pipe.write_stats.items_out
            total_write.truncated += pipe.write_stats.truncated
            for rec in pipe.write_stats.records:
                writer_rows.append({"qid": public.qid, **rec})
            if pipe.query_plan is not None:
                query_rows.append({"qid": public.qid, **pipe.query_plan})

            # Persist writer store + assembled retrieval (T04 / G8 traj #3).
            store_items = list(getattr(pipe, "store_items", None) or [])
            store_ids = [item.item_id for item in store_items]
            with (out / "items" / f"{public.qid}.jsonl").open("w", encoding="utf-8") as handle:
                handle.write(
                    json.dumps(
                        {
                            "item_ids": list(pipe.assembled.item_ids),
                            "session_ids": list(pipe.assembled.session_ids),
                            "store_item_ids": store_ids,
                            "n_items": len(store_ids) if store_ids else pipe.write_stats.items_out,
                        }
                    )
                    + "\n"
                )
            if store_items:
                with (out / "items" / f"{public.qid}.store.jsonl").open("w", encoding="utf-8") as handle:
                    for item in store_items:
                        handle.write(
                            json.dumps(
                                {
                                    "item_id": item.item_id,
                                    "session_id": item.session_id,
                                    "value": item.value,
                                    "kind": item.kind,
                                }
                            )
                            + "\n"
                        )

            messages = pipe.messages
            prompt_chunks.append(f"## {public.qid}\n\n{messages[1]['content']}\n")

            answers = []
            reader_raw = ""
            reader_model = None
            n_samples = 3 if methods.get("answer") == "G-SC" else 1
            samples_out = []
            for sample_index in range(n_samples):
                reader = llm.chat(
                    messages,
                    model=cfg["reader"]["model"],
                    max_tokens=int(cfg["reader"]["max_tokens"]),
                    role="read",
                    temperature=0.7 if n_samples > 1 else float(cfg["budget"]["temperature"]),
                    fallbacks=list(cfg["reader"].get("fallbacks") or []),
                    seed=base_seed + sample_index,
                    prompt_version=prompt_version,
                    setting=cfg["data"]["setting"],
                )
                answer, cited, parse_fallback = parse_reader(reader.text)
                answers.append((answer, cited, parse_fallback, reader.text, reader.model))
                samples_out.append({"answer": answer, "raw": reader.text, "model": reader.model})
                reader_raw = reader.text
                reader_model = reader.model
                if reader.model != cfg["reader"]["model"]:
                    any_fallback = True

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
                seed=base_seed,
                prompt_version=prompt_version,
                setting=cfg["data"]["setting"],
            )
            if judged.model != cfg["judge"]["model"]:
                any_fallback = True

            retrieved_remapped = list(pipe.assembled.session_ids)
            retrieved_original = _map_ids(retrieved_remapped, id_map)
            # T21: recall null for full/oracle/none contexts.
            context_mode = methods.get("context")
            if context_mode in {"F-FULL", "F-ORACLE", "F-NONE"}:
                recall_at_k = None
            else:
                recall_at_k = recall(list(gold.answer_session_ids), retrieved_original)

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
                "history_session_ids": list(gold.context_session_ids),
                "reader_context_ids": retrieved_remapped,
                "retrieved_session_ids": retrieved_remapped,
                "retrieved_item_ids": list(pipe.assembled.item_ids),
                "recall_at_k": recall_at_k,
                "retrieval_empty": pipe.retrieval_empty,
                "setting": cfg["data"]["setting"],
                "fallback_used": reader_model != cfg["reader"]["model"] or judged.model != cfg["judge"]["model"],
                "samples": samples_out if n_samples > 1 else None,
                "error": None,
            }
            reader_used = reader_model or reader_used
            judge_used = judged.model
            writer_used = cfg["writer"]["model"]
            print(
                f"{public.qid} judge={row['judge_label']} abstained={row['abstained']} "
                f"recall={row['recall_at_k']} writer_items={pipe.write_stats.items_out}",
                flush=True,
            )
            rows.append(row)

            # T02: empty writer store on a write arch fails the run.
            write_method = methods.get("write") or "B-STOREALL"
            needs_write = write_method != "B-STOREALL" or methods.get("tree") or methods.get("store") == "C-TREE"
            needs_write = needs_write or (methods.get("unit") in {"A-SUMMARY", "A-FACTKEY", "A-KVTIME"})
            needs_write = needs_write and methods.get("context") not in {"F-FULL", "F-ORACLE", "F-NONE"}
            if needs_write and pipe.write_stats.calls:
                # Fail hard on empty stores or any finish_reason=length (brief G7/G8 stop).
                # High parse_fail alone with a non-empty store is recorded in metrics and
                # blocks the gate via check_gate, but does not discard the run folder.
                if pipe.write_stats.items_out == 0:
                    status = "writer_failed"
                elif pipe.write_stats.truncated:
                    status = "writer_failed"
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
    with (out / "writer.jsonl").open("w", encoding="utf-8") as handle:
        for row in writer_rows:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")
    if query_rows:
        with (out / "query.jsonl").open("w", encoding="utf-8") as handle:
            for row in query_rows:
                handle.write(json.dumps(row, ensure_ascii=False) + "\n")

    metrics = summarize(rows, context_mode=methods.get("context"))
    http_calls = getattr(llm, "http_calls", 0)
    real_calls = 0 if mode == "fake" else http_calls
    # Prefer HTTP count (T16); fall back to budget for older fakes.
    if mode == "real" and real_calls == 0:
        real_calls = getattr(getattr(llm, "budget", None), "real_calls", 0)
    metrics["real_calls"] = real_calls
    metrics["estimated_calls"] = estimated
    metrics["writer_calls"] = total_write.calls
    metrics["writer_parse_ok"] = total_write.parse_ok
    metrics["writer_parse_fail"] = total_write.parse_fail
    metrics["writer_items"] = total_write.items_out
    metrics["writer_truncated"] = total_write.truncated
    (out / "metrics.json").write_text(json.dumps(metrics, indent=2) + "\n", encoding="utf-8")
    if mode == "real" and real_calls:
        add_calls(day_path, real_calls)

    cache_hits = getattr(llm, "cache_hits", {}) or {}
    if isinstance(cache_hits, int):
        cache_hits = {"write": cache_hits}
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
        "writer_model_configured": cfg["writer"]["model"],
        "judge_model_configured": cfg["judge"]["model"],
        "reader_model": reader_used,
        "writer_model": writer_used,
        "writer_max_tokens": int(cfg["writer"]["max_tokens"]),
        "judge_model": judge_used,
        "real_calls": real_calls,
        "http_calls": http_calls,
        "cache_hits": cache_hits,
        "prompt_versions": {**PROMPT_VERSIONS, "prompt_version": prompt_version},
        "judge_prompt": JUDGE_PROMPT_V,
        "proxies": proxies_for(methods),
        "placeholder": bool(cfg.get("placeholder")),
        "fallback_used": any_fallback,
        "question_ids": ids,
    }
    (out / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {out} status={status} real_calls={real_calls}", flush=True)
    return out


def main() -> None:
    parser = argparse.ArgumentParser(description="Run one LongMemEval architecture")
    parser.add_argument("--arch", default="A02")
    parser.add_argument("--mode", choices=("fake", "real"), required=True)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--qid", action="append", default=None, help="Optional canary question id(s)")
    args = parser.parse_args()
    try:
        execute(args.root, args.arch, args.mode, question_ids=args.qid)
    except (ConfigError, RuntimeError) as exc:
        raise SystemExit(str(exc)) from exc


if __name__ == "__main__":
    main()
