"""Leaderboard file and the local dashboard HTTP API."""

import json
import threading
from pathlib import Path
from urllib.request import urlopen

from analysis.dashboard.server import run_payload, runs_payload, serve
from analysis.leaderboard import write_leaderboard
from lme.llm import FakeLLM
from lme.runner import execute
from tests.test_runner import _mini_root


def test_leaderboard_and_dashboard_read_the_run_folder(tmp_path):
    root = _mini_root(tmp_path)
    execute(root, "A02", "fake", llm=FakeLLM())
    csv_path = write_leaderboard(root, tmp_path / "analysis" / "leaderboard.csv")
    text = csv_path.read_text()
    assert "A02" in text and "fake" in text
    payload = runs_payload(root)
    assert payload[0]["status"] == "success"
    detail = run_payload(root, payload[0]["arch"], payload[0]["timestamp"])
    assert len(detail["rows"]) == 2
    assert run_payload(root, "..", "x") is None

    server = serve(root, "127.0.0.1", 0)
    port = server.server_address[1]
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        with urlopen(f"http://127.0.0.1:{port}/") as response:
            page = response.read().decode()
        assert "LongMemEval runs" in page
        with urlopen(f"http://127.0.0.1:{port}/api/runs") as response:
            body = json.loads(response.read().decode())
        assert body[0]["arch"] == "A02"
    finally:
        server.shutdown()
