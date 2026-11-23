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
from lme.batching import JudgeItem
from lme.budget_day import DEFAULT_APPROVALS_FILE, add_calls, day_file, ensure_room, per_run_cap
from lme.config import ConfigError, dump_config, history_path, load_run_config
from lme.data import load_id_list, load_split
from lme.judge_batch import run_judge_pass
from lme.judge_prompts import JUDGE_PROMPT_V, get_anscheck_prompt
from lme.llm import Budget, BudgetExhausted, FakeLLM, OpenRouterLLM
from lme.metrics import failure_class, recall, summarize
from lme.parse import abstained, abstention_rule_label, judge_label, parse_reader
from lme.pipeline import estimate_calls, parse_confidence, proxies_for, run_pipeline
from lme.prompts import ABSTAIN_TEXT, INSTR_VERIFY_V1, PROMPT_VERSIONS, SYSTEM_READER_V1, VERIFY_USER_TEMPLATE_V1
from lme.route import apply_route, gold_to_route_label
from lme.write import WriteStats

ROOT = Path(__file__).resolve().parents[1]
VOLATILE_CONFIG_KEYS = {"prediction"}


def _git_sha(root: Path) -> str:
    try:
        return subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=root, text=True).strip()
    except (subprocess.CalledProcessError, FileNotFoundError):
        return "unknown"


FROZEN_SET_HASHES = {
    "sets/lme-hard30.json": "19457d1e27a623c6",
}


def _set_id_hash(ids: list[str]) -> str:
    blob = json.dumps(sorted(ids))
    return hashlib.sha256(blob.encode("utf-8")).hexdigest()[:16]


def _check_frozen_set(set_rel: str, ids: list[str]) -> None:
    expected = FROZEN_SET_HASHES.get(set_rel.replace("\\", "/"))
    if expected is None:
        # also accept absolute-looking keys by basename path under sets/
        for key, value in FROZEN_SET_HASHES.items():
            if set_rel.endswith(key) or set_rel.endswith(key.split("/", 1)[-1]):
                expected = value
                break
    if expected is None:
        return
    got = _set_id_hash(ids)
    if got != expected:
        raise ConfigError(
            f"frozen set hash mismatch for {set_rel}: got {got}, expected {expected}"
        )


def _git_dirty(root: Path) -> bool:
    try:
        out = subprocess.check_output(["git", "status", "--porcelain"], cwd=root, text=True)
        return bool(out.strip())
    except (subprocess.CalledProcessError, FileNotFoundError):
        return False


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _config_hash(cfg: dict) -> str:
    cleaned = {key: value for key, value in cfg.items() if key not in VOLATILE_CONFIG_KEYS}
    blob = json.dumps(cleaned, sort_keys=True, default=str)
    return hashlib.sha256(blob.encode("utf-8")).hexdigest()


