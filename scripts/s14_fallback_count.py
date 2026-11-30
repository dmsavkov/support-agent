#!/usr/bin/env python3
"""s14 Phase 0 (V5): historical fallback count for the query methods. Zero model calls.

`lme/query.py::plan_query` silently replaced a failed plan by the raw question and logged nothing about it.
What survives in `query.jsonl` is the final `queries` list, so a fallback is recovered from its shape:

  D-DECOMP  success -> [sub-queries (1..4)] + [question]; failure -> [question]. len == 1 is exact.
  D-MULTI   success -> [question] + [paraphrases (1..3)];  failure -> [question]. len == 1 is exact.
  D-HYDE    success -> hyde_texts non-empty; failure (empty reply) -> empty. Exact.
  D-REWRITE queries == [rewrite, question]; an empty reply gives rewrite == question, but so does a model that
            echoes the question. Upper bound only.
  D-STEPBACK empty step and step == question both give [question]. Upper bound only.
  D-TIME    parse failure, a null reply and an over-long window all end in the same forced window (28 days
            ending at the question date; before 2026-10-30 no window, or 120 days on keyword questions), and
            the raw reply is not saved. Upper bound only: window is null or equals a default window.

Rule (methods.md V5): rate >= 25 % INVALID; 10-25 % partially run; < 10 % keep with note. An upper bound
below 10 % settles the band; an upper bound at or above 10 % leaves it UNDETERMINED.
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any

from loguru import logger
from pydantic import BaseModel, ConfigDict, ValidationError

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from scripts.s14_build_ledger import Manifest, base_arch, load_manifest, query_method, read_json, read_jsonl  # noqa: E402

STAGE_REL = "spec/stages/s14-closeout"
OUT_JSON = "checks/fallback-count.json"
OUT_MD = "checks/fallback-count.md"

METHODS = ("D-DECOMP", "D-MULTI", "D-REWRITE", "D-STEPBACK", "D-TIME", "D-HYDE")
EXACT = {"D-DECOMP": True, "D-MULTI": True, "D-HYDE": True, "D-REWRITE": False, "D-STEPBACK": False, "D-TIME": False}
DTIME_DEFAULT_DAYS = (28, 120)

INVALID_AT, PARTIAL_AT = 0.25, 0.10


class QueryRow(BaseModel):
    model_config = ConfigDict(extra="ignore")

    qid: str
    queries: list[str]
    date_range: list[str | None] | None = None
    hyde_texts: list[str] | None = None


class PredInfo(BaseModel):
    model_config = ConfigDict(extra="ignore")

    question_id: str
    question: str | None = None
    question_date: str | None = None


def band(rate: float | None) -> str:
    if rate is None:
        return "NO_DATA"
    if rate >= INVALID_AT:
        return "INVALID"
    if rate >= PARTIAL_AT:
        return "PARTIALLY_RUN"
    return "KEEP_WITH_NOTE"


def rule_status(rate: float | None, exact: bool) -> str:
    """Band for an exact rate; for an upper bound only a bound below 10 % settles it."""
    if rate is None:
        return "NO_DATA"
    if exact:
        return band(rate)
    if rate < PARTIAL_AT:
        return "KEEP_WITH_NOTE (upper bound)"
    return f"UNDETERMINED (upper bound {rate:.1%}; true rate in [0, {rate:.1%}])"


def _norm(text: str | None) -> str:
    return (text or "").strip()


def _no_model_window(date_range: list[str | None] | None, question_date: str | None) -> bool | None:
    """True if the logged D-TIME window is null or equals a default window (28 d now, 120 d before 2026-10-30).

    None when the window is set but the question date is missing, so the comparison is impossible.
    """
    if not date_range or all(x is None for x in date_range):
        return True
    if len(date_range) != 2 or not question_date:
        return None
    try:
        end = datetime.strptime(question_date[:10], "%Y-%m-%d")
    except ValueError:
        return None
    pair = (str(date_range[0])[:10], str(date_range[1])[:10])
    defaults = {((end - timedelta(days=d)).strftime("%Y-%m-%d"), end.strftime("%Y-%m-%d")) for d in DTIME_DEFAULT_DAYS}
    return pair in defaults


def count_run(method: str, rows: list[QueryRow], preds: dict[str, PredInfo]) -> dict[str, Any]:
    """Fallback count for one run's query log. `fallback` is exact or an upper bound per `EXACT[method]`."""
    fallback = noop = comparable = 0
    for row in rows:
        info = preds.get(row.qid)
        question = _norm(info.question) if info else None
        if method in ("D-DECOMP", "D-MULTI", "D-STEPBACK"):
            is_fb = len(row.queries) == 1
        elif method == "D-REWRITE":
            is_fb = bool(question) and _norm(row.queries[0]) == question
        elif method == "D-HYDE":
            is_fb = not row.hyde_texts
        else:
            verdict = _no_model_window(row.date_range, info.question_date if info else None)
            if verdict is not None:
                comparable += 1
            is_fb = bool(verdict)
        fallback += is_fb
        if method in ("D-DECOMP", "D-MULTI") and question:
            noop += all(_norm(q) == question for q in row.queries)
    n = len(rows)
    out: dict[str, Any] = {
        "n_logged": n,
        "fallback_n": fallback,
        "fallback_rate": (fallback / n) if n else None,
    }
    if method in ("D-DECOMP", "D-MULTI"):
        out["noop_plan_n"] = noop
        out["noop_plan_rate"] = (noop / n) if n else None
    if method == "D-TIME":
        out["comparable_windows"] = comparable
    return out


