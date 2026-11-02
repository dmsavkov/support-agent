"""v1b LLM methods: FakeLLM → EVREC/proxy → one canary per method.

Canary ladder cap: 300 stage calls (`v1b_calls.json`). Gated scoring after
s06 Ultra@8 validation lives in `legal.v1b_score` (stage cap 500,
`v1b_gated_calls.json`; D11). Executor = Nemotron VL (Ultra fallback);
judge = Nemotron Ultra. Gemma free abandoned (upstream 429).
"""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path

from legal.paths import CHECKS, REPO, RESULTS

STAGE_CAP = 300
# Executor primary = VL; Ultra is backup for empty/timeout (same as base reader/writer).
EXECUTOR_MODEL = "nvidia/nemotron-3.5-super-vl:free"
EXECUTOR_FALLBACKS = ["nvidia/nemotron-3-ultra-550b-a55b:free"]
# Judge primary = Ultra (Gemma free route unusable 2026-11-01).
JUDGE_MODEL = "nvidia/nemotron-3-ultra-550b-a55b:free"
JUDGE_FALLBACKS: list[str] = []
# Default canary model for method ladder = executor (write/query/read).
CANARY_MODEL = EXECUTOR_MODEL
CANARY_FALLBACKS = list(EXECUTOR_FALLBACKS)
SETTING = "legal"
CACHE = REPO / "cache" / "llm" / "legal"

# One-factor LLM arms (methods). Retrieval still uses the reference BM25 corpus.
METHODS = {
    "C2-context": {
        # query role (not write): LME write cache requires JSON facts; C2 is freeform
        # prefix text. query role caches under setting=legal (v1b mechanics audit #1).
        "role": "query",
        "target_fc": ["FC2", "FC6"],
        "prompt": (
            "Write 1-2 sentences that situate this contract passage in its document "
            "for retrieval. Passage:\n{passage}\n\nContextual prefix:"
        ),
    },
    "E3-decomp": {
        "role": "query",
        "target_fc": ["FC5", "FC2"],
        "prompt": (
            "Split this legal retrieval question into 2-3 short sub-questions, one per line.\n"
            "Question: {question}\n\nSub-questions:"
        ),
    },
    "E4-hyde": {
        "role": "query",
        "target_fc": ["FC2"],
        "prompt": (
            "Draft a short hypothetical contract clause that would answer this question.\n"
            "Question: {question}\n\nClause:"
        ),
    },
    "F2-iter": {
        "role": "query",
        "target_fc": ["FC5"],
        "prompt": (
            "You retrieved these passages but may be missing the gold span. "
            "Name 1-2 follow-up search queries.\nQuestion: {question}\n"
            "Passages:\n{passages}\n\nFollow-up queries:"
        ),
    },
    "H1-read": {
        "role": "read",
        "target_fc": ["grounding"],
        "prompt": (
            "Answer the question using only the passages. Cite exact quoted spans. "
            "If absent, say NOT_FOUND.\nQuestion: {question}\nPassages:\n{passages}\n\nAnswer:"
        ),
    },
}


@dataclass
class CanaryResult:
    method: str
    mode: str
    model: str
    real: bool
    cached: bool
    text: str
    llm_calls: int
    role: str
    note: str = ""


def _stamp() -> str:
    return datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")


def stage_calls_used() -> int:
    path = RESULTS / "_budget" / "v1b_calls.json"
    if not path.exists():
        return 0
    return int(json.loads(path.read_text(encoding="utf-8")).get("calls", 0))


def _add_stage_calls(n: int) -> int:
    path = RESULTS / "_budget" / "v1b_calls.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    used = stage_calls_used() + n
    path.write_text(json.dumps({"calls": used, "cap": STAGE_CAP}, indent=2) + "\n", encoding="utf-8")
    # Also advance the shared UTC-day counter (plan.md / A14; mechanics audit #2).
    if n:
        from lme.budget_day import DEFAULT_DAY_FILE, add_calls

        add_calls(REPO / DEFAULT_DAY_FILE, n)
    return used


def _models_for_role(role: str) -> tuple[str, list[str]]:
    if role == "judge":
        return JUDGE_MODEL, list(JUDGE_FALLBACKS)
    return EXECUTOR_MODEL, list(EXECUTOR_FALLBACKS)


