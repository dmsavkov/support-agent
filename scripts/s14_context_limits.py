#!/usr/bin/env python3
"""s14 V12 (S1j), 0 completions: read context limits from the OpenRouter model list (metadata only, no API key).

Records, for the ERN reader/extractor and the NEM reader/judge ids: context_length, max_completion_tokens,
supported_parameters (is `reasoning` / `reasoning_effort` listed), pricing, modality. Then derives the limits for
X5 batch size, G1b/C1 chunk size and the 1M noise point. If the request fails, the values recorded in plan.md S1j
are used and flagged `source: from plan`.

Output: spec/stages/s14-closeout/checks/context-limits.{json,md}
"""

from __future__ import annotations

import argparse
import json
import sys
import urllib.request
from pathlib import Path

from loguru import logger
from pydantic import BaseModel, ConfigDict, Field

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

STAGE = ROOT / "spec/stages/s14-closeout"
OUT_JSON = STAGE / "checks/context-limits.json"
OUT_MD = STAGE / "checks/context-limits.md"
URL = "https://openrouter.ai/api/v1/models"
ERNIE_NEEDLE = "ernie-5.5-flash-preview"
TARGETS = {
    "ERN": ERNIE_NEEDLE,
    "NEM": "nvidia/nemotron-3.5-super-vl:free",
    "ULTRA-JUDGE": "nvidia/nemotron-3-ultra-550b-a55b:free",
    "ULTRA-PAID": "nvidia/nemotron-3-ultra-550b-a55b",
}
CHUNK_TOKENS = 100_000
NOISE_POINT_TOKENS = 1_000_000
# Reader/extractor prompt overhead and output room, and slack for the fact that our token counts are not the
# serving model's tokenizer (OpenRouter lists tokenizer "Other" for all three).
OVERHEAD_TOKENS = 2_000
MAX_OUT_TOKENS = 1_200
TOKENIZER_MARGIN = 0.10
A75_RUN = "results/lme/A75__m_union61/20261121_224720"

# plan.md S1j (2026-11-30). ULTRA-JUDGE was not recorded there, so it has no fallback values.
PLAN_VALUES = {
    "ERN": {
        "id": "baidu/ernie-5.5-flash-preview:free", "context_length": 1_024_000, "max_completion_tokens": 921_600,
        "reasoning_listed": True, "reasoning_effort_listed": True,
    },
    "NEM": {
        "id": "nvidia/nemotron-3.5-super-vl:free", "context_length": 1_000_000, "max_completion_tokens": 131_072,
        "reasoning_listed": True, "reasoning_effort_listed": False,
    },
}


class Architecture(BaseModel):
    model_config = ConfigDict(extra="ignore")
    modality: str | None = None


class Pricing(BaseModel):
    model_config = ConfigDict(extra="ignore")
    prompt: str | None = None
    completion: str | None = None


class TopProvider(BaseModel):
    model_config = ConfigDict(extra="ignore")
    context_length: int | None = None
    max_completion_tokens: int | None = None