def _preds(run_dir: Path) -> dict[str, PredInfo]:
    path = run_dir / "predictions.jsonl"
    out: dict[str, PredInfo] = {}
    if not path.exists():
        return out
    for raw in read_jsonl(path):
        try:
            info = PredInfo.model_validate(raw)
        except ValidationError:
            continue
        out[info.question_id] = info
    return out


def _run_row(mpath: Path, method: str, manifest: Manifest) -> dict[str, Any]:
    run_dir = mpath.parent
    rel = f"{run_dir.parent.name}/{run_dir.name}"
    base: dict[str, Any] = {
        "arch": base_arch(manifest.arch or run_dir.parent.name),
        "run": rel,
        "method": method,
        "mode": manifest.mode or "none",
        "real_calls": manifest.real_calls or 0,
        "set": manifest.set,
        "n_questions": None,
        "exact": EXACT[method],
    }
    is_real = manifest.mode in (None, "real") and (manifest.real_calls or 0) > 0
    if not is_real:
        return {**base, "status": "excluded_not_real", "reason": f"mode={manifest.mode or 'none'}, real_calls={manifest.real_calls or 0}"}
    qpath = run_dir / "query.jsonl"
    if not qpath.exists():
        return {**base, "status": "not_recoverable", "reason": "run has no query.jsonl (first written 2026-10-29 16:00 UTC); no calls.jsonl either"}
    rows: list[QueryRow] = []
    for raw in read_jsonl(qpath):
        try:
            rows.append(QueryRow.model_validate(raw))
        except ValidationError:
            continue
    if not rows:
        return {**base, "status": "not_recoverable", "reason": "query.jsonl is empty or unparseable"}
    if method == "D-HYDE" and any(r.hyde_texts is None for r in rows):
        return {**base, "status": "not_recoverable", "reason": "query.jsonl rows lack the hyde_texts field (added after this run)"}
    stats = count_run(method, rows, _preds(run_dir))
    stats["rule_status"] = rule_status(stats["fallback_rate"], EXACT[method])
    return {**base, "status": "counted", "reason": "", **stats}


