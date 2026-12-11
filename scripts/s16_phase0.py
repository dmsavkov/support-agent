#!/usr/bin/env python3
"""s16 Phase 0 — zero-call groundwork (position, exposure, agent relabel, cost, judge sheet)."""

from __future__ import annotations

import hashlib
import json
import random
import re
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "spec/stages/s16-presentation/checks"
ART = ROOT / "spec/stages/s16-presentation/artifacts"
RESULTS = ROOT / "results/lme"
HELD_OUT = set(json.loads((ROOT / "sets/confirm150.json").read_text())) - set(
    json.loads((ROOT / "sets/val40.json").read_text())
)


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def latest_session(run_dir: Path) -> Path | None:
    if not run_dir.is_dir():
        return None
    sessions = sorted([p for p in run_dir.iterdir() if p.is_dir()], reverse=True)
    return sessions[0] if sessions else None


def iter_runs():
    for d in sorted(RESULTS.iterdir()):
        if not d.is_dir():
            continue
        sess = latest_session(d)
        if sess and (sess / "manifest.json").exists():
            yield d.name, sess


def needed_qids() -> set[str]:
    need: set[str] = set()
    for p in RESULTS.glob("S14-PACK-*/**/predictions.jsonl"):
        for line in p.read_text().splitlines():
            if line.strip():
                need.add(json.loads(line)["question_id"])
    for p in RESULTS.glob("S15-PACK-*/**/predictions.jsonl"):
        for line in p.read_text().splitlines():
            if line.strip():
                need.add(json.loads(line)["question_id"])
    return need


def load_dataset_index() -> dict[str, dict]:
    """qid -> row for needed S + M ids (M overwrites on collision)."""
    import ijson

    need = needed_qids()
    idx: dict[str, dict] = {}
    s_path = ROOT / "data/longmemeval_s_cleaned.json"
    if s_path.exists():
        print(f"loading S for {len(need)} needed ids…")
        for row in load_json(s_path):
            if row["question_id"] in need:
                idx[row["question_id"]] = row
    m_path = ROOT / "data/longmemeval_m_cleaned.json"
    if m_path.exists():
        print("streaming M…")
        with m_path.open("rb") as fh:
            for row in ijson.items(fh, "item"):
                qid = row.get("question_id")
                if qid in need:
                    idx[qid] = row
                    if len([q for q in idx if q in need]) >= len(need):
                        # may still miss some S-only; don't break early
                        pass
        print(f"index size {len(idx)}")
    return idx


def answer_turn_offsets(row: dict) -> list[tuple[str, int, str]]:
    """(session_id, turn_index, content_prefix) for has_answer turns."""
    out = []
    ids = row["haystack_session_ids"]
    sessions = row["haystack_sessions"]
    for sid in row.get("answer_session_ids") or []:
        if sid not in ids:
            continue
        i = ids.index(sid)
        for ti, turn in enumerate(sessions[i]):
            if turn.get("has_answer"):
                out.append((sid, ti, (turn.get("content") or "")[:80]))
    return out


def parse_prompts_by_qid(prompts_path: Path) -> dict[str, str]:
    if not prompts_path.exists():
        return {}
    text = prompts_path.read_text(encoding="utf-8")
    parts = re.split(r"^## ([^\n]+)\n", text, flags=re.M)
    # parts[0]=preamble, then qid, body, qid, body...
    out = {}
    for i in range(1, len(parts), 2):
        qid = parts[i].strip()
        body = parts[i + 1] if i + 1 < len(parts) else ""
        out[qid] = body
    return out


def char_offset_of_answer(prompt_body: str, content_prefix: str) -> int | None:
    if not content_prefix or not prompt_body:
        return None
    # try exact then stripped
    for needle in (content_prefix, content_prefix.strip(), content_prefix[:40]):
        if needle and needle in prompt_body:
            return prompt_body.index(needle)
    return None


# ---------- A. position audit ----------


