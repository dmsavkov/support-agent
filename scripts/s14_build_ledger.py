#!/usr/bin/env python3
"""s14 Phase 0 (V1, V2, V3): findings ledger and judge-rule ledger. Zero model calls.

Scans ``results/lme/*/*/manifest.json`` and writes ``findings-ledger.json`` / ``findings-ledger.md``
under ``spec/stages/s14-closeout/``. Numbers come from ``metrics.json``; ``predictions.jsonl`` is read
only to tag the judge rule and the set name, never to recompute accuracy.

Validity classes (plan.md S1b, methods.md V1/V3), first match wins:
  EXCLUDED_NO_REAL_CALLS  mode present and not ``real`` (fake, proxy, replay, pack-only) or real_calls == 0
  INVALID_ACCURACY        A59 / A61 families (incl. ``-pre``) and D-TIME; accuracy withheld, cost kept
  LEGACY_REAL             no ``mode`` field, real_calls > 0 (s12/s13 reader-only replays on saved packs)
  VALID                   everything else
"""

from __future__ import annotations

import argparse
import ast
import json
import re
import subprocess
import sys
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable

import yaml
from loguru import logger
from pydantic import BaseModel, ConfigDict, ValidationError

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

STAGE_REL = "spec/stages/s14-closeout"
S13_ARTIFACTS = "spec/stages/s13-reader-robustness/artifacts"
OUT_JSON = "findings-ledger.json"
OUT_MD = "findings-ledger.md"

EXCLUDED = "EXCLUDED_NO_REAL_CALLS"
INVALID = "INVALID_ACCURACY"
LEGACY = "LEGACY_REAL"
VALID = "VALID"
VALIDITY_ORDER = (VALID, LEGACY, INVALID, EXCLUDED)
NUMBERED = (VALID, LEGACY)

# The `_abs`-only deterministic abstention rule (lme.parse.abstention_rule_label) entered the scoring path in
# commit 3efef88 (2026-11-22 02:12:53 +0300). Runs from code without it were scored by the LLM judge alone.
RULE_COMMIT = "3efef88"
ABS_RULE_CUTOFF = datetime(2026, 11, 21, 23, 12, 53, tzinfo=timezone.utc)

INVALID_ARCH = re.compile(r"^(A59|A61)(-pre)?$")
# Smallest run shown in the md accuracy table; smaller runs stay in the json.
MD_MIN_N = 8

SELECTED_BY_NAME = ("pool120", "hard30", "mini", "val40", "overabs23", "deep_gold_a75")
SET_FILES = {
    "pool120": "sets/s08_pool120.json",
    "hard30": "sets/lme-hard30.json",
    "mini": "spec/stages/s12-reader-fix/artifacts/mini-set.json",
    "val40": "sets/val40.json",
    "union61": "sets/m_union61.json",
}
SET_ALIASES = {
    "lme-hard30": "hard30",
    "s08_pool120": "pool120",
    "fresh_v1_qids": "fresh_v1",
}
LOCOMO_PREFIX = "locomo"
RETIRED_FRESH = {
    "fresh40": "contaminated: fresh40 was a subset of pool120, the set TEMP was selected on",
    "fresh_v1": "retired after s13 close-out (clean when used once for confirmation; now dev data)",
}


class Manifest(BaseModel):
    model_config = ConfigDict(extra="ignore")

    arch: str | None = None
    set: str | None = None
    setting: str | None = None
    mode: str | None = None
    status: str | None = None
    real_calls: int | None = None
    created_at: str | None = None
    ts: str | None = None
    batch_judge: int | None = None
    replay_only: bool | None = None
    git_sha: str | None = None
    git_dirty: bool | None = None


class Metrics(BaseModel):
    model_config = ConfigDict(extra="ignore")

    n: int | None = None
    n_scored: int | None = None
    n_correct: int | None = None
    accuracy: float | None = None


