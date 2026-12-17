# Assumptions register

| Assumption | Claims relying on it | Strength | How to test |
|---|---|---|---|
| Session in pack = evidence usable | C1, C2, S2 | Weak | Link evidence-turn recall and gold position to correctness per question |
| Gold_fill approximates perfect retrieval | C1, C2 | Weak | Token-matched, position-controlled, hard-filler factorial |
| Random fillers approximate real distractors | C2, S3, P1 | Weak | Ranked/hard filler control at matched tokens |
| TEMP effect is prompt mechanism, not length/search | C3, C4 | Weak-medium | Length-matched prompts; SCRATCH-only on fresh set; judge answer-length audit |
| Pooled qid bootstrap is confirmation unit | C3 | Medium | Pre-register pool before seeing cells; report per-cell too |
| Fresh_v1 can be pooled with fresh_v2 | C3 | Weak | Report fresh_v2-only primary; treat v1 as sensitivity |
| Reasoning tokens = useful reasoning | C4 | Weak-medium | Accuracy by reasoning-token quartile; overlap matrix; length controls |
| ERN historical route equals current ERN concept | C5 | Weak now | Cannot rerun; scope as historical |
| Extract recall quote-containment = usable facts | C6 | Medium-low | Human/LLM audit of notes vs gold operands; compose-only tests |
| Agent bucket labels are accurate | C7 | **Failed** | Recompute opened/cited gold from steps (done in audit) |
| Query fallback 0% = method ran usefully | C8 | Weak | No-op plan rate; plan quality; reader conversion |
| Judge label = correctness | All | Medium | Human spot-check; prevalence-weighted agreement; rule-version tagging |
| Replicates are independent evidence | C1-C4 | Weak | Cluster by qid/pack seed; report reps as stochasticity only |
| No tuning on fresh_v2 per-item outputs | C3, M | Medium (process claim) | Audit trail/code history; cannot prove from scores alone |
| S4 truncation does not affect saturation | C1 | **Unsupported** | Chunked retrieval recall/run only if gain |
