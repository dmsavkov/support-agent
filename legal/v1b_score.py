"""Gated v1b scoring on the D6-short stack (hold lifted after s06).

Ladder (AP5 / D11):
  1. smoke4 — FakeLLM then real — stop on infra/parse errors
  2. debug16 EN — all five methods; promote if beat D6-short or fix a named
     FC without >5% recall loss
  3. val80 EN+RU — promoted methods only; H1 uses Ultra batched judge size 8
  4. confirm200 — once for top 1–2

Caps: stage 500 (`results/legal/_budget/v1b_gated_calls.json`) + day soft 750 / hard 950.
Stop if >10% parse/infra errors or reference guards fail.
"""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path

from legal.arms import ARMS
from legal.bm25 import BM25Index
from legal.chunk import Chunk
from legal.load import Query, load
from legal.paths import CHECKS, REPO, RESULTS, data_present
from legal.pipeline import _query_text, _routed, build_chunks, chunks_by_file, score_query
from legal.report import summarize
from legal.splits import read_ids, read_mini, ru_ids
from legal.tokenize import Stemmer
from legal.v1b import (
    EXECUTOR_FALLBACKS,
    EXECUTOR_MODEL,
    JUDGE_FALLBACKS,
    JUDGE_MODEL,
    METHODS,
    SETTING,
    CACHE,
)

STACK = "D6-short"
STAGE_CAP = 870  # AP6 (b): was 500; +confirm200 E4+F2 (~400) + ~50 leftover
JUDGE_BATCH = 8
RECALL_LOSS_MAX = 5.0  # percentage points
BEAT_EPS = 0.5  # pp; ignore float-noise "beats" (audit #2)
PARSE_ERROR_MAX = 0.10
METHOD_IDS = list(METHODS)


@dataclass
class GateState:
    calls: int = 0
    parse_errors: int = 0
    infra_errors: int = 0
    items: int = 0
    stopped: str = ""
    promotions: list[str] = field(default_factory=list)
    rows: list[dict] = field(default_factory=list)


def _stamp() -> str:
    return datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")


def _budget_path() -> Path:
    return RESULTS / "_budget" / "v1b_gated_calls.json"


def stage_calls_used() -> int:
    path = _budget_path()
    if not path.exists():
        return 0
    return int(json.loads(path.read_text(encoding="utf-8")).get("calls", 0))


def _add_calls(n: int) -> int:
    path = _budget_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    prior = {}
    if path.exists():
        prior = json.loads(path.read_text(encoding="utf-8"))
    used = int(prior.get("calls", 0)) + n
    payload = {"calls": used, "cap": int(prior.get("cap", STAGE_CAP) or STAGE_CAP)}
    if prior.get("note"):
        payload["note"] = prior["note"]
    path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    if n:
        from lme.budget_day import DEFAULT_DAY_FILE, add_calls, ensure_room

        day = REPO / DEFAULT_DAY_FILE
        ensure_room(day, daily_cap=950, estimated=n, soft_cap=750, approvals_path=REPO / "results/lme/_budget/approvals.json")
        add_calls(day, n)
    return used


def stage_cap() -> int:
    path = _budget_path()
    if path.exists():
        return int(json.loads(path.read_text(encoding="utf-8")).get("cap", STAGE_CAP))
    return STAGE_CAP


def _client(mode: str, role: str = "query"):
    import os

    from lme.llm import Budget, FakeLLM, OpenRouterLLM

    if mode == "fake":
        return FakeLLM()
    from legal.v1b import _models_for_role

    _, fallbacks = _models_for_role(role)
    return OpenRouterLLM(
        api_key=os.environ.get("OPENROUTER_API_KEY", ""),
        budget=Budget(STAGE_CAP),
        temperature=0.0,
        cache_dir=CACHE,
        setting=SETTING,
        default_fallbacks=fallbacks,
    )


def _chat(client, prompt: str, *, role: str, mode: str, max_tokens: int = 400) -> tuple[str, int, dict]:
    if mode == "fake":
        model = "fake"
        fallbacks = []
    elif role == "judge":
        model, fallbacks = JUDGE_MODEL, list(JUDGE_FALLBACKS)
    else:
        model, fallbacks = EXECUTOR_MODEL, list(EXECUTOR_FALLBACKS)
    kwargs = {
        "model": model,
        "max_tokens": max_tokens,
        "role": role,
        "temperature": 0.0,
        "setting": SETTING,
    }
    if mode != "fake" and fallbacks:
        kwargs["fallbacks"] = fallbacks
    result = client.chat([{"role": "user", "content": prompt}], **kwargs)
    calls = 1 if (mode != "fake" and getattr(result, "real", False) and not getattr(result, "cached", False)) else 0
    meta = {
        "model": getattr(result, "model", model),
        "real": bool(getattr(result, "real", False)),
        "cached": bool(getattr(result, "cached", False)),
        "finish_reason": str(getattr(result, "finish_reason", "")),
        "text": (result.text or "")[:2000],
    }
    return result.text or "", calls, meta


