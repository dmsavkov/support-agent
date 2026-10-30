"""Offline HTML report generator. Zero API calls. ``python -m analysis.report``."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
from datetime import datetime, timezone
from pathlib import Path

import yaml

from analysis.plots import has_spread, measured_frontier_arches, pareto, per_type_dots
from analysis.plot_style import (
    fmt_acc,
    fmt_calls,
    fmt_delta_pt,
    fmt_p,
    fmt_tokens,
    stable_arch_colors,
)
from analysis.stats import (
    accuracy_with_exclusions,
    align_binary,
    bootstrap_ci,
    holm,
    load_label_note_ids,
    mcnemar_exact,
    mde,
    paired_bootstrap,
    verdict,
)
from analysis.tokens_estimate import estimate_from_prompts_md
from lme.artifacts import load_run, read_jsonl
from lme.metrics import failure_class
from lme.pipeline import proxies_for

ROOT = Path(__file__).resolve().parents[1]
ASSETS = Path(__file__).resolve().parent / "report_assets"
GENERATOR_VERSION = "s03-report-0.1"


def _load_group(root: Path, name: str) -> tuple[dict[str, str], str | None]:
    """Return (arch→timestamp pins, baseline override)."""
    desc = root / "analysis" / "groups" / f"{name}.yaml"
    if desc.exists():
        data = yaml.safe_load(desc.read_text(encoding="utf-8")) or {}
        pin_path = root / data.get("pin", f"results/lme/{name}.json")
        pins = json.loads(pin_path.read_text(encoding="utf-8")) if pin_path.exists() else {}
        return pins, data.get("baseline")
    pin_path = root / "results" / "lme" / f"{name}.json"
    if not pin_path.exists():
        raise FileNotFoundError(f"group pin not found: {pin_path} (or analysis/groups/{name}.yaml)")
    return json.loads(pin_path.read_text(encoding="utf-8")), None


def _default_baseline(root: Path) -> str:
    base = yaml.safe_load((root / "configs" / "base.yaml").read_text(encoding="utf-8"))
    return str(((base or {}).get("report") or {}).get("baseline") or "A07")


def _resolve_run(root: Path, spec: str) -> Path:
    arch, ts = spec.split("/", 1)
    path = root / "results" / "lme" / arch / ts
    if not (path / "manifest.json").exists():
        raise FileNotFoundError(path)
    return path


def _is_oracle_proxy(manifest: dict) -> bool:
    """Oracle-setting runs (A02) stay out of sections 1–8."""
    return manifest.get("setting") == "oracle"


def _is_evrec(manifest: dict) -> bool:
    """P-PROXY / EVREC screen — evidence recall at context, never accuracy."""
    tag = manifest.get("source_tag") or ""
    return manifest.get("mode") == "proxy" or str(tag).startswith("EVREC")


def _is_oracle_routing(manifest: dict) -> bool:
    """A71 upper-bound routing — never a method claim."""
    return (manifest.get("source_tag") or "") == "ORACLE" or bool(
        (manifest.get("routing") or {}).get("oracle")
    )


def _has_standin(manifest: dict) -> bool:
    return bool(manifest.get("proxies"))


def _claim_ok(manifest: dict) -> bool:
    """Eligible for sections 1–8. Fake, oracle-setting, and EVREC are not."""
    if manifest.get("mode") == "fake":
        return False
    if _is_oracle_proxy(manifest):
        return False
    if _is_evrec(manifest):
        return False
    if _is_oracle_routing(manifest):
        return False
    return True


def _standins_for_run(path: Path, manifest: dict) -> list[str]:
    """Prefer recomputing from the run's saved config (stale manifests mis-labelled F-FULL)."""
    cfg_path = path / "config.yaml"
    if cfg_path.exists():
        cfg = yaml.safe_load(cfg_path.read_text(encoding="utf-8")) or {}
        return proxies_for(dict(cfg.get("methods") or {}))
    return list(manifest.get("proxies") or [])


def _load_bundle(path: Path) -> dict:
    run = load_run(path)
    rows = run["rows"]
    # Always recompute: historical rows may store failure_class from remapped ids.
    for row in rows:
        row["failure_class"] = failure_class(row)
    est = estimate_from_prompts_md(path / "prompts.md")
    usage = bool(run["manifest"].get("usage_captured"))
    tokens_q = None
    tokens_source = "none"
    if usage:
        calls = read_jsonl(path / "calls.jsonl")
        tin = [c.get("tokens_in") for c in calls]
        if tin and all(v is not None for v in tin) and rows:
            tokens_q = sum(tin) / len(rows)
            tokens_source = "measured"
    if tokens_source != "measured" and est["tokens_source"] == "estimated":
        tokens_q = est["mean_tokens_in"]
        tokens_source = "estimated"
    calls_q = None
    if rows and run["manifest"].get("real_calls") is not None:
        calls_q = float(run["manifest"]["real_calls"]) / max(len(rows), 1)
    standins = _standins_for_run(path, run["manifest"])
    return {
        **run,
        "path": path,
        "tokens_q": tokens_q,
        "tokens_source": tokens_source,
        "calls_q": calls_q,
        "standins": standins,
        "proxy": _is_oracle_proxy(run["manifest"]) or bool(standins),
        "oracle_proxy": _is_oracle_proxy(run["manifest"]),
        "claim_ok": _claim_ok(run["manifest"]),
    }


