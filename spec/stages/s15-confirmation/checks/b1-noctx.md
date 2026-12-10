# Phase B1 — no-context baseline (union61)

**Question + question_date only** (empty `<memory>`). CUR prompt. 1 rep.

## ERN — **HALTED**

OpenRouter free ERN returned **404**: `baidu/ernie-5.5-flash-preview:free` unavailable; paid slug offered. Per brief: halt ERN arms, no substitute. Run `S14-ERN-CURb1__union61_noctx__rep1` status `infra_error`, n=0.

## NEM CUR — done

| slice | correct / n |
|-------|------------:|
| all | 9 / 61 |
| non-`_abs` | **0 / 52** |
| `_abs` (correct abstention) | **9 / 9** |

Per type (non-`_abs`): all **0** (KU 0/11, MS 0/15, SSA 0/3, SSP 0/4, SSU 0/5, TR 0/14).

**Non-`_abs` questions answered correctly without context:** none.

**Verdict:** non-`_abs` accuracy is zero → **contamination ruled out** for NEM on union61. (`_abs` correct abstentions are not knowledge.)

Run: `results/lme/S14-NEM-CURb1__union61_noctx__rep1/20261210_230456` (61 real calls).
