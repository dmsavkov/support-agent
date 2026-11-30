#!/usr/bin/env python3
"""Build normalized results inventory: methods x sets x evaluations.

Outputs (analysis/results_inventory/):
- methods.csv
- sets.csv
- evaluations.csv   (flat comparison: one row per method_id x set_id x mode)
- inventory.md

Sources: results/lme/**/manifest+metrics, results/legal/**/metrics,
         spec/EXPERIMENTS.md, configs/archs/*.yaml, sets/*.json.
"""
from __future__ import annotations

import csv
import json
import re
from collections import defaultdict
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "analysis" / "results_inventory"


def read_text(p: Path) -> str:
    return p.read_text(encoding="utf-8", errors="replace")


def load_json(p: Path) -> Any:
    return json.loads(read_text(p))


def load_yaml_simple(path: Path) -> dict:
    data: dict = {}
    methods: dict = {}
    in_methods = False
    for raw in read_text(path).splitlines():
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        if raw.startswith("methods:"):
            in_methods = True
            continue
        if in_methods:
            if re.match(r"^\S", raw):
                in_methods = False
            else:
                m = re.match(r"^\s{2}([A-Za-z0-9_]+):\s*(.*)$", raw)
                if m:
                    k, v = m.group(1), m.group(2).strip().strip('"').strip("'")
                    methods[k] = v
                continue
        m = re.match(r"^([A-Za-z0-9_]+):\s*(.*)$", raw)
        if m:
            k, v = m.group(1), m.group(2).strip()
            if v not in {"|", ">"}:
                data[k] = v.strip('"').strip("'")
    # prediction multiline
    pred_lines, cap = [], False
    for raw in read_text(path).splitlines():
        if raw.startswith("prediction:"):
            rest = raw.split(":", 1)[1].strip()
            if rest in {"|", ">"}:
                cap = True
                continue
            pred_lines.append(rest.strip('"').strip("'"))
            cap = True
            continue
        if cap:
            if raw.startswith("  ") and not re.match(r"^[A-Za-z0-9_]+:", raw.strip()):
                pred_lines.append(raw.strip())
            elif raw.strip() == "":
                continue
            else:
                break
    if pred_lines:
        data["prediction"] = " ".join([x for x in pred_lines if x]).strip()
    if methods:
        data["methods"] = methods
    return data


def load_arch_configs() -> dict[str, dict]:
    out = {}
    for p in sorted((ROOT / "configs/archs").glob("*.yaml")):
        d = load_yaml_simple(p)
        d["_path"] = p.relative_to(ROOT).as_posix()
        out[p.stem] = d
    return out


def method_how(d: dict) -> str:
    methods = d.get("methods", {}) if isinstance(d.get("methods"), dict) else {}
    parts = []
    for k in ["context", "unit", "write", "store", "rank", "k", "pool", "answer", "dense_backend", "rerank", "hyde", "decomp", "multi", "rewrite", "time_filter", "time", "con", "json", "cot", "abstain", "order", "rrf_k"]:
        v = methods.get(k)
        if v is not None and str(v) != "":
            parts.append(f"{k}={v}")
    pred = d.get("prediction", "")
    mech = ", ".join(parts)
    return " | ".join([x for x in [pred, mech] if x])


def norm_set_id(raw: str, track: str, lang: str = "") -> str:
    s = (raw or "").strip().replace("\\", "/")
    s = re.sub(r"^sets/", "", s)
    s = re.sub(r"\.json$", "", s)
    if track == "legal":
        # lang+split already passed
        return f"legal:{lang}:{s}" if lang else f"legal:{s}"
    if s.startswith("spec/stages/"):
        s = s.split("/")[-1].replace("_qids", "")
    return f"lme:{s}"


