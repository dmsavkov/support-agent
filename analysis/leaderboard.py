"""Regenerate analysis/leaderboard.csv from results/lme."""

from __future__ import annotations

import csv
from pathlib import Path

from lme.artifacts import list_run_dirs, load_run

COLUMNS = [
    "arch",
    "timestamp",
    "mode",
    "status",
    "setting",
    "n",
    "accuracy",
    "n_abstained",
    "real_calls",
    "reader_model",
    "judge_model",
    "prediction",
    "run_dir",
]


def rows_from(root: Path) -> list[dict]:
    table = []
    for path in list_run_dirs(root):
        run = load_run(path)
        manifest = run["manifest"]
        metrics = run["metrics"]
        table.append(
            {
                "arch": run["arch"],
                "timestamp": run["timestamp"],
                "mode": manifest.get("mode"),
                "status": manifest.get("status"),
                "setting": manifest.get("setting"),
                "n": metrics.get("n", manifest.get("n_questions")),
                "accuracy": metrics.get("accuracy"),
                "n_abstained": metrics.get("n_abstained"),
                "real_calls": manifest.get("real_calls"),
                "reader_model": manifest.get("reader_model"),
                "judge_model": manifest.get("judge_model"),
                "prediction": manifest.get("prediction"),
                "run_dir": str(path.relative_to(root)),
            }
        )
    return table


def write_leaderboard(root: Path, destination: Path | None = None) -> Path:
    destination = destination or (root / "analysis" / "leaderboard.csv")
    destination.parent.mkdir(parents=True, exist_ok=True)
    with destination.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=COLUMNS)
        writer.writeheader()
        writer.writerows(rows_from(root))
    return destination


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    path = write_leaderboard(root)
    print(path)


if __name__ == "__main__":
    main()