class PredRow(BaseModel):
    model_config = ConfigDict(extra="ignore")

    question_id: str | None = None
    abstained: bool | None = None
    judge_label: bool | None = None
    judge_model: str | None = None
    judge_raw: str | None = None
    judge_mode: str | None = None
    judge_batch_size: int | None = None
    set: str | None = None
    context_run: str | None = None


class LedgerRow(BaseModel):
    arch: str
    run: str
    set: str
    setting: str | None
    mode: str
    status: str | None
    replay_only: bool
    query_method: str | None
    real_calls: int
    validity: str
    validity_reason: str
    set_status: str
    set_note: str | None
    n: int | None
    correct: int | None
    accuracy: float | None
    judge_rule: str
    judge_rule_source: str
    judge_mode: str
    abs_credit_rows: int | None
    created: str | None


def read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def read_jsonl(path: Path) -> list[dict]:
    rows = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            rows.append(json.loads(line))
    return rows


def _qids(path: Path) -> set[str]:
    data = read_json(path)
    if isinstance(data, dict):
        data = data.get("items") or data.get("ids") or data.get("question_ids") or []
    return {x["qid"] if isinstance(x, dict) else x for x in data}


def _parse_ts(value: str | None) -> datetime | None:
    if not value:
        return None
    for fmt in ("%Y%m%d_%H%M%S",):
        try:
            return datetime.strptime(value[:15], fmt).replace(tzinfo=timezone.utc)
        except ValueError:
            pass
    try:
        parsed = datetime.fromisoformat(value)
    except ValueError:
        return None
    return parsed if parsed.tzinfo else parsed.replace(tzinfo=timezone.utc)


def base_arch(arch: str) -> str:
    return arch.split("__")[0]


def normalize_set(raw: str | None) -> str | None:
    """`sets/lme-hard30.json` -> `hard30`; bare names pass through; None stays None."""
    if not raw:
        return None
    stem = Path(raw).name
    if stem.endswith(".json"):
        stem = stem[: -len(".json")]
    return SET_ALIASES.get(stem, stem)


def query_method(run_dir: Path) -> str | None:
    cfg = run_dir / "config.yaml"
    if not cfg.exists():
        return None
    try:
        data = yaml.safe_load(cfg.read_text(encoding="utf-8")) or {}
    except yaml.YAMLError:
        return None
    return ((data.get("methods") or {}).get("query")) if isinstance(data, dict) else None


def classify_validity(manifest: Manifest, arch: str, query_method: str | None) -> tuple[str, str]:
    real_calls = manifest.real_calls or 0
    if manifest.mode is not None and manifest.mode != "real":
        return EXCLUDED, f"mode={manifest.mode}"
    if real_calls == 0:
        return EXCLUDED, "real_calls=0"
    if INVALID_ARCH.match(base_arch(arch)):
        return INVALID, "A59/A61 writer family: parse failures and truncations (V3)"
    if query_method == "D-TIME":
        return INVALID, "D-TIME forced date window (28-day clamp; 120-day keyword window before 2026-10-30) (V3)"
    if manifest.mode is None:
        return LEGACY, "no mode field, real_calls>0"
    return VALID, "mode=real, real_calls>0"


def load_ban_sets(root: Path) -> dict[str, set[str]]:
    """Only the development sets; the held-out 110 is never opened here."""
    out: dict[str, set[str]] = {}
    for name, rel in SET_FILES.items():
        path = root / rel
        if path.exists():
            out[name] = _qids(path)
    return out


def _set_file(root: Path, set_name: str) -> Path | None:
    for rel in (f"sets/{set_name}.json", f"{S13_ARTIFACTS}/{set_name}.json"):
        if (root / rel).exists():
            return root / rel
    return None


