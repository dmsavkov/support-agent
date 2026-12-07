#!/usr/bin/env python3
"""s14 V7 + V8, 0 LLM calls: rebuild the s13 D2 per-session extract prompts for the five all-NONE qids.

D2 (scripts/s13_replay.py, mode "d2") sent one `extract_one_messages` call per packed session. Those prompts were
not saved, so this rebuilds them from the saved A75 pack (`prompts.md` of the run named in each D2 prediction row)
with the same functions the replay used (`analysis.s10.prompts_extract.load_memories`, `lme.s13_methods`).

V7 rule: any empty session text -> harness bug, the D2 result is INVALID.
V8: D2 ran on A75 retrieved packs (context_run = A75 union61, k=10), not on oracle packs; the ledger label is
`S13-D2-on-A75-packs` (the run folder is committed history and is not renamed).

Output: spec/stages/s14-closeout/checks/d2-rebuild.{json,md}
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path
from typing import Sequence

from loguru import logger
from pydantic import BaseModel, ConfigDict

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from analysis.s10.gold_mark import gold_spans_for_row, mark_context  # noqa: E402
from analysis.s10.prompts_extract import load_memories  # noqa: E402
from lme.s13_methods import EXTRACT_ONE_INSTR, extract_one_messages, split_sessions  # noqa: E402

STAGE = ROOT / "spec/stages/s14-closeout"
OUT_JSON = STAGE / "checks/d2-rebuild.json"
OUT_MD = STAGE / "checks/d2-rebuild.md"
D2_ARM_DIR = "S13-D2__deep_gold_a75"
BENCH = "data/bench/m_union61.json"
QIDS = ("720133ac", "gpt4_98f46fc6", "32260d93", "e4e14d04", "gpt4_21adecb5")
RELABEL = "S13-D2-on-A75-packs"
NONE_NOTES = "(no relevant notes were extracted)"
# A 3-token reply is the model saying `NONE` (extract_tokens_out in the saved rows).
NONE_TOKENS = 3


class D2Row(BaseModel):
    """The D2 prediction fields this check reads; unknown fields are ignored."""

    model_config = ConfigDict(extra="ignore")

    question_id: str
    question: str
    context_run: str
    notes: str
    n_extract_calls: int
    extract_tokens_out: list[int]
    extract_prompt_sha256: str


class ContextRow(BaseModel):
    model_config = ConfigDict(extra="ignore")

    question_id: str
    question_date: str | None = None
    reader_context_ids: list[str] = []
    ranked_session_ids: list[str] = []
    reader_context_ids_remapped: list[str] = []


def _read_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def find_d2_run(root: Path, qids: Sequence[str]) -> Path:
    """Newest D2 deep-gold run that holds every requested qid."""
    runs = sorted((root / "results/lme" / D2_ARM_DIR).glob("*/predictions.jsonl"))
    for pred in reversed(runs):
        have = {r["question_id"] for r in _read_jsonl(pred)}
        if set(qids) <= have:
            return pred.parent
    raise FileNotFoundError(f"no {D2_ARM_DIR} run under {root} contains all of {list(qids)}")


def rebuild_qid(root: Path, d2: D2Row, bench_row: dict) -> dict:
    """Rebuild every per-session extract prompt for one qid and check text, ids and gold."""
    context_dir = root / d2.context_run
    memory = load_memories(context_dir).get(d2.question_id)
    if memory is None:
        raise SystemExit(f"{d2.question_id}: no <memory> block in {context_dir}/prompts.md")
    ctx = next(
        ContextRow.model_validate(r)
        for r in _read_jsonl(context_dir / "predictions.jsonl")
        if r["question_id"] == d2.question_id
    )
    qdate = ctx.question_date or ""
    sessions = split_sessions(memory)
    pack_ids = [s.sid for s in sessions]

    per_session = []
    for sess in sessions:
        msgs = extract_one_messages(sess, d2.question, qdate)
        user = msgs[-1]["content"]
        header_end = sess.text.find("\n") + 1
        body = sess.text[header_end:]
        per_session.append(
            {
                "session_id": sess.sid,
                "session_chars": len(sess.text),
                "body_chars": len(body.strip()),
                "input_chars": sum(len(m["content"]) for m in msgs),
                "text_in_prompt": sess.text in user,
                "empty": not body.strip() or sess.text not in user,
            }
        )

    info = gold_spans_for_row(
        bench_row,
        reader_context_ids=ctx.reader_context_ids,
        ranked_session_ids=ctx.ranked_session_ids,
        reader_context_ids_remapped=ctx.reader_context_ids_remapped,
    )
    by_id = {s.sid: s for s in sessions}
    gold = []
    for orig in info["evidence_ids"]:
        spans = [s for s in info["spans"] if s["session_id"] == orig]
        remapped = spans[0]["remapped_id"] if spans else None
        block = by_id[remapped].text if remapped in by_id else ""
        quotes_found = sum(1 for s in spans if s["quote"] and s["quote"] in block)
        marked = mark_context(block, [{**s, "in_context": True} for s in spans]) if block else ""
        gold.append(
            {
                "gold_session_id": orig,
                "prompt_session_id": remapped,
                "in_prompt": remapped in by_id,
                "gold_chars": len(block),
                "has_answer_quotes_total": len(spans),
                "has_answer_quotes_found_in_session_text": quotes_found,
                "gold_marked_in_text": "«GOLD»" in marked,
            }
        )
    gold_present = bool(gold) and all(
        g["in_prompt"] and g["gold_chars"] > 0 and g["has_answer_quotes_found_in_session_text"] > 0 for g in gold
    )
    empty = [p["session_id"] for p in per_session if p["empty"]]
    return {
        "qid": d2.question_id,
        "context_run": d2.context_run,
        "n_prompts": len(per_session),
        "n_extract_calls_saved": d2.n_extract_calls,
        "n_prompts_matches_saved_calls": len(per_session) == d2.n_extract_calls,
        "instruction_sha256_matches_saved": hashlib.sha256(EXTRACT_ONE_INSTR.encode("utf-8")).hexdigest()
        == d2.extract_prompt_sha256,
        "saved_all_none": d2.notes == NONE_NOTES and all(t <= NONE_TOKENS for t in d2.extract_tokens_out),
        "input_chars_total": sum(p["input_chars"] for p in per_session),
        "session_chars_total": sum(p["session_chars"] for p in per_session),
        "session_ids_in_prompt": pack_ids,
        "gold": gold,
        "gold_pack_status": info["gold_pack_status"],
        "gold_present": gold_present,
        "empty_session_ids": empty,
        "empty": bool(empty),
        "per_session": per_session,
    }


def v8_relabel(root: Path, d2_run: Path, rows: Sequence[D2Row]) -> dict:
    """Verify (from the saved configs) that D2's packs are A75 retrieval packs, not oracle packs."""
    import yaml

    contexts = sorted({r.context_run for r in rows})
    cfgs = {}
    for c in contexts:
        cfg = yaml.safe_load((root / c / "config.yaml").read_text(encoding="utf-8"))
        m = cfg.get("methods", {})
        cfgs[c] = {"arch": cfg.get("arch"), "context": m.get("context"), "rank": m.get("rank"), "k": m.get("k")}
    is_retrieval = all(v["context"] == "F-RETRIEVE" and str(v["arch"]).startswith("A75") for v in cfgs.values())
    return {
        "label": RELABEL,
        "d2_run": str(d2_run.relative_to(root)),
        "context_runs": cfgs,
        "ran_on_a75_retrieved_packs_not_oracle": is_retrieval,
        "statement": (
            f"D2 ran on A75 retrieved packs (k=10, hybrid RRF; context_run = A75 union61), not on oracle packs. "
            f"Ledger label: `{RELABEL}`; the run folder is not renamed."
        ),
    }


