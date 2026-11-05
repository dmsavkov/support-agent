"""Local data roots. The corpus is gitignored and is not redistributed."""

from __future__ import annotations

from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
DATA = REPO / "data" / "legal"
EN_ROOT = DATA / "en"
RU_ROOT = DATA / "ru"
EN_CORPUS = EN_ROOT / "corpus"
RU_CORPUS = RU_ROOT / "corpus" / "ru"
BI_EN_GOLDEN = RU_ROOT / "golden_set" / "en" / "contract.legalbench.jsonl"
BI_RU_GOLDEN = RU_ROOT / "golden_set" / "ru" / "contract.legalbench.translated.jsonl"
STAGE = REPO / "spec" / "stages" / "s07-legal-retrieval"
SPLITS = STAGE / "splits"
S09_SPLITS = REPO / "spec" / "stages" / "s09-new-runs" / "splits"
CHECKS = STAGE / "checks"
RESULTS = REPO / "results" / "legal"

SOURCES = ("privacy_qa", "contractnli", "maud", "cuad")
# Sources present in the Russian copy.
RU_SOURCES = ("contractnli", "cuad")


def data_present() -> bool:
    return (EN_ROOT / "benchmarks" / "cuad.json").is_file() and BI_RU_GOLDEN.is_file()