def position_audit(index: dict[str, dict]) -> dict:
    """Join pack predictions with scored NEM reader runs that cite those packs."""
    # map pack_run stem -> pack predictions + prompts
    packs = {}
    for name, sess in iter_runs():
        if not name.startswith("S14-PACK-") and not name.startswith("S15-PACK-"):
            continue
        pred_path = sess / "predictions.jsonl"
        if not pred_path.exists():
            continue
        preds = {
            json.loads(l)["question_id"]: json.loads(l)
            for l in pred_path.read_text().splitlines()
            if l.strip()
        }
        packs[str(sess)] = {
            "run_id": name,
            "preds": preds,
            "prompts": parse_prompts_by_qid(sess / "prompts.md"),
            "setting": next(iter(preds.values())).get("setting") if preds else None,
        }

    # scored NEM runs with pack_run field
    rows_out = []
    for name, sess in iter_runs():
        if "NEM" not in name and not name.startswith("S13-"):
            continue
        pred_path = sess / "predictions.jsonl"
        if not pred_path.exists():
            continue
        for line in pred_path.read_text().splitlines():
            if not line.strip():
                continue
            pr = json.loads(line)
            qid = pr.get("question_id")
            if not qid or qid in HELD_OUT:
                continue
            pack_run = pr.get("pack_run") or pr.get("context_run")
            # resolve pack
            pack = None
            if pack_run:
                # pack_run may be absolute or relative path
                p = Path(str(pack_run))
                if not p.is_absolute():
                    p = ROOT / p
                key = str(p.resolve()) if p.exists() else None
                if key and key in packs:
                    pack = packs[key]
                else:
                    # match by run folder name
                    for k, v in packs.items():
                        if v["run_id"] in str(pack_run) or Path(k).parent.name in str(pack_run):
                            pack = v
                            break
            if pack is None:
                continue
            pk = pack["preds"].get(qid)
            if not pk:
                continue
            status = pk.get("gold_pack_status")
            ctx = pk.get("reader_context_ids") or []
            evidence = pk.get("evidence_ids") or []
            ranks = []
            for eid in evidence:
                if eid in ctx:
                    ranks.append(ctx.index(eid) + 1)  # 1-based
            setting = pk.get("setting") or pack.get("setting") or "?"
            # answer turn offset
            offsets = []
            row = index.get(qid)
            if row:
                for sid, ti, prefix in answer_turn_offsets(row):
                    body = pack["prompts"].get(qid, "")
                    off = char_offset_of_answer(body, prefix)
                    offsets.append({"session_id": sid, "turn_index": ti, "char_offset": off})
            rows_out.append(
                {
                    "run_id": name,
                    "session": sess.name,
                    "qid": qid,
                    "setting": setting,
                    "question_type": pr.get("question_type") or pk.get("question_type"),
                    "correct": bool(pr.get("correct")),
                    "gold_pack_status": status,
                    "gold_ranks": ranks,
                    "min_gold_rank": min(ranks) if ranks else None,
                    "max_gold_rank": max(ranks) if ranks else None,
                    "n_context": len(ctx),
                    "answer_turn_offsets": offsets,
                    "min_answer_char_offset": min(
                        (o["char_offset"] for o in offsets if o["char_offset"] is not None),
                        default=None,
                    ),
                }
            )

    # summarize ALL-gold wrongs
    def summarize(subset):
        all_gold = [r for r in subset if r["gold_pack_status"] == "ALL"]
        wrong = [r for r in all_gold if not r["correct"]]
        right = [r for r in all_gold if r["correct"]]

        def mean(xs):
            xs = [x for x in xs if x is not None]
            return sum(xs) / len(xs) if xs else None

        return {
            "n_all_gold": len(all_gold),
            "n_wrong": len(wrong),
            "n_right": len(right),
            "mean_min_gold_rank_wrong": mean([r["min_gold_rank"] for r in wrong]),
            "mean_min_gold_rank_right": mean([r["min_gold_rank"] for r in right]),
            "mean_answer_offset_wrong": mean([r["min_answer_char_offset"] for r in wrong]),
            "mean_answer_offset_right": mean([r["min_answer_char_offset"] for r in right]),
        }

    by_setting = {
        "S": summarize([r for r in rows_out if r["setting"] == "s"]),
        "M": summarize([r for r in rows_out if r["setting"] == "m"]),
        "all": summarize(rows_out),
    }
    return {"n_rows": len(rows_out), "by_setting": by_setting, "rows_sample_n": min(20, len(rows_out))}


