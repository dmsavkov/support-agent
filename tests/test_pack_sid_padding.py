"""A72 store keys are zero-padded; s15/s16 builders must not emit bare s{i}."""

from __future__ import annotations

import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _load(name: str, rel: str):
    path = ROOT / rel
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(mod)
    return mod


def test_hist_sid_zero_padded():
    s15 = _load("s15_packs", "scripts/s15_build_dev_packs.py")
    s16 = _load("s16_packs", "scripts/s16_build_presentation_packs.py")
    assert s15._hist_sid(0) == "s000"
    assert s15._hist_sid(99) == "s099"
    assert s16._hist_sid(0) == "s000"
    assert s16._hist_sid(158) == "s158"


def test_render_rejects_unpadded_missing_key():
    s16 = _load("s16_packs", "scripts/s16_build_presentation_packs.py")
    store = {"s000": "User: bought five mugs\n"}
    try:
        s16._render(["s0"], store, {})
        raised = False
    except SystemExit:
        raised = True
    assert raised


def test_render_rejects_empty_gold():
    s16 = _load("s16_packs", "scripts/s16_build_presentation_packs.py")
    store = {"s000": ""}
    try:
        s16._render(["s000"], store, {"s000": "2023-01-01"}, gold_sids={"s000"})
        raised = False
    except SystemExit:
        raised = True
    assert raised