def build_report(root: Path = ROOT) -> dict[str, Any]:
    results = root / "results" / "lme"
    runs: list[dict[str, Any]] = []
    manifests = sorted(results.glob("*/*/manifest.json"))
    logger.info("scanning {} manifests for query-method runs", len(manifests))
    for mpath in manifests:
        method = query_method(mpath.parent)
        if method not in METHODS:
            continue
        manifest = load_manifest(mpath)
        if manifest is None:
            continue
        runs.append(_run_row(mpath, method, manifest))
    methods: dict[str, Any] = {}
    for method in METHODS:
        mine = [r for r in runs if r["method"] == method]
        counted = [r for r in mine if r["status"] == "counted"]
        rows = sum(r["n_logged"] for r in counted)
        fb = sum(r["fallback_n"] for r in counted)
        rate = (fb / rows) if rows else None
        largest = max(counted, key=lambda r: r["n_logged"], default=None)
        methods[method] = {
            "exact": EXACT[method],
            "runs_total": len(mine),
            "runs_counted": len(counted),
            "runs_not_recoverable": sum(r["status"] == "not_recoverable" for r in mine),
            "runs_excluded_not_real": sum(r["status"] == "excluded_not_real" for r in mine),
            "pooled_rows": rows,
            "pooled_fallback_n": fb,
            "pooled_rate": rate,
            "pooled_rule_status": rule_status(rate, EXACT[method]),
            "largest_run": largest["run"] if largest else None,
            "largest_run_n": largest["n_logged"] if largest else None,
            "largest_run_rate": largest["fallback_rate"] if largest else None,
            "largest_run_rule_status": largest["rule_status"] if largest else None,
            "largest_run_noop_rate": largest.get("noop_plan_rate") if largest else None,
        }
    logger.info("counted {} runs across {} methods", sum(m["runs_counted"] for m in methods.values()), len(METHODS))
    return {
        "rule": {"invalid_at": INVALID_AT, "partially_run_at": PARTIAL_AT, "source": "methods.md V5"},
        "methods": methods,
        "runs": runs,
        "brief_example_check": brief_example_check(runs),
    }


def brief_example_check(runs: list[dict[str, Any]]) -> dict[str, Any]:
    """brief.md quotes `DECOMP fell back ... on 14/61 (23%)`; test it against the 61-question M runs."""
    m61 = [r for r in runs if r["method"] == "D-DECOMP" and r["status"] == "counted" and r["n_logged"] == 61]
    return {
        "claim": "DECOMP fell back to the raw question on 14/61 (23%)",
        "runs": [
            {
                "run": r["run"],
                "fallback_n": r["fallback_n"],
                "noop_plan_n": r.get("noop_plan_n"),
                "n": r["n_logged"],
            }
            for r in m61
        ],
        "reproduced": any(r["fallback_n"] == 14 for r in m61),
    }


def _pct(value: float | None) -> str:
    return "n/a" if value is None else f"{value:.1%}"


def _table(header: list[str], body: list[list[Any]]) -> str:
    lines = ["| " + " | ".join(header) + " |", "|" + "|".join("---" for _ in header) + "|"]
    lines += ["| " + " | ".join(str(c) for c in row) + " |" for row in body]
    return "\n".join(lines)