def _compare_pair(a: dict, b: dict, *, exclude: set[str], measured_cost: bool) -> dict:
    aligned = align_binary(a["rows"], b["rows"], exclude_ids=exclude)
    aa, bb = aligned["a"], aligned["b"]
    n = len(aa)
    mc = mcnemar_exact(aa, bb)
    boot = paired_bootstrap(aa, bb, B=10000, seed=0) if n else {
        "delta": float("nan"),
        "lo": float("nan"),
        "hi": float("nan"),
        "p": float("nan"),
    }
    delta = (sum(aa) / n - sum(bb) / n) if n else 0.0
    disc = (mc["n_discordant"] / n) if n else 0.2
    mde_v = mde(n, discordance=max(disc, 0.05))
    cost_ratio = None
    if (
        measured_cost
        and a["tokens_source"] == "measured"
        and b["tokens_source"] == "measured"
        and b["tokens_q"]
    ):
        cost_ratio = (a["tokens_q"] or 0) / b["tokens_q"]
    tags = verdict(
        delta,
        mc["p"],
        mde_v,
        cost_ratio=cost_ratio,
        proxy=bool(a["proxy"]),
    )
    return {
        "n": n,
        "delta": delta,
        "delta_lo": boot["lo"],
        "delta_hi": boot["hi"],
        "p": mc["p"],
        "mde": mde_v,
        "tags": tags,
        "dropped_a": aligned["dropped_a"],
        "dropped_b": aligned["dropped_b"],
        "b01": mc["b01"],
        "b10": mc["b10"],
    }


def _acc_cell(rows: list[dict]) -> dict:
    labels = [1 if (r.get("error") is None and r.get("judge_label") is True) else 0 for r in rows]
    mean, lo, hi = bootstrap_ci(labels, B=10000, seed=0) if labels else (None, None, None)
    return {"n": len(rows), "accuracy": mean, "lo": lo, "hi": hi}


def _fmt_p_cell(cmp: dict | None) -> str:
    """McNemar p, plus Holm when present."""
    if cmp is None:
        return "—"
    cell = fmt_p(cmp["p"])
    if "p_holm" in cmp:
        cell = f'{cell} <span class="muted">(Holm {fmt_p(cmp["p_holm"])})</span>'
    return cell


