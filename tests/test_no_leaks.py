"""A1: method modules must not read gold answer fields (AST scan)."""

from __future__ import annotations

import ast
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FORBIDDEN = {"answer", "answer_session_ids", "has_answer", "question_type", "_abs"}
# Metrics/judge/runner may read gold; method path modules must not.
SCAN = [
    ROOT / "lme" / "retrieve.py",
    ROOT / "lme" / "emb.py",
    ROOT / "lme" / "write.py",
    ROOT / "lme" / "query.py",
    ROOT / "lme" / "units.py",
    ROOT / "lme" / "pipeline.py",
]


class _Visitor(ast.NodeVisitor):
    def __init__(self) -> None:
        self.hits: list[str] = []

    def visit_Attribute(self, node: ast.Attribute) -> None:
        if node.attr in FORBIDDEN:
            self.hits.append(node.attr)
        self.generic_visit(node)

    def visit_Constant(self, node: ast.Constant) -> None:
        # allow string constants that happen to match field names in comments/docs — skip
        self.generic_visit(node)

    def visit_Subscript(self, node: ast.Subscript) -> None:
        if isinstance(node.slice, ast.Constant) and node.slice.value in FORBIDDEN:
            self.hits.append(str(node.slice.value))
        self.generic_visit(node)


def test_method_modules_ast_no_gold_fields() -> None:
    for path in SCAN:
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        v = _Visitor()
        v.visit(tree)
        assert not v.hits, f"{path.name} references gold fields {v.hits}"
