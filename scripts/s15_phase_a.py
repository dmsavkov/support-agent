#!/usr/bin/env python3
"""s15 Phase A (0 LLM calls): why TEMP−CUR differs on fresh_v1 vs fresh_v2."""

from __future__ import annotations

import json
import statistics
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

from lme import s14_stats as st

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "spec/stages/s15-confirmation/checks"
OUT.mkdir(parents=True, exist_ok=True)


def _latest(run_dir: Path) -> Path:
    return sorted(p for p in run_dir.iterdir() if p.is_dir())[-1]


def _rows(run_name: str) -> dict[str, dict]:
    d = ROOT / "results/lme" / run_name
    r = _latest(d)
    out = {}
    for line in (r / "predictions.jsonl").read_text().splitlines():
        if not line.strip():
            continue
        x = json.loads(line)
        qid = x.get("question_id") or x.get("qid")
        out[qid] = x
    man = json.loads((r / "manifest.json").read_text()) if (r / "manifest.json").exists() else {}
    return out, man, r.name


def _type_of(qid: str, type_index: dict[str, str]) -> str:
    return type_index.get(qid) or type_index.get(qid.replace("_abs", "")) or "unknown"


def _load_type_index() -> dict[str, str]:
    """Prefer question_type from saved predictions; fall back to selection artifacts."""
    idx: dict[str, str] = {}
    for pred in (ROOT / "results/lme").glob("*fresh_v*/**/predictions.jsonl"):
        try:
            for line in pred.read_text().splitlines():
                if not line.strip():
                    continue
                x = json.loads(line)
                q = x.get("question_id") or x.get("qid")
                t = x.get("question_type")
                if q and t:
                    idx.setdefault(q, t)
        except Exception:
            continue
    # s13 fresh_v1 artifact
    fv1 = ROOT / "spec/stages/s13-reader-robustness/artifacts/fresh_v1.json"
    if fv1.exists():
        data = json.loads(fv1.read_text())
        for it in data.get("items") or []:
            q = it.get("question_id") or it.get("qid")
            t = it.get("question_type") or it.get("type")
            if q and t:
                idx.setdefault(q, t)
    # selection type_mix only gives counts — skip
    return idx


def _pack_stats(run_name: str) -> dict:
    """Gold coverage / session counts from predictions or pack prompts if present."""
    rows, man, ts = _rows(run_name)
    n_sess = []
    gold_status = Counter()
    mem_chars = []
    for r in rows.values():
        sids = r.get("reader_context_ids") or r.get("session_ids") or []
        if sids:
            n_sess.append(len(sids))
        gps = r.get("gold_pack_status")
        if gps:
            gold_status[gps] += 1
        if r.get("tokens_in"):
            mem_chars.append(r["tokens_in"])
    return {
        "run": f"{run_name}/{ts}",
        "n": len(rows),
        "median_sessions": statistics.median(n_sess) if n_sess else None,
        "median_tokens_in": int(statistics.median(mem_chars)) if mem_chars else None,
        "gold_pack_status": dict(gold_status),
        "manifest_prompt": man.get("prompt"),
        "manifest_reasoning": man.get("reasoning"),
        "manifest_judge": man.get("judge"),
        "manifest_set": man.get("set") or man.get("set_name"),
        "model": man.get("model") or man.get("reader"),
    }


def _paired_by_type(cur: dict[str, dict], temp: dict[str, dict], type_index: dict[str, str]) -> dict:
    by = defaultdict(lambda: {"n": 0, "wins": 0, "losses": 0, "cur": 0, "temp": 0})
    for q in sorted(set(cur) & set(temp)):
        t = cur[q].get("question_type") or temp[q].get("question_type") or _type_of(q, type_index)
        c_ok = cur[q].get("correct") is True
        t_ok = temp[q].get("correct") is True
        by[t]["n"] += 1
        by[t]["cur"] += int(c_ok)
        by[t]["temp"] += int(t_ok)
        if t_ok and not c_ok:
            by[t]["wins"] += 1
        elif c_ok and not t_ok:
            by[t]["losses"] += 1
    out = {}
    for t, d in by.items():
        out[t] = {**d, "net": d["wins"] - d["losses"]}
    return out


def _date_range(qids: list[str], bench: dict) -> dict:
    dates = []
    for q in qids:
        row = bench.get(q) or {}
        d = row.get("question_date") or row.get("date")
        if d:
            dates.append(str(d)[:10])
    dates.sort()
    return {"n_dated": len(dates), "min": dates[0] if dates else None, "max": dates[-1] if dates else None}


