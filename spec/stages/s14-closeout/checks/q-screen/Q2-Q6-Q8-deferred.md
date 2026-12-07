# Q2 / Q6 / Q8 retrieval-recall screen — not run (Day 6)

These variants need planner LLM calls and are outside `scripts/s14_query_screen.py` (0-call only: Q1/Q3/Q4/Q5/Q7).

| Method | Why skipped |
|--------|-------------|
| Q2 HyDE voice | Needs one planner call per qid (~61) before retrieval; no planner harness wired into the screen runner. |
| Q6 DECOMP/MULTI/REWRITE/STEPBACK | Needs planner calls + fallback logging path; would consume ~240 screen calls alone. |
| Q8 ERN query writer | Depends on picking winners from Q1/Q2/Q5/Q6/Q7; planner not wired. |

Day-6 0-call screens completed: Q4/Q5 on A72-M and A75-M (`*-Q45.md`). Neither passes the permissive reader rule (dALL/dANY &lt; 2). Q1/Q3/Q7 already screened earlier; only Q3 went to the reader.