def _prompt_sha256(messages: list[dict]) -> str:
    blob = json.dumps(messages, sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(blob.encode("utf-8")).hexdigest()


class _AccountingLLM:
    """Wraps an LLM, tagging each call with the current question_id for calls.jsonl."""

    def __init__(self, inner) -> None:
        self.inner = inner
        self.question_id: str | None = None
        self.calls: list[dict] = []

    def __getattr__(self, name: str):
        return getattr(self.inner, name)

    def chat(self, messages: list[dict], **kwargs):
        result = self.inner.chat(messages, **kwargs)
        role = kwargs.get("role") or getattr(result, "role", "") or ""
        configured = kwargs.get("model")
        fallback_used = bool(configured and result.model and result.model != configured)
        self.calls.append(
            {
                "question_id": self.question_id,
                "stage": role,
                "model": result.model,
                "prompt_sha256": _prompt_sha256(messages),
                "tokens_in": result.tokens_in,
                "tokens_out": result.tokens_out,
                "cached": bool(result.cached),
                "finish_reason": getattr(result, "finish_reason", None) or "stop",
                "latency_ms": result.latency_ms,
                "fallback_used": fallback_used,
            }
        )
        return result


def _aggregate_call_maps(calls: list[dict], question_id: str) -> tuple[dict, dict, dict, dict]:
    stages = ("write", "query", "read", "judge")
    n_calls = {stage: 0 for stage in stages}
    tokens_in = {stage: 0 for stage in stages}
    tokens_out = {stage: 0 for stage in stages}
    cache_hit = {stage: 0 for stage in stages}
    null_tokens = False
    for call in calls:
        if call.get("question_id") != question_id:
            continue
        stage = call.get("stage") or ""
        if stage not in n_calls:
            continue
        n_calls[stage] += 1
        if call.get("cached"):
            cache_hit[stage] += 1
        tin, tout = call.get("tokens_in"), call.get("tokens_out")
        if tin is None or tout is None:
            null_tokens = True
        else:
            tokens_in[stage] += int(tin)
            tokens_out[stage] += int(tout)
    if null_tokens:
        tokens_in = {stage: None for stage in stages}
        tokens_out = {stage: None for stage in stages}
    return n_calls, tokens_in, tokens_out, cache_hit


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



def _package_versions() -> dict[str, str | None]:
    """Resolved versions for D1 deps (A4). Missing package → None."""
    out: dict[str, str | None] = {}
    for name in ("fastembed", "bm25s", "networkx", "spacy", "numpy", "onnxruntime"):
        try:
            from importlib.metadata import version

            out[name] = version(name)
        except Exception:
            out[name] = None
    return out


def _model_ids(methods: dict) -> dict[str, str | None]:
    from lme.emb import DENSE_MODEL, CrossEncoderReranker

    store = methods.get("store") or ""
    rank = methods.get("rank") or ""
    dense_backend = (methods.get("dense_backend") or "hash256").lower()
    rerank_backend = (methods.get("rerank_backend") or "overlap").lower()
    dense_id = None
    if store in {"C-DENSE", "C-HYBRID", "C-TIERS", "C-TREE"} and dense_backend in {"fastembed", "bge", "real"}:
        dense_id = DENSE_MODEL
    elif store in {"C-DENSE", "C-HYBRID", "C-TIERS", "C-TREE"}:
        dense_id = "hash256"
    rerank_id = None
    if rank == "E-RERANK":
        rerank_id = (
            CrossEncoderReranker.model_id
            if rerank_backend in {"crossencoder", "ce", "real", "fastembed"}
            else "overlap"
        )
    return {"dense_model_id": dense_id, "rerank_model_id": rerank_id}

def execute(
    root: Path,
    arch: str,
    mode: str,
    *,
    llm=None,
    question_ids: list[str] | None = None,
    set_path: str | None = None,
    batch_judge: int | None = None,
) -> Path:
    if mode not in {"fake", "real", "replay", "proxy"}:
        raise ConfigError("mode must be fake, real, replay, or proxy")
    # Snapshot once at start (P2). Manifest must not re-check after results exist.
    git_dirty_at_start = _git_dirty(root)
    if mode == "real" and git_dirty_at_start:
        raise ConfigError(
            "real run refused: working tree is dirty "
            "(commit or stash before mode=real; I-4 clean-tree gate)"
        )
    cfg = load_run_config(root, arch)
    methods = dict(cfg.get("methods") or {})
    methods["_root"] = str(root)
    if cfg.get("placeholder"):
        raise ConfigError(f"{arch} is placeholder; skip in gate")
    if mode in {"real", "replay", "proxy"} and not str(cfg.get("prediction") or "").strip():
        raise ConfigError("real/replay/proxy run refused: prediction is empty")
    if mode in {"real", "replay", "proxy"} and find_fake_success(root, arch) is None:
        raise ConfigError("real/replay/proxy run refused: no successful fake run for this architecture")
    if not cfg["data"].get("setting"):
        raise ConfigError("real/fake/replay/proxy run refused: data.setting is missing")
    if set_path is not None:
        cfg["set"] = set_path
    if batch_judge is not None:
        from lme.config import ALLOWED_JUDGE_BATCH

        if int(batch_judge) not in ALLOWED_JUDGE_BATCH:
            raise ConfigError(
                f"batch.judge must be one of {sorted(ALLOWED_JUDGE_BATCH)}, got {batch_judge}"
            )
        batch = dict(cfg.get("batch") or {})
        batch["judge"] = int(batch_judge)
        cfg["batch"] = batch

    set_file = root / cfg["set"]
    hist_path = history_path(root, cfg)
    if not hist_path.exists():
        raise ConfigError(f"history file missing for setting={cfg['data']['setting']}: {hist_path}")
    ids = question_ids if question_ids is not None else load_id_list(set_file)
    set_rel = str(cfg["set"]).replace("\\", "/")
    # Frozen hash is over the set file membership, not a canary subset.
    _check_frozen_set(set_rel, load_id_list(set_file))
    cleaned_dates_path = None
    if methods.get("overlay_s_dates"):
        s_rel = cfg["data"].get("s_path")
        if not s_rel:
            raise ConfigError("methods.overlay_s_dates requires data.s_path")
        cleaned_dates_path = root / str(s_rel)
        if not cleaned_dates_path.exists():
            raise ConfigError(f"cleaned S missing for date overlay: {cleaned_dates_path}")
    pairs = load_split(hist_path, ids, cleaned_dates_path=cleaned_dates_path)

    n_sessions = len(pairs[0][0].sessions) if pairs else 0
    # s11 pre: write cost tracks top-P, not full M haystack length.
    est_sessions = n_sessions
    if methods.get("pre_top_p") not in (None, ""):
        est_sessions = min(n_sessions, int(methods["pre_top_p"]))
    estimated = estimate_calls(methods, est_sessions, n_questions=len(pairs))
    routing_cfg_est = dict(cfg.get("routing") or {})
    # H-CLS-LLM is +1 call/Q (always, or only on rules-default when llm_fallback).
    if routing_cfg_est.get("llm"):
        estimated += len(pairs)
    elif routing_cfg_est.get("llm_fallback"):
        estimated += max(1, len(pairs) // 3)  # rough: ~1/3 hit default branch
    print(
        f"estimate_calls={estimated} setting={cfg['data']['setting']} sessions≈{n_sessions} "
        f"cache={cache_key_prefix(cfg)}",
        flush=True,
    )

    run_cap = per_run_cap(int(cfg["budget"]["max_calls"]), estimated)
    print(f"per_run_cap={run_cap}", flush=True)
    budget = Budget(run_cap)
    day_path = day_file(root, cfg["budget"])
    approvals_path = root / str(cfg["budget"].get("approvals_file") or DEFAULT_APPROVALS_FILE)
    daily_cap = int(cfg["budget"].get("daily_cap") or 950)
    soft_cap = cfg["budget"].get("soft_cap")
    soft_cap = int(soft_cap) if soft_cap is not None else None
    # T03: v2 cache root only.
    cache_dir = root / cfg.get("cache_root", "cache") / "llm" / cfg["data"]["setting"] / "v2"
    if mode == "real":
        # Always reserve the full estimate. Shrinking when v2/write/ merely
        # *exists* under-reserved cold writers (~168) down to ~20 (G6 traj #2).
        ensure_room(day_path, daily_cap, estimated, soft_cap=soft_cap, approvals_path=approvals_path)
    if mode == "replay":
        os.environ["LME_REPLAY"] = "1"

    prompt_version = str((cfg.get("prompts") or {}).get("version") or "v1")
    if llm is None:
        if mode in {"fake", "proxy"}:
            llm = FakeLLM()
        else:
            # Writer/query chat() omit fallbacks=; client default covers VL→ultra backup.
            writer_fb = list(cfg["writer"].get("fallbacks") or [])
            llm = OpenRouterLLM(
                api_key=os.environ.get("OPENROUTER_API_KEY", ""),
                budget=budget,
                temperature=float(cfg["budget"]["temperature"]),
                cache_dir=cache_dir,
                setting=cfg["data"]["setting"],
                prompt_version=prompt_version,
                default_fallbacks=writer_fb,
            )
    accounted = _AccountingLLM(llm)
    llm = accounted

    out = _new_run_dir(root, cfg["output_root"], arch)
    (out / "config.yaml").write_text(dump_config(cfg), encoding="utf-8")
    (out / "items").mkdir(exist_ok=True)

    prompt_chunks = ["# Reader prompts\n", "System prompt:\n", SYSTEM_READER_V1, ""]
    rows: list[dict] = []
    writer_rows: list[dict] = []
    query_rows: list[dict] = []
    status = "success"
    batch_cfg = dict(cfg.get("batch") or {})
    batch_judge = int(batch_cfg.get("judge") or 0)
    batch_read = int(batch_cfg.get("read") or 0)
    read_item_cache = bool(batch_cfg.get("read_item_cache", False))
    defer_judge = batch_judge > 0 and mode != "proxy"
    pending_judge: list[JudgeItem] = []
    reader_used = cfg["reader"]["model"] if mode == "real" else ("proxy-reader" if mode == "proxy" else "fake-reader")
    judge_used = cfg["judge"]["model"] if mode == "real" else ("proxy-judge" if mode == "proxy" else "fake-judge")
    writer_used = cfg["writer"]["model"] if mode == "real" else ("proxy-writer" if mode == "proxy" else "fake-writer")
    abstain_threshold = float(methods.get("abstain_threshold") or 0.35)
    total_write = WriteStats()
    any_fallback = False
    base_seed = int(cfg.get("seed") or 42)
    # P-PROXY: LLM write/query/compact/SC without a replay cache → EVREC-degraded.
    write_m = methods.get("write") or "B-STOREALL"
    query_m = methods.get("query") or "D-RAW"
    routing_cfg = dict(cfg.get("routing") or {})
    evrec_degraded = mode == "proxy" and (
        write_m != "B-STOREALL"
        or query_m != "D-RAW"
        or bool(methods.get("compact"))
        or methods.get("answer") == "G-SC"
        or methods.get("store") == "C-TREE"
        or bool(methods.get("tree"))
        or bool(routing_cfg.get("llm"))
        or bool(routing_cfg.get("llm_fallback"))
    )
    source_tag = None
    if mode == "proxy":
        source_tag = "EVREC-degraded" if evrec_degraded else "EVREC"
    if routing_cfg.get("oracle"):
        source_tag = "ORACLE"
    # G-CALIB (A64): verbal confidence + threshold abstention.
    if (methods.get("answer") or "") == "G-CALIB" or methods.get("calib"):
        methods = dict(methods)
        methods["verbal"] = True
        methods["abstain"] = True
        if methods.get("abstain_threshold") is None:
            methods["abstain_threshold"] = float(methods.get("tau") or 0.4)

    for public, gold in pairs:
        accounted.question_id = public.qid
        q_call_start = len(accounted.calls)
        try:
            id_map = _session_id_map(public, gold)
            # X1: harness may pass route_label when routing.oracle=true; methods never see gold type.
            routing_cfg = dict(cfg.get("routing") or {})
            route_label = None
            q_methods = methods
            if routing_cfg.get("oracle"):
                route_label = gold_to_route_label(gold.question_type)
                q_methods = apply_route(methods, route_label)
            elif routing_cfg.get("llm"):
                from lme.route import classify_llm

                route_label = classify_llm(
                    llm,
                    public.question,
                    model=cfg["reader"]["model"],
                    max_tokens=int(cfg["query"]["max_tokens"]),
                    temperature=float(cfg["budget"]["temperature"]),
                )
                q_methods = apply_route(methods, route_label)
            elif routing_cfg.get("rules"):
                from lme.route import classify_rules

                route_label = classify_rules(public.question)
                # Optional: H-CLS-LLM only when rules hit the default branch.
                if routing_cfg.get("llm_fallback") and route_label == "single-session-user":
                    from lme.route import classify_llm

                    route_label = classify_llm(
                        llm,
                        public.question,
                        model=cfg["reader"]["model"],
                        max_tokens=int(cfg["query"]["max_tokens"]),
                        temperature=float(cfg["budget"]["temperature"]),
                    )
                q_methods = apply_route(methods, route_label)
            # Harness-only: temporal/agg prompt gating for G-TEMPORAL (I-11). Not a method input.
            q_methods = dict(q_methods)
            q_methods["_question_type"] = gold.question_type
            pipe = run_pipeline(
                llm,
                public,
                gold,
                q_methods,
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

            retrieved_remapped = list(pipe.assembled.session_ids)
            retrieved_original = _map_ids(retrieved_remapped, id_map)
            ranked_remapped = list(pipe.ranked_session_ids)
            ranked_original = _map_ids(ranked_remapped, id_map) if ranked_remapped else []
            context_mode = methods.get("context")
            if context_mode in {"F-FULL", "F-ORACLE", "F-NONE"}:
                recall_at_k = None
            else:
                recall_at_k = recall(list(gold.answer_session_ids), retrieved_original)

            samples_out = None
            n_samples = 1
            rule_label = None
            if mode == "proxy":
                # Evidence recall at context (METHODS P-PROXY). Metrics side only.
                gold_ids = set(gold.answer_session_ids)
                hit = any(sid in gold_ids for sid in retrieved_original)
                # `_abs` only. Deletion abstention keeps its id so a missing
                # evidence session scores 0 here, not a correct abstention.
                is_abs = public.qid.endswith("_abs")
                # LoCoMo cat 5: expect_abstain with empty evidence ids — exclude
                # from EVREC (trap-session retrieval must not count as success).
                if gold.expect_abstain and not gold_ids and not is_abs:
                    correct = None
                    answer = ABSTAIN_TEXT
                    judged_text = "skip"
                    conf = None
                    reader_raw = "EVREC skip expect_abstain_no_evidence"
                else:
                    # Non-ABS: correct iff evidence in context. ABS: correct iff none.
                    correct = (not hit) if is_abs else hit
                    answer = gold.answer if hit else "not mentioned"
                    if is_abs:
                        answer = ABSTAIN_TEXT if not hit else gold.answer
                    judged_text = "yes" if correct else "no"
                    conf = 1.0 if correct else 0.0
                    reader_raw = f"EVREC hit={hit} correct={correct}"
                cited = "proxy"
                parse_fallback = False
                reader_model = "proxy-reader"
                judged_model = "proxy-judge"
                n_calls, tokens_in, tokens_out, cache_hit = _aggregate_call_maps(
                    accounted.calls[q_call_start:], public.qid
                )
            else:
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

                if (methods.get("verify") or methods.get("answer") == "G-VERIFY") and mode != "proxy":
                    # Second read: may replace the draft with the canonical abstention.
                    memory_block = ""
                    for msg in messages:
                        if msg.get("role") == "user":
                            content = msg.get("content") or ""
                            if "<memory>" in content:
                                memory_block = content.split("<memory>", 1)[1].split("</memory>", 1)[0].strip()
                                break
                    verify_user = VERIFY_USER_TEMPLATE_V1.format(
                        instructions=INSTR_VERIFY_V1,
                        memory=memory_block or "(no records)",
                        current_date=public.question_date_label,
                        question=public.question,
                        draft=answer,
                    )
                    verified = llm.chat(
                        [
                            {"role": "system", "content": SYSTEM_READER_V1},
                            {"role": "user", "content": verify_user},
                        ],
                        model=cfg["reader"]["model"],
                        max_tokens=int(cfg["reader"]["max_tokens"]),
                        role="read",
                        temperature=float(cfg["budget"]["temperature"]),
                        fallbacks=list(cfg["reader"].get("fallbacks") or []),
                        seed=base_seed + 17,
                        prompt_version=prompt_version,
                        setting=cfg["data"]["setting"],
                    )
                    answer, cited, parse_fallback = parse_reader(verified.text)
                    reader_raw = reader_raw + "\n---VERIFY---\n" + verified.text
                    reader_model = verified.model
                    if samples_out is not None:
                        samples_out.append(
                            {"answer": answer, "raw": verified.text, "model": verified.model, "stage": "verify"}
                        )
                    if verified.model != cfg["reader"]["model"]:
                        any_fallback = True

                rule_label = abstention_rule_label(public.qid, answer)
                if rule_label is not None:
                    # s12: skip LLM judge when the deterministic abstention rule fires.
                    judged_text = (
                        f"rule:abstention:{'yes' if rule_label else 'no'}"
                    )
                    judged_model = "rule:abstention"
                elif defer_judge:
                    judged_text = "pending"
                    judged_model = cfg["judge"]["model"]
                    pending_judge.append(
                        JudgeItem(
                            item_id=public.qid,
                            question_type=gold.question_type,
                            question=public.question,
                            gold=gold.answer,
                            answer=answer,
                            abstention=public.qid.endswith("_abs") or gold.expect_abstain,
                        )
                    )
                else:
                    judge_prompt = get_anscheck_prompt(
                        gold.question_type,
                        public.question,
                        gold.answer,
                        answer,
                        abstention=public.qid.endswith("_abs") or gold.expect_abstain,
                    )
                    judged = llm.chat(
                        [{"role": "user", "content": judge_prompt}],
                        model=cfg["judge"]["model"],
                        max_tokens=int(cfg["judge"]["max_tokens"]),
                        role="judge",
                        temperature=0,
                        fallbacks=list(cfg["judge"].get("fallbacks") or []),
                        seed=base_seed,
                        prompt_version=prompt_version,
                        setting=cfg["data"]["setting"],
                    )
                    if judged.model != cfg["judge"]["model"]:
                        any_fallback = True
                    judged_text = judged.text
                    judged_model = judged.model
                n_calls, tokens_in, tokens_out, cache_hit = _aggregate_call_maps(
                    accounted.calls[q_call_start:], public.qid
                )

            # Persist ORIGINAL session ids for evidence/context/ranked so failure_class
            # and recall share one id space. Remapped prompt ids kept for debug only.
            row = {
                "question_id": public.qid,
                "ability": gold.ability,
                "deletion_abstention": bool(gold.expect_abstain),
                "question_type": gold.question_type,
                "question_date": public.question_date_label,
                "question": public.question,
                "gold": gold.answer,
                "answer": answer,
                "reader_raw": reader_raw,
                "evidence_cited": cited,
                "parse_fallback": parse_fallback,
                "judge_label": (
                    None
                    if judged_text in {"skip", "pending"}
                    else (
                        rule_label
                        if rule_label is not None
                        else judge_label(judged_text)
                    )
                ),
                "judge_raw": judged_text,
                "judge_model": judged_model,
                "reader_model": reader_model,
                "abstained": abstained(answer),
                "confidence": conf,
                "rrf_confidence": getattr(pipe, "rrf_confidence", None),
                "evidence_ids": list(gold.answer_session_ids),
                "history_session_ids": list(gold.context_session_ids),
                "reader_context_ids": retrieved_original,
                "retrieved_session_ids": retrieved_original,
                "ranked_session_ids": ranked_original,
                "reader_context_ids_remapped": retrieved_remapped,
                "retrieved_item_ids": list(pipe.assembled.item_ids),
                "recall_at_k": recall_at_k,
                "retrieval_empty": pipe.retrieval_empty,
                "setting": cfg["data"]["setting"],
                "fallback_used": (
                    False
                    if mode == "proxy"
                    else reader_model != cfg["reader"]["model"] or judged_model != cfg["judge"]["model"]
                ),
                "samples": samples_out if n_samples > 1 else None,
                "calls": n_calls,
                "tokens_in": tokens_in,
                "tokens_out": tokens_out,
                "cache_hit": cache_hit,
                "source_tag": (
                    "ORACLE"
                    if routing_cfg.get("oracle")
                    else source_tag
                ),
                "route_label": route_label,
                "error": None,
            }
            row["failure_class"] = failure_class(row)
            reader_used = reader_model or reader_used
            judge_used = judged_model
            writer_used = cfg["writer"]["model"] if mode == "real" else writer_used
            print(
                f"{public.qid} judge={row['judge_label']} abstained={row['abstained']} "
                f"recall={row['recall_at_k']} writer_items={pipe.write_stats.items_out}"
                + (f" tag={source_tag}" if source_tag else ""),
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
                # Truncation that was recovered by batch-split still increments
                # write_stats.truncated; only an empty store is a hard writer failure.
                if pipe.write_stats.items_out == 0:
                    status = "writer_failed"
        except BudgetExhausted as exc:
            row = {
                "question_id": public.qid,
                "ability": gold.ability,
                "deletion_abstention": bool(gold.expect_abstain),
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
                "deletion_abstention": bool(gold.expect_abstain),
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

    if defer_judge and pending_judge and status == "success":
        from lme.batching import ItemLedger

        ledger = ItemLedger(root, setting=cfg["data"]["setting"])
        # Normal runs keep the free judge fallback chain. Validation
        # (`scripts/rejudge_batch.py`) passes fallbacks=[] itself.
        judge_fb = list(cfg["judge"].get("fallbacks") or [])
        pass_result = run_judge_pass(
            llm,
            pending_judge,
            model=cfg["judge"]["model"],
            batch_size=batch_judge,
            max_tokens=int(batch_cfg.get("judge_max_tokens") or 800),
            setting=cfg["data"]["setting"],
            ledger=ledger,
            read_item_cache=read_item_cache,
            guards=[],
            fallbacks=judge_fb,
            seed=base_seed,
        )
        (out / "pass-invariants.json").write_text(
            json.dumps(pass_result.invariants, indent=2) + "\n", encoding="utf-8"
        )
        if pass_result.prompts:
            with (out / "judge-pass.prompts.jsonl").open("w", encoding="utf-8") as handle:
                for row in pass_result.prompts:
                    handle.write(json.dumps(row, ensure_ascii=False) + "\n")
        if pass_result.replies:
            with (out / "judge-pass.replies.jsonl").open("w", encoding="utf-8") as handle:
                for row in pass_result.replies:
                    handle.write(json.dumps(row, ensure_ascii=False) + "\n")
        if not pass_result.ok:
            status = "validation_failed"
        by_id = {r.item_id: r for r in pass_result.rows if not r.is_guard}
        for row in rows:
            if row.get("error") or row.get("judge_raw") != "pending":
                continue
            judged_row = by_id.get(row["question_id"])
            if judged_row is None:
                row["error"] = "batched_judge_missing"
                row["judge_label"] = None
                status = "validation_failed"
                continue
            row["judge_label"] = judged_row.label
            row["judge_raw"] = judged_row.raw
            row["judge_model"] = judged_row.model
            row["judge_mode"] = judged_row.mode
            row["judge_batch_size"] = judged_row.batch_size
            row["judge_batch_position"] = judged_row.batch_position
            if judged_row.model != cfg["judge"]["model"]:
                row["fallback_used"] = True
                any_fallback = True
            row["failure_class"] = failure_class(row)
            judge_used = judged_row.model
            # Refresh per-qid call accounting after the deferred judge pass.
            n_calls, tokens_in, tokens_out, cache_hit = _aggregate_call_maps(
                accounted.calls, row["question_id"]
            )
            # Judge batches are not tagged per qid in AccountingLLM; keep prior read/write counts.
            row["tokens_in"] = tokens_in
            row["tokens_out"] = tokens_out
            print(
                f"{row['question_id']} judge={row['judge_label']} "
                f"(batched size={batch_judge} pos={judged_row.batch_position})",
                flush=True,
            )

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
    with (out / "calls.jsonl").open("w", encoding="utf-8") as handle:
        for call in accounted.calls:
            handle.write(json.dumps(call, ensure_ascii=False) + "\n")

    metrics = summarize(rows, context_mode=methods.get("context"))
    inner = accounted.inner
    http_calls = getattr(inner, "http_calls", 0)
    real_calls = 0 if mode in {"fake", "replay", "proxy"} else http_calls
    # Prefer HTTP count (T16); fall back to budget for older fakes.
    if mode == "real" and real_calls == 0:
        real_calls = getattr(getattr(inner, "budget", None), "real_calls", 0)
    metrics["real_calls"] = real_calls
    if mode == "proxy":
        metrics["source_tag"] = source_tag
        # Prefer scored-only recall so skipped rows (LoCoMo cat-5 EVREC exclude:
        # expect_abstain + empty evidence → judge_label None) leave the denominator.
        # Fall back to accuracy_all only when nothing was scored.
        scored = metrics.get("accuracy_scored")
        metrics["evidence_recall"] = (
            scored if scored is not None else metrics.get("accuracy_all", metrics.get("accuracy"))
        )
        metrics["n_evrec_scored"] = metrics.get("n_scored")
        # A2/A11: EVREC must not sit in the accuracy field.
        for key in ("accuracy", "accuracy_all", "accuracy_scored"):
            if key in metrics:
                metrics[key] = None
        for bag_key in ("by_type", "by_question_type", "by_ability"):
            bag = metrics.get(bag_key)
            if isinstance(bag, dict):
                for cell in bag.values():
                    if isinstance(cell, dict) and "accuracy" in cell:
                        cell["accuracy"] = None
    metrics["estimated_calls"] = estimated
    metrics["writer_calls"] = total_write.calls
    metrics["writer_parse_ok"] = total_write.parse_ok
    metrics["writer_parse_fail"] = total_write.parse_fail
    metrics["writer_items"] = total_write.items_out
    metrics["writer_truncated"] = total_write.truncated
    (out / "metrics.json").write_text(json.dumps(metrics, indent=2) + "\n", encoding="utf-8")
    if mode == "real" and real_calls:
        add_calls(day_path, real_calls)

    cache_hits = getattr(inner, "cache_hits", {}) or {}
    if isinstance(cache_hits, int):
        cache_hits = {"write": cache_hits}
    usage_captured = any(
        call.get("tokens_in") is not None or call.get("tokens_out") is not None for call in accounted.calls
    )
    # FakeLLM reports 0 tokens; treat that as captured for fixture accounting tests.
    if mode == "fake" and accounted.calls:
        usage_captured = True
    manifest = {
        "status": status,
        "mode": mode,
        "arch": arch,
        "set": cfg["set"],
        "setting": cfg["data"]["setting"],
        "variant": cfg["data"].get("variant") or None,
        "history_path": cfg["data"].get("history_path") or None,
        "n_questions": len(rows),
        "prediction": cfg.get("prediction") or "",
        "git_sha": _git_sha(root),
        "git_dirty": git_dirty_at_start,
        "data_version": cfg["data"]["version"],
        "data_sha256": _sha256(hist_path),
        "split_sha256": _sha256(set_file),
        "config_hash": _config_hash(cfg),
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
        "cold_equivalent_calls": (
            int(real_calls)
            + sum(1 for call in accounted.calls if call.get("cached") and call.get("stage") in {"read", "judge", "query", "write"})
        ),
        "cached_calls": sum(1 for call in accounted.calls if call.get("cached")),
        "real_calls_by_role": (
            dict(getattr(inner, "real_calls_by_role", None) or {})
            if mode == "real"
            else {"write": 0, "query": 0, "read": 0, "judge": 0}
        ),
        "http_calls": http_calls,
        "cache_hits": cache_hits,
        "usage_captured": usage_captured,
        "prompt_versions": {**PROMPT_VERSIONS, "prompt_version": prompt_version},
        "judge_prompt": JUDGE_PROMPT_V,
        "proxies": proxies_for(methods),
        "source_tag": source_tag,
        "routing": dict(cfg.get("routing") or {}),
        "package_versions": _package_versions(),
        **{
            k: v
            for k, v in {
                "dense_backend": (
                    methods.get("dense_backend")
                    if (methods.get("store") or "") in {"C-DENSE", "C-HYBRID", "C-TIERS", "C-TREE"}
                    else None
                ),
                "rerank_backend": (
                    (methods.get("rerank_backend") or "overlap")
                    if (methods.get("rank") or "") == "E-RERANK"
                    else None
                ),
                **_model_ids(methods),
            }.items()
        },
        "placeholder": bool(cfg.get("placeholder")),
        "fallback_used": any_fallback,
        "question_ids": ids,
        "batch_judge": batch_judge,
        "batch_read": batch_read,
        "read_item_cache": read_item_cache,
    }
    (out / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {out} status={status} real_calls={real_calls}", flush=True)
    return out


def main() -> None:
    parser = argparse.ArgumentParser(description="Run one LongMemEval architecture")
    parser.add_argument("--arch", default="A02")
    parser.add_argument("--mode", choices=("fake", "real", "replay", "proxy"), required=True)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--qid", action="append", default=None, help="Optional canary question id(s)")
    parser.add_argument(
        "--set",
        dest="set_path",
        default=None,
        help="Override configs/*.yaml set path (e.g. sets/val40.json)",
    )
    parser.add_argument(
        "--batch-judge",
        type=int,
        default=None,
        choices=sorted({0, 4, 8, 16}),
        help="Override configs batch.judge (0=single; SC7 scoring pin is 8)",
    )
    args = parser.parse_args()
    try:
        execute(
            args.root,
            args.arch,
            args.mode,
            question_ids=args.qid,
            set_path=args.set_path,
            batch_judge=args.batch_judge,
        )
    except (ConfigError, RuntimeError) as exc:
        raise SystemExit(str(exc)) from exc


if __name__ == "__main__":
    main()