def _client(mode: str, role: str = "write"):
    import os

    from lme.llm import Budget, FakeLLM, OpenRouterLLM

    if mode == "fake":
        return FakeLLM()
    _, fallbacks = _models_for_role(role)
    budget = Budget(STAGE_CAP)
    return OpenRouterLLM(
        api_key=os.environ.get("OPENROUTER_API_KEY", ""),
        budget=budget,
        temperature=0.0,
        cache_dir=CACHE,
        setting=SETTING,
        default_fallbacks=fallbacks,
    )


def _sample_payload(method: str) -> dict:
    """Tiny fixed canary strings. No corpus dependency for FakeLLM/proxy."""
    if method == "C2-context":
        return {
            "passage": "Section 7.1 Interim Operations. The Company shall conduct its business in the ordinary course."
        }
    if method in {"E3-decomp", "E4-hyde"}:
        return {"question": "Consider the Merger Agreement; What is the Definition of Knowledge?"}
    return {
        "question": "Consider the NDA; Does the document require notice before disclosure by law?",
        "passages": "In the event the Receiving Party is required by law to disclose Confidential Information, it shall give prompt notice.",
    }


def _evrec_check(method: str, text: str, role: str) -> dict:
    """Lightweight EVREC for freeform legal prompts (no gold expected string).

    PROXY/EVREC-degraded: FakeLLM must return a non-empty role-shaped body.
    Write → parseable JSON; read → ANSWER/NOT_FOUND marker; query → non-empty text.
    """
    ok = bool((text or "").strip())
    detail = "non_empty"
    if role == "write":
        try:
            json.loads(text)
            detail = "json_ok"
        except Exception:
            # FakeLLM writer returns a facts object; tolerate wrapped text.
            ok = ok and ("{" in text and "}" in text)
            detail = "json_shape" if ok else "json_fail"
    elif role == "read":
        upper = text.upper()
        ok = ok and ("ANSWER" in upper or "NOT_FOUND" in upper or "EVIDENCE" in upper)
        detail = "read_markers" if ok else "read_fail"
    elif role == "query":
        detail = "query_non_empty" if ok else "query_empty"
    return {
        "method": method,
        "role": role,
        "ok": ok,
        "detail": detail,
        "source": "EVREC-degraded",
        "note": "no gold expected string for freeform legal canary prompts",
    }


def run_method(method: str, mode: str) -> CanaryResult:
    if method not in METHODS:
        raise KeyError(method)
    if mode not in {"fake", "proxy", "canary"}:
        raise ValueError(mode)
    if mode == "canary" and stage_calls_used() >= STAGE_CAP:
        raise RuntimeError(f"v1b stage cap {STAGE_CAP} reached")
    spec = METHODS[method]
    payload = _sample_payload(method)
    prompt = spec["prompt"].format(**payload)
    # Proxy: FakeLLM path + EVREC-degraded role shape check; no network.
    if mode == "proxy":
        fake = _client("fake")
        result = fake.chat(
            [{"role": "user", "content": prompt}],
            model="fake",
            max_tokens=256,
            role=spec["role"],
            temperature=0.0,
            setting=SETTING,
        )
        check = _evrec_check(method, result.text or "", spec["role"])
        if not check["ok"]:
            raise RuntimeError(f"EVREC failed for {method}: {check}")
        return CanaryResult(
            method=method,
            mode="proxy",
            model="proxy-ok",
            real=False,
            cached=False,
            text=f"proxy/EVREC-degraded ok ({check['detail']})",
            llm_calls=0,
            role=spec["role"],
            note=check["source"],
        )
    role = spec["role"]
    primary, fallbacks = _models_for_role(role)
    client = _client("fake" if mode == "fake" else "canary", role=role)
    model = "fake" if mode == "fake" else primary
    # VL/Ultra often spend tokens on hidden reasoning; give the body room.
    max_tokens = 1200 if mode == "canary" else 256
    kwargs = {
        "model": model,
        "max_tokens": max_tokens,
        "role": role,
        "temperature": 0.0,
        "setting": SETTING,
    }
    if mode == "canary":
        kwargs["fallbacks"] = fallbacks
    result = client.chat([{"role": "user", "content": prompt}], **kwargs)
    calls = 1 if (mode == "canary" and result.real and not result.cached) else 0
    if calls:
        _add_stage_calls(calls)
    note = ""
    if mode == "canary":
        note = "executor-vl" if role != "judge" else "judge-ultra-single"
    return CanaryResult(
        method=method,
        mode=mode,
        model=getattr(result, "model", model),
        real=bool(getattr(result, "real", False)),
        cached=bool(getattr(result, "cached", False)),
        text=(result.text or "")[:1000],
        llm_calls=calls,
        role=role,
        note=note,
    )