# ---------- B. fresh exposure ----------


def fresh_exposure() -> list[dict]:
    rows = []
    for name, sess in iter_runs():
        if "fresh_v1" not in name and "fresh_v2" not in name and "fresh40" not in name:
            continue
        man = load_json(sess / "manifest.json")
        met = load_json(sess / "metrics.json") if (sess / "metrics.json").exists() else {}
        ts = man.get("sessions", [{}])[-1].get("ts") if isinstance(man.get("sessions"), list) else sess.name
        start = None
        if isinstance(man.get("sessions"), list) and man["sessions"]:
            start = man["sessions"][-1].get("start")
        rows.append(
            {
                "run_id": name,
                "session": sess.name,
                "start": start or ts,
                "status": man.get("status") or met.get("status"),
                "n": met.get("n") or man.get("n"),
                "n_correct": met.get("n_correct"),
                "set": man.get("set"),
                "model": man.get("model_label") or man.get("arch"),
                "prompt": man.get("prompt"),
            }
        )
    rows.sort(key=lambda r: r.get("start") or "")
    return rows


# ---------- C. agent relabel ----------


def agent_relabel() -> dict:
    out = {}
    for label, pattern in [
        ("G0", "S14-G0-NEM__union61_g0_full30__rep1"),
        ("G3", "S14-G3-NEM__union61_g3_full30__rep1"),
    ]:
        runs = [p for p in RESULTS.glob(pattern) if p.is_dir()]
        if not runs:
            # fallback any full30
            runs = [p for p in RESULTS.glob(f"S14-{label}-NEM__*full30*") if p.is_dir()]
        if not runs:
            out[label] = {"error": "run not found"}
            continue
        sess = latest_session(runs[0])
        preds = [
            json.loads(l)
            for l in (sess / "predictions.jsonl").read_text().splitlines()
            if l.strip()
        ]
        # gold remapped ids: from opened∩evidence on correct, or pack
        # Use evidence_session_ids from gold via pack if needed — predictions may store gold opens
        buckets = Counter()
        detail = []
        for pr in preds:
            qid = pr["question_id"]
            opened = set(pr.get("opened") or [])
            cited = set(pr.get("evidence_session_ids") or [])
            correct = bool(pr.get("correct"))
            # gold sessions: from steps that should have been opened — use pack gold remapped
            # Heuristic: gold = evidence on correct answers OR intersection with known gold from pack
            gold = set()
            # Prefer explicit gold field
            if pr.get("gold_session_ids"):
                gold = set(pr["gold_session_ids"])
            else:
                # recover from A72 pack remapped evidence
                pack = latest_session(RESULTS / "S14-PACK-A72-M__union61")
                if pack:
                    for line in (pack / "predictions.jsonl").read_text().splitlines():
                        pk = json.loads(line)
                        if pk["question_id"] == qid:
                            # map evidence original -> remapped by zip
                            orig = pk.get("evidence_ids") or []
                            remap = pk.get("reader_context_ids_remapped") or []
                            ctx = pk.get("reader_context_ids") or []
                            for o in orig:
                                if o in ctx:
                                    gold.add(remap[ctx.index(o)])
                            break
            if not gold and cited:
                # last resort: treat cited as candidate only when correct
                gold = set(cited) if correct else set()

            opened_gold = bool(gold & opened)
            cited_gold = bool(gold & cited)
            if correct:
                bucket = "correct"
            elif not opened_gold:
                bucket = "never_opened_gold"
            elif opened_gold and not cited_gold:
                bucket = "opened_not_cited"
            else:
                bucket = "opened_cited_still_wrong"
            buckets[bucket] += 1
            detail.append(
                {
                    "qid": qid,
                    "correct": correct,
                    "bucket": bucket,
                    "opened": sorted(opened),
                    "cited": sorted(cited),
                    "gold": sorted(gold),
                }
            )
        out[label] = {"run": str(sess), "counts": dict(buckets), "n": len(preds), "detail": detail}
    return out


