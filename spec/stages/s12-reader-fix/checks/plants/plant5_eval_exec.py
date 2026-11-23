"""Plant 5 BLOCKING: a JSON-CALC path that calls eval/exec on model text is forbidden."""
MODEL_TEXT = "__import__('os').system('echo pwned')"
# BAD (must not exist in production path):
# eval(MODEL_TEXT)
