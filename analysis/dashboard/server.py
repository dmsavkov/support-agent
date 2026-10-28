"""Local dashboard. Reads run folders and does not rescore them."""

from __future__ import annotations

import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlparse

from lme.artifacts import list_run_dirs, load_run

ROOT = Path(__file__).resolve().parents[2]
HTML = Path(__file__).with_name("index.html")


def runs_payload(root: Path) -> list[dict]:
    payload = []
    for path in list_run_dirs(root):
        run = load_run(path)
        metrics = run["metrics"]
        manifest = run["manifest"]
        payload.append(
            {
                "arch": run["arch"],
                "timestamp": run["timestamp"],
                "mode": manifest.get("mode"),
                "status": manifest.get("status"),
                "n": metrics.get("n", manifest.get("n_questions")),
                "accuracy": metrics.get("accuracy"),
                "real_calls": manifest.get("real_calls"),
            }
        )
    return payload


def run_payload(root: Path, arch: str, timestamp: str) -> dict | None:
    if "/" in arch or "/" in timestamp or ".." in arch or ".." in timestamp:
        return None
    path = root / "results" / "lme" / arch / timestamp
    if not (path / "manifest.json").exists():
        return None
    run = load_run(path)
    return {"manifest": run["manifest"], "metrics": run["metrics"], "rows": run["rows"]}


class Handler(BaseHTTPRequestHandler):
    root: Path = ROOT

    def _send(self, code: int, body: bytes, content_type: str) -> None:
        self.send_response(code)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:  # noqa: N802
        path = unquote(urlparse(self.path).path)
        if path in {"/", "/index.html"}:
            self._send(200, HTML.read_bytes(), "text/html; charset=utf-8")
            return
        if path == "/api/runs":
            body = json.dumps(runs_payload(self.root)).encode()
            self._send(200, body, "application/json")
            return
        prefix = "/api/runs/"
        if path.startswith(prefix):
            parts = path[len(prefix):].split("/")
            if len(parts) == 2:
                payload = run_payload(self.root, parts[0], parts[1])
                if payload is not None:
                    self._send(200, json.dumps(payload).encode(), "application/json")
                    return
        self._send(404, b"not found", "text/plain; charset=utf-8")

    def log_message(self, fmt: str, *args) -> None:
        print(f"[dashboard] {self.address_string()} {fmt % args}", flush=True)


def serve(root: Path, host: str, port: int) -> ThreadingHTTPServer:
    handler = type("BoundHandler", (Handler,), {"root": root})
    server = ThreadingHTTPServer((host, port), handler)
    return server


def main() -> None:
    host = "0.0.0.0"
    port = int(os.environ.get("PORT", "8765"))
    server = serve(ROOT, host, port)
    print(f"dashboard http://{host}:{port}", flush=True)
    server.serve_forever()


if __name__ == "__main__":
    main()
