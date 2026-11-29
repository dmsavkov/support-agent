# TEMP vs CUR-RERUN pooled view (ALL-gold answerable, non-_abs)

| board | n | TEMP wins | TEMP losses | net | sign p | contamination |
|---|---:|---:|---:|---:|---:|---|
| val40 | 30 | 4 | 0 | +4 | 0.125 | SELECTION: TEMP was picked on val40 in s13 Phase A |
| A72-M | 34 | 6 | 3 | +3 | 0.508 | CONTAMINATED: 61 qids are hard30 + val40 (s12 development + s13 selection) |
| A75-M | 42 | 9 | 2 | +7 | 0.065 | CONTAMINATED: same 61 qids, deeper pack |
| A82-M | 39 | 4 | 0 | +4 | 0.125 | CONTAMINATED: same 61 qids, temporal-ordered pack |
| fresh40 | 40 | 3 | 0 | +3 | 0.250 | CONTAMINATED: subset of s12 pool120, where TEMP was selected |

| pooled (dedupe by qid) | independent n | wins | losses | net | sign p |
|---|---:|---:|---:|---:|---:|
| all independent qids | 86 | 17 | 4 | +13 | 0.007 |
| excluding val40 qids (the s13 selection board) | 55 | 10 | 2 | +8 | 0.039 |
| fresh40 only | 40 | 3 | 0 | +3 | 0.250 |

Board rows 185 collapse to 86 independent qids (41 appear on more than one board).
Dedupe rule: (stated before looking at the pooled number): the independent unit is the question id. A qid
that appears on several boards contributes ONE outcome: the sign of the sum over its boards of
(TEMP correct - CUR correct); a zero sum is a tie and is dropped from the sign test. The rule does not depend on
board order, so no board is preferred.

No board is clean: all five fed TEMP's development (labels above). The pooled p values describe these questions only and carry no generalisation claim.