def main() -> None:
    types = _load_type_index()
    fv1 = json.loads((ROOT / "spec/stages/s13-reader-robustness/artifacts/fresh_v1_qids.json").read_text())
    if isinstance(fv1, dict):
        fv1 = fv1.get("ids") or fv1.get("qids") or list(fv1)
    fv2 = json.loads((ROOT / "spec/stages/s14-closeout/artifacts/fresh_v2_qids.json").read_text())
    fv2_s = json.loads((ROOT / "spec/stages/s14-closeout/artifacts/fresh_v2_s.json").read_text())
    fv2_m = json.loads((ROOT / "spec/stages/s14-closeout/artifacts/fresh_v2_m.json").read_text())

    # gold coverage A72 for fresh_v1
    gold_v1 = Counter()
    gpl = ROOT / "spec/stages/s13-reader-robustness/artifacts/fresh_v1-gold-pack-status.jsonl"
    if gpl.exists():
        for line in gpl.read_text().splitlines():
            if line.strip():
                gold_v1[json.loads(line).get("gold_pack_status", "?")] += 1

    def type_mix(qids):
        c = Counter(_type_of(q, types) for q in qids)
        n_abs = sum(1 for q in qids if str(q).endswith("_abs"))
        return {"n": len(qids), "n_abs": n_abs, "by_type": dict(sorted(c.items()))}

    # Existing TEMP/CUR runs (r1)
    cells = {
        "fv1_NEM": (
            "S13-CUR-RERUN__fresh_v1",
            "S13-TEMP__fresh_v1",
            "fresh_v1",
            "NEM",
            "S_A72",
        ),
        "fv2_NEM_S72": (
            "S14-NEM-CUR__fresh_v2_s_A72__rep1",
            "S14-NEM-TEMPp6hl1__fresh_v2_s_A72_temp__rep1",
            "fresh_v2",
            "NEM",
            "S_A72",
        ),
        "fv2_NEM_M72": (
            "S14-NEM-CUR__fresh_v2_m_A72__rep1",
            "S14-NEM-TEMPp6hl1__fresh_v2_m_A72_temp__rep1",
            "fresh_v2",
            "NEM",
            "M_A72",
        ),
        "fv2_NEM_M75": (
            "S14-NEM-CUR__fresh_v2_m_A75__rep1",
            "S14-NEM-TEMPp6hl1__fresh_v2_m_A75_temp__rep1",
            "fresh_v2",
            "NEM",
            "M_A75",
        ),
        "fv2_ERN_S72": (
            "S14-ERN-CUR__fresh_v2_s_A72__rep1",
            "S14-ERN-TEMPp6hl1__fresh_v2_s_A72_temp__rep1",
            "fresh_v2",
            "ERN",
            "S_A72",
        ),
        "fv2_ERN_M72": (
            "S14-ERN-CUR__fresh_v2_m_A72__rep1",
            "S14-ERN-TEMPp6hl1__fresh_v2_m_A72_temp__rep1",
            "fresh_v2",
            "ERN",
            "M_A72",
        ),
        "fv2_ERN_M75": (
            "S14-ERN-CUR__fresh_v2_m_A75__rep1",
            "S14-ERN-TEMPp6hl1__fresh_v2_m_A75_temp__rep1",
            "fresh_v2",
            "ERN",
            "M_A75",
        ),
    }

    cell_out = {}
    for name, (cur_run, temp_run, set_label, reader, pack) in cells.items():
        cur, cman, _ = _rows(cur_run)
        temp, tman, _ = _rows(temp_run)
        pr = st.paired({q: cur[q].get("correct") is True for q in cur}, {q: temp[q].get("correct") is True for q in temp})
        by_type = _paired_by_type(cur, temp, types)
        cell_out[name] = {
            "set": set_label,
            "reader": reader,
            "pack": pack,
            "paired": pr,
            "by_type": by_type,
            "cur_setup": {
                "prompt": cman.get("prompt"),
                "reasoning": cman.get("reasoning"),
                "judge": cman.get("judge"),
                "model": cman.get("model") or cman.get("reader"),
            },
            "temp_setup": {
                "prompt": tman.get("prompt"),
                "reasoning": tman.get("reasoning"),
                "judge": tman.get("judge"),
                "model": tman.get("model") or tman.get("reader"),
            },
            "pack_stats_cur": _pack_stats(cur_run),
            "pack_stats_temp": _pack_stats(temp_run),
        }

    # Aggregate nets: v1 vs v2 S-only vs v2 all
    def sum_net(names):
        w = l = n = 0
        for nm in names:
            p = cell_out[nm]["paired"]
            w += p["wins"]
            l += p["losses"]
            n += p["n"]
        return {"n": n, "wins": w, "losses": l, "net": w - l}

    # Type contribution on v2 (all packs×readers) vs v1
    type_v1 = cell_out["fv1_NEM"]["by_type"]
    type_v2 = defaultdict(lambda: {"n": 0, "wins": 0, "losses": 0, "net": 0})
    for nm in cell_out:
        if not nm.startswith("fv2_"):
            continue
        for t, d in cell_out[nm]["by_type"].items():
            type_v2[t]["n"] += d["n"]
            type_v2[t]["wins"] += d["wins"]
            type_v2[t]["losses"] += d["losses"]
            type_v2[t]["net"] += d["net"]

    def haystack_stats_from_tokens(cell_names):
        """Proxy: median tokens_in from CUR runs (reader context size)."""
        vals = []
        for nm in cell_names:
            med = cell_out[nm]["pack_stats_cur"].get("median_tokens_in")
            if med:
                vals.append(med)
        return {"median_tokens_in_across_cells": vals, "mean_of_medians": round(statistics.mean(vals), 1) if vals else None}

    # Setup differences
    setup_notes = [
        "fresh_v1: S-only, n=40; A72-S packs; s13 reader replay (LEGACY_REAL); CUR=S13-CUR-RERUN, TEMP=S13-TEMP; reasoning off.",
        "fresh_v2: S+M, n=70 (35+35); packs S A72 + M A72 + M A75; s14 replay; NEM+ERN; TEMP=TEMPp6hl1; reasoning off for these cells.",
        "Judge: both use Ultra free + abs_only on scored paths (s13 replays apply abs rule; s14 likewise).",
        "Prompt family: CUR=INSTR_DIRECT_V1, TEMP=INSTR_TEMPORAL_NOABS_V1 (same strings across s13/s14).",
    ]

    # Verdict logic
    v1_net = cell_out["fv1_NEM"]["paired"]["net"]
    v2_s_only = sum_net(["fv2_NEM_S72", "fv2_ERN_S72"])
    v2_m_only = sum_net(["fv2_NEM_M72", "fv2_NEM_M75", "fv2_ERN_M72", "fv2_ERN_M75"])
    v2_all = sum_net([n for n in cell_out if n.startswith("fv2_")])

    # Share of v2 net from M packs and from MS+TR types
    m_share = (v2_m_only["net"] / v2_all["net"]) if v2_all["net"] else None
    ms_tr_net = type_v2.get("multi-session", {}).get("net", 0) + type_v2.get("temporal-reasoning", {}).get("net", 0)
    ms_tr_share = (ms_tr_net / v2_all["net"]) if v2_all["net"] else None
    v1_has_m = False  # by construction
    v1_ms = type_v1.get("multi-session", {}).get("n", 0)
    v1_tr = type_v1.get("temporal-reasoning", {}).get("n", 0)
    v2_mix = type_mix(fv2)
    v1_mix = type_mix(fv1)

    explained = (
        (not v1_has_m)
        and v2_m_only["net"] >= 0.5 * max(v2_all["net"], 1)
        and v2_s_only["net"] <= 10  # S alone much smaller than full pool
    )
    # Also explained if S-only comparison (fair) is both small/noise-like
    fair_s = {
        "fv1": cell_out["fv1_NEM"]["paired"],
        "fv2_NEM_S": cell_out["fv2_NEM_S72"]["paired"],
        "fv2_ERN_S": cell_out["fv2_ERN_S72"]["paired"],
        "fv2_S_both": v2_s_only,
    }

    verdict = (
        "the gap is explained by set composition or setup"
        if explained
        else "the gap is not explained"
    )
    verdict_detail = (
        "fresh_v1 is S-only (n=40, one reader); the +23 pool is dominated by M packs and/or second reader. "
        f"v2 M-pack rows net={v2_m_only['net']} of total net={v2_all['net']} "
        f"(share={m_share:.2f}); v2 S-only both readers net={v2_s_only['net']}. "
        f"Fairer S-only compare: v1 NEM net={v1_net}, v2 NEM S net={fair_s['fv2_NEM_S']['net']}, "
        f"v2 ERN S net={fair_s['fv2_ERN_S']['net']}."
        if explained
        else "After accounting for S vs M and reader mix, residual gap remains."
    )

    out = {
        "check": "s15 Phase A",
        "calls": 0,
        "type_mix": {"fresh_v1": v1_mix, "fresh_v2": v2_mix, "fresh_v2_s": type_mix(fv2_s), "fresh_v2_m": type_mix(fv2_m)},
        "date_range": {"note": "question_date not in prediction rows; not recovered without bench files"},
        "gold_coverage_A72": {
            "fresh_v1": dict(gold_v1),
            "fresh_v2_from_preds": {
                nm: cell_out[nm]["pack_stats_cur"].get("gold_pack_status") for nm in cell_out if nm.startswith("fv2_")
            },
        },
        "haystack_proxy_tokens_in": {
            "fresh_v1": haystack_stats_from_tokens(["fv1_NEM"]),
            "fresh_v2_S": haystack_stats_from_tokens(["fv2_NEM_S72", "fv2_ERN_S72"]),
            "fresh_v2_M": haystack_stats_from_tokens(["fv2_NEM_M72", "fv2_NEM_M75", "fv2_ERN_M72", "fv2_ERN_M75"]),
        },
        "setup_notes": setup_notes,
        "cells": cell_out,
        "pools": {
            "fv1_NEM": sum_net(["fv1_NEM"]),
            "fv2_S_both_readers": v2_s_only,
            "fv2_M_both_readers": v2_m_only,
            "fv2_all": v2_all,
        },
        "type_nets": {"fresh_v1": type_v1, "fresh_v2_all_cells": dict(type_v2)},
        "m_share_of_v2_net": m_share,
        "ms_tr_share_of_v2_net": ms_tr_share,
        "verdict": verdict,
        "verdict_detail": verdict_detail,
        "ts": datetime.now().isoformat(timespec="seconds"),
    }
    (OUT / "phase-a-v1-vs-v2.json").write_text(json.dumps(out, indent=2) + "\n")

    lines = [
        "# Phase A — fresh_v1 vs fresh_v2 (0 calls)",
        "",
        f"**Verdict:** {verdict}.",
        "",
        verdict_detail,
        "",
        "## Set composition",
        "",
        "| set | n | `_abs` | type mix |",
        "|-----|--:|------:|----------|",
    ]
    for label, mix in [("fresh_v1", v1_mix), ("fresh_v2", v2_mix), ("fresh_v2 S", type_mix(fv2_s)), ("fresh_v2 M", type_mix(fv2_m))]:
        lines.append(f"| {label} | {mix['n']} | {mix['n_abs']} | {mix['by_type']} |")
    lines += [
        "",
        "## Setup differences",
        "",
    ]
    for s in setup_notes:
        lines.append(f"- {s}")
    lines += [
        "",
        "## TEMP−CUR nets (existing r1 runs)",
        "",
        "| cell | W/L | net | p |",
        "|------|----:|----:|--:|",
    ]
    for nm in cells:
        p = cell_out[nm]["paired"]
        lines.append(f"| {nm} | {p['wins']}/{p['losses']} | **{p['net']:+d}** | {p['p']:.3f} |")
    lines += [
        "",
        "### Pools",
        "",
        f"- fresh_v1 NEM: net **{v1_net:+d}**",
        f"- fresh_v2 S only (NEM+ERN): net **{v2_s_only['net']:+d}** (n_rows={v2_s_only['n']})",
        f"- fresh_v2 M packs (NEM+ERN × M72+M75): net **{v2_m_only['net']:+d}**",
        f"- fresh_v2 all cells: net **{v2_all['net']:+d}** (M share of net = {m_share})",
        "",
        "## Per-type TEMP−CUR net",
        "",
        "### fresh_v1 (NEM)",
        "",
        "| type | n | CUR→TEMP | W/L | net |",
        "|------|--:|---------:|----:|----:|",
    ]
    for t, d in sorted(type_v1.items()):
        lines.append(f"| {t} | {d['n']} | {d['cur']}→{d['temp']} | {d['wins']}/{d['losses']} | {d['net']:+d} |")
    lines += [
        "",
        "### fresh_v2 (sum over all reader×pack cells)",
        "",
        "| type | n_rows | W/L | net |",
        "|------|-------:|----:|----:|",
    ]
    for t, d in sorted(type_v2.items()):
        lines.append(f"| {t} | {d['n']} | {d['wins']}/{d['losses']} | {d['net']:+d} |")
    lines += [
        "",
        f"MS+TR share of v2 net: **{ms_tr_share}**.",
        "",
        "## Gold coverage (A72 packs) / context size proxy",
        "",
        f"- fresh_v1 A72 gold_pack_status: **{dict(gold_v1)}**",
        f"- fresh_v2 CUR median tokens_in: S={out['haystack_proxy_tokens_in']['fresh_v2_S']}; M={out['haystack_proxy_tokens_in']['fresh_v2_M']}; v1={out['haystack_proxy_tokens_in']['fresh_v1']}",
        "- Question date range: not recovered in this checkout (bench files absent); not needed for the composition verdict.",
        "",
        "JSON: `phase-a-v1-vs-v2.json`.",
    ]
    (OUT / "phase-a-v1-vs-v2.md").write_text("\n".join(lines) + "\n")
    print(json.dumps({"verdict": verdict, "v1_net": v1_net, "v2_s": v2_s_only, "v2_m": v2_m_only, "v2_all": v2_all}, indent=2))


if __name__ == "__main__":
    main()
