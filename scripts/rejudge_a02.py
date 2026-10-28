#!/usr/bin/env python3
"""Re-judge stored A02 answers with the free judge. No reader calls."""
from __future__ import annotations
import json, os
from datetime import datetime, timezone
from pathlib import Path
from lme.judge_prompts import get_anscheck_prompt
from lme.llm import Budget, OpenRouterLLM
from lme.parse import judge_label

ROOT = Path(__file__).resolve().parents[1]
RUN = ROOT / "results" / "lme" / "A02" / "20261028_165357"
JUDGE = "poolside/laguna-s-2.1:free"
FALLBACK = "poolside/laguna-s-2.1"

def main() -> None:
    rows = [json.loads(line) for line in (RUN / "predictions.jsonl").read_text().splitlines() if line.strip()]
    llm = OpenRouterLLM(api_key=os.environ["OPENROUTER_API_KEY"], budget=Budget(20), temperature=0)
    out_rows = []
    for row in rows:
        prompt = get_anscheck_prompt(row["question_type"], row["question"], row["gold"], row["answer"], abstention=row["question_id"].endswith("_abs"))
        judged = llm.chat([{"role": "user", "content": prompt}], model=JUDGE, max_tokens=10, role="judge", temperature=0, fallbacks=[FALLBACK])
        label = judge_label(judged.text)
        out_rows.append({"question_id": row["question_id"], "ability": row["ability"], "answer": row["answer"], "gold": row["gold"], "original_judge_model": row.get("judge_model"), "original_judge_label": row.get("judge_label"), "rejudge_model": judged.model, "rejudge_raw": judged.text, "rejudge_label": label})
        print(row["question_id"], "orig", row.get("judge_label"), "new", label, flush=True)
    payload = {"source_run": str(RUN.relative_to(ROOT)), "judge_model": JUDGE, "created_at": datetime.now(timezone.utc).isoformat(), "n": len(out_rows), "n_correct": sum(1 for r in out_rows if r["rejudge_label"]), "accuracy": sum(1 for r in out_rows if r["rejudge_label"]) / len(out_rows), "rows": out_rows}
    dest = RUN / "rejudge_free.json"
    dest.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print("wrote", dest, "accuracy", payload["accuracy"], "calls", llm.budget.real_calls)

if __name__ == "__main__":
    main()