def _load_split(lang: str, split: str):
    loaded = load()
    ids = read_ids(split) if lang == "en" else ru_ids(read_ids(split), read_mini())
    wanted = set(ids)
    queries = [q for q in loaded.queries[lang] if q.qid in wanted]
    # Shared-index docs = all mini docs for that language (same as score_all).
    return loaded.documents[lang], queries


def _baseline_recall(split: str, lang: str) -> float | None:
    root = RESULTS / STACK / lang / split
    if not root.exists():
        return None
    run = sorted(root.iterdir())[-1]
    metrics = json.loads((run / "metrics.json").read_text(encoding="utf-8"))
    return float(metrics["summary"]["all"]["recall_at_64"])


def _score_ranked(
    queries: list[Query],
    ranked: dict[str, list[tuple[Chunk, float]]],
    chunks: list[Chunk],
    lang: str,
    method: str,
) -> list[dict]:
    grouped = chunks_by_file(chunks)
    rows = []
    for query in queries:
        hits = ranked.get(query.qid, [])
        row = score_query(query, hits, grouped.get(query.file_path, []))
        row["short_doc"] = query.short_doc
        row["language"] = lang
        row["index"] = "all"
        row["arm"] = method
        row["stack"] = STACK
        rows.append(row)
    return rows


def _headline_recall(rows: list[dict], lang: str) -> tuple[float | None, dict]:
    """Match D6 runner: RU drops short docs for the headline mean."""
    drop = lang == "ru"
    summary = summarize(rows, drop_short=drop)
    chosen = [row for row in rows if not (drop and row.get("short_doc"))]
    if not chosen:
        return None, summary
    recall = sum(float(r["k"]["64"]["recall"]) * 100.0 for r in chosen) / len(chosen)
    if drop and len(chosen) != len(rows):
        summary = dict(summary)
        summary["unfiltered_n"] = len(rows)
        summary["unfiltered_recall_at_64"] = sum(float(r["k"]["64"]["recall"]) * 100.0 for r in rows) / len(rows)
        summary["headline_n"] = len(chosen)
    return recall, summary


def _baseline_rows(split: str, lang: str) -> list[dict]:
    root = RESULTS / STACK / lang / split
    if not root.exists():
        return []
    run = sorted(root.iterdir())[-1]
    path = run / "predictions.jsonl"
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def _failure_class(row: dict) -> str | None:
    failure = row.get("failure")
    if isinstance(failure, dict):
        return failure.get("class")
    if isinstance(failure, str):
        return failure
    return None


def _class_fix_vs_baseline(method: str, rows: list[dict], baseline_rows: list[dict]) -> bool:
    """True iff target-FC count falls vs D6-short on the same qids (audit #2)."""
    targets = set(METHODS[method]["target_fc"])
    base = {r["qid"]: r for r in baseline_rows}
    before = after = paired = 0
    for row in rows:
        b = base.get(row["qid"])
        if not b:
            continue
        paired += 1
        before += int(_failure_class(b) in targets)
        after += int(_failure_class(row) in targets)
    return paired > 0 and after < before


def _rrf_merge(lists: list[list[tuple[Chunk, float]]], k: int = 64) -> list[tuple[Chunk, float]]:
    scores: dict[str, float] = {}
    by_id: dict[str, Chunk] = {}
    for ranked in lists:
        for rank, (chunk, _) in enumerate(ranked, start=1):
            scores[chunk.chunk_id] = scores.get(chunk.chunk_id, 0.0) + 1.0 / (60 + rank)
            by_id[chunk.chunk_id] = chunk
    ordered = sorted(scores, key=lambda cid: (-scores[cid], cid))
    return [(by_id[cid], scores[cid]) for cid in ordered[:k]]


def _d6_retrieve(documents, queries, lang: str, k: int = 64):
    arm = ARMS[STACK]
    chunks = build_chunks(documents, arm)
    stem = Stemmer(arm["stem"], lang)
    return _routed(chunks, queries, stem, arm["route"], arm["query"], k, documents), chunks, arm


