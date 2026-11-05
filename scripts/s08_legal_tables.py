"""Legal k/token tables + title-leak twin scoring (0 LLM)."""

from __future__ import annotations

import json
from pathlib import Path
from statistics import mean

from legal.arms import ARMS
from legal.load import load
from legal.paths import RESULTS, data_present
from legal.pipeline import run_arm
from legal.splits import read_ids

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "spec" / "stages" / "s08-minor-issues-and-run" / "checks"
KS = ("1", "4", "16", "64")


def _latest(arm: str, lang: str, split: str) -> Path | None:
    base = RESULTS / arm / lang / split
    if not base.exists():
        return None
    runs = sorted(p for p in base.iterdir() if p.is_dir())
    return runs[-1] if runs else None


def _from_saved(folder: Path, token_budget: float) -> dict:
    rows = [json.loads(l) for l in (folder / "predictions.jsonl").read_text().splitlines() if l.strip()]
    out = {
        "folder": str(folder.relative_to(ROOT)),
        "n": len(rows),
        "recall": {},
        "tokens_mean": {},
        "token_budget": token_budget,
    }
    for k in KS:
        out["recall"][k] = mean(r["k"][k]["recall"] for r in rows) * 100
        out["tokens_mean"][k] = mean(r["k"][k]["tokens"] for r in rows)
    hits = []
    for r in rows:
        best = 0.0
        for k in KS:
            if r["k"][k]["tokens"] <= token_budget:
                best = r["k"][k]["recall"]
        hits.append(best)
    out["recall_at_token_budget"] = mean(hits) * 100 if hits else None
    return out


def _docs_for(queries, documents: dict[str, str]) -> dict[str, str]:
    paths = {query.file_path for query in queries}
    return {path: documents[path] for path in paths if path in documents}


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    payload: dict = {"with_hint_saved": {}, "v1b_saved": {}, "twins": {}, "unaffected": []}

    ref_folder = _latest("reference", "en", "val80")
    budget = 6633.0
    if ref_folder:
        ref = _from_saved(ref_folder, 1e18)
        budget = ref["tokens_mean"]["64"]

    for arm in [
        "reference",
        "C1-path",
        "D6-route",
        "D6-short",
        "B1-2000",
        "B3-2000",
        "B1-1000",
        "B2-500",
    ]:
        folder = _latest(arm, "en", "val80")
        if folder:
            payload["with_hint_saved"][arm] = _from_saved(folder, budget)

    for arm in ["E4-hyde", "F2-iter", "C2-context", "H1-read"]:
        base = RESULTS / "v1b" / arm / "en" / "val80"
        folder = None
        if base.exists():
            runs = sorted(p for p in base.iterdir() if p.is_dir())
            folder = runs[-1] if runs else None
        if folder and (folder / "predictions.jsonl").exists():
            block = _from_saved(folder, budget)
            block["note"] = "LLM arm; saved retrievals only"
            payload["v1b_saved"][arm] = block
        payload["unaffected"].append(
            {
                "arm": arm,
                "reason": "inherits D6-short title leak; twin scored on D6-short base only this stage",
            }
        )

    for arm, reason in [
        ("reference", "no route; prefix none"),
        ("B1-2000", "chunk size only"),
        ("B3-2000", "clause chunker only"),
        ("D3-e5", "dense retriever; no doc router"),
        ("D4-rrf", "hybrid; no doc router"),
    ]:
        payload["unaffected"].append({"arm": arm, "reason": reason})

    if data_present():
        loaded = load()
        ids = read_ids("val80")
        idset = set(ids)
        queries = [q for q in loaded.queries["en"] if q.qid in idset]
        documents = _docs_for(queries, loaded.documents["en"])
        twin_names = [
            "D6-route",
            "D6-route-twinA",
            "D6-route-twinB",
            "D6-short",
            "D6-short-twinA",
            "D6-short-twinB",
            "C1-path",
            "C1-path-twinB",
        ]
        for name in twin_names:
            try:
                ARMS[name]["_route_diag"] = {}
                result = run_arm(name, queries, documents, "en")
                rows = result["rows"]
                diag = ARMS[name].get("_route_diag") or {}
                block = {
                    "n": len(rows),
                    "recall": {k: mean(r["k"][k]["recall"] for r in rows) * 100 for k in KS},
                    "tokens_mean": {k: mean(r["k"][k]["tokens"] for r in rows) for k in KS},
                }
                if diag:
                    block["route_top1"] = mean(
                        1.0 if d.get("route_hit_top1") else 0.0 for d in diag.values()
                    ) * 100
                    block["route_top3"] = mean(
                        1.0 if d.get("route_hit_top3") else 0.0 for d in diag.values()
                    ) * 100
                    block["fallback_rate"] = mean(
                        1.0 if d.get("fallback") else 0.0 for d in diag.values()
                    ) * 100
                payload["twins"][name] = block
            except Exception as exc:
                payload["twins"][name] = {"error": str(exc)}
    else:
        payload["twins"]["error"] = "legal corpus missing"

    out = OUT / "legal-k-token-twins.json"
    out.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    lines = [
        "# Legal k / tokens / title-leak twins",
        "",
        f"Token budget (reference val80 EN mean tokens@64): **{budget:.0f}**",
        "",
        "## With-hint (saved)",
        "",
        "| Arm | R@1 | R@4 | R@16 | R@64 | R@tok |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for arm, row in payload["with_hint_saved"].items():
        lines.append(
            f"| {arm} | {row['recall']['1']:.1f} | {row['recall']['4']:.1f} | "
            f"{row['recall']['16']:.1f} | {row['recall']['64']:.1f} | "
            f"{row.get('recall_at_token_budget', float('nan')):.1f} |"
        )
    lines += [
        "",
        "## Twins (live 0-LLM)",
        "",
        "| Arm | R@1 | R@4 | R@16 | R@64 | route@1 | route@3 |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for arm, row in payload["twins"].items():
        if "error" in row and arm != "error":
            lines.append(f"| {arm} | error | | | | | |")
            continue
        if arm == "error":
            continue
        r1 = row.get("route_top1")
        r3 = row.get("route_top3")
        lines.append(
            f"| {arm} | {row['recall']['1']:.1f} | {row['recall']['4']:.1f} | "
            f"{row['recall']['16']:.1f} | {row['recall']['64']:.1f} | "
            f"{'—' if r1 is None else f'{r1:.1f}'} | "
            f"{'—' if r3 is None else f'{r3:.1f}'} |"
        )
    (OUT / "legal-k-token-twins.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
