"""Load configs/base.yaml and one architecture delta."""

from __future__ import annotations

from pathlib import Path

import yaml

BASE_KEYS = {
    "schema_version",
    "data",
    "set",
    "seed",
    "budget",
    "reader",
    "writer",
    "query",
    "judge",
    "batch",
    "prompts",
    "output_root",
    "cache_root",
    "methods",
    "report",
}
ARCH_KEYS = BASE_KEYS | {"arch", "parent", "prediction", "methods", "placeholder", "status", "routing"}
NESTED = {
    "data",
    "budget",
    "reader",
    "writer",
    "query",
    "judge",
    "batch",
    "prompts",
    "methods",
    "report",
    "routing",
}
SETTINGS = {"oracle", "s", "m"}
ALLOWED_JUDGE_BATCH = {0, 4, 8, 16}
ALLOWED_READ_BATCH = {0, 4, 8, 16}


class ConfigError(ValueError):
    pass


def _load_yaml(path: Path) -> dict:
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ConfigError(f"{path} must be a mapping")
    return data


def merge_config(
    base: dict,
    arch: dict,
    *,
    base_name: str = "base",
    arch_name: str = "arch",
    require_dense_backend: bool = True,
) -> dict:
    unknown_base = set(base) - BASE_KEYS
    if unknown_base:
        raise ConfigError(f"unknown keys in {base_name}: {sorted(unknown_base)}")
    unknown_arch = set(arch) - ARCH_KEYS
    if unknown_arch:
        raise ConfigError(f"unknown keys in {arch_name}: {sorted(unknown_arch)}")
    merged = dict(base)
    for key, value in arch.items():
        if key in NESTED and isinstance(merged.get(key), dict) and isinstance(value, dict):
            merged[key] = {**merged[key], **value}
        else:
            merged[key] = value
    _validate(merged, require_dense_backend=require_dense_backend)
    return merged


def _validate(cfg: dict, *, require_dense_backend: bool = True) -> None:
    for key in ("reader", "writer", "query", "judge", "budget", "data", "prompts"):
        if key not in cfg or not isinstance(cfg[key], dict):
            raise ConfigError(f"missing {key} block")
    if not cfg["reader"].get("model") or not cfg["judge"].get("model"):
        raise ConfigError("reader and judge models are required")
    if not cfg["writer"].get("model"):
        raise ConfigError("writer.model is required")
    if cfg["reader"]["model"] == cfg["judge"]["model"]:
        raise ConfigError("reader and judge must be different models")
    reader_fallbacks = list(cfg["reader"].get("fallbacks") or [])
    judge_fallbacks = list(cfg["judge"].get("fallbacks") or [])
    if cfg["judge"]["model"] in reader_fallbacks or cfg["reader"]["model"] in judge_fallbacks:
        raise ConfigError("a fallback must not swap the reader and the judge")
    if "max_calls" not in cfg["budget"]:
        raise ConfigError("budget.max_calls is required")
    if "max_tokens" not in cfg["writer"]:
        raise ConfigError("writer.max_tokens is required")
    if "max_tokens" not in cfg["query"]:
        raise ConfigError("query.max_tokens is required")
    setting = str(cfg["data"].get("setting") or "").lower()
    if setting not in SETTINGS:
        raise ConfigError("data.setting must be oracle, s, or m")
    cfg["data"]["setting"] = setting
    if not str(cfg.get("prediction") or "").strip():
        cfg["prediction"] = ""
    if "methods" not in cfg or not isinstance(cfg["methods"], dict):
        cfg["methods"] = {}
    methods = cfg["methods"]
    store = methods.get("store") or ""
    context = methods.get("context") or "F-RETRIEVE"
    # Oracle/full/none never instantiate the dense index; only refuse silent hash on retrieve.
    # Gate/report loaders may set require_dense_backend=False to inspect legacy arch yamls.
    if (
        require_dense_backend
        and context not in {"F-ORACLE", "F-FULL", "F-NONE"}
        and store in {
            "C-DENSE",
            "C-HYBRID",
            "C-TIERS",
            "C-TREE",
        }
    ):
        dense = methods.get("dense_backend")
        if dense is None or str(dense).strip() == "":
            raise ConfigError(
                f"dense_backend required for store={store} "
                "(set fastembed or hash256 explicitly; silent hash256 default removed)"
            )
    if cfg.get("status") == "placeholder":
        cfg["placeholder"] = True
    cfg["placeholder"] = bool(cfg.get("placeholder"))
    batch = cfg.get("batch")
    if batch is None:
        cfg["batch"] = {
            "judge": 0,
            "read": 0,
            "read_item_cache": False,
            "judge_max_tokens": 800,
        }
        batch = cfg["batch"]
    if not isinstance(batch, dict):
        raise ConfigError("batch must be a mapping")
    judge_b = int(batch.get("judge") or 0)
    read_b = int(batch.get("read") or 0)
    if judge_b not in ALLOWED_JUDGE_BATCH:
        raise ConfigError(f"batch.judge must be one of {sorted(ALLOWED_JUDGE_BATCH)}")
    if read_b not in ALLOWED_READ_BATCH:
        raise ConfigError(f"batch.read must be one of {sorted(ALLOWED_READ_BATCH)}")
    batch["judge"] = judge_b
    batch["read"] = read_b
    batch["read_item_cache"] = bool(batch.get("read_item_cache", False))
    batch["judge_max_tokens"] = int(batch.get("judge_max_tokens") or 800)
    cfg["batch"] = batch


def history_path(root: Path, cfg: dict) -> Path:
    """History file for this run.

    ``data.history_path`` overrides the setting file. ``data.setting`` stays
    ``oracle``, ``s``, or ``m`` and remains part of the cache key. A mutation
    of S uses setting ``s`` plus a different history file so unchanged
    sessions keep the S write cache.
    """
    override = cfg["data"].get("history_path")
    if override:
        return root / str(override)
    setting = cfg["data"]["setting"]
    key = {"oracle": "oracle_path", "s": "s_path", "m": "m_path"}[setting]
    rel = cfg["data"].get(key)
    if not rel:
        raise ConfigError(f"data.{key} is required for setting={setting}")
    return root / rel


def load_run_config(root: Path, arch: str, *, require_dense_backend: bool = True) -> dict:
    base_path = root / "configs" / "base.yaml"
    arch_path = root / "configs" / "archs" / f"{arch}.yaml"
    if not arch_path.exists():
        raise ConfigError(f"missing architecture file {arch_path}")
    return merge_config(
        _load_yaml(base_path),
        _load_yaml(arch_path),
        base_name=str(base_path),
        arch_name=str(arch_path),
        require_dense_backend=require_dense_backend,
    )


def dump_config(cfg: dict) -> str:
    return yaml.safe_dump(cfg, sort_keys=False, allow_unicode=True)
