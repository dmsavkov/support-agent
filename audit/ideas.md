# New ideas found while stress-testing

| Idea | Verdict | Reason |
|---|---|---|
| Split C1 by S vs M and by ALL/PARTIAL/ABSENT wrong decomposition | **Pursue in paper wording** | Changes headline from universal reader bottleneck to setting-specific bottleneck |
| Token/position factorial gold_fill | **Pursue** | Only way to separate structure leak, position, token budget, and filler hardness |
| Turn-level evidence usability audit | **Pursue (0 calls)** | Session coverage may overstate usable evidence; link `has_answer` turns to correctness |
| Agent bucket relabelling from steps | **Pursue (0 calls)** | `evidence_not_opened` is false for many opened-gold failures |
| Fresh SCRATCH-only vs TEMP-full with abs-enriched set | **Pursue if mechanism matters** | B3 is dev/noise; fresh mechanism claim currently weak |
| Length-matched prompt controls | **Pursue** | TEMP/R4 both increase tokens; mechanism claims need length separation |
| Prevalence-weighted human judge audit | **Pursue** | V11 is balanced and agent-rated; human spot-check open |
| Chunked dense/reranker S4 retrieval screen | **Defer until runner exists** | Truncation audit flags it mandatory, but no runner; do not claim saturation beyond hybrid |
| Fresh_v3 | **Defer** | Phase A explained gap descriptively; use only if new mechanism question is pre-registered |
| General long-chat claims beyond LongMemEval | **Drop** | External validity not tested |
| ERN extension claims | **Drop** | ERN free route gone; historical only |

## Expansion addendum

| Idea | Verdict | Reason |
|---|---|---|
| Turn-level evidence usability audit | **Pursue (0 calls)** | Link `has_answer` turns, gold position, and correctness per question; session coverage may overstate usable evidence |
| Inventory-driven pattern checks | **Done in `patterns.md`** | 396 scored runs enriched by manifest/config; family/set/config inventories in `evidence-inventory.md` |
| Factorial gold_fill: token × position × filler hardness | **Pursue** | Separates structure leak from presentation effects |
| Length-matched TEMP/reasoning controls | **Pursue** | Output-token confound remains for C3/C4 mechanism claims |
| Agent bucket relabelling from raw steps | **Done in audit; pursue in repo if correcting labels** | `evidence_not_opened` is false for many opened-gold failures |
| Cost-scope reconciliation table | **Pursue** | Per-run, per-arm, attempts, usable, cached, discarded, and token scopes must not be summed blindly |