def run(root: Path = ROOT, qids: Sequence[str] = QIDS, d2_run: Path | None = None) -> dict:
    d2_run = d2_run or find_d2_run(root, qids)
    saved = {
        r["question_id"]: D2Row.model_validate(r)
        for r in _read_jsonl(d2_run / "predictions.jsonl")
        if r["question_id"] in qids
    }
    bench = {r["question_id"]: r for r in json.loads((root / BENCH).read_text(encoding="utf-8"))}
    logger.info("D2 run {} ; rebuilding {} qids from saved packs", d2_run.name, len(qids))
    per_qid = []
    for qid in qids:
        res = rebuild_qid(root, saved[qid], bench[qid])
        logger.info(
            "{}: {} prompts, input_chars={}, gold_present={}, empty={}",
            qid, res["n_prompts"], res["input_chars_total"], res["gold_present"], res["empty"],
        )
        per_qid.append(res)
    any_empty = any(r["empty"] for r in per_qid)
    gold_missing = [r["qid"] for r in per_qid if not r["gold_present"]]
    mismatch = [r["qid"] for r in per_qid if not (r["n_prompts_matches_saved_calls"] and r["instruction_sha256_matches_saved"])]
    relabel = v8_relabel(root, d2_run, list(saved.values()))
    if any_empty:
        verdict = "D2 INVALID: at least one extract prompt has empty session text (harness bug)"
    elif gold_missing or mismatch or not relabel["ran_on_a75_retrieved_packs_not_oracle"]:
        verdict = "NOT CONFIRMED: no empty text, but gold/alignment/relabel checks failed (see fields)"
    else:
        verdict = (
            "V7 PASS: no empty session text; every gold session is in the rebuilt prompts; "
            "D2 stays valid on this check (the all-NONE outputs were model replies to non-empty prompts)"
        )
    return {
        "check": "V7 D2 offline prompt rebuild + V8 relabel (s14 S1e)",
        "calls": 0,
        "d2_run": str(d2_run.relative_to(root)),
        "qids": list(qids),
        "any_empty": any_empty,
        "gold_missing_qids": gold_missing,
        "alignment_mismatch_qids": mismatch,
        "verdict": verdict,
        "v8": relabel,
        "per_qid": per_qid,
        "caveat": (
            "The original extract prompts were not stored; this rebuilds them with the same code from the same saved "
            "pack. Matching call count and instruction hash, plus the saved 3-token replies, support the rebuild; "
            "they cannot prove byte equality of each prompt."
        ),
    }


