# Proposed experiments (not run in this audit)

| Purpose | Claim it could flip | Design | Est. calls |
|---|---|---|---:|
| Token-matched gold_fill factorial | C1, C2 | Same fillers/tokens; gold first vs shuffled vs last; CUR only first | ~330 NEM CUR 1-rep; ~660 with TEMP/2 reps |
| Chunked dense/reranker retrieval recall | C1 saturation | Retrieval-only recall on ≤512-token chunks | 0 LLM; reader ~130 only if recall gains |
| Fresh TEMP mechanism | C3 | CUR vs TEMP vs SCRATCH-only vs WORDS-only, abs-enriched clean set, pre-registered pooled rule | NEM-only ~70×4×2 reps×1.8 ≈ 1000; ERN if route returns |
| Abstention safety | C3 | Abs-enriched clean set; report OVER-ANS by reader/pack | included above |
| Agent forced-open-gold | C7 | Force/seed gold session opening, then answer | ~54 |
| Human judge spot-check | M-validity | Label V11 10 + prevalence sample | 0 LLM if human |
| W1 ERN writer debug8 | C6 write-time | Only if ERN route returns; require 0 parse/trunc | ~50-60 |