def infer_set_status(root: Path, set_name: str, arch: str, dev_union: set[str], cache: dict[str, str | None]) -> tuple[str, str | None]:
    """Status labels per plan.md section 2 and methods.md V3; brief.md wins on the TEMP-on-val40/M relabel."""
    if set_name.startswith("fresh_v2"):
        return "clean", None
    if set_name in RETIRED_FRESH:
        return "contaminated", RETIRED_FRESH[set_name]
    is_union61 = set_name == "union61" or set_name.startswith("m_union61")
    if "TEMP" in arch and (set_name == "val40" or is_union61):
        return "contaminated", "TEMP family on val40 / union61: both fed prompt selection (brief decision 4)"
    if set_name in SELECTED_BY_NAME or is_union61:
        return "selected", None
    if set_name.startswith(LOCOMO_PREFIX):
        return "unknown", "non-LME benchmark (LoCoMo); not covered by the LME ban lists"
    if set_name == "unknown":
        return "unknown", "set not recoverable from manifest or predictions"
    if set_name not in cache:
        path = _set_file(root, set_name)
        cache[set_name] = None
        if path is not None and dev_union:
            qids = _qids(path)
            cache[set_name] = "inside" if qids and qids <= dev_union else "outside"
    verdict = cache[set_name]
    if verdict == "inside":
        return "selected", "all qids inside pool120 / hard30 / mini / val40 / union61"
    if verdict == "outside":
        return "unknown", "qids not all inside the dev sets; not checked against held-out"
    return "unknown", "no set file to resolve"


def count_abs_credit(preds: list[PredRow]) -> int:
    """Abstained rows on non-`_abs` ids that the LLM judge scored correct: what the `abs_only` rule would flip."""
    return sum(
        1
        for r in preds
        if r.abstained and r.judge_label is True and not (r.question_id or "").endswith("_abs")
        and r.judge_model != "rule:abstention"
    )


def has_rule_commit(root: Path, sha: str | None, cache: dict[str, bool | None]) -> bool | None:
    """True/False if `RULE_COMMIT` is / is not an ancestor of `sha`; None when git cannot tell."""
    if not sha:
        return None
    if sha not in cache:
        try:
            rc = subprocess.run(
                ["git", "-C", str(root), "merge-base", "--is-ancestor", RULE_COMMIT, sha],
                capture_output=True,
                check=False,
            ).returncode
        except OSError:
            rc = -1
        cache[sha] = {0: True, 1: False}.get(rc)
    return cache[sha]


def derive_judge_rule(
    preds: list[PredRow],
    created: datetime | None,
    *,
    replay_only: bool = False,
    rule_commit_in_code: bool | None = None,
    dirty_tree: bool = False,
) -> tuple[str, str]:
    """Tag the abstention rule behind a run's accuracy: `old` (LLM judge alone) or `abs_only`.

    Evidence order, strongest first: (1) prediction rows, a `rule:abstention` judge row proves abs_only, an
    abstained non-`_abs` row scored correct proves old, both is `unknown`; (2) s12/s13 replay scripts always
    run the rule before the judge; (3) whether `manifest.git_sha` descends from the rule commit; (4) creation
    time against the rule commit, last resort because M runs made on a branch without the commit exist after it.
    """
    marker = any(
        r.judge_model == "rule:abstention" or (r.judge_raw or "").startswith("rule:abstention") for r in preds
    )
    counted_correct = count_abs_credit(preds) > 0
    if marker and counted_correct:
        return "unknown", "conflicting_row_evidence"
    if marker:
        return "abs_only", "rule_marker_in_predictions"
    if counted_correct:
        return "old", "abstention_counted_correct_on_non_abs"
    if replay_only:
        return "abs_only", "replay_script_applies_rule"
    if rule_commit_in_code is not None:
        suffix = "_dirty_tree" if dirty_tree else ""
        if rule_commit_in_code:
            return "abs_only", f"git_sha_descends_from_rule_commit{suffix}"
        return "old", f"git_sha_lacks_rule_commit{suffix}"
    if created is None:
        return "unknown", "no_row_evidence_no_date"
    return ("abs_only" if created >= ABS_RULE_CUTOFF else "old"), "code_date_cutoff"


