#!/usr/bin/env python3
"""Build analysis/story/index.html from committed run JSON (offline, no fetch)."""

from __future__ import annotations

import html
import json
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def esc(x: object) -> str:
    return html.escape("" if x is None else str(x))


def main() -> None:
    runs = []
    for mpath in sorted(ROOT.glob("results/lme/*/*/manifest.json")):
        m = json.loads(mpath.read_text())
        metrics_path = mpath.parent / "metrics.json"
        metrics = json.loads(metrics_path.read_text()) if metrics_path.exists() else {}
        rows = [
            json.loads(line)
            for line in (mpath.parent / "predictions.jsonl").read_text().splitlines()
            if line.strip()
        ]
        setting = m.get("setting")
        if mpath.parent.parent.name == "A02" and not setting:
            setting = "oracle"
        runs.append(
            {
                "arch": m.get("arch") or mpath.parent.parent.name,
                "timestamp": mpath.parent.name,
                "mode": m.get("mode"),
                "status": m.get("status"),
                "setting": setting,
                "accuracy": metrics.get("accuracy"),
                "real_calls": m.get("real_calls"),
                "reader_model": m.get("reader_model"),
                "judge_model": m.get("judge_model"),
                "n": metrics.get("n"),
                "by_ability": metrics.get("by_ability") or {},
                "recall": metrics.get("recall_mean_non_abs"),
                "prediction": m.get("prediction") or "",
                "dir": str(mpath.parent.relative_to(ROOT)),
                "has_analyst": (mpath.parent / "analyst.md").exists(),
                "rows": [
                    {
                        "qid": r.get("question_id"),
                        "ability": r.get("ability"),
                        "judge": r.get("judge_label"),
                        "answer": (r.get("answer") or "")[:240],
                        "gold": str(r.get("gold") or "")[:240],
                        "abstained": r.get("abstained"),
                        "recall": r.get("recall_at_k"),
                        "error": r.get("error"),
                    }
                    for r in rows
                ],
            }
        )

    latest: dict[tuple[str, str], dict] = {}
    for run in runs:
        if run["mode"] != "real" or run["status"] != "success":
            continue
        key = (run["arch"], run["setting"] or "oracle")
        if key not in latest or run["timestamp"] > latest[key]["timestamp"]:
            latest[key] = run
    board = [latest[k] for k in sorted(latest, key=lambda item: (item[0], item[1] or ""))]

    rejudge = None
    rj = ROOT / "results/lme/A02/20261028_165357/rejudge_free.json"
    if rj.exists():
        rejudge = json.loads(rj.read_text())
    for run in board:
        if run["arch"] == "A02" and rejudge:
            run["accuracy"] = rejudge["accuracy"]
            run["judge_model"] = rejudge.get("judge_model")
            run["setting"] = "oracle"

    planners = [
        {"path": str(path.relative_to(ROOT)), "name": path.name}
        for path in sorted((ROOT / "results/planner").glob("*.md"))
    ]
    analysts = []
    for run in board:
        ap = Path(run["dir"]) / "analyst.md"
        if ap.exists():
            analysts.append({"arch": run["arch"], "path": str(ap), "head": ap.read_text()[:300]})

    data = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "reader": "nvidia/nemotron-3.5-super-vl:free",
        "judge": "poolside/laguna-s-2.1:free",
        "set": "debug8",
        "a02_rejudge": rejudge,
        "board": board,
        "planners": planners,
        "analysts": analysts,
    }
    payload = json.dumps(data, ensure_ascii=False)

    rows_html = []
    for run in sorted(board, key=lambda item: item["arch"]):
        cls = "oracle" if run["setting"] != "s" else "s"
        rows_html.append(
            "<tr class='%s'><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td>"
            "<td><button type='button' data-open='%s|%s'>open</button></td></tr>"
            % (
                cls,
                esc(run["arch"]),
                esc(run["setting"]),
                esc(run["accuracy"]),
                esc(run["recall"]),
                esc(run["real_calls"]),
                esc(run["judge_model"]),
                esc(run["arch"]),
                esc(run["timestamp"]),
            )
        )

    miss_blocks = []
    for run in board:
        wrong = [row for row in run["rows"] if row["judge"] is False]
        if not wrong:
            continue
        items = "".join(
            "<li><code>%s</code> [%s] gold=%s · got=%s · recall=%s</li>"
            % (
                esc(w["qid"]),
                esc(w["ability"]),
                esc(w["gold"]),
                esc(w["answer"]),
                esc(w["recall"]),
            )
            for w in wrong
        )
        miss_blocks.append(
            "<details><summary>%s (%d misses)</summary><ul>%s</ul></details>"
            % (esc(run["arch"]), len(wrong), items)
        )

    s_board = [run for run in board if run["setting"] == "s"]
    s_sorted = sorted(s_board, key=lambda run: (-(run["accuracy"] or 0), run["arch"]))
    closed = next((run for run in s_board if run["arch"] == "A04"), None)
    bm25 = next((run for run in s_board if run["arch"] == "A05"), None)
    hybrid = next((run for run in s_board if run["arch"] == "A07"), None)
    patterns = []
    if closed and bm25:
        patterns.append(f"Closed book A04={closed['accuracy']}; BM25 A05={bm25['accuracy']}.")
    if hybrid and bm25:
        patterns.append(f"Hybrid A07={hybrid['accuracy']} vs BM25 A05={bm25['accuracy']}.")
    if rejudge:
        patterns.append(
            f"Oracle ceiling A02 re-judged free = {rejudge['accuracy']} (not mixed into S average)."
        )
    patterns.append(
        "Top S on debug8: "
        + ", ".join(f"{run['arch']}={run['accuracy']}" for run in s_sorted[:5])
        + "."
    )
    patterns.append("n=8 is thin; treat ranks as smoke signals, not claims about the 500.")

    page = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1"/>
