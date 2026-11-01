"""The main track does not import the legal package."""

import ast
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _imports(path: Path) -> list[str]:
    tree = ast.parse(path.read_text(encoding="utf-8"))
    found = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            found.extend(alias.name.split(".")[0] for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            found.append(node.module.split(".")[0])
    return found


def test_core_does_not_import_legal():
    paths = list((ROOT / "lme").rglob("*.py"))
    paths += list((ROOT / "analysis").rglob("*.py"))
    paths.append(ROOT / "main.py")
    offenders = []
    for path in paths:
        if "legal" in _imports(path):
            offenders.append(str(path.relative_to(ROOT)))
    assert offenders == []