def derive_judge_mode(manifest: Manifest, preds: list[PredRow]) -> str:
    if manifest.batch_judge and manifest.batch_judge > 0:
        return f"batch{manifest.batch_judge}"
    for r in preds:
        if r.judge_mode == "batched":
            return f"batch{r.judge_batch_size or ''}"
    return "single"


def load_manifest(path: Path) -> Manifest | None:
    try:
        return Manifest.model_validate(read_json(path))
    except (json.JSONDecodeError, ValidationError, OSError) as exc:
        logger.warning("unreadable manifest {}: {}", path, exc)
        return None


def _load_preds(path: Path) -> list[PredRow]:
    if not path.exists():
        return []
    out = []
    for raw in read_jsonl(path):
        try:
            out.append(PredRow.model_validate(raw))
        except ValidationError:
            continue
    return out


def _load_metrics(path: Path) -> Metrics | None:
    if not path.exists():
        return None
    try:
        return Metrics.model_validate(read_json(path))
    except (json.JSONDecodeError, ValidationError):
        return None


def build_rows(root: Path) -> tuple[list[LedgerRow], list[str], dict[str, Any]]:
    results = root / "results" / "lme"
    manifests = sorted(results.glob("*/*/manifest.json"))
    logger.info("scanning {} manifests under {}", len(manifests), results)
    ban_sets = load_ban_sets(root)
    dev_union: set[str] = set().union(*ban_sets.values()) if ban_sets else set()
    status_cache: dict[str, str | None] = {}
    sha_cache: dict[str, bool | None] = {}
    rows: list[LedgerRow] = []
    unreadable: list[str] = []
    metric_mismatch: list[str] = []
    for mpath in manifests:
        run_dir = mpath.parent
        rel = f"{run_dir.parent.name}/{run_dir.name}"
        manifest = load_manifest(mpath)
        if manifest is None:
            unreadable.append(rel)
            continue
        arch = base_arch(manifest.arch or run_dir.parent.name)
        qmethod = query_method(run_dir)
        validity, reason = classify_validity(manifest, arch, qmethod)
        numbered = validity in NUMBERED
        preds = _load_preds(run_dir / "predictions.jsonl") if (numbered or manifest.set is None) else []
        set_name = normalize_set(manifest.set)
        if set_name is None:
            if not preds:
                preds = _load_preds(run_dir / "predictions.jsonl")
            set_name = next((normalize_set(p.set) for p in preds if p.set), None) or "unknown"
        set_status, set_note = infer_set_status(root, set_name, arch, dev_union, status_cache)
        created = _parse_ts(manifest.created_at) or _parse_ts(manifest.ts) or _parse_ts(run_dir.name)

        n = correct = accuracy = None
        judge_rule, rule_source, judge_mode, abs_credit = "n/a", "no_accuracy_number", "n/a", None
        if numbered:
            metrics = _load_metrics(run_dir / "metrics.json")
            if metrics is not None:
                n = metrics.n_scored if metrics.n_scored is not None else metrics.n
                correct = metrics.n_correct
                if n and correct is not None:
                    accuracy = round(correct / n, 6)
                    if metrics.accuracy is not None and abs(metrics.accuracy - correct / n) > 1e-6:
                        metric_mismatch.append(rel)
            judge_rule, rule_source = derive_judge_rule(
                preds,
                created,
                replay_only=bool(manifest.replay_only),
                rule_commit_in_code=has_rule_commit(root, manifest.git_sha, sha_cache),
                dirty_tree=bool(manifest.git_dirty),
            )
            judge_mode = derive_judge_mode(manifest, preds)
            abs_credit = count_abs_credit(preds)
        rows.append(
            LedgerRow(
                arch=arch,
                run=rel,
                set=set_name,
                setting=manifest.setting,
                mode=manifest.mode or "none",
                status=manifest.status,
                replay_only=bool(manifest.replay_only),
                query_method=qmethod,
                real_calls=manifest.real_calls or 0,
                validity=validity,
                validity_reason=reason,
                set_status=set_status,
                set_note=set_note,
                n=n,
                correct=correct,
                accuracy=accuracy,
                judge_rule=judge_rule,
                judge_rule_source=rule_source,
                judge_mode=judge_mode,
                abs_credit_rows=abs_credit,
                created=created.isoformat() if created else None,
            )
        )
    extras = {"metric_mismatch": metric_mismatch}
    logger.info("built {} rows ({} unreadable)", len(rows), len(unreadable))
    return rows, unreadable, extras


