# fix_plan — s07-legal-retrieval

Deviations from `plan.md` (recorded before acting) and audit issue verdicts (CONFIRMED / REFUTED + evidence).
Where this file and `plan.md` disagree, this file wins.

## Open items
- [open] Gate not run. `legal.prep` and `legal.run --gate` are still to be written and executed. Wave-1 scoring stays blocked until recall@64 is inside the plan table.
- [open] Unit tests listed in `plan.md` are not written yet.
- [open] `checks/licences.md`, `checks/prep.json`, and `splits/` are not written yet.
- [open] D3/D4 prefix probe (`checks/dense-prefix.json`) not done. Those arms stay out of the gate.

## Deviations
| ID | Date | What | Why / evidence | Status |
|---|---|---|---|---|
| D1 | 2026-11-01 | `legal/*.py` was started before `plan.md` and `fix_plan.md` existed. | Process miss. The approved design was only in the chat. This plan freezes that design; the modules already on disk follow it (`legal/arms.py`, `legal/metric.py`, `legal/load.py`, `legal/pipeline.py`, and the chunk/tokenize/corpus helpers). No further behaviour change until it is recorded here first. | done |

## Audit verdicts
(none yet)

## Approvals
| ID | Date | What | Why / evidence | Status |
|---|---|---|---|---|
| AP1 | 2026-11-01 | Chat approval of the prep design: rename to `s07-legal-retrieval`, link fixes, wave-1 registry, reference = fixed 500 / bm25s / Snowball, union metric. | User message 2026-11-01 02:02 Europe/Moscow. | done |
| AP2 | 2026-11-01 | Start commit `db323e6db1851dc8ddc45a5a9766fbfc8ee1d6c4` | Commit that adds `plan.md`. | done |

## SPEC-CHANGE
| ID | Date | What | Why / evidence | Status |
|---|---|---|---|---|
| SC1 | 2026-11-01 | Brief and orchestration links retargeted to `context/01_b/LEGAL-TRACK.md` and `LEGAL-METHODS.md`. Stage folder renamed from `s07-legalbench`. | The relative links resolved under `spec/stages/`, where those files are not. `legalbench` is a different benchmark. Approved in the same message as AP1. | done |
| SC2 | 2026-11-01 | `spec/stages/s06-performance/brief.md` link retargeted to `context/v2/CHEAP-EVAL.md`. | Same class of broken relative link. User asked for this fix in that message. s06 has no fix_plan yet; the edit is only the URL. | done |