def infer_validation_role(set_id: str, track: str) -> str:
    s = set_id.lower()
    if track == "legal":
        if "confirm200" in s:
            return "confirm"
        if "val80" in s:
            return "screen"
        if "debug16" in s or "hard40" in s or "miss9" in s:
            return "diagnostic"
        if "smoke" in s:
            return "dev_smoke"
        return "eval"
    if "smoke" in s:
        return "dev_smoke"
    if "debug" in s or s.endswith(":mini"):
        return "dev_debug"
    if "canary" in s:
        return "canary"
    if any(x in s for x in ["hard30", "val40", "pool120"]):
        return "screen"
    if "confirm150" in s:
        return "confirm"
    if "full500" in s or "heldout" in s:
        return "final"
    if any(x in s for x in ["deletion", "distractors", "noise", "date_shift", "d12"]):
        return "robustness"
    if "locomo" in s:
        return "transfer"
    if "fresh_v1" in s or "fresh40" in s or "deep_gold" in s or "m_union61_a75" in s or "m_union61_a82" in s:
        return "special"
    if "unknown" in s:
        return "unknown"
    if "m_" in s or ":m" in s:
        return "m_eval"
    return "eval"


SET_EXCLUDE = {"lme:label_notes"}


def load_set_defs() -> dict[str, dict]:
    out = {}
    for p in sorted((ROOT / "sets").glob("*.json")):
        sid = norm_set_id(p.name, "lme")
        if sid in SET_EXCLUDE:
            continue
        try:
            d = load_json(p)
        except Exception:
            d = None
        n = None
        if isinstance(d, list):
            n = len(d)
        elif isinstance(d, dict):
            for k in ["question_ids", "ids", "questions", "items"]:
                if k in d and isinstance(d[k], list):
                    n = len(d[k])
                    break
        out[sid] = {"set_id": sid, "track": "lme", "definition_path": p.relative_to(ROOT).as_posix(), "n_items": n}
    return out