def _root_constants(source: str, var: str) -> dict[str, str]:
    """`NAME = {"k": ROOT / "rel/path", ...}` -> {"k": "rel/path"} without importing the module."""
    out: dict[str, str] = {}
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == var for t in node.targets):
            if isinstance(node.value, ast.Dict):
                for k, v in zip(node.value.keys, node.value.values):
                    if isinstance(k, ast.Constant) and isinstance(v, ast.BinOp) and isinstance(v.right, ast.Constant):
                        out[str(k.value)] = str(v.right.value)
    return out


def _run_mode(root: Path, rel: str) -> tuple[str, str]:
    """(state, detail) for a `results/lme/<arch>/<ts>` pin: `real`, `not_real:<mode>`, or `missing`."""
    mpath = root / rel / "manifest.json"
    if not mpath.exists():
        return "missing", "no manifest.json"
    manifest = load_manifest(mpath)
    if manifest is None:
        return "missing", "unreadable manifest"
    if manifest.mode == "real":
        return "real", f"real_calls={manifest.real_calls}"
    return f"not_real:{manifest.mode or 'none'}", f"real_calls={manifest.real_calls}"


def check_pins(root: Path) -> dict[str, Any]:
    """Every gate_s02 pin and every s13_replay saved-pack input must be a mode=real folder."""
    checked: list[dict[str, str]] = []

    def add(source: str, key: str, rel: str) -> None:
        state, detail = _run_mode(root, rel)
        checked.append({"source": source, "key": key, "run": rel, "state": state, "detail": detail})

    gate = root / "results/lme/gate_s02.json"
    if gate.exists():
        for arch, ts in sorted(read_json(gate).items()):
            add("gate_s02", arch, f"results/lme/{arch}/{ts}")
    replay = root / "scripts/s13_replay.py"
    if replay.exists():
        source = replay.read_text(encoding="utf-8")
        for name, rel in sorted(_root_constants(source, "A72_PINS").items()):
            add("s13_replay.A72_PINS", name, rel)
        for name, rel in sorted(_root_constants(source, "SET_FILES").items()):
            path = root / rel
            if not path.exists():
                continue
            data = read_json(path)
            items = data.get("items") if isinstance(data, dict) else None
            for ctx in sorted({it["context_run"] for it in items or [] if isinstance(it, dict) and it.get("context_run")}):
                add(f"s13_replay.SET_FILES[{name}].context_run", name, ctx)
    seen_ctx: set[str] = set()
    results = root / "results" / "lme"
    for pred_path in sorted(results.glob("S1[23]-*/*/predictions.jsonl")):
        for row in _load_preds(pred_path):
            if row.context_run and row.context_run not in seen_ctx:
                seen_ctx.add(row.context_run)
                add("S12/S13 predictions.context_run", pred_path.parent.parent.name, row.context_run)
    unique = {}
    for item in checked:
        unique[(item["source"], item["key"], item["run"])] = item
    items = list(unique.values())
    bad = [i for i in items if i["state"] != "real"]
    logger.info("pin check: {} pins, {} not mode=real", len(items), len(bad))
    return {"n_checked": len(items), "n_not_real": len(bad), "not_real": bad, "checked": items}


