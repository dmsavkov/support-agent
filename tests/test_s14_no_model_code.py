import ast
from pathlib import Path

BANNED_CALLS = {"exec", "eval", "compile", "__import__"}
BANNED_IMPORTS = {"subprocess", "os.system"}


def test_no_model_code_execution_in_s14_modules():
    for path in Path("lme").glob("s14_*.py"):
        tree = ast.parse(path.read_text())
        for node in ast.walk(tree):
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
                assert node.func.id not in BANNED_CALLS, f"{path}: {node.func.id}"
            if isinstance(node, (ast.Import, ast.ImportFrom)):
                names = [a.name for a in node.names] + ([node.module] if isinstance(node, ast.ImportFrom) and node.module else [])
                assert not BANNED_IMPORTS & set(names), f"{path}: {names}"