# ---------- D. cost scope ----------


def cost_scope() -> list[dict]:
    families = defaultdict(list)
    for name, sess in iter_runs():
        met_path = sess / "metrics.json"
        pred_path = sess / "predictions.jsonl"
        if not met_path.exists() or not pred_path.exists():
            continue
        met = load_json(met_path)
        preds = [json.loads(l) for l in pred_path.read_text().splitlines() if l.strip()]
        if not preds:
            continue
        # family key
        fam = name.split("__")[0]
        def as_int(v) -> int:
            if v is None:
                return 0
            if isinstance(v, dict):
                return int(v.get("total") or v.get("prompt") or v.get("completion") or 0)
            try:
                return int(v)
            except (TypeError, ValueError):
                return 0

        tin = sum(as_int(p.get("tokens_in")) for p in preds)
        tout = sum(as_int(p.get("tokens_out")) for p in preds)
        tr = sum(as_int(p.get("reasoning_tokens")) for p in preds)
        calls = as_int(met.get("real_calls")) or sum(as_int(p.get("real_calls")) for p in preds)
        n = int(met.get("n") or len(preds))
        families[fam].append(
            {
                "run_id": name,
                "n": n,
                "real_calls": calls,
                "tokens_in": tin,
                "tokens_out": tout,
                "reasoning_tokens": tr,
                "calls_per_q": calls / n if n else None,
                "tok_in_per_q": tin / n if n else None,
                "tok_out_per_q": tout / n if n else None,
                "scope": "reader_total_usable_calls_and_tokens",
            }
        )
    # aggregate per family (mean across runs)
    summary = []
    for fam, runs in sorted(families.items()):
        n_runs = len(runs)
        summary.append(
            {
                "family": fam,
                "n_runs": n_runs,
                "mean_calls_per_q": sum(r["calls_per_q"] or 0 for r in runs) / n_runs,
                "mean_tok_in_per_q": sum(r["tok_in_per_q"] or 0 for r in runs) / n_runs,
                "mean_tok_out_per_q": sum(r["tok_out_per_q"] or 0 for r in runs) / n_runs,
                "scope": "reader_total; attempts may exceed usable (see real_calls)",
                "example_run": runs[0]["run_id"],
            }
        )
    return summary


# ---------- E. judge sheet ----------