def summarize(rows: list[LedgerRow]) -> dict[str, Any]:
    by_validity = {v: {"runs": 0, "real_calls": 0} for v in VALIDITY_ORDER}
    for r in rows:
        by_validity[r.validity]["runs"] += 1
        by_validity[r.validity]["real_calls"] += r.real_calls
    numbered = [r for r in rows if r.n is not None]
    return {
        "n_runs": len(rows),
        "by_validity": by_validity,
        "by_mode_validity": {
            f"{m}|{v}": c
            for (m, v), c in sorted(Counter((r.mode, r.validity) for r in rows).items())
        },
        "numbered_rows": len(numbered),
        "set_status_numbered": dict(sorted(Counter(r.set_status for r in numbered).items())),
        "judge_rule_numbered": dict(sorted(Counter(r.judge_rule for r in numbered).items())),
        "judge_rule_source_numbered": dict(sorted(Counter(r.judge_rule_source for r in numbered).items())),
        "judge_mode_numbered": dict(sorted(Counter(r.judge_mode for r in numbered).items())),
        "set_unknown_numbered": sum(1 for r in numbered if r.set == "unknown"),
        "judge_rule_unknown_numbered": sum(1 for r in numbered if r.judge_rule == "unknown"),
        "abs_credit_rows_old": sum(r.abs_credit_rows or 0 for r in numbered if r.judge_rule == "old"),
        "abs_credit_rows_abs_only": sum(r.abs_credit_rows or 0 for r in numbered if r.judge_rule == "abs_only"),
        "non_success_status_numbered": sum(1 for r in numbered if r.status not in (None, "success")),
    }


def accuracy_table_rows(rows: Iterable[LedgerRow]) -> list[LedgerRow]:
    """The only rows an accuracy table may use: counted validity class, a stored number, completed run."""
    return [
        r
        for r in rows
        if r.validity in NUMBERED and r.n is not None and r.correct is not None and r.status in (None, "success")
    ]


def _natural(arch: str) -> list:
    return [int(t) if t.isdigit() else t for t in re.split(r"(\d+)", arch)]


def build_ledger(root: Path = ROOT) -> dict[str, Any]:
    rows, unreadable, extras = build_rows(root)
    return {
        "meta": {
            "abs_rule_cutoff_utc": ABS_RULE_CUTOFF.isoformat(),
            "md_min_n": MD_MIN_N,
            "unreadable_manifests": unreadable,
            "metric_accuracy_mismatch": extras["metric_mismatch"],
        },
        "summary": summarize(rows),
        "pins": check_pins(root),
        "rows": [r.model_dump() for r in rows],
    }


def _table(header: list[str], body: list[list[Any]]) -> str:
    lines = ["| " + " | ".join(header) + " |", "|" + "|".join("---" for _ in header) + "|"]
    for row in body:
        lines.append("| " + " | ".join(str(c) for c in row) + " |")
    return "\n".join(lines)


