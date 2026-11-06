#!/usr/bin/env python3
"""s09 legal real: E4-hyde + H1×2 on legal-hard40 with D6-short-twinB-fb stack.

Corpus = val80 docs (P4). Shares lme day soft 750 via v1b _add_calls.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import legal.v1b_score as v1b
from legal.arms import ARMS
from legal.load import Query, load
from legal.paths import RESULTS
from legal.pipeline import _routed, build_chunks
from legal.run import _docs_for, _select
from legal.splits import read_ids
from legal.tokenize import Stemmer
from legal.v1b_score import (
    GateState,
    _add_calls,
    _chat,
    _client,
    _passages_text,
    _stamp,
    _write_run,
    run_h1,
    run_retrieval_method,
)
from legal.v1b import JUDGE_BATCH, JUDGE_FALLBACKS, JUDGE_MODEL, METHODS, SETTING
from lme.batching import ItemLedger, JudgeItem
from lme.judge_batch import run_judge_pass
from legal.paths import REPO

STACK = "D6-short-twinB-fb"
SPLIT = "legal-hard40"


def _load_hard40_val80_corpus():
    loaded = load()
    hard40 = read_ids(SPLIT)
    val80 = read_ids("val80")
    queries = _select(loaded.queries["en"], hard40)
    docs = _docs_for(_select(loaded.queries["en"], val80), loaded.documents["en"])
    return docs, queries


def _e4_ranked(docs, queries, call_meta: list[dict]):
    """Rebuild E4 tops from HyDE texts (0 LLM) using the fb stack router."""
    hyde_by_qid = {
        m["qid"]: m["text"] for m in call_meta if m.get("qid") and m.get("text")
    }
    arm = dict(ARMS[STACK])
    chunks = build_chunks(docs, arm)
    stem = Stemmer(arm["stem"], "en")
    thr = float(arm.get("route_fallback_threshold") or 0)
    ranked = {}
    for query in queries:
        hyp = (hyde_by_qid.get(query.qid) or "").strip()[:500]
        if hyp:
            text = (
                f"{query.text.split(';')[0]}; {hyp}" if ";" in query.text else hyp
            )
        else:
            text = query.text
        clone = Query(
            qid=query.qid,
            source=query.source,
            language=query.language,
            file_path=query.file_path,
            text=text,
            spans=list(query.spans),
            short_doc=query.short_doc,
        )
        out = _routed(
            chunks,
            [clone],
            stem,
            arm["route"],
            arm["query"],
            64,
            docs,
            route_fallback_threshold=thr,
        )
        ranked[query.qid] = out.get(query.qid, [])
    return ranked


def _h1_on_ranked(docs, queries, ranked: dict, *, tag: str) -> tuple[list[dict], dict]:
    state = GateState()
    reader = _client("real", role="read")
    answers: dict[str, dict] = {}
    for query in queries:
        state.items += 1
        hits = ranked.get(query.qid, [])
        prompt = METHODS["H1-read"]["prompt"].format(
            question=query.text, passages=_passages_text(hits, n=6)
        )
        text, calls, meta = _chat(reader, prompt, role="read", mode="real", max_tokens=600)
        if calls:
            _add_calls(calls)
            state.calls += calls
        answers[query.qid] = {"answer": text, **meta, "llm_calls": calls}

    study = []
    for query in queries:
        gold_bits = []
        doc = docs.get(query.file_path, "")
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
    judge_client = _client("real", role="judge")
    ledger = ItemLedger(REPO / "cache" / "llm" / "legal" / "judge-ledger", setting=SETTING)
    result = run_judge_pass(
        judge_client,
        study,
        model=JUDGE_MODEL,
        batch_size=JUDGE_BATCH,
        max_tokens=800,
        setting=SETTING,
        ledger=ledger,
        read_item_cache=False,
        guards=[],
        fallbacks=list(JUDGE_FALLBACKS),
    )
    if result.real_calls:
        _add_calls(result.real_calls)
        state.calls += result.real_calls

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
                "answer": answers.get(qid, {}).get("answer"),
                "on": tag,
                "model": row.model,
            }
        )
    n = max(1, len(rows))
    summary = {
        "n": len(rows),
        "judge_yes_rate": 100.0 * yes / n,
        "accuracy": yes / n,
        "real_calls": result.real_calls + state.calls,
        "ok": result.ok,
    }
    return rows, summary


def main() -> int:
    v1b.STACK = STACK
    docs, queries = _load_hard40_val80_corpus()
    print(
        json.dumps(
            {"stack": STACK, "split": SPLIT, "n": len(queries), "n_docs": len(docs)}
        ),
        flush=True,
    )

    # E4-hyde
    state = GateState()
    rows_e4, info_e4 = run_retrieval_method("E4-hyde", docs, queries, "en", "real", state)
    if state.stopped:
        print("E4 stopped:", state.stopped, file=sys.stderr)
        return 1
    folder_e4 = RESULTS / "v1b" / "E4-hyde" / "en" / SPLIT / _stamp()
    payload_e4 = {
        "method": "E4-hyde",
        "stack": STACK,
        "split": SPLIT,
        "language": "en",
        "corpus": "val80",
        "llm_calls": info_e4.get("llm_calls"),
        "recall_at_64": info_e4.get("recall_at_64"),
        "summary": info_e4.get("summary"),
    }
    _write_run(folder_e4, payload_e4, rows_e4)
    print(
        json.dumps(
            {
                "wrote": str(folder_e4),
                "recall_at_64": info_e4.get("recall_at_64"),
                "calls": info_e4.get("llm_calls"),
            }
        ),
        flush=True,
    )

    # H1 on base fb stack
    state_h1 = GateState()
    rows_h1, info_h1 = run_h1(docs, queries, "en", "real", state_h1)
    if state_h1.stopped:
        print("H1-base stopped:", state_h1.stopped, file=sys.stderr)
        return 1
    folder_h1 = RESULTS / "v1b" / "H1-read" / "en" / f"{SPLIT}-base" / _stamp()
    payload_h1 = {
        "method": "H1-read",
        "stack": STACK,
        "split": SPLIT,
        "on": "base_retrieval",
        "language": "en",
        "corpus": "val80",
        "summary": info_h1.get("summary"),
    }
    _write_run(folder_h1, payload_h1, rows_h1)
    print(json.dumps({"wrote": str(folder_h1), "summary": info_h1.get("summary")}), flush=True)

    # H1 on E4 tops (0 extra HyDE — rebuild from call_meta)
    e4_ranked = _e4_ranked(docs, queries, list(info_e4.get("call_meta") or []))
    rows_h1e4, summary_h1e4 = _h1_on_ranked(docs, queries, e4_ranked, tag="E4_retrieval")
    folder_h1e4 = RESULTS / "v1b" / "H1-read" / "en" / f"{SPLIT}-E4-hyde" / _stamp()
    payload_h1e4 = {
        "method": "H1-read",
        "stack": f"E4-hyde-on-{STACK}",
        "split": SPLIT,
        "on": "E4_retrieval",
        "language": "en",
        "corpus": "val80",
        "summary": summary_h1e4,
    }
    _write_run(folder_h1e4, payload_h1e4, rows_h1e4)
    print(
        json.dumps({"wrote": str(folder_h1e4), "summary": summary_h1e4}),
        flush=True,
    )

    summary = {
        "stack": STACK,
        "split": SPLIT,
        "E4_folder": str(folder_e4),
        "E4_recall_at_64": info_e4.get("recall_at_64"),
        "H1_base": str(folder_h1),
        "H1_base_summary": info_h1.get("summary"),
        "H1_e4": str(folder_h1e4),
        "H1_e4_summary": summary_h1e4,
    }
    out = ROOT / "spec/stages/s09-new-runs/checks/legal-real.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    (ROOT / "spec/stages/s09-new-runs/checks/legal-real.md").write_text(
        "\n".join(
            [
                "# Legal real (hard40)",
                "",
                f"Stack: `{STACK}` (E10 τ). Corpus: val80 docs.",
                "",
                f"- E4-hyde R@64: **{info_e4.get('recall_at_64')}** → `{folder_e4}`",
                f"- H1 base judge_yes_rate: **{(info_h1.get('summary') or {}).get('judge_yes_rate')}** → `{folder_h1}`",
                f"- H1 on E4 accuracy: **{summary_h1e4.get('accuracy')}** → `{folder_h1e4}`",
                "",
            ]
        ),
        encoding="utf-8",
    )
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