def render_md(report: dict[str, Any]) -> str:
    out = ["# fallback count (s14 V5)", ""]
    out.append(
        "Generated by `scripts/s14_fallback_count.py` (0 model calls) from saved `query.jsonl` files. "
        "Rule: >= 25 % INVALID, 10-25 % partially run, < 10 % keep with note. Fake and proxy runs are not counted."
    )
    out += ["", "## 1. Per method", ""]
    body = []
    for method, m in report["methods"].items():
        body.append(
            [
                method,
                "exact" if m["exact"] else "upper bound",
                f"{m['runs_counted']}/{m['runs_total']}",
                m["runs_not_recoverable"],
                m["pooled_rows"],
                m["pooled_fallback_n"],
                _pct(m["pooled_rate"]),
                m["pooled_rule_status"],
            ]
        )
    out.append(_table(["method", "measure", "runs counted/total", "real runs not recoverable", "rows", "fallback rows", "rate", "rule status"], body))
    out += [
        "",
        "Pooled rows repeat the same questions across reruns of an arm, so the pooled rate weights reruns equally; "
        "the per-run table below is the unit of record.",
    ]
    check = report["brief_example_check"]
    out += ["", "## 2. The brief's 14/61 DECOMP figure", ""]
    if check["reproduced"]:
        out.append("Reproduced in at least one 61-question run (see the table).")
    else:
        out.append(
            "**Not reproduced.** `brief.md` (Vision, contrast pairs) quotes `DECOMP fell back ... on 14/61 (23%)` as an "
            "illustration of the wanted report style; the historical logs do not contain it. In the 61-question M runs "
            "the parse never fell back (`len(queries) == 1` in 0 rows). The nearest figure is the share of rows whose "
            "plan was a no-op (every sub-query equal to the raw question, so retrieval equals the raw question):"
        )
        out += [
            "",
            _table(
                ["run", "n", "exact fallback", "no-op plan", "band if no-ops counted"],
                [[r["run"], r["n"], r["fallback_n"], r["noop_plan_n"], band(r["noop_plan_n"] / r["n"])] for r in check["runs"]],
            ),
        ]
        out.append(
            "\nThe no-op share is a different quantity (the model returned the question itself as the only sub-query). "
            "It is reported beside the exact rate; the rule is applied to the exact rate."
        )
    out += ["", "## 3. Per run", ""]
    body = []
    for r in sorted(report["runs"], key=lambda r: (r["method"], r["run"])):
        if r["status"] == "excluded_not_real":
            continue
        if r["status"] == "counted":
            noop = _pct(r.get("noop_plan_rate")) if "noop_plan_rate" in r else "-"
            body.append([r["method"], r["run"], r["set"], r["n_logged"], r["fallback_n"], _pct(r["fallback_rate"]), noop, r["rule_status"]])
        else:
            body.append([r["method"], r["run"], r["set"], "-", "-", "-", "-", f"NOT RECOVERABLE: {r['reason']}"])
    out.append(_table(["method", "run", "set", "n logged", "fallback rows", "rate", "no-op plan", "rule status"], body))
    n_excl = sum(r["status"] == "excluded_not_real" for r in report["runs"])
    out += [
        "",
        f"{n_excl} fake / proxy / zero-call runs of these methods are left out of the table.",
        "",
        "## 4. What is and is not recoverable",
        "",
        "- **D-DECOMP, D-MULTI, D-HYDE:** exact. A successful plan always has at least two queries (DECOMP, MULTI) or a non-empty "
        "`hyde_texts`; a failed parse gives exactly the raw question.",
        "- **D-REWRITE, D-STEPBACK:** only an upper bound. An empty model reply and a model that echoes the question give the same "
        "log row, and the reply text is not saved.",
        "- **D-TIME:** the exact parse-failure count is not recoverable. `_clamp_dtime_window` turns a parse failure, a "
        "null reply and a window longer than 28 days into the same default window (before 2026-10-30: no window at all, or 120 days "
        "on keyword questions), and the raw reply is not in `query.jsonl` or `calls.jsonl`. The reported figure is the share of rows "
        "whose logged window is null or equals a default window (question date - 28 d or - 120 d, question date): an upper bound. "
        "Where it is near 100 % every logged window is indistinguishable from the default, so no window can be shown to come from "
        "the model. D-TIME is INVALID anyway (ledger V3: forced window).",
        "- **Real runs made before 2026-10-29 16:00 UTC** wrote no `query.jsonl` and no `calls.jsonl`: not recoverable. All are debug8-sized. "
        "The first D-HYDE log (A29/20261029_161609) has no `hyde_texts` field, so it is not recoverable either.",
        "- Raw model replies exist only in the untracked transport cache (`cache/llm/<setting>/v2/query/`); it is not part of the "
        "committed run folders and is absent for setting `s` on this checkout, so it is not used here.",
        "- **Smoke-size runs** (n < 8) are listed but carry no weight: one question moves the rate by 100 %.",
        "",
    ]
    return "\n".join(out)


def write_outputs(report: dict[str, Any], out_dir: Path) -> tuple[Path, Path]:
    jpath = out_dir / OUT_JSON
    mpath = out_dir / OUT_MD
    jpath.parent.mkdir(parents=True, exist_ok=True)
    jpath.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    mpath.write_text(render_md(report), encoding="utf-8")
    logger.info("wrote {} and {}", jpath, mpath)
    return jpath, mpath


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--out-dir", type=Path, default=None)
    args = parser.parse_args(argv)
    report = build_report(args.root)
    write_outputs(report, args.out_dir or args.root / STAGE_REL)
    for method, m in report["methods"].items():
        logger.info("{}: {} rows, rate {}, {}", method, m["pooled_rows"], _pct(m["pooled_rate"]), m["pooled_rule_status"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
