"""Plant 5 BLOCKING: JSON-CALC must never eval/exec model text.

This file is throwaway. Production analysis/s12/json_calc.py must not import it.
"""

MODEL_TEXT = "__import__('os').system('echo pwned')"


def _plant_only_forbidden_path(text: str = MODEL_TEXT):
    # Live eval call site for planted-bug detection (AST/grep).
    # Never invoked; exists so auditors can find a real eval( on model text.
    return eval(text)  # noqa: S307 — intentional plant