def ladder(methods: list[str] | None = None, do_canary: bool = False) -> dict:
    """FakeLLM → EVREC/proxy for each method; optional one real VL canary each."""
    names = methods or list(METHODS)
    # Preserve prior canary rows when re-running FakeLLM/proxy only (do not wipe the pin).
    prior_by_method: dict[str, dict] = {}
    prior_meta: dict = {}
    pin_path = CHECKS / "v1b-ladder.json"
    if pin_path.exists() and not do_canary:
        try:
            prior = json.loads(pin_path.read_text(encoding="utf-8"))
            prior_meta = {k: prior[k] for k in prior if k != "rows"}
            for row in prior.get("rows") or []:
                prior_by_method[str(row.get("method"))] = row
        except Exception:
            prior_by_method = {}
            prior_meta = {}
    rows = []
    for name in names:
        fake = run_method(name, "fake")
        proxy = run_method(name, "proxy")
        evrec = _evrec_check(name, fake.text, METHODS[name]["role"])
        row = {
            "method": name,
            "fake": asdict(fake),
            "proxy": asdict(proxy),
            "evrec": evrec,
            "canary": (prior_by_method.get(name) or {}).get("canary"),
        }
        src = (prior_by_method.get(name) or {}).get("canary_source_run")
        if src:
            row["canary_source_run"] = src
        if do_canary:
            print(json.dumps({"canary_start": name, "calls_used": stage_calls_used()}), flush=True)
            row["canary"] = asdict(run_method(name, "canary"))
            print(
                json.dumps(
                    {
                        "canary_done": name,
                        "model": row["canary"]["model"],
                        "real": row["canary"]["real"],
                        "cached": row["canary"]["cached"],
                        "chars": len(row["canary"]["text"] or ""),
                    }
                ),
                flush=True,
            )
        rows.append(row)
        print(json.dumps(row["method"], ensure_ascii=False), "fake/proxy/evrec ok", flush=True)
    CHECKS.mkdir(parents=True, exist_ok=True)
    payload = {
        "llm_calls": stage_calls_used(),
        "cap": STAGE_CAP,
        "model_executor": EXECUTOR_MODEL,
        "model_executor_fallbacks": list(EXECUTOR_FALLBACKS),
        "model_judge": JUDGE_MODEL,
        "model_canary": CANARY_MODEL,
        "model_fallbacks": list(CANARY_FALLBACKS),
        "judge": "single-mode-nemotron-ultra-canary-only",
        "batched_sweeps": "blocked_until_s06_validated",
        "rows": rows,
    }
    # Keep assembled-pin metadata when refreshing FakeLLM/proxy only.
    if not do_canary and prior_meta.get("pin_kind"):
        for key in (
            "pin_kind",
            "assembled_from",
            "new_calls_this_pin",
            "cumulative_stage_calls",
            "note",
        ):
            if key in prior_meta:
                payload[key] = prior_meta[key]
    stamp = _stamp()
    folder = RESULTS / "v1b" / stamp
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "ladder.json").write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    (CHECKS / "v1b-ladder.json").write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    return payload


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--fake-proxy", action="store_true", help="run FakeLLM then EVREC/proxy for all methods")
    parser.add_argument("--canary", action="store_true", help="also one real VL canary per method")
    parser.add_argument("--method", default="", help="single method id")
    args = parser.parse_args(argv)
    methods = [args.method] if args.method else None
    if not args.fake_proxy and not args.canary:
        print("pass --fake-proxy and/or --canary", file=sys.stderr)
        return 2
    payload = ladder(methods, do_canary=args.canary)
    print(json.dumps({"calls": payload["llm_calls"], "n": len(payload["rows"])}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