def render_md(res: dict) -> str:
    v8 = res["v8"]
    lines = [
        "# V7 D2 offline rebuild and V8 relabel (s14 S1e)",
        "",
        "0 LLM calls. Extract prompts rebuilt per packed session with `lme.s13_methods.extract_one_messages` from the saved A75 pack.",
        "",
        f"- D2 run: `{res['d2_run']}`",
        f"- **Verdict: {res['verdict']}**",
        "- Rule (methods V7): any empty session text means harness bug and D2 INVALID.",
        "",
        "## Per qid",
        "",
        "| qid | prompts (saved calls) | input chars (total) | session ids in prompt | gold session(s) in prompt | gold quote found | empty |",
        "|---|---|---:|---|---|---|---|",
    ]
    for r in res["per_qid"]:
        gold = ", ".join(f"{g['gold_session_id']}->{g['prompt_session_id']}" for g in r["gold"])
        found = ", ".join(f"{g['has_answer_quotes_found_in_session_text']}/{g['has_answer_quotes_total']}" for g in r["gold"])
        lines.append(
            f"| {r['qid']} | {r['n_prompts']} ({r['n_extract_calls_saved']}) | {r['input_chars_total']} | "
            f"{', '.join(r['session_ids_in_prompt'])} | {'yes' if r['gold_present'] else 'NO'}: {gold} | {found} | "
            f"{'YES' if r['empty'] else 'no'} |"
        )
    lines += [
        "",
        "Checks on the rebuild: prompt count equals saved `n_extract_calls`, instruction sha256 equals the saved "
        "`extract_prompt_sha256`, saved notes are `(no relevant notes were extracted)` with 3-token replies:",
        "",
    ]
    for r in res["per_qid"]:
        lines.append(
            f"- {r['qid']}: count match {r['n_prompts_matches_saved_calls']}, instruction hash match "
            f"{r['instruction_sha256_matches_saved']}, saved all-NONE {r['saved_all_none']}, gold pack status {r['gold_pack_status']}"
        )
    lines += [
        "",
        "## V8 relabel",
        "",
        f"- {v8['statement']}",
        f"- Verified from saved config: `ran_on_a75_retrieved_packs_not_oracle` = {v8['ran_on_a75_retrieved_packs_not_oracle']} ({v8['context_runs']}).",
        "",
        "## Caveat",
        "",
        res["caveat"],
    ]
    return "\n".join(lines) + "\n"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", type=Path, default=ROOT)
    args = ap.parse_args()
    res = run(args.root)
    out_json, out_md = args.root / OUT_JSON.relative_to(ROOT), args.root / OUT_MD.relative_to(ROOT)
    out_json.parent.mkdir(parents=True, exist_ok=True)
    out_json.write_text(json.dumps(res, indent=2), encoding="utf-8")
    out_md.write_text(render_md(res), encoding="utf-8")
    logger.info("verdict: {}", res["verdict"])
    logger.info("wrote {} and {}", out_json, out_md)


if __name__ == "__main__":
    main()