def _passages_text(hits: list[tuple[Chunk, float]], n: int = 4) -> str:
    parts = []
    for chunk, _ in hits[:n]:
        parts.append(chunk.text[:800])
    return "\n---\n".join(parts)


def run_retrieval_method(
    method: str,
    documents: dict[str, str],
    queries: list[Query],
    lang: str,
    mode: str,
    state: GateState,
) -> tuple[list[dict], dict]:
    """E3 / E4 / F2 / C2 retrieval variants on the D6-short stack."""
    if stage_calls_used() >= stage_cap():
        state.stopped = f"stage cap {stage_cap()}"
        return [], {"stopped": state.stopped}
    base_ranked, chunks, arm = _d6_retrieve(documents, queries, lang, k=64)
    client = _client(mode, role=METHODS[method]["role"])
    out_ranked: dict[str, list[tuple[Chunk, float]]] = {}
    call_meta: list[dict] = []
    stem = Stemmer(arm["stem"], lang)

    if method == "C2-context":
        # Contextualize only chunks that appear in the base top-64 for this split.
        needed: dict[str, Chunk] = {}
        for hits in base_ranked.values():
            for chunk, _ in hits:
                needed[chunk.chunk_id] = chunk
        # Cap: at most 32 chunks on smoke4, 64 on debug16, 120 on val80.
        cap = 32 if len(queries) <= 4 else (64 if len(queries) <= 16 else 120)
        selected = list(needed.values())[:cap]
        prefixed: dict[str, str] = {}
        for chunk in selected:
            prompt = METHODS[method]["prompt"].format(passage=chunk.text[:1200])
            try:
                text, calls, meta = _chat(client, prompt, role="query", mode=mode, max_tokens=120)
                if calls:
                    _add_calls(calls)
                    state.calls += calls
                if not (text or "").strip():
                    state.parse_errors += 1
                prefixed[chunk.chunk_id] = (text.strip().split("\n")[0][:240] + " " + chunk.index_text).strip()
                call_meta.append({"chunk_id": chunk.chunk_id, **meta, "llm_calls": calls})
            except Exception as exc:  # noqa: BLE001
                state.infra_errors += 1
                state.stopped = f"C2 infra: {exc}"
                return [], {"error": str(exc), "call_meta": call_meta}
            state.items += 1
        # Rebuild index text for selected chunks only; others keep original.
        new_chunks = []
        for chunk in chunks:
            if chunk.chunk_id in prefixed:
                new_chunks.append(
                    Chunk(
                        chunk_id=chunk.chunk_id,
                        file_path=chunk.file_path,
                        start=chunk.start,
                        end=chunk.end,
                        text=chunk.text,
                        index_text=prefixed[chunk.chunk_id],
                    )
                )
            else:
                new_chunks.append(chunk)
        out_ranked = _routed(new_chunks, queries, stem, arm["route"], arm["query"], 64, documents)

    elif method in {"E3-decomp", "E4-hyde"}:
        for query in queries:
            state.items += 1
            qtext = _query_text(query, arm, [])
            prompt = METHODS[method]["prompt"].format(question=query.text)
            try:
                text, calls, meta = _chat(client, prompt, role="query", mode=mode, max_tokens=256)
                if calls:
                    _add_calls(calls)
                    state.calls += calls
                call_meta.append({"qid": query.qid, **meta, "llm_calls": calls})
                if not (text or "").strip():
                    state.parse_errors += 1
                    out_ranked[query.qid] = base_ranked.get(query.qid, [])
                    continue
            except Exception as exc:  # noqa: BLE001
                state.infra_errors += 1
                state.stopped = f"{method} infra on {query.qid}: {exc}"
                return [], {"error": str(exc), "call_meta": call_meta}
            if method == "E3-decomp":
                subs = [ln.strip(" -*\t") for ln in text.splitlines() if ln.strip()][:3]
                if not subs:
                    subs = [qtext]
                lists = []
                # Reuse routed machinery by cloning query text.
                for sub in subs:
                    clone = Query(
                        qid=query.qid,
                        source=query.source,
                        language=query.language,
                        file_path=query.file_path,
                        text=(f"{query.text.split(';')[0]}; {sub}" if ";" in query.text else sub),
                        spans=list(query.spans),
                        short_doc=query.short_doc,
                    )
                    part, _, _ = _d6_retrieve(documents, [clone], lang, k=64)
                    lists.append(part.get(query.qid, []))
                out_ranked[query.qid] = _rrf_merge(lists, k=64)
            else:
                clone = Query(
                    qid=query.qid,
                    source=query.source,
                    language=query.language,
                    file_path=query.file_path,
                    text=(
                        f"{query.text.split(';')[0]}; {text.strip()[:500]}"
                        if ";" in query.text
                        else text.strip()[:500]
                    ),
                    spans=list(query.spans),
                    short_doc=query.short_doc,
                )
                part, _, _ = _d6_retrieve(documents, [clone], lang, k=64)
                out_ranked[query.qid] = part.get(query.qid, [])

    elif method == "F2-iter":
        for query in queries:
            state.items += 1
            hits = base_ranked.get(query.qid, [])
            prompt = METHODS[method]["prompt"].format(question=query.text, passages=_passages_text(hits))
            try:
                text, calls, meta = _chat(client, prompt, role="query", mode=mode, max_tokens=200)
                if calls:
                    _add_calls(calls)
                    state.calls += calls
                call_meta.append({"qid": query.qid, **meta, "llm_calls": calls})
                if not (text or "").strip():
                    state.parse_errors += 1
                    out_ranked[query.qid] = hits
                    continue
            except Exception as exc:  # noqa: BLE001
                state.infra_errors += 1
                state.stopped = f"F2 infra on {query.qid}: {exc}"
                return [], {"error": str(exc), "call_meta": call_meta}
            follow = [ln.strip(" -*\t0123456789.") for ln in text.splitlines() if ln.strip()][:2]
            lists = [hits]
            for sub in follow:
                clone = Query(
                    qid=query.qid,
                    source=query.source,
                    language=query.language,
                    file_path=query.file_path,
                    text=(f"{query.text.split(';')[0]}; {sub}" if ";" in query.text else sub),
                    spans=list(query.spans),
                    short_doc=query.short_doc,
                )
                part, _, _ = _d6_retrieve(documents, [clone], lang, k=64)
                lists.append(part.get(query.qid, []))
            out_ranked[query.qid] = _rrf_merge(lists, k=64)
    else:
        raise KeyError(method)

    rows = _score_ranked(queries, out_ranked, chunks, lang, method)
    recall, summary = _headline_recall(rows, lang)
    return rows, {
        "summary": summary,
        "call_meta": call_meta,
        "recall_at_64": recall,
        "llm_calls": sum(int(m.get("llm_calls") or 0) for m in call_meta),
    }


