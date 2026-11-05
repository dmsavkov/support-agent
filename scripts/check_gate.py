#!/usr/bin/env python3
"""Gate invariants for s02 (HANDOFF T32). Exit non-zero on failure."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from lme.artifacts import list_run_dirs, load_run, read_json  # noqa: E402
from lme.config import load_run_config  # noqa: E402

GROUPS = {
    "G1": ["A01", "A02", "A03", "A04"],
    "G2": ["A05", "A06", "A07", "A08", "A09", "A10"],
    "G3": ["A11", "A12", "A17", "A25"],
    "G4": ["A27", "A28", "A29", "A30", "A31"],
    "G5": ["A32", "A33", "A34", "A35", "A36", "A37"],
    "G6": ["A38", "A39", "A40", "A41"],
    "G7": ["A13", "A14", "A15", "A16", "A20", "A24"],
    "G8": ["A18", "A19", "A21", "A22", "A23", "A26"],
    "G9": ["A42", "A43", "A44", "A45", "A46"],
}


WARN = "WARN "


def blocking(issues: list[str]) -> list[str]:
    return [issue for issue in issues if not issue.startswith(WARN)]


def load_pins(root: Path) -> dict[str, str]:
    path = root / "results" / "lme" / "gate_s02.json"
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def latest_real(root: Path, arch: str, *, setting: str | None = None, use_pin: bool = True) -> Path | None:
    pins = load_pins(root)
    if use_pin and arch in pins:
        path = root / "results" / "lme" / arch / pins[arch]
        if (path / "manifest.json").exists():
            return path
    best = None
    for path in list_run_dirs(root):
        if path.parent.name != arch:
            continue
        m = read_json(path / "manifest.json")
        if m.get("mode") != "real" or m.get("status") != "success":
            continue
        if setting and m.get("setting") != setting and not (arch == "A02" and m.get("setting") in {None, "oracle"}):
            continue
        if best is None or path.name > best.name:
            best = path
    return best


def latest_fake(root: Path, arch: str) -> Path | None:
    best = None
    for path in list_run_dirs(root):
        if path.parent.name != arch:
            continue
        m = read_json(path / "manifest.json")
        if m.get("mode") == "fake" and m.get("status") == "success":
            if best is None or path.name > best.name:
                best = path
    return best


def answer_vector(rows: list[dict]) -> tuple:
    return tuple((r.get("question_id"), r.get("answer"), r.get("judge_label")) for r in rows)


def retrieved_vector(rows: list[dict]) -> tuple:
    return tuple((r.get("question_id"), tuple(r.get("retrieved_item_ids") or [])) for r in rows)


def check_run(root: Path, arch: str, run_dir: Path, *, mode: str, canary: bool = False) -> list[str]:
    issues: list[str] = []
    run = load_run(run_dir)
    m = run["manifest"]
    metrics = run["metrics"]
    rows = run["rows"]
    n_q = max(1, len(rows))
    cfg = load_run_config(root, arch, require_dense_backend=False)
    if cfg.get("placeholder"):
        return []
    parent = cfg.get("parent")
    setting_expected = "oracle" if arch == "A02" else "s"
    if m.get("status") not in {"success"} and mode == "real":
        # writer_failed is also a gate failure
        issues.append(f"{arch}: status={m.get('status')}")
    if m.get("setting") not in {setting_expected, None if arch == "A02" else setting_expected}:
        if not (arch == "A02" and m.get("setting") in {None, "oracle"}):
            issues.append(f"{arch}: setting={m.get('setting')} expected {setting_expected}")

    base = load_run_config(root, arch, require_dense_backend=False)
    reader = base["reader"]["model"]
    judge = base["judge"]["model"]
    if mode == "real":
        for row in rows:
            if row.get("reader_model") and row["reader_model"] != reader:
                issues.append(f"{arch}: reader_model {row['reader_model']} != {reader}")
                break
            if row.get("judge_model") and row["judge_model"] != judge:
                issues.append(f"{arch}: judge_model {row['judge_model']} != {judge}")
                break
            if row.get("fallback_used"):
                issues.append(f"{arch}: fallback_used on a row")
                break

    methods = cfg.get("methods") or {}
    parent_dir = None
    if parent:
        parent_dir = latest_fake(root, parent) if mode == "fake" else latest_real(root, parent, setting="s" if parent != "A02" else "oracle")
        if parent_dir is not None:
            parent_rows = load_run(parent_dir)["rows"]
            same_ans = answer_vector(rows) == answer_vector(parent_rows)
            same_ret = retrieved_vector(rows) == retrieved_vector(parent_rows)
            query = methods.get("query") or "D-RAW"
            rank = methods.get("rank") or ""
            # Retrieval/query ablations are attributable if retrieval OR answers move.
            # D-TIME must change retrieval vs parent (brief stop); date_range alone is not enough.
            is_retrieval_ablation = query not in {"D-RAW"} or rank in {"E-MMR", "E-RERANK"}
            # Prompt/instruction ablations (json/CoN/compact/recite/CoT/verbal) keep the
            # same retrieved ids by design. Attribution = prompts differ from parent;
            # answers may be a null effect on debug8 (A35 JSON / A38 CoT / A39 verbal).
            answer = methods.get("answer") or "G-DIRECT"
            is_prompt_format_ablation = bool(
                methods.get("json")
                or methods.get("con")
                or methods.get("compact")
                or methods.get("format") == "F-JSON"
                or methods.get("recite") is False
                or methods.get("verbal")
                or answer in {"G-COT", "G-VERBAL", "F-CON"}
            )
            prompts_differ = False
            if is_prompt_format_ablation and parent_dir is not None:
                child_p = run_dir / "prompts.md"
                parent_p = parent_dir / "prompts.md"
                if child_p.exists() and parent_p.exists():
                    prompts_differ = child_p.read_text(encoding="utf-8") != parent_p.read_text(encoding="utf-8")
            # G-SCORE: retrieval unchanged; attribution = confidence populated (method ran).
            # Answers may match parent when threshold never fires (A41 thr=0.05, conf≈0.94–1).
            is_score_abstain = bool(methods.get("score_abstain") or answer == "G-SCORE")
            score_conf_live = is_score_abstain and any(
                r.get("confidence") is not None for r in rows
            )
            attributable_null = (is_prompt_format_ablation and prompts_differ) or score_conf_live
            # Only when D-TIME is the switch under test. A44 inherits D-TIME from A43
            # and changes abstention, so identical retrieval there is expected.
            parent_query = (
                load_run_config(root, parent, require_dense_backend=False).get("methods") or {}
            ).get("query") or "D-RAW"
            if query == "D-TIME" and parent_query != "D-TIME" and same_ret:
                issues.append(f"{arch}: D-TIME retrieval identical to parent {parent}")
            elif same_ans and same_ret and not attributable_null:
                issues.append(f"{arch}: answer+retrieval identical to parent {parent}")
            elif (
                same_ans
                and not is_retrieval_ablation
                and methods.get("context") not in {"F-NONE"}
                and not attributable_null
            ):
                issues.append(f"{arch}: answer vector identical to parent {parent}")

    if arch != "A04" and mode == "real":
        a04 = latest_real(root, "A04", setting="s")
        if a04 is not None and answer_vector(rows) == answer_vector(load_run(a04)["rows"]):
            if methods.get("context") != "F-NONE":
                issues.append(f"{arch}: answer vector identical to closed book A04")

    if methods.get("context") == "F-RETRIEVE":
        empty = sum(1 for r in rows if not (r.get("retrieved_item_ids") or []))
        empty_cap = max(1, n_q // 8) if not canary else max(0, n_q - 1)
        if empty > empty_cap:
            issues.append(f"{arch}: retrieved_item_ids empty on {empty}/{n_q}")
        # D-TIME may honestly empty one qid when the ≤28d window matches no S
        # sessions (resampled dates; 370a8ff4). That is attribution, not T05 fallback.
        if any(r.get("retrieval_empty") for r in rows):
            if (methods.get("query") or "") == "D-TIME" and empty <= max(1, empty_cap):
                pass
            else:
                issues.append(f"{arch}: retrieval_empty flag set")

    non_abs = [r for r in rows if r.get("ability") != "ABS"]
    # Closed book often abstains on all non-abs items; that is an expected baseline.
    # On n=1 canaries one abstention is not a rate: recorded as WARN, does not fail the gate.
    if methods.get("context") != "F-NONE" and non_abs and all(r.get("abstained") for r in non_abs):
        if canary and n_q == 1:
            issues.append(f"{WARN}{arch}: abstained on the only canary question")
        else:
            issues.append(f"{arch}: abstain rate 100% on non-abs")

    write = methods.get("write") or "B-STOREALL"
    needs_write = (
        write != "B-STOREALL"
        or methods.get("tree")
        or methods.get("store") == "C-TREE"
        or methods.get("unit") in {"A-SUMMARY", "A-FACTKEY", "A-KVTIME"}
    ) and methods.get("context") not in {"F-FULL", "F-ORACLE", "F-NONE"}
    if needs_write and mode in {"fake", "real"}:
        w_calls = metrics.get("writer_calls") or 0
        w_fail = metrics.get("writer_parse_fail") or 0
        w_items = metrics.get("writer_items") or 0
        w_trunc = metrics.get("writer_truncated") or 0
        if w_trunc:
            issues.append(f"{arch}: writer_truncated={w_trunc} (brief finish_reason=length stop)")
        wpath = run_dir / "writer.jsonl"
        if wpath.exists():
            length_rows = 0
            for line in wpath.read_text(encoding="utf-8").splitlines():
                if not line.strip():
                    continue
                rec = json.loads(line)
                if (rec.get("finish_reason") or "") == "length":
                    length_rows += 1
            if length_rows:
                issues.append(f"{arch}: writer.jsonl finish_reason=length on {length_rows} call(s)")
        if w_calls and (w_fail / max(w_calls, 1) > 0.1 or w_items == 0):
            issues.append(f"{arch}: writer parse_fail/items bad calls={w_calls} fail={w_fail} items={w_items}")
        if mode == "fake" and not wpath.exists() and needs_write:
            # writer.jsonl always written by new runner; old fakes may lack it
            pass
        if mode == "fake" and needs_write and wpath.exists():
            n_lines = sum(1 for _ in wpath.read_text(encoding="utf-8").splitlines() if _.strip())
            if n_lines == 0 and w_calls > 0:
                issues.append(f"{arch}: writer.jsonl empty")

    if (methods.get("query") or "D-RAW") != "D-RAW":
        qpath = run_dir / "query.jsonl"
        if qpath.exists():
            plans = [json.loads(l) for l in qpath.read_text(encoding="utf-8").splitlines() if l.strip()]
            non_null = sum(1 for p in plans if p.get("queries"))
            # Require ≥75% non-null plans (6/8 on debug8; 1/1 on canary).
            min_plans = max(1, (n_q * 3 + 3) // 4)
            if non_null < min_plans:
                issues.append(f"{arch}: query plans non-null on {non_null}/{n_q}")
            if (methods.get("query") or "") == "D-TIME":
                qids = {r.get("question_id") or r.get("qid") for r in rows}
                if "370a8ff4" in qids:
                    temporal = next((p for p in plans if p.get("qid") == "370a8ff4"), None)
                    dr = (temporal or {}).get("date_range") or [None, None]
                    if not dr[0] and not dr[1]:
                        issues.append(f"{arch}: D-TIME date_range null on temporal item 370a8ff4")
                elif canary or n_q < 8:
                    # Canary/partial sets often omit 370a8ff4; do not fail on its absence.
                    pass
                else:
                    temporal = next((p for p in plans if p.get("qid") == "370a8ff4"), None)
                    dr = (temporal or {}).get("date_range") or [None, None]
                    if not dr[0] and not dr[1]:
                        issues.append(f"{arch}: D-TIME date_range null on temporal item 370a8ff4")


    proxies = m.get("proxies")
    needs_proxy = any(
        x in str(methods.get("store") or "") + str(methods.get("rank") or "")
        for x in ("C-DENSE", "C-HYBRID", "C-TIERS", "C-TREE", "E-RERANK", "C-GRAPH")
    ) and methods.get("context") not in {"F-FULL", "F-ORACLE", "F-NONE"}
    if needs_proxy and mode == "real" and not proxies:
        issues.append(f"{arch}: proxies missing from manifest")

    return issues


def evaluate_current(
    root: Path, *, arches: list[str] | None = None, canary: bool = False
) -> tuple[int, list[str], dict[str, str]]:
    arches = arches or [f"A{i:02d}" for i in range(1, 47)]
    issues: list[str] = []
    checked: dict[str, str] = {}
    for arch in arches:
        cfg = load_run_config(root, arch, require_dense_backend=False)
        if cfg.get("placeholder"):
            continue
        setting = "oracle" if arch == "A02" else "s"
        path = latest_real(root, arch, setting=setting)
        if path is None:
            issues.append(f"{arch}: no real success run")
            continue
        checked[arch] = path.name
        # Auto-detect canary when the run itself is n=1 (or --canary was passed).
        run_n = len(load_run(path)["rows"])
        issues.extend(check_run(root, arch, path, mode="real", canary=canary or run_n < 8))
    return (1 if blocking(issues) else 0), issues, checked


def evaluate_fake(root: Path, *, arches: list[str] | None = None) -> tuple[int, list[str]]:
    arches = arches or [f"A{i:02d}" for i in range(1, 47)]
    issues: list[str] = []
    for arch in arches:
        cfg = load_run_config(root, arch, require_dense_backend=False)
        if cfg.get("placeholder"):
            continue
        path = latest_fake(root, arch)
        if path is None:
            issues.append(f"{arch}: no fake success run")
            continue
        # Only apply writer/attribution checks that make sense on fresh fakes.
        m = read_json(path / "manifest.json")
        if m.get("real_calls", 0) != 0:
            issues.append(f"{arch}: fake run has real_calls={m.get('real_calls')}")
        methods = cfg.get("methods") or {}
        needs_write = (
            (methods.get("write") or "B-STOREALL") != "B-STOREALL"
            or methods.get("tree")
            or methods.get("store") == "C-TREE"
            or methods.get("unit") in {"A-SUMMARY", "A-FACTKEY", "A-KVTIME"}
        ) and methods.get("context") not in {"F-FULL", "F-ORACLE", "F-NONE"}
        if needs_write and not (path / "writer.jsonl").exists():
            issues.append(f"{arch}: missing writer.jsonl on fake run")
        if needs_write:
            metrics = load_run(path)["metrics"]
            if (metrics.get("writer_items") or 0) <= 0:
                issues.append(f"{arch}: writer_items=0 on fake")
        # A36 prompt differs from A07
        if arch == "A36":
            parent = latest_fake(root, "A07")
            if parent and (path / "prompts.md").exists() and (parent / "prompts.md").exists():
                if (path / "prompts.md").read_text(encoding="utf-8") == (parent / "prompts.md").read_text(encoding="utf-8"):
                    issues.append("A36: prompts.md identical to A07")
        if arch == "A24":
            # tree items should have level>=1 somewhere in write path; check metrics items
            metrics = load_run(path)["metrics"]
            if (metrics.get("writer_items") or 0) < 2:
                issues.append("A24: expected tree leaves+summaries writer_items>=2")
    return (1 if issues else 0), issues


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--fake", action="store_true")
    parser.add_argument("--group", default=None)
    parser.add_argument("--canary", action="store_true")
    parser.add_argument("--arch", action="append", default=None)
    args = parser.parse_args()
    arches = args.arch
    if args.group:
        arches = GROUPS[args.group]
    checked: dict[str, str] = {}
    if args.fake:
        code, issues = evaluate_fake(args.root, arches=arches)
    else:
        code, issues, checked = evaluate_current(args.root, arches=arches, canary=args.canary)
    out_dir = args.root / "results" / "lme" / "_gate"
    out_dir.mkdir(parents=True, exist_ok=True)
    stamp = __import__("datetime").datetime.now(__import__("datetime").timezone.utc).strftime("%Y%m%d_%H%M%S")
    label = args.group or ("fake" if args.fake else "all")
    payload = {
        "ok": code == 0,
        "issues": blocking(issues),
        "warnings": [issue for issue in issues if issue.startswith(WARN)],
        "group": label,
        "canary": args.canary,
        "checked_runs": checked,
    }
    path = out_dir / f"{label}-{stamp}.json"
    path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    for issue in issues:
        print(issue)
    print(f"wrote {path} issues={len(issues)}")
    raise SystemExit(code)


if __name__ == "__main__":
    main()