def _html_escape(text: str) -> str:
    return (
        str(text)
        .replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def _tags_html(tags: list[str]) -> str:
    return " ".join(f'<span class="tag {t}">{t}</span>' for t in tags)


def _table(headers: list[str], rows: list[list[str]], *, caption: str, baseline_idx: int | None = None) -> str:
    head = "".join(f'<th class="{"num" if i else ""}">{h}</th>' for i, h in enumerate(headers))
    body = []
    for ri, row in enumerate(rows):
        cls = ' class="baseline"' if baseline_idx is not None and ri == baseline_idx else ""
        cells = "".join(f'<td class="{"num" if i else ""}">{c}</td>' for i, c in enumerate(row))
        body.append(f"<tr{cls}>{cells}</tr>")
    return (
        f"<table><caption>{_html_escape(caption)}</caption><thead><tr>{head}</tr></thead>"
        f"<tbody>{''.join(body)}</tbody></table>"
    )


def build_report(
    *,
    root: Path,
    bundles: list[dict],
    baseline_arch: str,
    mode: str,
    out_dir: Path,
) -> dict:
    exclude = load_label_note_ids(root)
    claim = [b for b in bundles if b["claim_ok"]]
    proxy_bundles = [b for b in bundles if not b["claim_ok"]]
    by_arch = {b["arch"]: b for b in claim}
    baseline = by_arch.get(baseline_arch) or next((b for b in claim if b["arch"] == baseline_arch), None)
    if baseline is None and claim:
        # fall back to first claimable if requested baseline missing from this report set
        baseline = claim[0]
        baseline_arch = baseline["arch"]

    comparisons: dict[str, dict] = {}
    if baseline is not None:
        for b in claim:
            if b["arch"] == baseline_arch:
                continue
            comparisons[b["arch"]] = _compare_pair(b, baseline, exclude=set(), measured_cost=True)
    # Holm over non-PROXY comparisons only; keep McNemar as p; verdict uses Holm.
    primary_archs = [a for a, c in comparisons.items() if "PROXY" not in c["tags"]]
    if len(primary_archs) > 1:
        adj = holm([comparisons[a]["p"] for a in primary_archs])
        for arch, p_adj in zip(primary_archs, adj, strict=True):
            comparisons[arch]["p_holm"] = p_adj
            c = comparisons[arch]
            cost_ratio = None
            if (
                by_arch[arch]["tokens_source"] == "measured"
                and baseline["tokens_source"] == "measured"
                and baseline["tokens_q"]
            ):
                cost_ratio = (by_arch[arch]["tokens_q"] or 0) / baseline["tokens_q"]
            comparisons[arch]["tags"] = verdict(
                c["delta"],
                p_adj,
                c["mde"],
                cost_ratio=cost_ratio,
                proxy=bool(by_arch[arch]["proxy"]),
            )

    # Accuracy table
    ordered = sorted(claim, key=lambda b: (-(b["metrics"].get("accuracy") or -1), b["arch"]))
    if baseline is not None:
        ordered = [baseline] + [b for b in ordered if b["arch"] != baseline_arch]

    def acc_row_for(b: dict, excl: set[str]) -> list[str]:
        rows = [r for r in b["rows"] if r.get("question_id") not in excl]
        cell = _acc_cell(rows)
        cmp = comparisons.get(b["arch"])
        delta = fmt_delta_pt(cmp["delta"]) if cmp else "—"
        p = _fmt_p_cell(cmp)
        if cmp:
            tags = _tags_html(cmp["tags"])
        elif b["arch"] == baseline_arch:
            base_tags = ["BASELINE"]
            if b.get("proxy"):
                base_tags.append("PROXY")
            tags = _tags_html(base_tags)
        else:
            tags = ""
        src = b["tokens_source"]
        cost = fmt_tokens(b["tokens_q"])
        if src == "estimated":
            cost = f'{cost} <span class="tag ESTIMATED">ESTIMATED</span>'
        elif src == "none":
            cost = "not measured"
        return [
            f'<span class="mono">{b["arch"]}</span>',
            f'{fmt_acc(cell["accuracy"])} [{fmt_acc(cell["lo"])}, {fmt_acc(cell["hi"])}]',
            delta,
            p,
            tags,
            cost,
            fmt_calls(b["calls_q"]),
        ]

    def split_primary_proxy(excl: set[str]) -> tuple[list[list[str]], list[list[str]], int]:
        """Primary = baseline + non-PROXY; PROXY arches go in a collapsed block."""
        primary, proxy_rows = [], []
        bidx = 0
        for b in ordered:
            row = acc_row_for(b, excl)
            cmp = comparisons.get(b["arch"])
            is_proxy = bool(cmp and "PROXY" in cmp["tags"])
            if b["arch"] == baseline_arch or not is_proxy:
                if b["arch"] == baseline_arch:
                    bidx = len(primary)
                primary.append(row)
            else:
                proxy_rows.append(row)
        return primary, proxy_rows, bidx

    headers = ["arch", "acc [lo, hi]", "Δ", "p (McNemar, Holm)", "tag", "tokens/q", "calls/q"]
    primary_all, proxy_all, bidx = split_primary_proxy(set())
    primary_excl, proxy_excl, _ = split_primary_proxy(exclude)
    accuracy_table = _table(
        headers, primary_all, caption="Sorted by accuracy; baseline first. PROXY arches collapsed below.", baseline_idx=bidx
    )
    if proxy_all:
        accuracy_table += (
            '<details class="compact"><summary class="muted">'
            f"PROXY arches ({len(proxy_all)}) — stand-ins, never SIGNIFICANT</summary>"
            + _table(headers, proxy_all, caption="PROXY / stand-in arches.")
            + "</details>"
        )
    accuracy_excl_table = _table(
        headers, primary_excl, caption="Same sort; ids in sets/label_notes.json excluded.", baseline_idx=bidx
    )
    if proxy_excl:
        accuracy_excl_table += (
            '<details class="compact"><summary class="muted">'
            f"PROXY arches excl. label notes ({len(proxy_excl)})</summary>"
            + _table(headers, proxy_excl, caption="PROXY arches, excl. label notes.")
            + "</details>"
        )

    # Per-type + abstention matrix (brief §2); primary arches only to stay compact
    type_names_early = sorted(
        {
            r.get("question_type")
            for b in ordered
            for r in b["rows"]
            if r.get("question_type")
        }
    )
    type_headers = ["arch"] + [t.replace("-", "‑") for t in type_names_early] + ["abstention"]
    type_rows: list[list[str]] = []
    primary_arch_set = {baseline_arch} | {
        a for a, c in comparisons.items() if "PROXY" not in c["tags"]
    }
    if not comparisons and baseline is not None:
        primary_arch_set = {baseline_arch}
    for b in ordered:
        if b["arch"] not in primary_arch_set and comparisons:
            continue
        cells = [f'<span class="mono">{b["arch"]}</span>']
        for t in type_names_early:
            subset = [r for r in b["rows"] if r.get("question_type") == t]
            cell = _acc_cell(subset) if subset else {"accuracy": None}
            cells.append(fmt_acc(cell["accuracy"]))
        abs_rows = [r for r in b["rows"] if str(r.get("question_id") or "").endswith("_abs")]
        if abs_rows:
            abs_ok = sum(1 for r in abs_rows if r.get("error") is None and r.get("judge_label") is True)
            cells.append(f"{abs_ok}/{len(abs_rows)}")
        else:
            cells.append("—")
        type_rows.append(cells)
    if type_rows and type_names_early:
        accuracy_table += (
            "<h3>By question type</h3>"
            + _table(
                type_headers,
                type_rows,
                caption="Primary (non-PROXY) arches; abstention = correct/n on _abs items.",
                baseline_idx=0 if baseline is not None else None,
            )
        )

    # TL;DR — prefer non-PROXY extremes; fill remaining slots with PROXY if needed
    tldr_lines = []
    split = (baseline or claim[0])["manifest"].get("set", "") if (baseline or claim) else ""
    if baseline is not None and comparisons:
        non_proxy = sorted(
            ((a, c) for a, c in comparisons.items() if "PROXY" not in c["tags"]),
            key=lambda kv: -abs(kv[1]["delta"]),
        )
        proxy_only = sorted(
            ((a, c) for a, c in comparisons.items() if "PROXY" in c["tags"]),
            key=lambda kv: -abs(kv[1]["delta"]),
        )
        tldr_pairs = (non_proxy + proxy_only)[:4]
        for arch, cmp in tldr_pairs:
            b = by_arch[arch]
            cost = fmt_tokens(b["tokens_q"])
            src = b["tokens_source"]
            p_bit = f"p={fmt_p(cmp['p'])}"
            if "p_holm" in cmp:
                p_bit += f" (Holm {fmt_p(cmp['p_holm'])})"
            d_ci = (
                f" [{fmt_delta_pt(cmp.get('delta_lo'))}, {fmt_delta_pt(cmp.get('delta_hi'))}]"
                if cmp.get("delta_lo") is not None
                else ""
            )
            tldr_lines.append(
                "<p>"
                f'<span class="mono">{arch}</span> vs <span class="mono">{baseline_arch}</span> '
                f"on <span class=\"mono\">{split}</span> (n={cmp['n']}): "
                f"Δ {fmt_delta_pt(cmp['delta'])}{d_ci}, {p_bit}, MDE {fmt_delta_pt(cmp['mde'])} "
                f"→ {_tags_html(cmp['tags'])}. "
                f"Cost: {cost} tokens/q ({src}), {fmt_calls(b['calls_q'])} calls/q."
                "</p>"
            )
    elif claim:
        b = claim[0]
        tldr_lines.append(
            f"<p>Single run <span class=\"mono\">{b['arch']}</span>: "
            f"{fmt_acc(b['metrics'].get('accuracy'))} (n={b['metrics'].get('n')}). "
            f"Baseline for later compares: <span class=\"mono\">{baseline_arch}</span>.</p>"
        )
    else:
        tldr_lines.append("<p>No claimable runs in this report.</p>")
    if baseline is not None and baseline.get("proxy"):
        tldr_lines.append(
            "<p class=\"meta\">Baseline <span class=\"mono\">"
            f"{baseline_arch}</span> has stand-in components "
            f"({', '.join(baseline.get('standins') or [])}) → "
            f"{_tags_html(['BASELINE', 'PROXY'])}.</p>"
        )

    # Plots
    plots_dir = out_dir / "plots"
    plots_dir.mkdir(parents=True, exist_ok=True)
    n_sub = f"n={len((baseline or claim[0])['rows']) if (baseline or claim) else 0}; split={split}"
    # Label ≤8: baseline + largest |Δ| non-PROXY, then fill from ordered
    label_set: list[str] = []
    if baseline is not None:
        label_set.append(baseline_arch)
    for arch, _cmp in sorted(
        ((a, c) for a, c in comparisons.items() if "PROXY" not in c["tags"]),
        key=lambda kv: -abs(kv[1]["delta"]),
    ):
        if arch not in label_set:
            label_set.append(arch)
        if len(label_set) >= 8:
            break
    if len(label_set) < 8:
        for b in ordered:
            if b["arch"] not in label_set:
                label_set.append(b["arch"])
            if len(label_set) >= 8:
                break
    label_set = label_set[:8]

    # per-type arches: same selection rule as label_set (shared colour map)
    type_names = sorted(
        {
            r.get("question_type")
            for b in ordered
            for r in b["rows"]
            if r.get("question_type")
        }
    )
    series_archs = list(label_set)
    # Frozen ARCH_COLORS only — same arch same colour across every report (rule 4).
    shared_colors = stable_arch_colors(sorted(set(label_set) | set(series_archs)))

    pareto_points = []
    for b in ordered:
        if b["metrics"].get("accuracy") is None:
            continue
        cell = _acc_cell(b["rows"])
        pareto_points.append(
            {
                "arch": b["arch"],
                "acc": cell["accuracy"],
                "lo": cell["lo"],
                "hi": cell["hi"],
                "tokens_q": b["tokens_q"],
                "calls_q": b["calls_q"],
                "tokens_source": b["tokens_source"],
                "labelled": b["arch"] in label_set,
            }
        )
    # Winner prose: exactly one SIGNIFICANT arch that sits on the measured frontier
    front_arches = set(measured_frontier_arches(pareto_points, x_key="tokens_q"))
    winners = [
        a
        for a, c in comparisons.items()
        if "SIGNIFICANT" in c["tags"] and a in front_arches
    ]
    if len(winners) == 1:
        tldr_lines.append(
            f"<p>Winner on measured frontier: "
            f'<span class="tag SIGNIFICANT">SIGNIFICANT</span> '
            f'<span class="mono">{winners[0]}</span>.</p>'
        )

    pareto_tokens = pareto(
        [p for p in pareto_points if p["tokens_q"] is not None],
        out=plots_dir / "pareto_tokens.svg",
        baseline=baseline_arch,
        x_key="tokens_q",
        title="Accuracy vs tokens / question",
        subtitle=n_sub,
        colors=shared_colors,
    ) if any(p["tokens_q"] is not None for p in pareto_points) else None
    pareto_calls = pareto(
        [p for p in pareto_points if p["calls_q"] is not None],
        out=plots_dir / "pareto_calls.svg",
        baseline=baseline_arch,
        x_key="calls_q",
        title="Accuracy vs calls / question",
        subtitle=n_sub,
        estimated_marker=False,
        colors=shared_colors,
    ) if has_spread([p["calls_q"] for p in pareto_points]) else None

    series = []
    by_arch_all = {b["arch"]: b for b in ordered}
    for arch in series_archs:
        b = by_arch_all[arch]
        values = {}
        for t in type_names:
            subset = [r for r in b["rows"] if r.get("question_type") == t]
            cell = _acc_cell(subset)
            values[t] = (cell["accuracy"], cell["lo"], cell["hi"])
        series.append({"arch": b["arch"], "values": values})
    per_type_path = None
    if series and type_names:
        per_type_path = per_type_dots(
            series,
            out=plots_dir / "per_type.svg",
            types=type_names,
            title="Accuracy by question type",
            subtitle=n_sub,
            colors=shared_colors,
        )

    def svg_block(path: Path | None, caption: str) -> str:
        if path is None:
            return f"<p class=\"muted\">{_html_escape(caption)}: no data.</p>"
        rel = path.name
        raw = path.read_text(encoding="utf-8")
        # inline svg for offline single-file friendliness in plots/ sibling; also keep file
        return f'<div class="plot"><div class="muted">{_html_escape(caption)}</div>{raw}</div>'

    calls_block = svg_block(pareto_calls, "calls") if pareto_calls else (
        '<p class="muted">calls: every run uses the same calls/question; plot skipped.</p>'
    )
    pareto_html = svg_block(pareto_tokens, "tokens") + calls_block
    per_type_html = svg_block(per_type_path, "per-type")

    # Cost table (PROXY collapsed)
    cost_primary, cost_proxy = [], []
    for b in ordered:
        src = b["tokens_source"]
        tag = f' <span class="tag ESTIMATED">ESTIMATED</span>' if src == "estimated" else ""
        if src == "none":
            tok = "not measured"
        else:
            tok = fmt_tokens(b["tokens_q"]) + tag
        row = [
            f'<span class="mono">{b["arch"]}</span>',
            tok,
            fmt_calls(b["calls_q"]),
            src,
            str(b["manifest"].get("real_calls")),
        ]
        cmp = comparisons.get(b["arch"])
        if cmp and "PROXY" in cmp["tags"]:
            cost_proxy.append(row)
        else:
            cost_primary.append(row)
    cost_headers = ["arch", "tokens/q", "calls/q", "source", "real_calls"]
    cost_table = _table(
        cost_headers,
        cost_primary,
        caption="Judge cost included in calls. PROXY collapsed below.",
    )
    if cost_proxy:
        cost_table += (
            '<details class="compact"><summary class="muted">'
            f"PROXY cost rows ({len(cost_proxy)})</summary>"
            + _table(cost_headers, cost_proxy, caption="PROXY cost.")
            + "</details>"
        )

    # Failure classes (PROXY collapsed)
    fail_primary, fail_proxy = [], []
    for b in ordered:
        counts: dict[str, int] = {}
        for r in b["rows"]:
            fc = r.get("failure_class")
            if fc:
                counts[fc] = counts.get(fc, 0) + 1
        row = [
            f'<span class="mono">{b["arch"]}</span>',
            ", ".join(f"{k}:{v}" for k, v in sorted(counts.items())) or "—",
        ]
        cmp = comparisons.get(b["arch"])
        if cmp and "PROXY" in cmp["tags"]:
            fail_proxy.append(row)
        else:
            fail_primary.append(row)
    fails_table = _table(
        ["arch", "failure_class counts"],
        fail_primary,
        caption="First-match rules from brief. PROXY collapsed below.",
    )
    if fail_proxy:
        fails_table += (
            '<details class="compact"><summary class="muted">'
            f"PROXY failure rows ({len(fail_proxy)})</summary>"
            + _table(["arch", "failure_class counts"], fail_proxy, caption="PROXY failures.")
            + "</details>"
        )

    # Fixed/broken
    fixed_html = "<p class=\"muted\">Compare/group only.</p>"
    if baseline is not None and mode in {"compare", "group"}:
        blocks = []
        base_map = {r["question_id"]: r for r in baseline["rows"]}
        for b in ordered:
            if b["arch"] == baseline_arch:
                continue
            fixed, broken = [], []
            for r in b["rows"]:
                o = base_map.get(r["question_id"])
                if not o:
                    continue
                a_ok = r.get("error") is None and r.get("judge_label") is True
                b_ok = o.get("error") is None and o.get("judge_label") is True
                if a_ok and not b_ok:
                    fixed.append(r["question_id"])
                if b_ok and not a_ok:
                    broken.append(r["question_id"])
            blocks.append(
                f"<p><span class=\"mono\">{b['arch']}</span> "
                f"fixed ({len(fixed)}): <span class=\"mono\">{', '.join(fixed) or '—'}</span>; "
                f"broken ({len(broken)}): <span class=\"mono\">{', '.join(broken) or '—'}</span></p>"
            )
        fixed_html = "".join(blocks) or fixed_html

    # Methods table = same as comparisons sorted by delta (non-PROXY first; PROXY collapsed)
    methods_primary, methods_proxy = [], []
    for arch, cmp in sorted(comparisons.items(), key=lambda kv: -kv[1]["delta"]):
        row = [
            f'<span class="mono">{arch}</span>',
            fmt_delta_pt(cmp["delta"]),
            _fmt_p_cell(cmp),
            fmt_delta_pt(cmp["mde"]),
            _tags_html(cmp["tags"]),
        ]
        if "PROXY" in cmp["tags"]:
            methods_proxy.append(row)
        else:
            methods_primary.append(row)
    m_headers = ["arch", "Δ", "p (McNemar, Holm)", "MDE", "tag"]
    if methods_primary or methods_proxy:
        methods_table = _table(
            m_headers,
            methods_primary,
            caption=f"Vs baseline {baseline_arch}; sorted by Δ. PROXY collapsed below.",
        )
        if methods_proxy:
            methods_table += (
                '<details class="compact"><summary class="muted">'
                f"PROXY methods ({len(methods_proxy)})</summary>"
                + _table(m_headers, methods_proxy, caption="PROXY methods.")
                + "</details>"
            )
    else:
        methods_table = "<p class=\"muted\">No comparisons.</p>"

    def _row_ok(r: dict) -> bool:
        return r.get("error") is None and r.get("judge_label") is True

    # Cards: failure_class failures + fixed/broken vs baseline (not bare abstained)
    card_ids: set[str] = set()
    if baseline is not None:
        base_map = {r["question_id"]: r for r in baseline["rows"]}
        for b in ordered:
            for r in b["rows"]:
                if failure_class(r) is not None:
                    card_ids.add(r["question_id"])
                o = base_map.get(r["question_id"])
                if o and _row_ok(r) != _row_ok(o):
                    card_ids.add(r["question_id"])
    else:
        for b in ordered:
            for r in b["rows"]:
                if failure_class(r) is not None:
                    card_ids.add(r["question_id"])

    # group by type
    type_of = {}
    for b in bundles:
        for r in b["rows"]:
            type_of[r["question_id"]] = r.get("question_type") or "unknown"
    by_type: dict[str, list[str]] = {}
    for qid in sorted(card_ids):
        by_type.setdefault(type_of.get(qid, "unknown"), []).append(qid)

    # Prefer baseline + non-PROXY arches inside cards to keep HTML short
    card_archs = [b for b in ordered if b["arch"] == baseline_arch or "PROXY" not in (comparisons.get(b["arch"]) or {}).get("tags", [])]
    if len(card_archs) < 2:
        card_archs = ordered[:8]

    # Structured card payloads (same membership / fields as HTML → data.json)
    cards_payload: list[dict] = []
    for qid in sorted(card_ids):
        sample = next((r for b in ordered for r in b["rows"] if r["question_id"] == qid), {})
        arches = []
        for b in card_archs:
            row = next((r for r in b["rows"] if r["question_id"] == qid), None)
            if not row:
                continue
            arches.append(
                {
                    "arch": b["arch"],
                    "answer": row.get("answer"),
                    "judge_label": row.get("judge_label"),
                    "failure_class": row.get("failure_class"),
                    "recall_at_k": row.get("recall_at_k"),
                }
            )
        cards_payload.append(
            {
                "question_id": qid,
                "question_type": type_of.get(qid, "unknown"),
                "question": sample.get("question"),
                "gold": sample.get("gold"),
                "label_note": qid in exclude,
                "arches": arches,
            }
        )

    card_parts = []
    for t, qids in sorted(by_type.items()):
        type_cards = []
        for qid in qids:
            card = next(c for c in cards_payload if c["question_id"] == qid)
            note = " · label-note" if card["label_note"] else ""
            inner = [
                f"<p><span class=\"mono\">{a['arch']}</span>: "
                f"answer=<span class=\"mono\">{_html_escape(a.get('answer'))}</span> "
                f"judge={a.get('judge_label')} class={a.get('failure_class')} "
                f"recall={a.get('recall_at_k')}</p>"
                for a in card["arches"]
            ]
            type_cards.append(
                f'<details class="card"><summary><span class="mono">{qid}</span>{note} · '
                f'{_html_escape(card.get("question") or "")[:100]}</summary>'
                f'<p class="muted">gold: {_html_escape(card.get("gold"))}</p>{"".join(inner)}</details>'
            )
        card_parts.append(
            f'<details class="compact"><summary><strong>{_html_escape(t)}</strong> '
            f'<span class="muted">({len(qids)})</span></summary>{"".join(type_cards)}</details>'
        )
    cards_html = "".join(card_parts) or "<p class=\"muted\">No failure cards.</p>"

    # Proxy / EVREC section — stand-ins listed; EVREC is evidence recall, never accuracy.
    evrec_bundles = [b for b in bundles if _is_evrec(b["manifest"])]
    standin_only = [b for b in proxy_bundles if not _is_evrec(b["manifest"])]
    parts: list[str] = []
    if evrec_bundles:
        ev_rows = []
        for b in sorted(evrec_bundles, key=lambda x: x["arch"]):
            tag = b["manifest"].get("source_tag") or "EVREC"
            score = b["metrics"].get("evidence_recall")
            if score is None:
                # Legacy proxy runs may still store the rate under accuracy.
                score = b["metrics"].get("accuracy")
            mean_r = b["metrics"].get("recall_mean_non_abs")
            if mean_r is None:
                recalls = [
                    r.get("recall_at_k")
                    for r in b["rows"]
                    if r.get("recall_at_k") is not None and not str(r.get("question_id") or "").endswith("_abs")
                ]
                mean_r = sum(recalls) / len(recalls) if recalls else None
            proxies = ", ".join(b.get("standins") or []) or "—"
            ev_rows.append(
                [
                    b["arch"],
                    f"{score:.3f}" if score is not None else "—",
                    f"{mean_r:.3f}" if mean_r is not None else "—",
                    tag,
                    proxies,
                ]
            )
        parts.append(
            "<p class=\"muted\">EVREC = evidence recall at context (mode=proxy). "
            "Not accuracy — never compare these to judged scores.</p>"
            + _table(
                ["arch", "EVREC", "mean recall@k", "tag", "proxies"],
                ev_rows,
                caption="EVREC screen.",
            )
        )
    if standin_only:
        parts.append(
            "<ul>"
            + "".join(
                f'<li class="mono">{b["arch"]}/{b["timestamp"]} mode={b["manifest"].get("mode")} '
                f'setting={b["manifest"].get("setting")} proxies={b.get("standins")}</li>'
                for b in standin_only
            )
            + "</ul>"
        )
    proxy_html = "".join(parts) or "<p class=\"muted\">None.</p>"

    def _run_provenance(b: dict) -> dict:
        manifest = b["manifest"]
        split_sha = manifest.get("split_sha256")
        if not split_sha:
            set_rel = manifest.get("set")
            if set_rel:
                set_path = root / set_rel
                if set_path.exists():
                    split_sha = hashlib.sha256(set_path.read_bytes()).hexdigest()
        config_hash = manifest.get("config_hash")
        if not config_hash:
            cfg_path = b["path"] / "config.yaml"
            if cfg_path.exists():
                config_hash = hashlib.sha256(cfg_path.read_bytes()).hexdigest()
        return {
            "run_id": f"{b['arch']}/{b['timestamp']}",
            "arch": b["arch"],
            "mode": manifest.get("mode"),
            "setting": manifest.get("setting"),
            "config_hash": config_hash,
            "git_sha": manifest.get("git_sha"),
            "git_dirty": manifest.get("git_dirty"),
            "split_sha256": split_sha,
            "reader_model": manifest.get("reader_model"),
            "judge_model": manifest.get("judge_model"),
            "judge_prompt": manifest.get("judge_prompt"),
            "tokens_source": b["tokens_source"],
            "standins": list(b.get("standins") or []),
            "proxy": bool(b.get("proxy")),
        }

    provenance = {
        "generator_version": GENERATOR_VERSION,
        "baseline": baseline_arch,
        "mode": mode,
        "runs": [_run_provenance(b) for b in bundles],
    }
    provenance_html = (
        '<details class="compact"><summary class="muted">Provenance JSON</summary>'
        f'<pre class="mono">{_html_escape(json.dumps(provenance, indent=2))}</pre>'
        "</details>"
    )

    css = (ASSETS / "report.css").read_text(encoding="utf-8")
    js = (ASSETS / "toggle.js").read_text(encoding="utf-8")
    template = (ASSETS / "template.html").read_text(encoding="utf-8")
    title = f"LME report ({mode}) · baseline {baseline_arch}"
    html = (
        template.replace("{{ title }}", _html_escape(title))
        .replace("{{ css }}", css)
        .replace("{{ js }}", js)
        .replace("{{ baseline }}", _html_escape(baseline_arch))
        .replace("{{ split }}", _html_escape(str(split)))
        .replace("{{ tldr_html }}", "".join(tldr_lines))
        .replace("{{ accuracy_table }}", accuracy_table)
        .replace("{{ accuracy_excl_table }}", accuracy_excl_table)
        .replace("{{ pareto_html }}", pareto_html)
        .replace("{{ per_type_html }}", per_type_html)
        .replace("{{ cost_table }}", cost_table)
        .replace("{{ fails_table }}", fails_table)
        .replace("{{ fixed_html }}", fixed_html)
        .replace("{{ methods_table }}", methods_table)
        .replace("{{ cards_html }}", cards_html)
        .replace("{{ proxy_html }}", proxy_html)
        .replace("{{ provenance_html }}", provenance_html)
    )

    # Build rich data.json (every number shown in HTML)
    run_rows = []
    for b in bundles:
        cell = _acc_cell(b["rows"]) if b["claim_ok"] else {
            "n": len(b["rows"]),
            "accuracy": b["metrics"].get("accuracy"),
            "lo": None,
            "hi": None,
        }
        fails: dict[str, int] = {}
        for r in b["rows"]:
            fc = r.get("failure_class")
            if fc:
                fails[fc] = fails.get(fc, 0) + 1
        per_type: dict[str, dict] = {}
        for t in type_names:
            subset = [r for r in b["rows"] if r.get("question_type") == t]
            if subset:
                per_type[t] = _acc_cell(subset)
        base_tags = []
        if b["arch"] == baseline_arch:
            base_tags = ["BASELINE"] + (["PROXY"] if b.get("proxy") else [])
        run_rows.append(
            {
                "arch": b["arch"],
                "timestamp": b["timestamp"],
                "accuracy": cell["accuracy"],
                "lo": cell["lo"],
                "hi": cell["hi"],
                "n": cell["n"],
                "tokens_q": b["tokens_q"],
                "tokens_source": b["tokens_source"],
                "calls_q": b["calls_q"],
                "claim_ok": b["claim_ok"],
                "proxy": bool(b.get("proxy")),
                "standins": list(b.get("standins") or []),
                "failure_class_counts": fails,
                "per_type": per_type,
                "tags": comparisons.get(b["arch"], {}).get("tags") or base_tags,
                "excl_label_notes": accuracy_with_exclusions(b["rows"], exclude),
            }
        )
    data = {
        "title": title,
        "baseline": baseline_arch,
        "baseline_proxy": bool(baseline.get("proxy")) if baseline else False,
        "baseline_standins": list(baseline.get("standins") or []) if baseline else [],
        "mode": mode,
        "split": split,
        "generator_version": GENERATOR_VERSION,
        "measured_frontier_arches": sorted(front_arches),
        "comparisons": {
            arch: {
                "delta": c["delta"],
                "delta_lo": c.get("delta_lo"),
                "delta_hi": c.get("delta_hi"),
                "p": c["p"],
                **({"p_holm": c["p_holm"]} if "p_holm" in c else {}),
                "mde": c["mde"],
                "tags": c["tags"],
                "n": c["n"],
                "b01": c.get("b01"),
                "b10": c.get("b10"),
            }
            for arch, c in comparisons.items()
        },
        "runs": run_rows,
        "cards": cards_payload,
        "label_notes": sorted(exclude),
        "provenance": provenance,
    }
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "index.html").write_text(html, encoding="utf-8")
    (out_dir / "data.json").write_text(json.dumps(data, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return data


def _report_id(parts: list[str]) -> str:
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    digest = hashlib.sha256("|".join(parts).encode()).hexdigest()[:8]
    return f"{stamp}_{digest}"


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate an offline LME HTML report")
    g = parser.add_mutually_exclusive_group(required=True)
    g.add_argument("--run", help="arch/timestamp")
    g.add_argument("--compare", nargs=2, metavar=("A", "B"))
    g.add_argument("--group", help="pin file stem (gate_s02) or analysis/groups name")
    parser.add_argument("--baseline", default=None, help="override report.baseline")
    parser.add_argument("--out", type=Path, default=None)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--report-id", default=None)
    args = parser.parse_args()
    root = args.root
    baseline = args.baseline or _default_baseline(root)

    if args.run:
        paths = [_resolve_run(root, args.run)]
        mode = "run"
        id_parts = [args.run, baseline]
    elif args.compare:
        paths = [_resolve_run(root, args.compare[0]), _resolve_run(root, args.compare[1])]
        mode = "compare"
        id_parts = list(args.compare) + [baseline]
    else:
        pins, group_baseline = _load_group(root, args.group)
        if group_baseline and not args.baseline:
            baseline = group_baseline
        paths = []
        for arch, ts in sorted(pins.items()):
            p = root / "results" / "lme" / arch / ts
            if (p / "manifest.json").exists():
                paths.append(p)
        mode = "group"
        id_parts = [args.group, baseline]

    # Refuse cross-judge/split/setting compares
    bundles = [_load_bundle(p) for p in paths]
    if len(bundles) > 1:
        keys = [
            (
                b["manifest"].get("judge_prompt"),
                b["manifest"].get("judge_model_configured") or b["manifest"].get("judge_model"),
                b["manifest"].get("split_sha256") or b["manifest"].get("set"),
                b["manifest"].get("setting"),
            )
            for b in bundles
            if b["claim_ok"]
        ]
        if keys and len(set(keys)) > 1:
            raise SystemExit(f"I8 refuse: mismatched judge/split/setting among claimable runs: {set(keys)}")

    report_id = args.report_id or _report_id(id_parts)
    out_dir = args.out or (root / "analysis" / "reports" / report_id)
    build_report(root=root, bundles=bundles, baseline_arch=baseline, mode=mode, out_dir=out_dir)
    print(out_dir)


if __name__ == "__main__":
    main()