def run_h1(
    documents: dict[str, str],
    queries: list[Query],
    lang: str,
    mode: str,
    state: GateState,
) -> tuple[list[dict], dict]:
    """Reader (VL) + Ultra batched judge size 8 on D6-short tops."""
    from lme.batching import JudgeItem, ItemLedger
    from lme.judge_batch import run_judge_pass

    base_ranked, _, _ = _d6_retrieve(documents, queries, lang, k=64)
    reader = _client(mode, role="read")
    answers: dict[str, dict] = {}
    for query in queries:
        state.items += 1
        hits = base_ranked.get(query.qid, [])
        prompt = METHODS["H1-read"]["prompt"].format(question=query.text, passages=_passages_text(hits, n=6))
        try:
            text, calls, meta = _chat(reader, prompt, role="read", mode=mode, max_tokens=600)
            if calls:
                _add_calls(calls)
                state.calls += calls
            if not (text or "").strip():
                state.parse_errors += 1
            answers[query.qid] = {"answer": text, **meta, "llm_calls": calls}
        except Exception as exc:  # noqa: BLE001
            state.infra_errors += 1
            state.stopped = f"H1 read infra on {query.qid}: {exc}"
            return [], {"error": str(exc), "answers": answers}

    # Build judge items. Gold = concatenated gold answer spans from the document.
    study: list[JudgeItem] = []
    for query in queries:
        gold_bits = []
        doc = documents.get(query.file_path, "")
        for span in query.spans:
            bit = span.text or doc[span.start : span.end]
            gold_bits.append(bit)
        gold = " ".join(gold_bits)[:1500] or "(empty)"
        ans = answers[query.qid]["answer"][:1500]
        study.append(
            JudgeItem(
                item_id=query.qid.replace(":", "_")[:40],
                question_type="single-session-user",
                question=query.text[:800],
                gold=gold,
                answer=ans,
                abstention="NOT_FOUND" in ans.upper(),
            )
        )
    guards = [
        JudgeItem(
            item_id="guard-yes",
            question_type="single-session-user",
            question="What integer is the reference?",
            gold="42",
            answer="42",
            is_guard=True,
            expect="yes",
        ),
        JudgeItem(
            item_id="guard-no",
            question_type="single-session-user",
            question="What integer is the reference?",
            gold="42",
            answer="The capital of France is Paris.",
            is_guard=True,
            expect="no",
        ),
    ]
    judge_client = _client(mode, role="judge")
    ledger = ItemLedger(REPO / "cache" / "llm" / "legal" / "judge-ledger", setting=SETTING)
    try:
        result = run_judge_pass(
            judge_client,
            study,
            model=JUDGE_MODEL if mode != "fake" else "fake",
            batch_size=JUDGE_BATCH if mode != "fake" else 0,
            max_tokens=800,
            setting=SETTING,
            ledger=ledger,
            read_item_cache=False,
            guards=guards if mode != "fake" else [],
            fallbacks=list(JUDGE_FALLBACKS) if mode != "fake" else [],
        )
    except Exception as exc:  # noqa: BLE001
        state.infra_errors += 1
        state.stopped = f"H1 judge infra: {exc}"
        return [], {"error": str(exc), "answers": answers}

    if result.real_calls:
        _add_calls(result.real_calls)
        state.calls += result.real_calls
    if result.guard_errors:
        state.stopped = f"reference guards failed: {result.guard_errors}"
    # Map labels back to qids
    id_to_qid = {q.qid.replace(":", "_")[:40]: q.qid for q in queries}
    rows = []
    yes = 0
    for row in result.rows:
        if row.is_guard:
            continue
        qid = id_to_qid.get(row.item_id, row.item_id)
        if row.label:
            yes += 1
        rows.append(
            {
                "qid": qid,
                "label": row.label,
                "model": row.model,
                "mode": row.mode,
                "batch_size": row.batch_size,
                "cached": row.cached,
                "real": row.real,
            }
        )
    n = max(1, len(rows))
    summary = {
        "n": len(rows),
        "judge_yes_rate": 100.0 * yes / n,
        "real_calls": result.real_calls,
        "guard_errors": result.guard_errors,
        "ok": result.ok and not result.guard_errors,
        "invariants": result.invariants,
    }
    return rows, {"summary": summary, "answers": answers, "judge": summary}


