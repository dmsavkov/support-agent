# Phase 4 — fresh_v2 M A72 R4-low confirm

**Low − off = 7.0** CI90=[3.5, 11.0] excludes0=True.

| Arm | correct /35 | mean | mean reasoning_tokens | judge |
|-----|------------:|-----:|----------------------:|-------|
| off | [15, 14] | 14.5 | 0.0 | Ultra (existing) |
| low | [22, 21] | 21.5 | 429.4 | VL fallback |

- Paired qid wins/losses/ties: 8/0/27
- Confirm rule (CI excludes 0 or same sign with |Δ| > 3/35): **yes**
- Dev union61 A75 low−off was +7.0; fresh_v2 M A72 low−off is also +7.0.
- VL rejudge of the saved CUR off answers left 15/35 and 14/35 unchanged.
- C7 paper-final still needs fresh high ×2; this cell confirms the low gain only.
