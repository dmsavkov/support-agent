#!/usr/bin/env python3
"""Judge validity artifact tool.

Commands:
  index-legacy   Scan repo for legacy blind/agreement artifacts and write index.csv
  score          Compute agreement.json + report.md for a canonical check bundle
  normalize-legacy  Create canonical copies for known legacy bundles (non-destructive)

Canonical bundle: see analysis/judge_validity/README.md
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
JV_DIR = ROOT / "analysis" / "judge_validity"
CHECKS_DIR = JV_DIR / "checks"
INDEX_CSV = JV_DIR / "index.csv"
INDEX_COLS = [
    "check_id", "type", "agreement_kind", "status", "date", "judge_model", "baseline_judge", "set_id",
    "n_items", "agree", "disagree", "agreement_rate", "ci95_lo", "ci95_hi",
    "rater_kind", "rater_id", "rater_method", "source_runs", "location", "path", "notes",
]


def read_json(p: Path) -> Any:
    return json.loads(p.read_text(encoding="utf-8-sig", errors="replace"))


def write_json(p: Path, obj: Any) -> None:
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def read_jsonl(p: Path) -> list[dict]:
    rows = []
    for line in p.read_text(encoding="utf-8-sig", errors="replace").splitlines():
        line = line.strip()
        if not line:
            continue
        rows.append(json.loads(line))
    return rows


def write_jsonl(p: Path, rows: list[dict]) -> None:
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("w", encoding="utf-8", newline="\n") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")


def wilson_ci(k: int, n: int, z: float = 1.96) -> tuple[float | None, float | None]:
    if n <= 0:
        return None, None
    phat = k / n
    denom = 1 + z * z / n
    center = (phat + z * z / (2 * n)) / denom
    half = z * math.sqrt((phat * (1 - phat) + z * z / (4 * n)) / n) / denom
    return max(0.0, center - half), min(1.0, center + half)


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def read_json_or_jsonl(path: Path) -> Any:
    if path.suffix == ".jsonl":
        return read_jsonl(path)
    return read_json(path)


def load_verdicts(path: Path) -> dict[str, dict]:
    """Return item_id -> {rater_label: bool|None, note, rater_id, timestamp}."""
    obj = read_json_or_jsonl(path)
    rows = obj if isinstance(obj, list) else obj.get("verdicts", obj.get("rows", []))
    out = {}
    for r in rows:
        iid = str(r.get("item_id") or r.get("id"))
        label = r.get("rater_label")
        if label is None:
            # legacy formats
            if "correct" in r:
                label = r["correct"]
            elif "blind" in r:
                label = r["blind"]
        if label is not None:
            label = bool(label)
        out[iid] = {
            "item_id": iid,
            "rater_label": label,
            "note": r.get("note", ""),
            "rater_id": r.get("rater_id", r.get("rater", "")),
            "timestamp": r.get("timestamp", ""),
        }
    return out


def load_key(path: Path) -> dict[str, dict]:
    obj = read_json_or_jsonl(path)
    rows = obj if isinstance(obj, list) else obj.get("items", obj.get("rows", []))
    out = {}
    for r in rows:
        iid = str(r.get("item_id") or r.get("id"))
        # original judge label may be in different shapes
        jl = r.get("original_judge_label")
        if jl is None and "judge" in r:
            jv = r["judge"]
            jl = jv  # bool, dict, or string - normalize_judge_label handles later
        if jl is None and "llm_judge" in r:
            jl = r["llm_judge"]
        if jl is None and "llm_judge_arm" in r:
            jl = r["llm_judge_arm"]
        out[iid] = {**r, "item_id": iid, "original_judge_label": jl}
    return out


def normalize_judge_label(v: Any) -> bool | None:
    if v is None:
        return None
    if isinstance(v, bool):
        return v
    if isinstance(v, (int, float)) and v in (0, 1):
        return bool(v)
    if isinstance(v, str):
        s = v.strip().lower()
        if s in {"true", "yes", "correct", "1"}:
            return True
        if s in {"false", "no", "wrong", "incorrect", "0"}:
            return False
    if isinstance(v, dict):
        vals = [normalize_judge_label(x) for x in v.values()]
        vals = [x for x in vals if x is not None]
        if not vals:
            return None
        # if all same, use it; else ambiguous
        return vals[0] if all(x == vals[0] for x in vals) else None
    return None


def compute_agreement(manifest: dict, key: dict[str, dict], verdicts: dict[str, dict]) -> dict:
    disagreements = []
    per_arm = {}
    n = 0
    agree = 0
    skipped = 0
    for iid, v in verdicts.items():
        rlab = v.get("rater_label")
        if rlab is None:
            skipped += 1
            continue
        k = key.get(iid, {})
        jraw = k.get("original_judge_label")
        jlab = normalize_judge_label(jraw)
        # s12 combined style: rows may carry llm_judge as string
        if jlab is None and "llm_judge" in k:
            jlab = normalize_judge_label(k.get("llm_judge"))
        if jlab is None:
            skipped += 1
            continue
        n += 1
        ok = (bool(rlab) == bool(jlab))
        if ok:
            agree += 1
        else:
            disagreements.append({
                "item_id": iid,
                "qid": k.get("qid"),
                "arm": k.get("arm") or k.get("arms"),
                "judge_label": jlab,
                "rater_label": bool(rlab),
                "note": v.get("note", ""),
            })
        arm = k.get("arm")
        arms = [arm] if isinstance(arm, str) and arm else (arm if isinstance(arm, list) else k.get("arms") or ["_unknown"])
        for a in arms:
            pa = per_arm.setdefault(a, {"n": 0, "agree": 0, "disagree": 0})
            pa["n"] += 1
            pa["agree" if ok else "disagree"] += 1
    disagree = n - agree
    lo, hi = wilson_ci(agree, n)
    return {
        "schema": "judge_validity.agreement.v1",
        "check_id": manifest.get("check_id"),
        "computed_at": now_iso(),
        "n_scored": n,
        "n_skipped": skipped,
        "agree": agree,
        "disagree": disagree,
        "agreement_rate": (agree / n) if n else None,
        "wilson_ci95": [lo, hi],
        "disagreements": disagreements,
        "per_arm": per_arm,
        "judge": manifest.get("judge"),
        "rater": manifest.get("rater"),
        "sample": manifest.get("sample"),
    }


def write_report(check_dir: Path, manifest: dict, agreement: dict) -> None:
    lines = []
    lines.append(f"# Judge validity: {manifest.get('check_id','')}")
    lines.append("")
    lines.append(f"- Type: `{manifest.get('type')}`")
    lines.append(f"- Status: `{manifest.get('status')}`")
    lines.append(f"- Judge: `{(manifest.get('judge') or {}).get('model','')}` prompt `{(manifest.get('judge') or {}).get('prompt_id','')}`")
    lines.append(f"- Rater: `{(manifest.get('rater') or {}).get('kind','')}` `{(manifest.get('rater') or {}).get('id','')}`")
    s = manifest.get("sample") or {}
    lines.append(f"- Sample: n={s.get('n_items')} set={s.get('set_id','')} rule={s.get('selection_rule','')}")
    lines.append("")
    n = agreement.get("n_scored", 0)
    a = agreement.get("agree", 0)
    d = agreement.get("disagree", 0)
    rate = agreement.get("agreement_rate")
    ci = agreement.get("wilson_ci95") or [None, None]
    lines.append("## Agreement")
    lines.append("")
    lines.append(f"- Scored: {n} (skipped {agreement.get('n_skipped',0)})")
    lines.append(f"- Agree: {a} | Disagree: {d}")
    if rate is not None:
        lines.append(f"- Agreement rate: {rate:.3%}")
    if ci[0] is not None:
        lines.append(f"- Wilson 95% CI: [{ci[0]:.3%}, {ci[1]:.3%}]")
    lines.append("")
    if agreement.get("disagreements"):
        lines.append("## Disagreements")
        lines.append("")
        lines.append("| item_id | qid | arm | judge | rater | note |")
        lines.append("|---|---|---|---:|---:|---|")
        for r in agreement["disagreements"]:
            lines.append(f"| {r.get('item_id','')} | {r.get('qid','')} | {r.get('arm','')} | {r.get('judge_label')} | {r.get('rater_label')} | {str(r.get('note','')).replace('|','/')} |")
        lines.append("")
    lines.append("## Caveats")
    lines.append("")
    lines.append("- Small samples have wide CIs; report CI, not just point estimate.")
    lines.append("- Rater type matters (human vs agent vs model).")
    lines.append("- This checks label agreement, not full error taxonomy.")
    (check_dir / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def cmd_score(args: argparse.Namespace) -> int:
    check_dir = Path(args.check_dir)
    if not check_dir.is_absolute():
        check_dir = ROOT / check_dir
    manifest = read_json(check_dir / "manifest.json")
    key_path = check_dir / manifest.get("files", {}).get("key", "key.jsonl")
    verdicts_path = check_dir / manifest.get("files", {}).get("verdicts", "verdicts.jsonl")
    # support json/jsonl
    if not key_path.exists() and (check_dir / "key.json").exists():
        key_path = check_dir / "key.json"
    if not verdicts_path.exists() and (check_dir / "verdicts.json").exists():
        verdicts_path = check_dir / "verdicts.json"
    key = load_key(key_path)
    verdicts = load_verdicts(verdicts_path)
    agreement = compute_agreement(manifest, key, verdicts)
    out = check_dir / manifest.get("files", {}).get("agreement", "agreement.json")
    write_json(out, agreement)
    write_report(check_dir, manifest, agreement)
    print(f"scored {check_dir} n={agreement['n_scored']} agree={agreement['agree']} disagree={agreement['disagree']}")
    return 0


# --- legacy indexing ---

def find_legacy_agreements() -> list[Path]:
    pats = ["*blind*agreement*.json", "*judge*agreement*.json"]
    out = []
    for pat in pats:
        out.extend(ROOT.glob(f"spec/stages/**/{pat}"))
        out.extend(ROOT.glob(f"analysis/**/{pat}"))
    # dedupe
    seen = set()
    uniq = []
    for p in sorted(out):
        rp = p.resolve()
        if rp in seen:
            continue
        seen.add(rp)
        uniq.append(p)
    return uniq


def legacy_row_from_agreement(p: Path) -> dict:
    rel = p.relative_to(ROOT).as_posix()
    obj = {}
    try:
        obj = read_json(p)
    except Exception:
        obj = {}
    # infer
    check_id = rel.replace("/", "__").replace(".json", "")
    # try to extract numbers
    n = agree = disagree = None
    rate = lo = hi = None
    if isinstance(obj, dict):
        if "n_answers" in obj and "agree" in obj:
            n = obj.get("n_answers"); agree = obj.get("agree")
            disagree = obj.get("disagree")
        elif "combined" in obj and isinstance(obj["combined"], dict):
            c = obj["combined"]
            n, agree, disagree = c.get("n"), c.get("agree"), c.get("disagree")
        elif "n" in obj and "agree" in obj:
            n = obj.get("n"); agree = obj.get("agree")
            disagree = obj.get("disagree")
        # s4-blind2 style: rater dict + disagreements list
        if n is None and isinstance(obj.get("rater"), dict):
            n = len(obj["rater"])
            disagree = len(obj.get("disagreements", [])) if isinstance(obj.get("disagreements"), list) else None
            agree = (n - disagree) if (n is not None and disagree is not None) else None
        if n is not None and agree is not None and disagree is None:
            try:
                disagree = int(n) - int(agree)
            except Exception:
                pass
        try:
            if n is not None and agree is not None and int(n) > 0:
                rate = int(agree) / int(n)
                lo, hi = wilson_ci(int(agree), int(n))
        except Exception:
            pass
    # infer type/date
    ctype = "judge_vs_human" if "blind" in rel else "judge_agreement"
    m = re.search(r"(20\d{2}-\d{2}-\d{2})", rel)
    date = m.group(1) if m else ""
    return {
        "check_id": check_id,
        "type": ctype,
        "agreement_kind": "judge_vs_blind_rater" if "blind" in rel else "",
        "status": "legacy_indexed",
        "date": date,
        "judge_model": "",
        "baseline_judge": "",
        "set_id": "",
        "n_items": n if n is not None else "",
        "agree": agree if agree is not None else "",
        "disagree": disagree if disagree is not None else "",
        "agreement_rate": f"{rate:.6f}" if isinstance(rate, float) else "",
        "ci95_lo": f"{lo:.6f}" if isinstance(lo, float) else "",
        "ci95_hi": f"{hi:.6f}" if isinstance(hi, float) else "",
        "rater_kind": "human_or_agent" if "blind" in rel else "",
        "rater_id": "",
        "rater_method": "blind_items_only" if "blind" in rel else "",
        "source_runs": "",
        "location": "legacy",
        "path": rel,
        "notes": "auto-indexed legacy artifact; schema not normalized",
    }


def find_canonical_checks() -> list[Path]:
    if not CHECKS_DIR.exists():
        return []
    return sorted(p for p in CHECKS_DIR.glob("*/manifest.json"))


def row_from_canonical(manifest_path: Path) -> dict:
    m = read_json(manifest_path)
    check_dir = manifest_path.parent
    rel = check_dir.relative_to(ROOT).as_posix()
    agreement = {}
    ap = check_dir / m.get("files", {}).get("agreement", "agreement.json")
    if ap.exists():
        try:
            agreement = read_json(ap)
        except Exception:
            agreement = {}
    n = agreement.get("n_scored", (m.get("sample") or {}).get("n_items", ""))
    agree = agreement.get("agree", "")
    disagree = agreement.get("disagree", "")
    rate = agreement.get("agreement_rate", "")
    ci = agreement.get("wilson_ci95") or [None, None]
    src_runs = m.get("source_runs") or (m.get("sample") or {}).get("source_runs") or []
    if isinstance(src_runs, list):
        src_runs = "; ".join(str(x) for x in src_runs[:4])
    return {
        "check_id": m.get("check_id", check_dir.name),
        "type": m.get("type", ""),
        "agreement_kind": m.get("agreement_kind", m.get("type", "")),
        "status": m.get("status", ""),
        "date": str(m.get("created_at", ""))[:10],
        "judge_model": (m.get("judge") or {}).get("model", ""),
        "baseline_judge": (m.get("baseline_judge") or {}).get("model", ""),
        "set_id": (m.get("sample") or {}).get("set_id", ""),
        "n_items": n if n is not None else "",
        "agree": agree if agree is not None else "",
        "disagree": disagree if disagree is not None else "",
        "agreement_rate": f"{rate:.6f}" if isinstance(rate, (int, float)) and rate != "" else "",
        "ci95_lo": f"{ci[0]:.6f}" if isinstance(ci[0], float) else "",
        "ci95_hi": f"{ci[1]:.6f}" if isinstance(ci[1], float) else "",
        "rater_kind": (m.get("rater") or {}).get("kind", ""),
        "rater_id": (m.get("rater") or {}).get("id", ""),
        "rater_method": m.get("rater_method", ""),
        "source_runs": src_runs,
        "location": "canonical",
        "path": rel,
        "notes": str(m.get("notes", ""))[:200],
    }


def cmd_index(args: argparse.Namespace) -> int:
    JV_DIR.mkdir(parents=True, exist_ok=True)
    legacy = [legacy_row_from_agreement(p) for p in find_legacy_agreements()]
    canonical = [row_from_canonical(p) for p in find_canonical_checks()]
    # canonical takes precedence by check_id? keep both; mark legacy as superseded if normalized copy exists
    canon_ids = {r["check_id"] for r in canonical}
    canon_sources = set()
    for p in find_canonical_checks():
        try:
            m = read_json(p)
            for s in (m.get("legacy_sources") or []):
                canon_sources.add(s)
        except Exception:
            pass
    for r in legacy:
        if r["path"] in canon_sources:
            r["status"] = "legacy_normalized"
            r["notes"] = (r.get("notes", "") + "; normalized to canonical").strip("; ")
    rows = canonical + legacy
    rows.sort(key=lambda r: (r["location"] != "canonical", r["date"], r["path"]))
    with INDEX_CSV.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=INDEX_COLS)
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, "") for k in INDEX_COLS})
    print(f"indexed {len(canonical)} canonical + {len(legacy)} legacy -> {INDEX_CSV.relative_to(ROOT).as_posix()}")
    return 0


def cmd_index_legacy(args: argparse.Namespace) -> int:
    return cmd_index(args)


def cmd_new_packet(args: argparse.Namespace) -> int:
    # Minimal generator: take predictions jsonl, sample n, emit blinded items+key+manifest template.
    import random
    preds_path = Path(args.predictions)
    if not preds_path.is_absolute():
        preds_path = ROOT / preds_path
    preds = read_jsonl(preds_path)
    if args.n and args.n < len(preds):
        rng = random.Random(args.seed)
        preds = rng.sample(preds, args.n)
    check_id = args.check_id
    check_dir = CHECKS_DIR / check_id
    check_dir.mkdir(parents=True, exist_ok=True)
    items, key = [], []
    for i, r in enumerate(preds, 1):
        iid = f"J{i:03d}"
        qid = r.get("question_id") or r.get("qid") or ""
        items.append({
            "item_id": iid,
            "qid": qid,
            "question": r.get("question", ""),
            "gold": r.get("gold", ""),
            "answer": r.get("answer", ""),
            "question_type": r.get("question_type", ""),
        })
        key.append({
            "item_id": iid,
            "qid": qid,
            "run_path": str(preds_path.relative_to(ROOT).as_posix()),
            "original_judge_label": r.get("judge_label"),
            "source_path": str(preds_path.relative_to(ROOT).as_posix()),
        })
    write_jsonl(check_dir / "items.jsonl", items)
    write_jsonl(check_dir / "key.jsonl", key)
    # verdicts template
    write_jsonl(check_dir / "verdicts.jsonl", [{"item_id": it["item_id"], "rater_label": None, "rater_id": "", "timestamp": "", "note": ""} for it in items])
    manifest = {
        "schema": "judge_validity.v1",
        "check_id": check_id,
        "type": args.type,
        "created_at": now_iso(),
        "status": "draft",
        "judge": {"model": args.judge_model, "prompt_id": args.judge_prompt, "mode": "single"},
        "sample": {"source_runs": [str(preds_path.relative_to(ROOT).as_posix())], "set_id": args.set_id, "selection_rule": f"random_n={args.n},seed={args.seed}" if args.n else "all", "seed": args.seed, "n_items": len(items)},
        "blinding": {"hide_arm_labels": True, "hide_judge_labels": True, "hide_other_model_answers": True},
        "rater": {"kind": "human", "id": ""},
        "files": {"items": "items.jsonl", "key": "key.jsonl", "verdicts": "verdicts.jsonl", "agreement": "agreement.json", "report": "report.md"},
        "notes": args.notes or "",
    }
    write_json(check_dir / "manifest.json", manifest)
    print(f"created {check_dir} with {len(items)} items; fill verdicts.jsonl then run score")
    return 0


# --- normalize known legacy bundles ---

KNOWN_LEGACY = [
    {
        "check_id": "s12-s6-blind25-gains",
        "type": "judge_vs_human",
        "agreement_kind": "judge_vs_blind_rater",
        "items": "spec/stages/s12-reader-fix/checks/s6-blind25-items.json",
        "key": "spec/stages/s12-reader-fix/checks/s6-blind25-key.json",
        "agreement": "spec/stages/s12-reader-fix/checks/s6-blind25-agreement.json",
        "verdicts": None,
        "judge": {"model": "nvidia/nemotron-3-ultra-550b-a55b:free", "prompt_id": "lme/judge_prompts.py::get_anscheck_prompt (s12 reader-fix)", "mode": "single"},
        "rater": {"kind": "agent", "id": "generalPurpose:bc-f150d46a-2b0d-5792-b584-7c0e81b1d9b3"},
        "rater_method": "blind_rater_saw_items_only_no_arm_no_judge_label",
        "sample": {"set_id": "s12-reader-fix pool120 gains", "selection_rule": "25 frozen CUR->arm gains; pre-rated before looking at outcomes"},
        "source_runs": ["results/lme/* (see s12 reader-fix-report.md / pool120 summaries)"],
        "evidence_paths": ["spec/stages/s12-reader-fix/reader-fix-report.md", "spec/stages/s12-reader-fix/checks/s6-blind25-agreement.json"],
        "notes": "S12 blind25 gains. Judge=Nemotron 3 Ultra free per s12 report. Rater verdicts extracted from agreement rows.",
    },
    {
        "check_id": "s12-s6-blind-losses",
        "type": "judge_vs_human",
        "agreement_kind": "judge_vs_blind_rater",
        "items": "spec/stages/s12-reader-fix/checks/s6-blind-losses-items.json",
        "key": "spec/stages/s12-reader-fix/checks/s6-blind-losses-key.json",
        "agreement": "spec/stages/s12-reader-fix/checks/s6-blind-losses-agreement.json",
        "verdicts": None,
        "judge": {"model": "nvidia/nemotron-3-ultra-550b-a55b:free", "prompt_id": "lme/judge_prompts.py::get_anscheck_prompt (s12 reader-fix)", "mode": "single"},
        "rater": {"kind": "agent", "id": "s12-blind-losses-rater"},
        "rater_method": "blind_rater_saw_items_only_no_arm_no_judge_label",
        "sample": {"set_id": "s12-reader-fix pool120 losses", "selection_rule": "S12 blind losses sample"},
        "source_runs": ["results/lme/* (see s12 reader-fix-report.md / pool120 summaries)"],
        "evidence_paths": ["spec/stages/s12-reader-fix/reader-fix-report.md", "spec/stages/s12-reader-fix/checks/s6-blind-losses-agreement.json"],
        "notes": "S12 blind losses.",
    },
    {
        "check_id": "s12-s6-blind-combined",
        "type": "judge_vs_human",
        "agreement_kind": "judge_vs_blind_rater",
        "items": None,
        "key": None,
        "agreement": "spec/stages/s12-reader-fix/checks/s6-blind-combined-agreement.json",
        "verdicts": None,
        "judge": {"model": "nvidia/nemotron-3-ultra-550b-a55b:free", "prompt_id": "lme/judge_prompts.py::get_anscheck_prompt (s12 reader-fix)", "mode": "single"},
        "rater": {"kind": "agent", "id": "s12-blind-combined-rater"},
        "rater_method": "blind_rater_saw_items_only_no_arm_no_judge_label",
        "sample": {"set_id": "s12-reader-fix pool120 gains+losses", "selection_rule": "S12 combined blind gains+losses; synthesized from agreement rows"},
        "source_runs": ["results/lme/* (see s12 reader-fix-report.md / pool120 summaries)"],
        "evidence_paths": ["spec/stages/s12-reader-fix/reader-fix-report.md", "spec/stages/s12-reader-fix/checks/s6-blind-combined-agreement.json"],
        "notes": "S12 combined gains+losses. Overlaps component checks.",
    },
    {
        "check_id": "s13-fresh-v1-blind",
        "type": "judge_vs_human",
        "agreement_kind": "judge_vs_blind_rater",
        "items": "spec/stages/s13-reader-robustness/checks/fresh-v1-blind-items.json",
        "key": "spec/stages/s13-reader-robustness/checks/fresh-v1-blind-key.json",
        "agreement": "spec/stages/s13-reader-robustness/checks/fresh-v1-blind-agreement.json",
        "verdicts": "spec/stages/s13-reader-robustness/checks/fresh-v1-blind-verdicts.json",
        "judge": {"model": "nvidia/nemotron-3-ultra-550b-a55b:free", "prompt_id": "lme/judge_prompts.py::get_anscheck_prompt (s13 same Ultra judge as s12, per brief)", "mode": "single"},
        "rater": {"kind": "agent_or_human", "id": "s13-fresh-v1-blind-rater"},
        "rater_method": "blind_rater_saw_items_only_no_arm_no_judge_label; 34 anonymised answers on 10 discordant questions per close note",
        "sample": {"set_id": "s13 fresh_v1 (40q, 32 primary)", "selection_rule": "Discordant-question blind sample; see fresh-v1 report/close note"},
        "source_runs": [
            "results/lme/S13-CUR-RERUN__fresh_v1/20261128_105053",
            "results/lme/S13-CUR-RERUN-2__fresh_v1/20261128_111516",
            "results/lme/S13-TEMP__fresh_v1/20261128_105613",
            "results/lme/S13-TEMP-2__fresh_v1/20261128_112058",
            "results/lme/S13-SCRATCH-ONLY__fresh_v1/20261128_110236",
            "results/lme/S13-TEMP-WORDS-ONLY__fresh_v1/20261128_110858",
        ],
        "evidence_paths": ["spec/stages/s13-reader-robustness/reader-close-note.md", "spec/stages/s13-reader-robustness/checks/fresh-v1-report.json", "spec/stages/s13-reader-robustness/checks/fresh-v1-blind-agreement.json"],
        "notes": "S13 fresh-v1 blind judge-vs-rater. Reader Nemotron 3.5 Super VL free; judge same Ultra as s12 (per s13 brief).",
    },
    {
        "check_id": "s13-c1-blind",
        "type": "judge_vs_human",
        "agreement_kind": "judge_vs_blind_rater",
        "items": "spec/stages/s13-reader-robustness/checks/c1-blind-items.json",
        "key": "spec/stages/s13-reader-robustness/checks/c1-blind-key.json",
        "agreement": "spec/stages/s13-reader-robustness/checks/c1-blind-agreement.json",
        "verdicts": "spec/stages/s13-reader-robustness/checks/c1-blind-verdicts.json",
        "judge": {"model": "nvidia/nemotron-3-ultra-550b-a55b:free", "prompt_id": "lme/judge_prompts.py::get_anscheck_prompt (s13 same Ultra judge as s12, per brief)", "mode": "single"},
        "rater": {"kind": "agent_or_human", "id": "s13-c1-blind-rater"},
        "rater_method": "blind_rater_saw_items_only_no_arm_no_judge_label",
        "sample": {"set_id": "s13 c1", "selection_rule": "S13 C1 blind sample"},
        "evidence_paths": ["spec/stages/s13-reader-robustness/checks/c1-blind-agreement.json"],
        "notes": "S13 C1 blind agreement.",
    },
    {
        "check_id": "s13-s5-blind",
        "type": "judge_vs_human",
        "agreement_kind": "judge_vs_blind_rater",
        "items": "spec/stages/s13-reader-robustness/checks/s5-blind-items.json",
        "key": "spec/stages/s13-reader-robustness/checks/s5-blind-key.json",
        "agreement": "spec/stages/s13-reader-robustness/checks/s5-blind-agreement.json",
        "verdicts": "spec/stages/s13-reader-robustness/checks/s5-blind-verdicts.json",
        "judge": {"model": "nvidia/nemotron-3-ultra-550b-a55b:free", "prompt_id": "lme/judge_prompts.py::get_anscheck_prompt (s13 same Ultra judge as s12, per brief)", "mode": "single"},
        "rater": {"kind": "agent_or_human", "id": "s13-s5-blind-rater"},
        "rater_method": "blind_rater_saw_items_only_no_arm_no_judge_label",
        "sample": {"set_id": "s13 s5", "selection_rule": "S13 S5 blind sample"},
        "evidence_paths": ["spec/stages/s13-reader-robustness/checks/s5-blind-agreement.json"],
        "notes": "S13 S5 blind agreement.",
    },
    {
        "check_id": "s13-s4-blind2",
        "type": "judge_vs_human",
        "agreement_kind": "judge_vs_blind_rater",
        "items": "spec/stages/s13-reader-robustness/checks/s4-blind2-items.json",
        "key": "spec/stages/s13-reader-robustness/checks/s4-blind2-key.json",
        "agreement": "spec/stages/s13-reader-robustness/checks/s4-blind2-agreement.json",
        "verdicts": "spec/stages/s13-reader-robustness/checks/s4-blind2-verdicts.json",
        "judge": {"model": "nvidia/nemotron-3-ultra-550b-a55b:free", "prompt_id": "lme/judge_prompts.py::get_anscheck_prompt (s13 same Ultra judge as s12, per brief)", "mode": "single"},
        "rater": {"kind": "agent_or_human", "id": "s13-s4-blind2-rater"},
        "rater_method": "blind_rater_saw_items_only_no_arm_no_judge_label",
        "sample": {"set_id": "s13 s4", "selection_rule": "S13 S4 blind2 sample"},
        "evidence_paths": ["spec/stages/s13-reader-robustness/checks/s4-blind2-agreement.json"],
        "notes": "S13 S4 blind2 agreement.",
    },
]


def _load_legacy_rows(path: Path) -> list[dict]:
    obj = read_json_or_jsonl(path)
    if isinstance(obj, list):
        return obj
    if isinstance(obj, dict):
        for k in ("items", "rows", "verdicts", "data"):
            if isinstance(obj.get(k), list):
                return obj[k]
        # dict keyed by id -> list of records
        vals = list(obj.values())
        if vals and all(isinstance(v, dict) for v in vals):
            out = []
            for k, v in obj.items():
                if "id" not in v and "item_id" not in v:
                    v = {"id": k, **v}
                out.append(v)
            return out
    return []


def _agreement_rows(agreement_obj: dict) -> list[dict]:
    if isinstance(agreement_obj.get("rows"), list):
        return agreement_obj["rows"]
    rows = []
    for k in ("combined", "gains", "losses"):
        v = agreement_obj.get(k)
        if isinstance(v, dict) and isinstance(v.get("rows"), list):
            for r in v["rows"]:
                rr = dict(r)
                rr.setdefault("_section", k)
                rows.append(rr)
    return rows


def _extract_verdicts_from_agreement(agreement_obj: dict) -> list[dict]:
    rows = _agreement_rows(agreement_obj)
    out = []
    for r in rows:
        iid = str(r.get("item_id") or r.get("id") or "")
        if not iid:
            continue
        rv = r.get("rater")
        if isinstance(rv, str):
            rv = rv.strip().lower() in {"correct", "yes", "true", "1"}
        elif rv is not None:
            rv = bool(rv)
        out.append({
            "item_id": iid,
            "rater_label": rv,
            "rater_id": "legacy-embedded",
            "timestamp": "",
            "note": str(r.get("note", "")),
        })
    if out:
        return out
    # s4-blind2 style: {"rater": {"C1":"CORRECT",...}, "disagreements":[...]}
    rmap = agreement_obj.get("rater")
    if isinstance(rmap, dict):
        for iid, rv in rmap.items():
            if isinstance(rv, str):
                val = rv.strip().lower() in {"correct", "yes", "true", "1"}
            elif isinstance(rv, bool):
                val = rv
            else:
                val = None
            out.append({"item_id": str(iid), "rater_label": val, "rater_id": "legacy-embedded", "timestamp": "", "note": ""})
    return out


def normalize_one(spec: dict) -> dict:
    check_id = spec["check_id"]
    check_dir = CHECKS_DIR / check_id
    check_dir.mkdir(parents=True, exist_ok=True)
    legacy_sources = []

    def _copy_as_jsonl(src_rel: str | None, dst_name: str) -> Path | None:
        if not src_rel:
            return None
        src = ROOT / src_rel
        if not src.exists():
            return None
        legacy_sources.append(src_rel)
        rows = _load_legacy_rows(src)
        dst = check_dir / dst_name
        write_jsonl(dst, rows)
        return dst

    items_p = _copy_as_jsonl(spec.get("items"), "items.jsonl")
    key_p = _copy_as_jsonl(spec.get("key"), "key.jsonl")

    verdicts_rel = spec.get("verdicts")
    verdicts_rows = []
    agreement_rel = spec.get("agreement")
    agreement_obj = None
    if agreement_rel and (ROOT / agreement_rel).exists():
        legacy_sources.append(agreement_rel)
        agreement_obj = read_json((ROOT / agreement_rel))
    if verdicts_rel:
        vp = ROOT / verdicts_rel
        if vp.exists():
            legacy_sources.append(verdicts_rel)
            verdicts_rows = _load_legacy_rows(vp)
    if not verdicts_rows and agreement_obj is not None:
        verdicts_rows = _extract_verdicts_from_agreement(agreement_obj)

    # synthesize items/key from embedded agreement rows when missing
    if (items_p is None or key_p is None) and agreement_obj is not None:
        arows = _agreement_rows(agreement_obj)
        if arows and any(r.get("question") for r in arows):
            if items_p is None:
                items_rows = []
                for r in arows:
                    iid = str(r.get("item_id") or r.get("id") or "")
                    items_rows.append({
                        "item_id": iid, "qid": r.get("qid", ""), "question": r.get("question", ""),
                        "gold": r.get("gold", ""), "answer": r.get("answer", ""),
                        "question_type": r.get("question_type", ""),
                    })
                items_p = check_dir / "items.jsonl"
                write_jsonl(items_p, items_rows)
            if key_p is None:
                key_rows = []
                for r in arows:
                    iid = str(r.get("item_id") or r.get("id") or "")
                    jl = r.get("llm_judge", r.get("judge", r.get("original_judge_label")))
                    key_rows.append({
                        "item_id": iid, "qid": r.get("qid", ""), "arm": r.get("arm"),
                        "original_judge_label": jl, "source_path": agreement_rel,
                        "section": r.get("_section", ""),
                    })
                key_p = check_dir / "key.jsonl"
                write_jsonl(key_p, key_rows)
    # normalize verdict rows
    norm_verdicts = []
    for r in verdicts_rows:
        iid = str(r.get("item_id") or r.get("id") or "")
        if not iid:
            continue
        label = r.get("rater_label")
        if label is None and "correct" in r:
            label = r["correct"]
        if label is None and "blind" in r:
            label = r["blind"]
        if isinstance(label, str):
            ll = label.strip().lower()
            if ll in {"correct", "yes", "true", "1"}:
                label = True
            elif ll in {"incorrect", "no", "false", "0"}:
                label = False
        if label is not None and not isinstance(label, bool):
            try:
                label = bool(label)
            except Exception:
                label = None
        norm_verdicts.append({
            "item_id": iid,
            "rater_label": label,
            "rater_id": r.get("rater_id", spec.get("rater", {}).get("id", "legacy")),
            "timestamp": r.get("timestamp", ""),
            "note": r.get("note", ""),
        })
    write_jsonl(check_dir / "verdicts.jsonl", norm_verdicts)

    # determine n from items or verdicts
    n_items = 0
    if items_p and items_p.exists():
        n_items = len(read_jsonl(items_p))
    elif norm_verdicts:
        n_items = len(norm_verdicts)

    existing_manifest = {}
    mp = check_dir / "manifest.json"
    if mp.exists():
        try:
            existing_manifest = read_json(mp)
        except Exception:
            existing_manifest = {}
    manifest = {
        "schema": "judge_validity.v1",
        "check_id": check_id,
        "type": spec.get("type", "judge_vs_human"),
        "agreement_kind": spec.get("agreement_kind", existing_manifest.get("agreement_kind", spec.get("type", "judge_vs_human"))),
        "created_at": existing_manifest.get("created_at", now_iso()),
        "normalized_at": now_iso(),
        "status": "normalized_legacy",
        "judge": {**spec.get("judge", {}), **(existing_manifest.get("judge") or {})} if not spec.get("judge") else spec.get("judge", {}),
        "sample": {**spec.get("sample", {}), "n_items": n_items, **({"source_runs": spec.get("source_runs")} if spec.get("source_runs") else {})},
        "blinding": {"hide_arm_labels": True, "hide_judge_labels": True, "hide_other_model_answers": True},
        "rater": spec.get("rater", {}),
        "files": {"items": "items.jsonl", "key": "key.jsonl", "verdicts": "verdicts.jsonl", "agreement": "agreement.json", "report": "report.md"},
        "legacy_sources": legacy_sources,
        "notes": spec.get("notes", ""),
    }
    # preserve manually curated provenance fields
    for k in ("source_runs", "run_refs", "rater_method", "evidence_paths", "comparison"):
        if k in existing_manifest and k not in manifest:
            manifest[k] = existing_manifest[k]
        if k in spec:
            manifest[k] = spec[k]
    write_json(check_dir / "manifest.json", manifest)

    # score
    key = load_key(check_dir / "key.jsonl") if (check_dir / "key.jsonl").exists() else {}
    verdicts = load_verdicts(check_dir / "verdicts.jsonl")
    agreement = compute_agreement(manifest, key, verdicts)
    # if no key/judge labels, fallback to legacy agreement
    if agreement["n_scored"] == 0 and spec.get("agreement"):
        ap = ROOT / spec["agreement"]
        if ap.exists():
            legacy_ag = read_json(ap)
            agreement["legacy_agreement_fallback"] = {
                "path": spec["agreement"],
                "n": legacy_ag.get("n_answers", legacy_ag.get("n")),
                "agree": legacy_ag.get("agree"),
                "disagree": legacy_ag.get("disagree"),
            }
            # try to fill top-level if possible
            ln = legacy_ag.get("n_answers", legacy_ag.get("n"))
            la = legacy_ag.get("agree")
            if ln is not None and la is not None:
                try:
                    ln, la = int(ln), int(la)
                    ld = int(legacy_ag.get("disagree", ln - la))
                    lo, hi = wilson_ci(la, ln)
                    agreement.update({"n_scored": ln, "agree": la, "disagree": ld, "agreement_rate": la/ln if ln else None, "wilson_ci95": [lo, hi]})
                except Exception:
                    pass
    write_json(check_dir / "agreement.json", agreement)
    write_report(check_dir, manifest, agreement)
    return {"check_id": check_id, "n_scored": agreement.get("n_scored"), "agree": agreement.get("agree"), "disagree": agreement.get("disagree")}


def cmd_normalize_legacy(args: argparse.Namespace) -> int:
    results = []
    for spec in KNOWN_LEGACY:
        try:
            r = normalize_one(spec)
            results.append(r)
            print(f"normalized {r['check_id']}: n={r['n_scored']} agree={r['agree']} disagree={r['disagree']}")
        except Exception as e:
            print(f"FAILED {spec['check_id']}: {e}")
    cmd_index(args)
    return 0


def main() -> int:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("index")
    sub.add_parser("index-legacy")
    sub.add_parser("normalize-legacy")
    sc = sub.add_parser("score")
    sc.add_argument("--check-dir", required=True)
    np = sub.add_parser("new-packet")
    np.add_argument("--check-id", required=True)
    np.add_argument("--predictions", required=True)
    np.add_argument("--n", type=int, default=0)
    np.add_argument("--seed", type=int, default=42)
    np.add_argument("--type", default="judge_vs_human")
    np.add_argument("--judge-model", default="")
    np.add_argument("--judge-prompt", default="")
    np.add_argument("--set-id", default="")
    np.add_argument("--notes", default="")
    args = ap.parse_args()
    if args.cmd in ("index", "index-legacy"):
        return cmd_index(args)
    if args.cmd == "normalize-legacy":
        return cmd_normalize_legacy(args)
    if args.cmd == "score":
        return cmd_score(args)
    if args.cmd == "new-packet":
        return cmd_new_packet(args)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