def error_rate(state: GateState) -> float:
    if state.items <= 0:
        return 0.0
    return (state.parse_errors + state.infra_errors) / state.items


def promote(method: str, recall: float | None, baseline: float | None, class_fix: bool) -> bool:
    if method == "H1-read":
        return True  # reading check: promote after smoke+debug16 if no stop
    if recall is None or baseline is None:
        return False
    if recall >= baseline + BEAT_EPS:
        return True
    if class_fix and (baseline - recall) <= RECALL_LOSS_MAX:
        return True
    return False


def _merge_check(path: Path, results: dict) -> dict:
    """Merge methods across per-method CLI invocations (audit #5)."""
    merged = results
    if path.exists():
        prior = json.loads(path.read_text(encoding="utf-8"))
        if (
            prior.get("phase") == results.get("phase")
            and prior.get("lang") == results.get("lang")
            and prior.get("mode") == results.get("mode")
        ):
            methods = dict(prior.get("methods") or {})
            methods.update(results.get("methods") or {})
            merged = dict(results)
            merged["methods"] = methods
            # Keep cumulative promotions / stage_calls from the latest run.
            prev_promos = list((prior.get("state") or {}).get("promotions") or [])
            cur_promos = list((merged.get("state") or {}).get("promotions") or [])
            merged.setdefault("state", {})["promotions"] = list(dict.fromkeys(prev_promos + cur_promos))
    return merged


def _write_run(folder: Path, payload: dict, rows: list[dict]) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "metrics.json").write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    with (folder / "predictions.jsonl").open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")