def judge_sheet() -> str:
    """10 items: 5 correct, 5 wrong; mix arms; include TEMP flips; hide judge label in sheet."""
    rng = random.Random(20261211)
    candidates = {"correct": [], "wrong": []}
    # prefer TEMP/CUR union61 and fresh
    prefer = []
    for name, sess in iter_runs():
        if "NEM" not in name and not name.startswith("S13-TEMP") and not name.startswith("S13-CUR"):
            continue
        if "TEMP" not in name and "CUR" not in name:
            continue
        pred_path = sess / "predictions.jsonl"
        if not pred_path.exists():
            continue
        for line in pred_path.read_text().splitlines():
            if not line.strip():
                continue
            pr = json.loads(line)
            if pr.get("question_id") in HELD_OUT:
                continue
            if "judge_label" not in pr and "correct" not in pr:
                continue
            item = {
                "run_id": name,
                "qid": pr["question_id"],
                "question": pr.get("question"),
                "gold": pr.get("gold"),
                "answer": pr.get("answer"),
                "correct": bool(pr.get("correct")),
                "question_type": pr.get("question_type"),
            }
            prefer.append(item)
    # TEMP flips: qids where CUR wrong TEMP right on same set if detectable
    by_key = defaultdict(dict)
    for it in prefer:
        key = (it["qid"], "TEMP" if "TEMP" in it["run_id"] else "CUR" if "CUR" in it["run_id"] else "?")
        # coarsen run
        arm = "TEMP" if "TEMP" in it["run_id"] else ("CUR" if "CUR" in it["run_id"] else None)
        if not arm:
            continue
        by_key[it["qid"]][arm] = it
    flips = []
    for qid, arms in by_key.items():
        if arms.get("CUR") and arms.get("TEMP"):
            if (not arms["CUR"]["correct"]) and arms["TEMP"]["correct"]:
                flips.append(arms["TEMP"])
    rng.shuffle(flips)
    chosen = []
    # take up to 3 flips into the sheet
    for it in flips[:3]:
        chosen.append({**it, "note": "TEMP flip vs CUR"})
    # fill correct/wrong
    pool_c = [it for it in prefer if it["correct"] and it["qid"] not in {c["qid"] for c in chosen}]
    pool_w = [it for it in prefer if (not it["correct"]) and it["qid"] not in {c["qid"] for c in chosen}]
    rng.shuffle(pool_c)
    rng.shuffle(pool_w)
    need_c = 5 - sum(1 for c in chosen if c["correct"])
    need_w = 5 - sum(1 for c in chosen if not c["correct"])
    chosen.extend(pool_c[: max(0, need_c)])
    chosen.extend(pool_w[: max(0, need_w)])
    # pad if short
    while len(chosen) < 10 and (pool_c or pool_w):
        if len([c for c in chosen if c["correct"]]) < 5 and pool_c:
            chosen.append(pool_c.pop())
        elif pool_w:
            chosen.append(pool_w.pop())
        else:
            break
    rng.shuffle(chosen)
    chosen = chosen[:10]

    # hidden key file for Dmitry after labeling
    key = [{"qid": c["qid"], "run_id": c["run_id"], "correct": c["correct"]} for c in chosen]
    (ART / "judge-sheet-dmitry.key.json").write_text(json.dumps(key, indent=2) + "\n", encoding="utf-8")

    lines = [
        "# Human judge sample (Dmitry)",
        "",
        "Label each item **correct** or **wrong** relative to the gold answer (LongMemEval sense).",
        "Do not look up model/judge labels. Return a list of `qid → your label`.",
        "",
    ]
    for i, c in enumerate(chosen, 1):
        lines += [
            f"## Item {i}",
            f"- qid: `{c['qid']}`",
            f"- type: {c.get('question_type')}",
            f"- arm (context only): `{c['run_id']}`",
            f"- question: {c.get('question')}",
            f"- gold answer: {c.get('gold')}",
            f"- model answer: {c.get('answer')}",
            "- your label: _(correct / wrong)_",
            "",
        ]
    return "\n".join(lines)