def parse_experiments() -> list[dict]:
    rows = []
    p = ROOT / "spec/EXPERIMENTS.md"
    for line in read_text(p).splitlines():
        if not line.startswith("|") or line.startswith("| ID |") or line.startswith("| ---"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 11:
            continue
        rows.append({
            "id": cells[0], "date": cells[1], "goal": cells[2], "set": cells[3], "config": cells[4],
            "metric": cells[5], "delta": cells[6], "verdict": cells[7], "run_id": cells[8],
            "evidence": cells[9], "notes": "|".join(cells[10:]).strip(),
        })
    return rows


def safe_float(x):
    try:
        if x is None or x == "":
            return None
        return float(x)
    except Exception:
        return None


def scan_lme_manifests() -> list[dict]:
    rows = []
    for mp in (ROOT / "results/lme").glob("**/manifest.json"):
        run_dir = mp.parent
        m = {}
        met = {}
        try:
            m = load_json(mp)
        except Exception:
            continue
        metrics_path = run_dir / "metrics.json"
        if metrics_path.exists():
            try:
                met = load_json(metrics_path)
            except Exception:
                met = {}
        raw_arch = str(m.get("arch") or run_dir.parent.name.split("__")[0] or "")
        # Normalize overlay/variant arch names: A05__m_debug8 -> A05, A59-pre__m_debug8 -> A59-pre
        # Keep S12-*/S13-* arms as-is.
        arch = raw_arch
        if "__" in raw_arch and not raw_arch.startswith("S1"):
            base = raw_arch.split("__")[0]
            arch = base
        # S12/S13 manifests may have different fields
        mode = m.get("mode")
        if not mode:
            if m.get("fake") is True:
                mode = "fake"
            elif m.get("replay_only") is True:
                mode = "replay"
            else:
                mode = "unknown"
        raw_set = m.get("set") or m.get("split") or ""
        # infer from dir name for S12/S13 style: S12-TEMP__pool120
        if not raw_set:
            dn = run_dir.parent.name
            if "__" in dn:
                raw_set = dn.split("__", 1)[1]
        # last resort: keep unknown explicit rather than creating lme:
        if not str(raw_set).strip():
            raw_set = "unknown"
        lang = ""
        set_id = norm_set_id(str(raw_set), "lme", lang)
        setting = str(m.get("setting") or "")
        n_scored = met.get("n_scored", met.get("n"))
        acc = met.get("accuracy", met.get("accuracy_scored"))
        ci = met.get("acc_ci95") or []
        ci_lo = ci[0] if isinstance(ci, list) and len(ci) > 0 else None
        ci_hi = ci[1] if isinstance(ci, list) and len(ci) > 1 else None
        rows.append({
            "track": "lme",
            "method_id": arch,
            "set_id": set_id,
            "raw_set": str(raw_set),
            "setting": setting,
            "lang": "",
            "mode": str(mode),
            "status": str(m.get("status", "unknown")),
            "n": met.get("n"),
            "n_scored": n_scored,
            "n_correct": met.get("n_correct"),
            "accuracy": acc,
            "acc_ci95_lo": ci_lo,
            "acc_ci95_hi": ci_hi,
            "parse_fail": met.get("n_parse_fallback"),
            "abstained": met.get("n_abstained"),
            "errors": met.get("n_errors"),
            "retrieval_fail": met.get("retrieval_fail"),
            "reading_fail": met.get("reading_fail"),
            "real_calls": m.get("real_calls", met.get("real_calls")),
            "proxies": json.dumps(m.get("proxies", []), ensure_ascii=False),
            "git_sha": m.get("git_sha", ""),
            "created_at": m.get("created_at", m.get("ts", "")),
            "run_id": run_dir.relative_to(ROOT / "results/lme").as_posix(),
            "evidence": run_dir.relative_to(ROOT).as_posix(),
            "source_type": "manifest_metrics",
            "extra_metrics_json": json.dumps({
                k: met.get(k) for k in ["by_ability", "by_question_type", "failure_class_counts", "recall_mean_non_abs", "accuracy_all"] if k in met
            }, ensure_ascii=False),
            "prediction": m.get("prediction", ""),
            "config_hash": m.get("config_hash", ""),
        })
    return rows


def scan_legal_metrics() -> list[dict]:
    rows = []
    for p in (ROOT / "results/legal").glob("**/metrics.json"):
        try:
            d = load_json(p)
        except Exception:
            continue
        rel = p.relative_to(ROOT).as_posix()
        parts = rel.split("/")
        # results/legal/<arm...>/<lang>/<split>/<ts>/metrics.json OR v1b/<sub>/<lang>/<split>/<ts>/...
        # detect v1b
        if len(parts) >= 7 and parts[2] == "v1b":
            arm = f"v1b/{parts[3]}"
            lang = parts[4]
            split = parts[5]
            ts = parts[6]
        elif len(parts) >= 6:
            arm = parts[2]
            lang = parts[3]
            split = parts[4]
            ts = parts[5]
        else:
            continue
        summary = d.get("summary", {}) if isinstance(d.get("summary"), dict) else {}
        all_s = summary.get("all", {}) if isinstance(summary.get("all"), dict) else {}
        by_k = all_s.get("by_k", {})
        rec64 = all_s.get("recall_at_64")
        prec64 = all_s.get("precision_at_64")
        full = all_s.get("fully_covered")
        n = all_s.get("n")
        set_id = norm_set_id(split or d.get("split", ""), "legal", lang)
        rows.append({
            "track": "legal",
            "method_id": arm,
            "set_id": set_id,
            "raw_set": split,
            "setting": "legal",
            "lang": lang,
            "mode": "eval",
            "status": "ok",
            "n": n,
            "n_scored": n,
            "n_correct": None,
            "accuracy": None,
            "acc_ci95_lo": None,
            "acc_ci95_hi": None,
            "parse_fail": None,
            "abstained": None,
            "errors": None,
            "retrieval_fail": None,
            "reading_fail": None,
            "real_calls": d.get("llm_calls"),
            "proxies": "[]",
            "git_sha": "",
            "created_at": ts,
            "run_id": ts,
            "evidence": rel,
            "source_type": "legal_metrics",
            "extra_metrics_json": json.dumps({"by_k": by_k, "classes": all_s.get("classes"), "flags": all_s.get("flags")}, ensure_ascii=False),
            "prediction": "",
            "config_hash": "",
            "recall_at_64": rec64,
            "precision_at_64": prec64,
            "fully_covered": full,
            "leaky": d.get("leaky"),
        })
    return rows


def build_methods(arch_cfg: dict, lme_rows: list[dict], legal_rows: list[dict], exp: list[dict]) -> list[dict]:
    methods = {}
    for stem, d in arch_cfg.items():
        base = d.get("arch") or stem.split("__")[0]
        if base not in methods:
            methods[base] = {
                "method_id": base,
                "track": "lme",
                "method_kind": "A_arch" if re.match(r"^A\d+[A-Z]*$", base) else "A_variant",
                "base_arch": base,
                "family": (d.get("methods", {}) or {}).get("context", ""),
                "how_it_works": method_how(d),
                "config_path": d.get("_path", ""),
                "notes": d.get("parent", ""),
            }
    for r in lme_rows:
        mid = r["method_id"]
        if mid not in methods:
            if mid.startswith("S12-"):
                kind, family = "S12_arm", "reader_replay"
            elif mid.startswith("S13-"):
                kind, family = "S13_arm", "reader_replay"
            elif re.match(r"^A\d+.*-retrieval$", mid):
                kind, family = "A_variant", "retrieval_variant"
            else:
                kind, family = "LME_other", ""
            methods[mid] = {
                "method_id": mid, "track": "lme", "method_kind": kind, "base_arch": mid.split("-")[0] if "-" in mid and mid.startswith("A") else "",
                "family": family, "how_it_works": r.get("prediction", ""),
                "config_path": "", "notes": "inferred from manifests",
            }
    for r in legal_rows:
        mid = r["method_id"]
        if mid not in methods:
            methods[mid] = {
                "method_id": mid, "track": "legal", "method_kind": "legal_arm", "base_arch": "",
                "family": "legal_retrieval_or_v1b", "how_it_works": f"Legal arm {mid}",
                "config_path": "", "notes": "inferred from results/legal",
            }
    return [methods[k] for k in sorted(methods.keys())]


def build_sets(set_defs: dict, lme_rows: list[dict], legal_rows: list[dict]) -> list[dict]:
    sets = dict(set_defs)
    for r in lme_rows + legal_rows:
        sid = r["set_id"]
        if sid in SET_EXCLUDE:
            continue
        if sid not in sets:
            sets[sid] = {
                "set_id": sid, "track": r["track"], "setting": r.get("setting", ""),
                "split": r.get("raw_set", ""), "lang": r.get("lang", ""),
                "validation_role": infer_validation_role(sid, r["track"]),
                "n_items": r.get("n"), "definition_path": "", "notes": "inferred from results",
            }
        else:
            sets[sid].setdefault("validation_role", infer_validation_role(sid, r["track"]))
            if not sets[sid].get("n_items") and r.get("n"):
                sets[sid]["n_items"] = r.get("n")
    # fill roles
    for sid, s in list(sets.items()):
        if sid in SET_EXCLUDE:
            sets.pop(sid, None)
            continue
        s.setdefault("validation_role", infer_validation_role(sid, s.get("track", "lme")))
        s.setdefault("setting", "")
        s.setdefault("split", sid.split(":", 1)[-1])
        s.setdefault("lang", "")
        s.setdefault("definition_path", "")
        s.setdefault("notes", "")
    return [sets[k] for k in sorted(sets.keys())]


def aggregate_evaluations(rows: list[dict]) -> list[dict]:
    groups = defaultdict(list)
    for r in rows:
        key = (r["method_id"], r["set_id"], r["mode"], r["track"])
        groups[key].append(r)
    out = []
    for key, rs in groups.items():
        mode_pref = {"real": 0, "replay": 1, "unknown": 2, "proxy": 3, "fake": 4}
        rs_sorted = sorted(rs, key=lambda x: (mode_pref.get(str(x.get("mode","unknown")), 9), str(x.get("created_at",""))))
        # prefer success/ok, then by mode pref+latest
        success = [r for r in rs_sorted if r.get("status") in {"success", "ok"}]
        rep = success[-1] if success else rs_sorted[-1]
        # aggregate - report representative value; keep range in extra
        acc_vals = [safe_float(r.get("accuracy")) for r in rs if safe_float(r.get("accuracy")) is not None]
        rec_vals = [safe_float(r.get("recall_at_64")) for r in rs if safe_float(r.get("recall_at_64")) is not None]
        rep_acc = safe_float(rep.get("accuracy"))
        rep_rec = safe_float(rep.get("recall_at_64"))
        best_acc = rep_acc
        best_rec = rep_rec
        out.append({
            "method_id": rep["method_id"],
            "set_id": rep["set_id"],
            "track": rep["track"],
            "mode": rep["mode"],
            "validation_role": infer_validation_role(rep["set_id"], rep["track"]),
            "n_runs": len(rs),
            "n_scored": rep.get("n_scored"),
            "primary_metric": "accuracy" if rep["track"] == "lme" else "recall_at_64",
            "primary_value": best_acc if rep["track"] == "lme" else best_rec,
            "accuracy": best_acc,
            "acc_ci95_lo": rep.get("acc_ci95_lo"),
            "acc_ci95_hi": rep.get("acc_ci95_hi"),
            "recall_at_64": best_rec,
            "precision_at_64": rep.get("precision_at_64"),
            "fully_covered": rep.get("fully_covered"),
            "n_correct": rep.get("n_correct"),
            "parse_fail": rep.get("parse_fail"),
            "abstained": rep.get("abstained"),
            "errors": rep.get("errors"),
            "retrieval_fail": rep.get("retrieval_fail"),
            "reading_fail": rep.get("reading_fail"),
            "real_calls": rep.get("real_calls"),
            "llm_calls": rep.get("real_calls") if rep["track"] == "legal" else None,
            "proxies": rep.get("proxies", "[]"),
            "status": rep.get("status"),
            "selection_rule": "latest_success_by_mode_pref(real>replay>unknown>proxy>fake)_then_created_at",
            "delta_vs_baseline": "",
            "baseline_ref": "",
            "verdict": "",
            "caveats": "; ".join([c for c in [
                ("primary metric unavailable (proxy/EVREC/no scored accuracy)" if (best_acc is None and best_rec is None) else ""),
                (f"proxies={rep.get('proxies','[]')}" if rep.get('proxies') not in (None, '', '[]') else ""),
            ] if c]),
            "selected_run_id": rep.get("run_id"),
            "evidence": rep.get("evidence"),
            "all_run_ids": ";".join([str(r.get("run_id", "")) for r in rs_sorted[-5:]]),
            "source_type": rep.get("source_type"),
            "extra_metrics_json": (lambda _r=rep, _acc=acc_vals, _rec=rec_vals: json.dumps({**(json.loads(_r.get("extra_metrics_json","{}") or "{}") if isinstance(_r.get("extra_metrics_json"), str) else (_r.get("extra_metrics_json") or {})), **({"accuracy_range":[min(_acc),max(_acc)]} if len(_acc)>1 else {}), **({"recall_at_64_range":[min(_rec),max(_rec)]} if len(_rec)>1 else {})}, ensure_ascii=False))(),
        })
    return out


def _token_in(text: str, token: str, allow_double_underscore: bool = False) -> bool:
    """Boundary-aware token match. Default avoids matching inside longer ids."""
    t = token.lower()
    if not t:
        return False
    # Build regex: boundaries are start/end or non-alnum chars.
    # Allow '__' as separator boundary (common in run ids) but not single '_' continuation.
    pat = r"(?<![A-Za-z0-9])" + re.escape(t) + r"(?![A-Za-z0-9])"
    for m in re.finditer(pat, text.lower()):
        after = text.lower()[m.end():]
        before = text.lower()[:m.start()]
        # reject if inside a longer underscore-token like m_union61_a75 when matching m_union61
        if after.startswith("_") and not after.startswith("__"):
            # if followed by alnum, it's an extension
            if len(after) > 1 and re.match(r"[A-Za-z0-9]", after[1]):
                continue
        if before.endswith("_") and not before.endswith("__"):
            if len(before) > 1 and re.match(r"[A-Za-z0-9]", before[-2]):
                continue
        return True
    return False


def enrich_with_experiments(evals_rows: list[dict], exp: list[dict]) -> None:
    # Best-effort mapping: attach curated verdict/delta when experiment id mentions method and set.
    for r in evals_rows:
        mid = r["method_id"]
        sid = r["set_id"]
        set_token = sid.split(":")[-1].lower()
        candidates = []
        for e in exp:
            text = " ".join([e["id"], e["goal"], e["config"], e["run_id"], e["evidence"], e["set"]]).lower()
            method_ok = _token_in(text, mid)
            set_ok = _token_in(text, set_token) or _token_in(text, sid.lower())
            if method_ok and set_ok:
                candidates.append(e)
        if candidates:
            e = candidates[-1]
            r["verdict"] = e.get("verdict", "")
            r["delta_vs_baseline"] = e.get("delta", "")
            existing = str(r.get("caveats", "") or "").strip()
            note = str(e.get("notes", "") or "").strip()
            r["caveats"] = note if not existing else (note + " | " + existing if note else existing)
            r["baseline_ref"] = e.get("metric", "")
            r["curated_evidence"] = e.get("evidence", "")
            r["curated_id"] = e.get("id", "")
        else:
            r["curated_evidence"] = ""
            r["curated_id"] = ""


def write_csv(path: Path, rows: list[dict], cols: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        for r in rows:
            w.writerow(r)


def md_cell(x: Any, limit: int = 90) -> str:
    s = "" if x is None else str(x)
    s = s.replace("\n", " ").replace("|", "\\|").strip()
    return s if len(s) <= limit else s[: limit - 1] + "…"


def write_md(methods, sets, evals, exp):
    lines = []
    lines.append("# Results inventory: methods × sets × metrics")
    lines.append("")
    lines.append("Normalized summary inventory generated from repo artifacts. **Not** a replacement for raw traces.")
    lines.append("")
    lines.append("## Files")
    lines.append("- `analysis/results_inventory/methods.csv` — method catalog (N methods)")
    lines.append("- `analysis/results_inventory/sets.csv` — evaluation set/context catalog (K sets)")
    lines.append("- `analysis/results_inventory/evaluations.csv` — flat comparison, unique key `(method_id, set_id, mode)` (sparse N×K×modes)")
    lines.append("- `analysis/results_inventory/evaluations_real.csv` — same schema, filtered to `mode=real` only")
    lines.append("- `analysis/results_inventory/inventory.md` — this file")
    lines.append("")
    lines.append("## Important caveats / data quality notes")
    lines.append("- Primary execution source: `results/**/manifest.json` + `metrics.json` (698 LME manifests, 387 legal metric files found by scan). `results/lme/registry.jsonl` has 198 rows and is debug8-only/incomplete; it is **not** authoritative. All 92 registry (arch,set,mode) keys are covered by manifest-based evaluation cells, but 3 registry run dirs have no manifest/metrics on disk (`results/lme/A42/20261028_215036`, `20261028_223217`, `20261029_152711`).")
    lines.append("- Evaluation key is `(method_id, set_id, mode)`. Each row is a **cell summary**: `n_runs`, `selected_run_id`, and `selection_rule` show the representative run. Per-run differences are in `extra_metrics_json` ranges and `all_run_ids`/evidence paths; for exact per-run metrics read the run's `metrics.json`.")
    lines.append("- Curated deltas/verdicts come from `spec/EXPERIMENTS.md` where mapped; mapping is best-effort and may be incomplete. Unmapped rows still have measured evidence.")
    lines.append("- `proxy/fake/replay/canary/screen/invalid/superseded` rows are not equivalent to confirmed real wins. `validation_role` is inferred from names and should be treated as a guide.")
    lines.append("- LME primary metric = accuracy; legal primary metric = recall@64(all) unless noted; EVREC != accuracy. Empty `primary_value` usually means proxy/EVREC/no scored accuracy.")
    lines.append("")

    lines.append("## Method catalog")
    lines.append("")
    cols = ["method_id", "track", "method_kind", "family", "how_it_works", "config_path"]
    lines.append("| " + " | ".join(cols) + " |")
    lines.append("|" + "|".join(["---"] * len(cols)) + "|")
    for r in methods:
        lines.append("| " + " | ".join(md_cell(r.get(c), 60 if c!="how_it_works" else 80) for c in cols) + " |")
    lines.append("")

    lines.append("## Set/context catalog")
    lines.append("")
    cols = ["set_id", "track", "setting", "lang", "validation_role", "n_items", "definition_path"]
    lines.append("| " + " | ".join(cols) + " |")
    lines.append("|" + "|".join(["---"] * len(cols)) + "|")
    for r in sets:
        lines.append("| " + " | ".join(md_cell(r.get(c), 55) for c in cols) + " |")
    lines.append("")

    lines.append("## Flat comparison (all evaluations)")
    lines.append("")
    cols = ["method_id", "set_id", "mode", "validation_role", "n_runs", "n_scored", "primary_metric", "primary_value", "delta_vs_baseline", "verdict", "caveats", "evidence"]
    lines.append("| " + " | ".join(cols) + " |")
    lines.append("|" + "|".join(["---"] * len(cols)) + "|")
    for r in sorted(evals, key=lambda x: (x.get("track",""), x.get("method_id",""), x.get("set_id",""), x.get("mode",""))):
        row = dict(r)
        pv = row.get("primary_value")
        if isinstance(pv, float):
            row["primary_value"] = f"{pv:.3f}"
        lines.append("| " + " | ".join(md_cell(row.get(c), 45 if c not in {"caveats","evidence"} else 55) for c in cols) + " |")
    lines.append("")

    # compact LME matrix: method x set, real/replay preferred
    lines.append("## LME matrix (preferred real/replay over proxy/fake where available)")
    lines.append("")
    lme = [r for r in evals if r.get("track") == "lme"]
    pref_order = {"real": 0, "replay": 1, "unknown": 2, "proxy": 3, "fake": 4}
    best = {}
    for r in lme:
        k = (r["method_id"], r["set_id"])
        cur = best.get(k)
        if cur is None or pref_order.get(r.get("mode"), 9) < pref_order.get(cur.get("mode"), 9):
            best[k] = r
    set_ids = sorted({k[1] for k in best.keys()})
    method_ids = sorted({k[0] for k in best.keys()})
    # limit columns for readability
    show_sets = set_ids[:18]
    lines.append("| method \\ set | " + " | ".join(md_cell(s.replace('lme:',''),25) for s in show_sets) + " |")
    lines.append("|" + "|".join(["---"] * (len(show_sets) + 1)) + "|")
    for mid in method_ids:
        row = [md_cell(mid,20)]
        for sid in show_sets:
            r = best.get((mid, sid))
            if not r:
                row.append("")
            else:
                pv = r.get("primary_value")
                val = f"{pv:.2f}" if isinstance(pv, float) else ""
                flag = "" if r.get("mode") in {"real","replay"} else f" {r.get('mode')}"
                row.append(md_cell(val + flag, 20))
        lines.append("| " + " | ".join(row) + " |")
    if len(set_ids) > len(show_sets):
        lines.append("")
        lines.append(f"_Matrix truncated to {len(show_sets)} of {len(set_ids)} LME sets for readability; full data in `evaluations.csv`._")
    lines.append("")

    OUT.joinpath("inventory.md").write_text("\n".join(lines), encoding="utf-8")


def main():
    arch_cfg = load_arch_configs()
    set_defs = load_set_defs()
    exp = parse_experiments()
    lme = scan_lme_manifests()
    legal = scan_legal_metrics()
    methods = build_methods(arch_cfg, lme, legal, exp)
    sets = build_sets(set_defs, lme, legal)
    evals = aggregate_evaluations(lme + legal)
    evals = [e for e in evals if e.get("set_id") not in SET_EXCLUDE]
    enrich_with_experiments(evals, exp)

    write_csv(OUT / "methods.csv", methods, ["method_id","track","method_kind","base_arch","family","how_it_works","config_path","notes"])
    write_csv(OUT / "sets.csv", sets, ["set_id","track","setting","split","lang","validation_role","n_items","definition_path","notes"])
    eval_cols = ["method_id","set_id","track","mode","validation_role","n_runs","n_scored","primary_metric","primary_value","accuracy","acc_ci95_lo","acc_ci95_hi","recall_at_64","precision_at_64","fully_covered","n_correct","parse_fail","abstained","errors","retrieval_fail","reading_fail","real_calls","llm_calls","proxies","status","selection_rule","delta_vs_baseline","baseline_ref","verdict","caveats","curated_id","curated_evidence","selected_run_id","evidence","all_run_ids","source_type","extra_metrics_json"]
    write_csv(OUT / "evaluations.csv", evals, eval_cols)
    evals_real = [e for e in evals if str(e.get("mode","")).lower() == "real"]
    write_csv(OUT / "evaluations_real.csv", evals_real, eval_cols)
    write_md(methods, sets, evals, exp)
    print(f"methods={len(methods)} sets={len(sets)} evaluations={len(evals)} evaluations_real={len(evals_real)}")


if __name__ == "__main__":
    main()
