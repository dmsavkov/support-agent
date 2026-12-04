#!/usr/bin/env python3
"""s14 X1/X2 extraction stage (methods.md section 4): per-session, question-conditioned fact extraction on a saved pack.

  python3 scripts/s14_extract_run.py --variant X1 --pack-run results/lme/S14-PACK-A75-M__union61/<ts> \
      --history data/bench/m_union61.json --set-name dev_x30 --set-status diagnostic --qids-file sets/dev_x30.json

What it does (plan.md section 7, "X-methods"; X5 level 1 = one session per call):
1. split each question's `<memory>` into its packed sessions (`[id=<sid> | <date>]` headers),
2. one ERN call per session with the X1 prompt (X2 appends the one-row-per-item suffix), quote check and NONE re-ask in
   code (`lme/s14_extract.py`),
3. write a *notes pack* (`prompts.md` + `predictions.jsonl`, same layout as `scripts/s14_pack_builder.py`) whose
   `<memory>` holds the surviving facts, so the composer + judge run through the unchanged `scripts/s14_replay.py run`
   (`--pack-run <this folder>`); extraction and composition therefore have separate ledger rows and separate logs,
4. log extraction recall against gold evidence turns (`has_answer`) from the history file.

Recall definition (documented because it is a judgement call): a gold evidence turn that sits in a *packed* session is
covered when a valid quote and the turn text contain one another (quotes shorter than 15 characters never count, so a
fragment such as "yes" cannot cover a turn). Gold turns in sessions the pack did not retrieve are reported separately as
`gold_turns_not_packed`; they are a retrieval miss and are excluded from extraction recall.

The extractor is always ERN (`fallbacks=[]`, served-model check as in the replay script).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import re
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

from loguru import logger

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from analysis.s10.prompts_extract import load_memories  # noqa: E402
from lme import leak_guard as lg  # noqa: E402
from lme import s14_budget  # noqa: E402
from lme.budget_day import add_calls, day_file  # noqa: E402
from lme.llm import BudgetExhausted, LLMCallError  # noqa: E402
from lme.prompts import SYSTEM_READER_V1  # noqa: E402
from lme.s14_extract import REASK_PROMPT, X1_PROMPT, X2_SUFFIX, Fact, _norm, process_session  # noqa: E402
from lme.s14_log import enter_s14_mode, write_calls_jsonl  # noqa: E402
from scripts import s14_replay as rp  # noqa: E402

HEADER = re.compile(r"^\[id=(?P<sid>[^\s|\]]+) \| (?P<date>[^\]]*)\]$", re.MULTILINE)
EXTRACT_MAX_TOKENS = 1500
# Empirically ~1.7–1.9 usable extract calls/session on X1 (NONE re-asks). 1.15 under-budgeted Day4 resume
# (BudgetExhausted at 25/30 with cap 171). Pad to 2.0 so a resume finishes without mid-arm cap stops.
CALLS_PER_SESSION = 2.0
MIN_QUOTE_CHARS = 15
LONG_SESSION_CHARS = 250_000


def split_sessions(memory: str) -> list[tuple[str, str, str]]:
    """(session_id, date_label, text) per packed session, in pack order. Header lines only start a session at line start."""
    marks = list(HEADER.finditer(memory))
    out = []
    for i, m in enumerate(marks):
        end = marks[i + 1].start() if i + 1 < len(marks) else len(memory)
        out.append((m.group("sid"), m.group("date"), memory[m.end() : end].strip("\n")))
    return out


def gold_turns(history_row: dict, orig_ids_in_pack: set[str]) -> tuple[list[str], int]:
    """(gold turn texts inside packed sessions, count of gold turns in sessions the pack did not carry)."""
    packed, missing = [], 0
    for sid, turns in zip(history_row["haystack_session_ids"], history_row["haystack_sessions"]):
        for t in turns:
            if t.get("has_answer"):
                if sid in orig_ids_in_pack:
                    packed.append(t["content"])
                else:
                    missing += 1
    return packed, missing


def turn_covered(turn: str, quotes: list[str]) -> bool:
    nt = _norm(turn)
    return any(len(q) >= MIN_QUOTE_CHARS and (q in nt or nt in q) for q in (_norm(x) for x in quotes))


def render_notes(per_session: list[tuple[str, str, list[Fact]]]) -> str:
    blocks = []
    for sid, date, facts in per_session:
        if not facts:
            continue
        lines = [f"[id={sid} | {date}]"]
        lines += [f'- {f.item}: {f.value} (date {f.date or "unknown"}) | quote: "{f.quote}"' for f in facts]
        blocks.append("\n".join(lines))
    return "\n\n".join(blocks) if blocks else "(no facts extracted)"


def _session_prompt(variant: str, question: str, qdate: str, sid: str, sdate: str, text: str) -> str:
    base = X1_PROMPT.format(question=question, question_date=qdate, session_id=sid, session_date=sdate, session_text=text)
    return base + (X2_SUFFIX if variant == "X2" else "")


def run(args: argparse.Namespace) -> dict:
    pack_run = Path(args.pack_run)
    preds = rp._load_preds(pack_run)
    mems = load_memories(pack_run, set(preds))
    history = {r["question_id"]: r for r in json.loads(Path(args.history).read_text(encoding="utf-8"))}
    qids = json.loads(Path(args.qids_file).read_text(encoding="utf-8")) if args.qids_file else list(preds)
    todo = [q for q in qids if q in preds]
    if args.limit:
        todo = todo[: args.limit]
    held = lg.ban_sets()["heldout110"]
    if any(q in held for q in todo):
        raise SystemExit("held-out qids refused (never read)")
    if args.set_name.startswith("fresh"):
        lg.require_guard("fresh_v2" if args.set_name.startswith("fresh_v2") else args.set_name, todo)
    n_sessions = sum(len(split_sessions(mems[q])) for q in todo if q in mems)
    est = math.ceil(n_sessions * CALLS_PER_SESSION)
    arm_label = f"S14-ERN-{args.variant}EXTRACT"
    run_id = f"{arm_label}__{args.set_name}__rep{args.replicate}"
    ns = f"s14-{arm_label}-rep{args.replicate}-{args.set_name}"
    prompt_sha = hashlib.sha256((X1_PROMPT + (X2_SUFFIX if args.variant == "X2" else "") + REASK_PROMPT).encode()).hexdigest()
    ts = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    out = Path(args.resume) if args.resume else ROOT / "results/lme" / f"S14-{args.variant}-NOTES-ERN__{args.set_name}__rep{args.replicate}" / ts
    done: dict[str, dict] = {}
    if args.resume and (out / "notes.jsonl").exists():
        for line in (out / "notes.jsonl").read_text(encoding="utf-8").splitlines():
            if line.strip():
                row = json.loads(line)
                done[row["qid"]] = row
    est_left = math.ceil(sum(len(split_sessions(mems[q])) for q in todo if q not in done and q in mems) * CALLS_PER_SESSION)
    logger.info("{}: {} questions, {} sessions, estimate {} requests ({} left)", run_id, len(todo), n_sessions, est, est_left)
    if not args.fake:
        if os.environ.get("LME_REPLAY") == "1":
            raise SystemExit("LME_REPLAY=1: scored s14 runs must hit the live model")
        if rp._dirty_tracked():
            raise SystemExit("real run refused: tracked files are modified (commit first)")
        s14_budget.check(ROOT, run_id, est_left, remote=s14_budget.remote_used())
    out.mkdir(parents=True, exist_ok=True)
    enter_s14_mode()
    llm = rp._make_llm(args.fake, est_left, ns)
    notes_path, extract_path = out / "notes.jsonl", out / "extract.jsonl"
    status, stop_reason = "success", None
    t0 = time.perf_counter()
    with notes_path.open("a", encoding="utf-8") as nfh, extract_path.open("a", encoding="utf-8") as efh:
        for qid in todo:
            if qid in done:
                continue
            if qid not in mems or qid not in history:
                logger.error("MISSING memory or history for {}", qid)
                status = "missing_context"
                continue
            if not args.fake and (llm.budget.attempts - llm.budget.attempts_429) > rp.ATTEMPTS_CAP_FACTOR * est_left:
                logger.error("{}: non-429 attempts passed {}x the estimate; stopping", arm_label, rp.ATTEMPTS_CAP_FACTOR)
                status, stop_reason = "quota_stopped", "attempts_cap"
                break
            if not args.fake and len(done) and len(done) % 5 == 0:
                # Shrink estimate to qids still ahead — a stale start-of-arm est_left false-stops
                # resumes when parallel arms (or earlier qids) already spent into the soft day.
                remain_est = math.ceil(
                    sum(len(split_sessions(mems[q])) for q in todo if q not in done and q in mems) * CALLS_PER_SESSION
                )
                try:
                    s14_budget.check(ROOT, run_id, remain_est, remote=s14_budget.remote_used())
                except RuntimeError as exc:
                    logger.error("{}: mid-arm budget check refused: {}", arm_label, exc)
                    status, stop_reason = "quota_stopped", "mid_arm_budget_check"
                    break
            pred = preds[qid]
            question, qdate = pred["question"], pred.get("question_date") or ""
            sessions = split_sessions(mems[qid])
            llm.tag = {"arm": arm_label, "qid": qid, "step": 0}
            before, b_att, b_429 = llm.budget.real_calls, llm.budget.attempts, llm.budget.attempts_429
            per_session, logs, dropped, reasks, nones, parse_fail = [], [], 0, 0, 0, 0
            try:
                for sid, sdate, text in sessions:
                    prompt = _session_prompt(args.variant, question, qdate, sid, sdate, text)

                    def call(p: str) -> str:
                        res = llm.chat(
                            [{"role": "system", "content": SYSTEM_READER_V1}, {"role": "user", "content": p}],
                            model=rp.ERN_ID, max_tokens=EXTRACT_MAX_TOKENS, role="extract", temperature=0, fallbacks=[],
                            prompt_version=f"s14-{args.variant.lower()}", setting=ns,
                            timeout_s=rp.LONG_READ_TIMEOUT_S if len(p) > LONG_SESSION_CHARS else None,
                        )
                        if not args.fake and not rp.served_ok("ERN", res.model):
                            raise rp.InvalidModel(f"{qid}: extractor served by {res.model!r}")
                        return res.text

                    first = call(prompt)
                    r = process_session(
                        qid=qid, session_id=sid, session_text=text, first_output=first, entity=question,
                        reask=call, prompt=prompt,
                    )
                    per_session.append((sid, sdate, r.facts))
                    logs.append(r.log)
                    dropped += r.dropped_quotes
                    reasks += r.reasks
                    nones += int(r.accepted_none)
                    parse_fail += int(r.parse_failed)
            except (LLMCallError, rp.InvalidModel, BudgetExhausted) as exc:
                logger.error("{} {}: {}", arm_label, qid, exc)
                status = "INVALID_MODEL" if isinstance(exc, rp.InvalidModel) else "quota_stopped" if isinstance(exc, BudgetExhausted) else "infra_error"
                stop_reason = "extract_call_error"
                rp._flush_events(llm, out, run_id)
                if not args.fake:
                    n = llm.budget.real_calls - before
                    add_calls(day_file(ROOT, {"day_file": s14_budget.DAY_FILE}), n)
                    s14_budget.record_attempts(ROOT, arm=arm_label, qid=qid, attempts=llm.budget.attempts - b_att,
                                               attempts_429=llm.budget.attempts_429 - b_429, usable=n)
                break
            remap, orig = pred.get("reader_context_ids_remapped") or [], pred.get("reader_context_ids") or []
            packed_orig = set(orig)
            gt, gt_missing = gold_turns(history[qid], packed_orig)
            quotes = [f.quote for _sid, _d, fs in per_session for f in fs]
            covered = sum(turn_covered(t, quotes) for t in gt)
            valid = sum(len(fs) for _s, _d, fs in per_session)
            n_calls = llm.budget.real_calls - before
            rec = {
                "qid": qid, "n_sessions": len(sessions), "n_facts": valid, "dropped_quotes": dropped, "reasks": reasks,
                "accepted_none": nones, "parse_failed": parse_fail, "gold_turns_packed": len(gt), "gold_turns_covered": covered,
                "gold_turns_not_packed": gt_missing, "real_calls": n_calls, "memory": render_notes(per_session),
                "session_map": dict(zip(remap, orig)),
            }
            nfh.write(json.dumps(rec, ensure_ascii=False) + "\n")
            nfh.flush()
            for lg_row in logs:
                efh.write(lg_row.model_dump_json() + "\n")
            efh.flush()
            done[qid] = rec
            rp._flush_events(llm, out, run_id)
            logger.info("{} {} facts={} dropped={} recall={}/{} real={}", arm_label, qid, valid, dropped, covered, len(gt), n_calls)
            if not args.fake:
                add_calls(day_file(ROOT, {"day_file": s14_budget.DAY_FILE}), n_calls)
                s14_budget.record_attempts(ROOT, arm=arm_label, qid=qid, attempts=llm.budget.attempts - b_att,
                                           attempts_429=llm.budget.attempts_429 - b_429, usable=n_calls)
    write_notes_pack(out, todo, done, preds, args, pack_run)
    rows = [done[q] for q in todo if q in done]
    tot = {k: sum(r[k] for r in rows) for k in ("n_sessions", "n_facts", "dropped_quotes", "reasks", "accepted_none",
                                                "parse_failed", "gold_turns_packed", "gold_turns_covered", "gold_turns_not_packed", "real_calls")}
    metrics = {
        "run_id": run_id, "status": status, "n": len(rows), **tot,
        "extraction_recall": round(tot["gold_turns_covered"] / tot["gold_turns_packed"], 4) if tot["gold_turns_packed"] else None,
        "quote_valid_rate": round(tot["n_facts"] / (tot["n_facts"] + tot["dropped_quotes"]), 4) if tot["n_facts"] + tot["dropped_quotes"] else None,
        "prompt_sha256": prompt_sha, "wall_s": round(time.perf_counter() - t0, 1), "stop_reason": stop_reason, "fake": args.fake,
    }
    # Sessions that returned no valid fact (accepted NONE or all quotes dropped) over all packed sessions.
    metrics["empty_session_rate"] = round(_empty_sessions(out) / (tot["n_sessions"] or 1), 4)
    (out / "extract-metrics.json").write_text(json.dumps(metrics, indent=2) + "\n", encoding="utf-8")
    logger.info("done {}", metrics)
    if status == "INVALID_MODEL":
        raise SystemExit(2)
    if status == "quota_stopped":
        raise SystemExit(3)
    if status != "success":
        raise SystemExit(4)
    return {"out": str(out), "metrics": metrics}


def _empty_sessions(out: Path) -> int:
    p = out / "extract.jsonl"
    if not p.exists():
        return 0
    return sum(1 for line in p.read_text(encoding="utf-8").splitlines() if line.strip() and not json.loads(line)["rows"])


def write_notes_pack(out: Path, todo: list[str], done: dict[str, dict], preds: dict[str, dict], args, pack_run: Path) -> None:
    """Notes pack for `s14_replay.py run --pack-run`: same layout as the 0-call pack builder."""
    chunks = ["# Reader prompts\n", "System prompt:\n", SYSTEM_READER_V1, ""]
    # Chunk resumes pass a partial todo; still emit every completed note so compose sees full prompts.md.
    ordered = list(todo) + [q for q in done if q not in todo]
    with (out / "predictions.jsonl").open("w", encoding="utf-8") as fh:
        for qid in ordered:
            if qid not in done or qid not in preds:
                continue
            chunks.append(f"## {qid}\n\n<memory>\n{done[qid]['memory']}\n</memory>\n")
            fh.write(json.dumps({**preds[qid], "gold_pack_status": preds[qid].get("gold_pack_status"), "extract_variant": args.variant}, ensure_ascii=False) + "\n")
    (out / "prompts.md").write_text("\n".join(chunks), encoding="utf-8")
    manifest = {
        "arch": f"S14-{args.variant}-NOTES-ERN", "set": args.set_name, "mode": "pack-only", "pack_mode": "notes",
        "source_pack": str(pack_run), "n": len(done), "real_calls": sum(r["real_calls"] for r in done.values()),
        "prompts_sha256": hashlib.sha256((out / "prompts.md").read_bytes()).hexdigest(),
    }
    (out / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--variant", choices=("X1", "X2"), default="X1")
    ap.add_argument("--pack-run", required=True)
    ap.add_argument("--history", required=True, help="raw history json with has_answer turns (data/bench/*.json)")
    ap.add_argument("--set-name", required=True)
    ap.add_argument("--set-status", choices=("clean", "selected", "diagnostic", "retired"), required=True)
    ap.add_argument("--qids-file")
    ap.add_argument("--limit", type=int)
    ap.add_argument("--replicate", type=int, default=1)
    ap.add_argument("--resume")
    ap.add_argument("--fake", action="store_true")
    run(ap.parse_args())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