def write_md_position(data: dict) -> str:
    lines = [
        "# Phase 0 — turn-level position audit (0 calls)",
        "",
        f"Joined **{data['n_rows']}** scored NEM/S13 prediction rows to pack runs with `gold_pack_status` and context ids.",
        "Gold rank = 1-based index of evidence session in `reader_context_ids`. "
        "Answer-turn char offset = position of `has_answer` turn content inside the pack `prompts.md` body.",
        "",
        "## ALL-gold: wrong vs right (mean min gold rank / answer offset)",
        "",
        "| setting | n ALL-gold | wrong | mean min-rank wrong | mean min-rank right | mean ans-offset wrong | mean ans-offset right |",
        "|---------|----------:|------:|--------------------:|--------------------:|----------------------:|----------------------:|",
    ]
    for setting, s in data["by_setting"].items():
        lines.append(
            f"| {setting} | {s['n_all_gold']} | {s['n_wrong']} | "
            f"{s['mean_min_gold_rank_wrong']!s} | {s['mean_min_gold_rank_right']!s} | "
            f"{s['mean_answer_offset_wrong']!s} | {s['mean_answer_offset_right']!s} |"
        )
    lines += [
        "",
        "**Read:** if wrongs have higher mean min-rank or later answer offsets than rights, deeper/later gold tracks errors.",
        "S and M reported separately as required.",
        "",
        "JSON: `p0-position-audit.json`.",
        "",
    ]
    return "\n".join(lines)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    ART.mkdir(parents=True, exist_ok=True)
    index = load_dataset_index()
    print("position audit…")
    pos = position_audit(index)
    (OUT / "p0-position-audit.json").write_text(json.dumps(pos, indent=2, default=str) + "\n", encoding="utf-8")
    (OUT / "p0-position-audit.md").write_text(write_md_position(pos), encoding="utf-8")

    print("fresh exposure…")
    exp = fresh_exposure()
    (OUT / "p0-fresh-exposure.json").write_text(json.dumps(exp, indent=2) + "\n", encoding="utf-8")
    lines = [
        "# Phase 0 — fresh_v1 / fresh_v2 exposure count",
        "",
        f"**{len(exp)}** run sessions touched a fresh_* set (incl. fresh40 legacy).",
        "",
        "| when (start) | run_id | set | model/arch | n | correct | status |",
        "|--------------|--------|-----|------------|--:|--------:|--------|",
    ]
    for r in exp:
        lines.append(
            f"| {r.get('start')} | `{r['run_id']}` | {r.get('set')} | {r.get('model')} | "
            f"{r.get('n')} | {r.get('n_correct')} | {r.get('status')} |"
        )
    lines += ["", "JSON: `p0-fresh-exposure.json`.", ""]
    (OUT / "p0-fresh-exposure.md").write_text("\n".join(lines), encoding="utf-8")

    print("agent relabel…")
    ag = agent_relabel()
    (OUT / "p0-agent-relabel.json").write_text(json.dumps(ag, indent=2) + "\n", encoding="utf-8")
    lines = [
        "# Phase 0 — G0/G3 failure relabel",
        "",
        "Buckets from steps/opened/cited vs gold remapped ids:",
        "",
        "| run | n | correct | never_opened_gold | opened_not_cited | opened_cited_still_wrong |",
        "|-----|--:|--------:|------------------:|-----------------:|-------------------------:|",
    ]
    for label, block in ag.items():
        if block.get("error"):
            lines.append(f"| {label} | — | ERROR: {block['error']} | | | |")
            continue
        c = block["counts"]
        lines.append(
            f"| {label} | {block['n']} | {c.get('correct',0)} | {c.get('never_opened_gold',0)} | "
            f"{c.get('opened_not_cited',0)} | {c.get('opened_cited_still_wrong',0)} |"
        )
    lines += ["", "JSON: `p0-agent-relabel.json`.", ""]
    (OUT / "p0-agent-relabel.md").write_text("\n".join(lines), encoding="utf-8")

    print("cost scope…")
    cost = cost_scope()
    # keep top families by n_runs
    cost_sorted = sorted(cost, key=lambda r: -r["n_runs"])
    (OUT / "p0-cost-scope.json").write_text(json.dumps(cost_sorted, indent=2) + "\n", encoding="utf-8")
    lines = [
        "# Phase 0 — cost-scope table",
        "",
        "Scope: **reader total** usable calls (`real_calls`) and summed `tokens_in` / `tokens_out` per question. "
        "Attempts may exceed usable when retries occur; reasoning tokens included when present.",
        "",
        "| family | n_runs | mean calls/q | mean tok_in/q | mean tok_out/q | example |",
        "|--------|-------:|-------------:|--------------:|---------------:|---------|",
    ]
    for r in cost_sorted[:40]:
        lines.append(
            f"| `{r['family']}` | {r['n_runs']} | {r['mean_calls_per_q']:.2f} | "
            f"{r['mean_tok_in_per_q']:.0f} | {r['mean_tok_out_per_q']:.0f} | `{r['example_run']}` |"
        )
    lines += ["", "JSON: `p0-cost-scope.json` (all families).", ""]
    (OUT / "p0-cost-scope.md").write_text("\n".join(lines), encoding="utf-8")

    print("judge sheet…")
    sheet = judge_sheet()
    (ART / "judge-sheet-dmitry.md").write_text(sheet, encoding="utf-8")
    print("done", datetime.now(timezone.utc).isoformat())


if __name__ == "__main__":
    main()