def render_md(ledger: dict[str, Any]) -> str:
    rows = [LedgerRow.model_validate(r) for r in ledger["rows"]]
    s = ledger["summary"]
    meta = ledger["meta"]
    pins = ledger["pins"]
    out: list[str] = ["# findings ledger (s14 V1 / V2 / V3)", ""]
    out.append(
        f"Generated by `scripts/s14_build_ledger.py` (0 model calls) from {s['n_runs']} manifests under "
        "`results/lme/*/*/`. Full rows: `findings-ledger.json`. Cost = manifest `real_calls`."
    )
    out += ["", "## 1. Runs by validity class", ""]
    out.append(
        _table(
            ["validity", "runs", "real_calls (cost)"],
            [[v, s["by_validity"][v]["runs"], s["by_validity"][v]["real_calls"]] for v in VALIDITY_ORDER],
        )
    )
    out += ["", "Mode by validity (mode `none` = manifest has no `mode` field):", ""]
    out.append(
        _table(
            ["mode", "validity", "runs"],
            [[k.split("|")[0], k.split("|")[1], c] for k, c in s["by_mode_validity"].items()],
        )
    )
    out += [
        "",
        "Rules, first match wins: EXCLUDED = `mode` present and not `real`, or `real_calls` 0 or missing; "
        "INVALID_ACCURACY = arch A59 / A61 (incl. `-pre`) or config `methods.query: D-TIME` (accuracy and `n` "
        "withheld in the json, cost kept); LEGACY_REAL = no `mode`, `real_calls` > 0 (all are s12/s13 reader-only "
        "replays with `replay_only: true`); VALID = the rest.",
    ]
    out += ["", "## 2. How each tag was derived", ""]
    out.append(
        f"Tags exist only for rows that carry an accuracy number (VALID or LEGACY_REAL, {s['numbered_rows']} rows); "
        "other rows show `n/a`."
    )
    out += [
        "",
        f"- **judge_rule** `old` = LLM judge alone (abstention can be scored correct on any id); `abs_only` = "
        "`lme.parse.abstention_rule_label` runs before the judge (abstention correct only on `*_abs`). The rule "
        f"entered the scoring path in commit `{RULE_COMMIT}` ({ABS_RULE_CUTOFF.isoformat()}). Evidence order: "
        "(1) a prediction row with `judge_model == rule:abstention` -> `abs_only`; an abstained row on a non-`_abs` "
        "id scored correct by the judge -> `old`; both -> `unknown`; (2) `replay_only` manifests (s12/s13 replay "
        "scripts call the rule before the judge) -> `abs_only`; (3) `git merge-base --is-ancestor "
        f"{RULE_COMMIT} <manifest.git_sha>` -> `abs_only` if true, `old` if false (M runs made on the s11 branch "
        "postdate the commit but lack it, so creation time alone is wrong for them); (4) creation time vs the "
        "commit, only if no sha. Counts by source: "
        + ", ".join(f"{k} {v}" for k, v in s["judge_rule_source_numbered"].items())
        + ".",
        f"- **judge_rule totals** (numbered rows): "
        + ", ".join(f"{k} {v}" for k, v in s["judge_rule_numbered"].items())
        + f". **Unknown: {s['judge_rule_unknown_numbered']}.** `abs_credit_rows` (json) counts abstained non-`_abs` "
        f"rows scored correct: {s['abs_credit_rows_old']} across `old` rows, {s['abs_credit_rows_abs_only']} across "
        "`abs_only` rows (must be 0). Tags from rule (3) or (4) on a run with `abs_credit_rows` 0 are provenance only; "
        "the number is the same under both rules.",
        "- **judge_mode** `batch8` = manifest `batch_judge` 8 (or predictions `judge_mode == batched`); otherwise `single` "
        "(old runs and all s12/s13 replays, which judge per item). Counts: "
        + ", ".join(f"{k} {v}" for k, v in s["judge_mode_numbered"].items())
        + ".",
        "- **set** = manifest `set` (basename, `lme-hard30` -> `hard30`, `s08_pool120` -> `pool120`); if absent, the "
        f"predictions `set` field; else `unknown`. Numbered rows with set `unknown`: {s['set_unknown_numbered']}.",
        "- **set_status** (plan.md section 2, methods V3; brief decision 4 wins where plan.md says `selected`): "
        "`contaminated` = fresh40, fresh_v1 (retired), and TEMP-family arms on val40 / m_union61*; `selected` = "
        "pool120, hard30, mini, val40, union61 and any set whose qids all lie inside them (debug8, smoke3, "
        "their robustness variants, m_debug8, m_smoke*); `clean` = fresh_v2 only (no run exists yet); `unknown` = "
        "LoCoMo benches and sets without a resolvable file. The held-out 110 file is never opened. Counts "
        "(numbered rows): "
        + ", ".join(f"{k} {v}" for k, v in s["set_status_numbered"].items())
        + ".",
        f"- Numbered rows whose manifest `status` is not `success` (validation_failed / writer_failed): "
        f"{s['non_success_status_numbered']}. They stay in the json with their class but are left out of the table below.",
    ]
    if meta["metric_accuracy_mismatch"]:
        out.append(f"- Runs where `metrics.accuracy` != `n_correct/n`: {len(meta['metric_accuracy_mismatch'])}.")
    out += ["", "## 3. Pins and replay inputs", ""]
    out.append(
        f"Checked {pins['n_checked']} run references (gate_s02 pins; `A72_PINS` and set-file `context_run` values in "
        "`scripts/s13_replay.py`; `context_run` values seen in S12/S13 predictions). "
        f"Not resolving to a `mode=real` folder: **{pins['n_not_real']}**."
    )
    if pins["not_real"]:
        out += ["", _table(["source", "key", "run", "state", "detail"], [[i["source"], i["key"], i["run"], i["state"], i["detail"]] for i in pins["not_real"]])]
    out += ["", "## 4. INVALID_ACCURACY runs (cost kept, number withheld)", ""]
    inv: dict[tuple[str, str], list[LedgerRow]] = defaultdict(list)
    for r in rows:
        if r.validity == INVALID:
            inv[(r.arch, r.validity_reason.split(" (")[0])].append(r)
    out.append(
        _table(
            ["arch", "reason", "runs", "real_calls"],
            [[a, why, len(v), sum(x.real_calls for x in v)] for (a, why), v in sorted(inv.items(), key=lambda kv: _natural(kv[0][0]))],
        )
    )
    table = accuracy_table_rows(rows)
    shown = [r for r in table if (r.n or 0) >= MD_MIN_N]
    out += ["", "## 5. Valid accuracy runs per arch", ""]
    out.append(
        f"{len(table)} runs qualify (VALID or LEGACY_REAL, number on disk, status success). Runs with n < {MD_MIN_N} "
        f"({len(table) - len(shown)}) are in the json only. Shown: {len(shown)}. Never ranked here: numbers under "
        "different `judge_rule` or `set_status` are not comparable; `correct` is `n_correct` from `metrics.json`."
    )
    body = []
    for r in sorted(shown, key=lambda x: (_natural(x.arch), x.set, x.created or "")):
        body.append(
            [r.arch, r.set, r.n, r.correct, r.judge_rule, r.judge_mode, r.set_status, r.real_calls, r.validity, r.run.split("/")[-1]]
        )
    out += ["", _table(["arch", "set", "n", "correct", "judge_rule", "judge_mode", "set_status", "real_calls", "validity", "run ts"], body)]
    out += [
        "",
        "## 6. Caveats",
        "",
        "- `judge_rule` is observed from rows only where a `rule:abstention` row or an abstention-credited row exists; "
        "otherwise it is inferred from the code version (replay script, git ancestry). `git_sha_*_dirty_tree` rows were "
        "run with uncommitted changes, so the sha is a lower bound on the code that ran.",
        "- Replays (LEGACY_REAL) pay reader + judge calls only; their `real_calls` is not the cost of the pack they read.",
        "- TEMP-family contamination is by arch name containing `TEMP`; COMB / CON arms built on the TEMP wording are not relabelled.",
        "- fresh_v1 is labelled `contaminated` per plan.md section 2 although it was clean when used; the reason is in `set_note`.",
        "- INVALID_ACCURACY applies to every D-TIME run, including the 2026-10-28/29 runs that predate the 28-day clamp (they used a 120-day keyword-gated window; same defect class).",
        "",
    ]
    return "\n".join(out)


def write_outputs(ledger: dict[str, Any], out_dir: Path) -> tuple[Path, Path]:
    out_dir.mkdir(parents=True, exist_ok=True)
    jpath = out_dir / OUT_JSON
    mpath = out_dir / OUT_MD
    jpath.write_text(json.dumps(ledger, indent=2, sort_keys=False) + "\n", encoding="utf-8")
    mpath.write_text(render_md(ledger), encoding="utf-8")
    logger.info("wrote {} and {}", jpath, mpath)
    return jpath, mpath


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--out-dir", type=Path, default=None)
    args = parser.parse_args(argv)
    ledger = build_ledger(args.root)
    write_outputs(ledger, args.out_dir or args.root / STAGE_REL)
    s = ledger["summary"]
    logger.info("validity: {}", {v: s["by_validity"][v]["runs"] for v in VALIDITY_ORDER})
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
