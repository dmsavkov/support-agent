#!/usr/bin/env python3
"""Run FakeLLM / proxy / real on a bench variant history file."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from lme.llm import FakeLLM  # noqa: E402
from lme.runner import execute  # noqa: E402


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--arch", default="A72B")
    parser.add_argument("--mode", choices=("fake", "proxy", "real", "replay"), required=True)
    parser.add_argument("--history", required=True, help="relative to repo root")
    parser.add_argument("--set", required=True, help="sets/*.json relative path")
    parser.add_argument("--variant", required=True)
    parser.add_argument("--setting", default="s", choices=("oracle", "s", "m"))
    parser.add_argument("--question-ids", nargs="*", default=None)
    args = parser.parse_args()

    root = ROOT
    # Patch the arch yaml's data/history in a resolved config by editing a temp arch file.
    arch_src = yaml.safe_load((root / "configs" / "archs" / f"{args.arch}.yaml").read_text())
    arch_src.setdefault("data", {})
    arch_src["data"]["setting"] = args.setting
    arch_src["data"]["history_path"] = args.history
    arch_src["data"]["variant"] = args.variant
    if args.setting == "m":
        arch_src["data"]["m_path"] = arch_src["data"].get("m_path") or "data/longmemeval_m_cleaned.json"
    arch_src["set"] = args.set
    # Keep prediction non-empty for proxy/real.
    arch_src["prediction"] = arch_src.get("prediction") or f"s05 {args.variant}"
    # Result folder is configs/archs/<tmp_name>/… — keep the historical
    # `<arch>__<variant>` name. If that YAML already exists (e.g. committed
    # A72__m_smoke3.yaml), restore it after the run instead of deleting it.
    tmp_name = f"{args.arch}__{args.variant}"
    tmp_path = root / "configs" / "archs" / f"{tmp_name}.yaml"
    existed = tmp_path.exists()
    backup = tmp_path.read_text(encoding="utf-8") if existed else None
    tmp_path.write_text(yaml.safe_dump(arch_src, sort_keys=False), encoding="utf-8")
    try:
        llm = FakeLLM() if args.mode in {"fake", "proxy"} else None
        out = execute(root, tmp_name, args.mode, llm=llm, question_ids=args.question_ids)
    finally:
        if existed and backup is not None:
            tmp_path.write_text(backup, encoding="utf-8")
        elif tmp_path.exists():
            tmp_path.unlink()
    metrics = json.loads((out / "metrics.json").read_text(encoding="utf-8"))
    manifest = json.loads((out / "manifest.json").read_text(encoding="utf-8"))
    print(
        json.dumps(
            {
                "out": str(out),
                "mode": manifest.get("mode"),
                "variant": manifest.get("variant"),
                "setting": manifest.get("setting"),
                "real_calls": manifest.get("real_calls"),
                "source_tag": manifest.get("source_tag"),
                "evidence_recall": metrics.get("evidence_recall"),
                "accuracy": metrics.get("accuracy"),
                "n": manifest.get("n_questions"),
            }
        )
    )


if __name__ == "__main__":
    main()