<title>LongMemEval stage 2 — debug8 on S</title>
<style>
:root {{
  --ink:#1c1917; --muted:#78716c; --paper:#faf7f2; --line:#e7e0d5;
  --accent:#0f766e; --oracle:#a16207;
  --display:"Iowan Old Style","Palatino Linotype",Palatino,serif;
  --body:"Palatino Linotype",Palatino,serif;
  --mono:ui-monospace,monospace;
}}
* {{ box-sizing:border-box; }}
body {{
  margin:0; color:var(--ink); font:18px/1.55 var(--body);
  background:
    radial-gradient(1200px 600px at 10% -10%, #d9f3ef 0%, transparent 55%),
    radial-gradient(900px 500px at 100% 0%, #f3e7d3 0%, transparent 50%),
    var(--paper);
}}
header.hero {{
  min-height:88vh; padding:4.5rem 6vw 3rem; display:flex; flex-direction:column;
  justify-content:flex-end; border-bottom:1px solid var(--line);
  animation:rise .8s ease both;
}}
@keyframes rise {{ from {{ opacity:0; transform:translateY(12px); }} to {{ opacity:1; transform:none; }} }}
.brand {{ font:700 clamp(2.8rem, 8vw, 5.5rem)/1.02 var(--display); letter-spacing:-.02em; margin:0 0 .6rem; }}
.lede {{ max-width:36rem; color:var(--muted); font-size:1.1rem; margin:0 0 1.5rem; }}
.cta {{ display:inline-flex; gap:.75rem; flex-wrap:wrap; }}
.cta a {{
  text-decoration:none; color:#fff; background:var(--accent); padding:.7rem 1.1rem;
  border-radius:2px; font:500 .95rem var(--mono);
}}
.cta a.secondary {{ background:transparent; color:var(--ink); border:1px solid var(--ink); }}
main {{ padding:2.5rem 6vw 5rem; max-width:1100px; }}
section {{ margin:3rem 0; }}
h2 {{ font:700 1.8rem/1.2 var(--display); margin:0 0 .6rem; }}
p.sub {{ color:var(--muted); margin:0 0 1.2rem; max-width:40rem; }}
table {{ width:100%; border-collapse:collapse; font-size:.95rem; }}
th, td {{ text-align:left; padding:.55rem .4rem; border-bottom:1px solid var(--line); vertical-align:top; }}
th {{ font:500 .75rem var(--mono); text-transform:uppercase; letter-spacing:.04em; color:var(--muted); }}
tr.oracle td:first-child::after {{ content:" · oracle"; color:var(--oracle); font:500 .75rem var(--mono); }}
button {{ font:500 .8rem var(--mono); background:transparent; border:1px solid var(--line); padding:.25rem .55rem; cursor:pointer; }}
#detail {{ margin-top:1rem; padding:1rem 1.1rem; background:#fff; border:1px solid var(--line); display:none; }}
#detail.open {{ display:block; }}
.flags {{ white-space:pre-wrap; font:.9rem/1.45 var(--mono); background:#fff; border:1px solid var(--line); padding:1rem; }}
footer {{ padding:2rem 6vw; color:var(--muted); font-size:.9rem; border-top:1px solid var(--line); }}
@media (max-width:700px) {{
  header.hero {{ min-height:auto; padding-top:3rem; }}
  .brand {{ font-size:2.6rem; }}
}}
</style>
</head>
<body>
<header class="hero">
  <div class="brand">LongMemEval · stage 2</div>
  <p class="lede">Forty-six memory architectures on the same eight questions, history setting S. Reader {esc(data['reader'])}. Judge {esc(data['judge'])}. Offline page — no server.</p>
  <div class="cta">
    <a href="#board">See the board</a>
    <a class="secondary" href="#patterns">Patterns</a>
  </div>
</header>
<main>
<section id="what">
  <h2>What this is</h2>
  <p class="sub">LongMemEval is a 500-question benchmark over timestamped chat history. This stage freezes eight ids (<code>debug8</code>) and attaches the medium S history. A score means the method had to find evidence and then read it. <code>val40</code> and M wait.</p>
</section>
<section id="how">
  <h2>How a run is produced</h2>
  <p class="sub">One YAML under <code>configs/archs/</code>, fake gate, then real OpenRouter calls. Official judge prompt. Folders at <code>results/lme/&lt;arch&gt;/&lt;timestamp&gt;/</code>.</p>
</section>
<section id="board">
  <h2>Scoreboard</h2>
  <p class="sub">A02 is the oracle ceiling (re-judged free = {esc(rejudge['accuracy'] if rejudge else 'n/a')}). It is not in the S average. A26 awaits the next UTC budget day for a live reader/judge replay.</p>
  <table>
    <thead><tr><th>Arch</th><th>Setting</th><th>Acc</th><th>Recall</th><th>Calls</th><th>Judge</th><th></th></tr></thead>
    <tbody>
{chr(10).join(rows_html)}
    </tbody>
  </table>
  <div id="detail"></div>
</section>
<section id="patterns">
  <h2>Patterns on these eight</h2>
  <p class="sub">{esc(' '.join(patterns))}</p>
  <ul>
    <li>Full history A01 / CoN A03 can match the oracle ceiling on this tiny set.</li>
    <li>Closed book A04 collapses; BM25 recovers.</li>
    <li>Fact-only / weak-extract writers often abstain — free-model extraction on S fails on debug8.</li>
    <li>n=8 is too thin to rank the 500.</li>
  </ul>
</section>
<section id="misses">
  <h2>Misses</h2>
  <p class="sub">Wrong answers with gold, prediction, and recall.</p>
  {''.join(miss_blocks) or '<p>No misses recorded.</p>'}
</section>
<section id="agents">
  <h2>What the subagents said</h2>
  <p class="sub">Analyst reports in each run folder. Planner reports under <code>results/planner/</code>.</p>
  <div class="flags" id="planner-flags"></div>
</section>
<section id="not-run">
  <h2>Not run in this stage</h2>
  <p class="sub">M history, A45-on-M, <code>val40</code>/<code>confirm150</code>/<code>full500</code>.</p>
</section>
</main>
<footer>Generated {esc(data['generated_at'])} · data embedded · opens from disk with no server.</footer>
<script id="data" type="application/json">{payload}</script>
<script>
const DATA = JSON.parse(document.getElementById('data').textContent);
const byKey = {{}};
DATA.board.forEach(r => {{ byKey[r.arch + '|' + r.timestamp] = r; }});
const detail = document.getElementById('detail');
document.querySelectorAll('button[data-open]').forEach(btn => {{
  btn.addEventListener('click', () => {{
    const r = byKey[btn.dataset.open];
    if (!r) return;
    const ability = Object.entries(r.by_ability || {{}}).map(([k,v]) => k + ' ' + Math.round((v.accuracy||0)*100) + '%').join(' · ');
    detail.className = 'open';
    detail.innerHTML = '<strong>' + r.arch + '</strong> · ' + r.dir + '<br/>' + (r.prediction||'') +
      '<br/>abilities: ' + (ability || '—') +
      '<pre style="white-space:pre-wrap;font:12px/1.4 var(--mono)">' +
      r.rows.map(x => x.qid + ' judge=' + x.judge + ' recall=' + x.recall + ' :: ' + (x.answer||'').slice(0,120)).join('\\n') +
      '</pre>';
    detail.scrollIntoView({{behavior:'smooth', block:'nearest'}});
  }});
}});
const lines = [];
(DATA.planners || []).forEach(p => lines.push('planner: ' + p.path));
(DATA.analysts || []).forEach(a => lines.push('analyst ' + a.arch + ': ' + a.path));
document.getElementById('planner-flags').textContent = lines.join('\\n') || 'No reports yet.';
</script>
</body>
</html>
"""
    out = ROOT / "analysis" / "story" / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(page, encoding="utf-8")
    print(f"wrote {out} bytes={out.stat().st_size} board={len(board)} analysts={len(analysts)}")


if __name__ == "__main__":
    main()