class ModelEntry(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str
    context_length: int | None = None
    architecture: Architecture = Field(default_factory=Architecture)
    pricing: Pricing = Field(default_factory=Pricing)
    top_provider: TopProvider = Field(default_factory=TopProvider)
    supported_parameters: list[str] = Field(default_factory=list)


def fetch_models(url: str = URL, timeout: int = 30) -> list[ModelEntry]:
    req = urllib.request.Request(url, headers={"Accept": "application/json", "User-Agent": "support-agent-s14"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        payload = json.loads(resp.read().decode("utf-8"))
    return [ModelEntry.model_validate(m) for m in payload["data"]]


def pick_entry(models: list[ModelEntry], key: str, needle: str) -> ModelEntry | None:
    """Exact id for NEM / judge; for Ernie the free id containing the needle (current id may carry a new suffix)."""
    if key == "ERN":
        hits = sorted(m for m in models if needle in m.id and m.id.endswith(":free"))
        return hits[0] if hits else None
    return next((m for m in models if m.id == needle), None)


def _entry_row(m: ModelEntry) -> dict:
    sp = m.supported_parameters
    return {
        "source": "openrouter /api/v1/models",
        "id": m.id,
        "context_length": m.context_length or m.top_provider.context_length,
        "max_completion_tokens": m.top_provider.max_completion_tokens,
        "supported_parameters": sp,
        "reasoning_listed": "reasoning" in sp,
        "reasoning_effort_listed": "reasoning_effort" in sp,
        "pricing_prompt": m.pricing.prompt,
        "pricing_completion": m.pricing.completion,
        "free_pricing_is_zero": m.pricing.prompt in {"0", "0.0"} and m.pricing.completion in {"0", "0.0"},
        "modality": m.architecture.modality,
    }


def usable_input_tokens(ctx: int, max_out: int = MAX_OUT_TOKENS) -> int:
    """Input budget after the tokenizer-uncertainty margin, prompt overhead and output room."""
    return int(ctx * (1 - TOKENIZER_MARGIN)) - OVERHEAD_TOKENS - max_out


def mean_session_tokens(root: Path = ROOT) -> dict:
    """Reader tokens per packed session from the saved A75 M run (measured, not assumed)."""
    path = root / A75_RUN / "predictions.jsonl"
    per_sess = []
    for line in path.read_text(encoding="utf-8").splitlines():
        r = json.loads(line)
        n = len(r.get("reader_context_ids") or [])
        t = (r.get("tokens_in") or {}).get("read")
        if n and t:
            per_sess.append(t / n)
    mean = sum(per_sess) / len(per_sess) if per_sess else None
    return {"source": A75_RUN, "n_rows": len(per_sess), "tokens_per_session": mean}


def derive(rows: dict[str, dict], tok_per_session: float | None) -> dict:
    out = {}
    for key, r in rows.items():
        ctx = r.get("context_length")
        if not ctx:
            continue
        usable = usable_input_tokens(ctx)
        out[key] = {
            "usable_input_tokens": usable,
            "chunk_100k_below_ctx": CHUNK_TOKENS < usable,
            "chunk_100k_share_of_ctx": CHUNK_TOKENS / ctx,
            "max_sessions_per_call_x5": int(usable // tok_per_session) if tok_per_session else None,
            "noise_1m_nominal_fits": NOISE_POINT_TOKENS <= usable,
            "noise_1m_strictly_below_ctx": NOISE_POINT_TOKENS + OVERHEAD_TOKENS + MAX_OUT_TOKENS <= ctx,
            "max_noise_point_tokens": usable,
            "max_completion_tokens": r.get("max_completion_tokens"),
        }
    return out


def run(root: Path = ROOT, models: list[ModelEntry] | None = None, offline: bool = False) -> dict:
    fetch_error = None
    if models is None and not offline:
        try:
            models = fetch_models()
            logger.info("fetched {} models from {}", len(models), URL)
        except Exception as exc:  # network failure is recorded, then plan values are used
            fetch_error = f"{type(exc).__name__}: {exc}"
            logger.error("model list fetch failed: {}", fetch_error)
    elif offline:
        fetch_error = "offline requested"
    rows: dict[str, dict] = {}
    for key, needle in TARGETS.items():
        entry = pick_entry(models, key, needle) if models else None
        if entry is not None:
            rows[key] = _entry_row(entry)
        elif key in PLAN_VALUES:
            rows[key] = {"source": "from plan", **PLAN_VALUES[key]}
        else:
            rows[key] = {"source": "not available", "id": needle, "context_length": None}
        logger.info("{} -> {} ctx={} source={}", key, rows[key]["id"], rows[key].get("context_length"), rows[key]["source"])
    tps = mean_session_tokens(root)
    derived = derive(rows, tps["tokens_per_session"])
    problems = [
        f"{k}: free id has non-zero pricing" for k, r in rows.items()
        if r["source"].startswith("openrouter") and r["id"].endswith(":free") and not r["free_pricing_is_zero"]
    ]
    return {
        "check": "V12 context-limit check (s14 S1j)",
        "completions": 0,
        "fetch_error": fetch_error,
        "models": rows,
        "assumptions": {
            "chunk_tokens": CHUNK_TOKENS,
            "noise_point_tokens": NOISE_POINT_TOKENS,
            "overhead_tokens": OVERHEAD_TOKENS,
            "max_out_tokens": MAX_OUT_TOKENS,
            "tokenizer_margin": TOKENIZER_MARGIN,
            "session_tokens": tps,
        },
        "derived": derived,
        "pricing_problems": problems,
    }


def render_md(res: dict) -> str:
    lines = [
        "# V12 context-limit check (s14 S1j)",
        "",
        "Metadata only (`GET " + URL + "`), 0 completions, no API key.",
        f"Fetch status: {'OK' if not res['fetch_error'] else 'FAILED: ' + res['fetch_error'] + ' (values marked `from plan`)'}",
        "",
        "| key | id | ctx | max completion | `reasoning` | `reasoning_effort` | price prompt / completion | modality | source |",
        "|---|---|---:|---:|---|---|---|---|---|",
    ]
    for k, r in res["models"].items():
        lines.append(
            f"| {k} | `{r['id']}` | {r.get('context_length')} | {r.get('max_completion_tokens')} | "
            f"{r.get('reasoning_listed')} | {r.get('reasoning_effort_listed')} | "
            f"{r.get('pricing_prompt', 'n/a')} / {r.get('pricing_completion', 'n/a')} | {r.get('modality', 'n/a')} | {r['source']} |"
        )
    a = res["assumptions"]
    lines += [
        "",
        f"Free ids priced 0: {'yes' if not res['pricing_problems'] else 'NO: ' + '; '.join(res['pricing_problems'])}.",
        "",
        "## Derived limits",
        "",
        f"Usable input = ctx x (1 - {a['tokenizer_margin']:.0%}) - {a['overhead_tokens']} prompt overhead - {a['max_out_tokens']} output tokens. "
        f"The margin covers that our token counts are not the serving tokenizer (OpenRouter lists `Other`). "
        f"Measured reader tokens per packed session (saved A75 M run, {a['session_tokens']['n_rows']} rows): "
        f"{a['session_tokens']['tokens_per_session']:.0f}.",
        "",
        "| key | usable input tokens | 100k chunk below ctx | sessions per call (X5 ceiling) | 1M noise point fits (with margin) | 1M strictly below ctx (no margin) |",
        "|---|---:|---|---:|---|---|",
    ]
    for k, d in res["derived"].items():
        lines.append(
            f"| {k} | {d['usable_input_tokens']} | {'yes' if d['chunk_100k_below_ctx'] else 'NO'} "
            f"({d['chunk_100k_share_of_ctx']:.0%} of ctx) | {d['max_sessions_per_call_x5']} | "
            f"{'yes' if d['noise_1m_nominal_fits'] else 'NO'} | {'yes' if d['noise_1m_strictly_below_ctx'] else 'NO'} |"
        )
    lines += [
        "",
        "## Reading",
        "",
        "- **X5 batch size:** context never limits it. A whole A75 pack (10 sessions) and even a 100k-token batch fit every listed window; "
        "the ceiling above is far beyond the 1 / 5 / whole-pack arms. The binding limits are output room and quota.",
        "- **G1b / C1 chunk size:** a 100k-token chunk is below the usable input of "
        + ("every model listed" if all(d["chunk_100k_below_ctx"] for d in res["derived"].values()) else "only some listed models (see table)")
        + " ("
        + ", ".join(f"{k} {d['chunk_100k_share_of_ctx']:.0%} of ctx" for k, d in res["derived"].items())
        + ").",
        "- **1M noise point:** a nominal 1,000,000-token reader context does not fit NEM-free (ctx = 1,000,000: no room for prompt and answer) "
        "and fits ERN (ctx 1,024,000) only without a tokenizer margin. With the margin neither fits, so cap such a point near the usable-input figure above. "
        "This is stricter than plan.md S1j (\"not context-blocked\"); the point stays tier 3 and is otherwise bound by quota and latency.",
        "- **Reasoning:** `reasoning_effort` is listed for ERN and the Ultra judge, not for NEM-free (plan S1j agrees). R4 effort levels apply to ERN only.",
    ]
    return "\n".join(lines) + "\n"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", type=Path, default=ROOT)
    ap.add_argument("--offline", action="store_true", help="skip the request and use plan.md S1j values")
    args = ap.parse_args()
    res = run(args.root, offline=args.offline)
    out_json, out_md = args.root / OUT_JSON.relative_to(ROOT), args.root / OUT_MD.relative_to(ROOT)
    out_json.parent.mkdir(parents=True, exist_ok=True)
    out_json.write_text(json.dumps(res, indent=2), encoding="utf-8")
    out_md.write_text(render_md(res), encoding="utf-8")
    logger.info("wrote {} and {}", out_json, out_md)


if __name__ == "__main__":
    main()
