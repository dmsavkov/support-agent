# Phase 3 — fresh_v2 confirm (SCRATCH + FREECOT)

Noise floor for n=35: **3**/35. Rule: same FREE−CUR as union61 (C6).

## fresh_v2_s_A72

**C6 not supported.** **C5 reinforced.**

| Arm | correct | mean | tok out |
|-----|--------:|-----:|--------:|
| CUR | [21, 22] | 21.5 | 23.2 |
| TEMP | [24, 25] | 24.5 | 150.6 |
| SCRATCH | [25, 26] | 25.5 | 122.2 |
| FREECOT | [20, 21] | 20.5 | 24.8 |

- FREE−CUR: -1.0 CI90=[-3.0, 0.5] excludes0=False
- SCRATCH−FREE: 5.0 CI90=[1.0, 9.0]

## fresh_v2_m_A72

**C6 not supported.** **C5 not reinforced.**

| Arm | correct | mean | tok out |
|-----|--------:|-----:|--------:|
| CUR | [15, 14] | 14.5 | 28.0 |
| TEMP | [19, 18] | 18.5 | 167.8 |
| SCRATCH | [17, 19] | 18.0 | 125.9 |
| FREECOT | [15, 15] | 15.0 | 28.9 |

- FREE−CUR: 0.5 CI90=[0.0, 1.5] excludes0=False
- SCRATCH−FREE: 3.0 CI90=[-1.0, 7.0]

## Roll-up

- C6 supported on any confirm cell: **False**
- Aligns with union61: FREECOT does not explain TEMP via brief CoT.