def run_gate(
    *,
    phase: str,
    methods: list[str] | None = None,
    mode: str = "fake",
    lang: str = "en",
) -> dict:
    """Run one gated phase. phase in smoke4|debug16|val80|confirm200."""
    if not data_present():
        raise SystemExit("data/legal missing")
    methods = methods or list(METHOD_IDS)
    state = GateState()
    documents, queries = _load_split(lang, phase if phase != "confirm200" else "confirm200")
    # Restrict confirm200 to EN for top methods later; caller sets methods.
    split_name = phase if phase != "confirm200" else "confirm200"
    baseline = _baseline_recall(split_name if phase != "smoke4" else "smoke4", lang)
    baseline_rows = _baseline_rows(split_name if phase != "smoke4" else "smoke4", lang)
    results = {"phase": phase, "lang": lang, "mode": mode, "baseline_recall": baseline, "methods": {}}

    for method in methods:
        if state.stopped:
            break
        if stage_calls_used() >= stage_cap():
            state.stopped = f"stage cap {stage_cap()}"
            break
        calls_before = stage_calls_used()
        print(json.dumps({"start": method, "phase": phase, "lang": lang, "mode": mode, "calls": calls_before}), flush=True)
        if method == "H1-read":
            rows, info = run_h1(documents, queries, lang, mode, state)
            recall = None
            class_fix = False
            method_calls = int(info.get("summary", {}).get("real_calls", 0) or 0)
            payload = {
                "method": method,
                "stack": STACK,
                "split": phase,
                "language": lang,
                "llm_calls_method": method_calls,
                "llm_calls_stage": stage_calls_used(),
                "summary": info.get("summary", {}),
                "judge_batch": JUDGE_BATCH,
            }
        else:
            rows, info = run_retrieval_method(method, documents, queries, lang, mode, state)
            recall = info.get("recall_at_64")
            class_fix = _class_fix_vs_baseline(method, rows, baseline_rows) if rows else False
            method_calls = int(info.get("llm_calls") or 0)
            payload = {
                "method": method,
                "stack": STACK,
                "split": phase,
                "language": lang,
                "llm_calls_method": method_calls,
                "llm_calls_stage": stage_calls_used(),
                "recall_at_64": recall,
                "baseline_recall_at_64": baseline,
                "delta_vs_d6_short": None if recall is None or baseline is None else recall - baseline,
                "summary_rows_n": len(rows),
                "headline_drop_short": lang == "ru",
                "class_fix_vs_baseline": class_fix,
                "summary": info.get("summary"),
            }
        if state.stopped:
            results["stopped"] = state.stopped
            break
        # smoke4 is a pipeline check: any parse/infra error stops.
        if phase == "smoke4" and (state.parse_errors or state.infra_errors):
            state.stopped = (
                f"smoke4 parse/infra errors "
                f"(parse={state.parse_errors}, infra={state.infra_errors})"
            )
            results["stopped"] = state.stopped
            break
        if error_rate(state) > PARSE_ERROR_MAX and state.items >= 4:
            state.stopped = f"parse/infra rate {error_rate(state):.2%} > {PARSE_ERROR_MAX:.0%}"
            results["stopped"] = state.stopped
            break

        folder = RESULTS / "v1b" / method / lang / phase / _stamp()
        _write_run(folder, payload, rows)
        entry = {
            "folder": str(folder),
            "payload": payload,
            "promoted": promote(method, payload.get("recall_at_64"), baseline, class_fix)
            if phase == "debug16" and method != "H1-read"
            else (method == "H1-read" and phase == "debug16" and not state.stopped),
        }
        if entry["promoted"]:
            state.promotions.append(method)
        results["methods"][method] = entry
        print(
            json.dumps(
                {
                    "done": method,
                    "recall": payload.get("recall_at_64"),
                    "promoted": entry["promoted"],
                    "llm_calls_method": payload.get("llm_calls_method"),
                    "calls": stage_calls_used(),
                }
            ),
            flush=True,
        )

    results["state"] = asdict(state)
    results["stage_calls"] = stage_calls_used()
    CHECKS.mkdir(parents=True, exist_ok=True)
    out = CHECKS / f"v1b-gated-{phase}-{lang}-{mode}.json"
    merged = _merge_check(out, results)
    out.write_text(json.dumps(merged, indent=2) + "\n", encoding="utf-8")
    return merged


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--phase", required=True, choices=["smoke4", "debug16", "val80", "confirm200"])
    parser.add_argument("--mode", default="fake", choices=["fake", "real"])
    parser.add_argument("--lang", default="en", choices=["en", "ru"])
    parser.add_argument("--method", action="append", default=[], help="repeatable; default all")
    args = parser.parse_args(argv)
    methods = args.method or None
    payload = run_gate(phase=args.phase, methods=methods, mode=args.mode, lang=args.lang)
    print(json.dumps({"phase": args.phase, "calls": payload.get("stage_calls"), "stopped": payload.get("stopped"), "promotions": payload.get("state", {}).get("promotions")}, indent=2))
    return 1 if payload.get("stopped") else 0


if __name__ == "__main__":
    raise SystemExit(main())
