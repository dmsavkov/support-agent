"""Field-guide recall@64 targets, in percent. Stop outside ±1 point."""

from __future__ import annotations

TOLERANCE_PT = 1.0

EN_RECALL_64 = {
    "cuad": 48.1,
    "maud": 5.4,
    "contractnli": 65.0,
    "privacy_qa": 48.2,
    "all": 35.0,
}

RU_STEM_RECALL_64 = {
    "cuad": 38.4,
    "contractnli": 54.9,
}

RU_RAW_RECALL_64 = {
    "cuad": 24.6,
    "contractnli": 47.2,
}


def within(actual: float, expected: float, tolerance: float = TOLERANCE_PT) -> bool:
    return abs(actual - expected) <= tolerance
