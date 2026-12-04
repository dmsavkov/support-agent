# NEM G3 lim15 — crashed mid-run

- Run (partial): `results/lme/S14-G3-NEM__union61_g3_lim15__rep1/20261204_004241`
- Completed before crash: **4/5** {'correct': 4, 'evidence_not_opened': 1}
- Tool mentions in agent.jsonl: {}
- **Root cause:** `Store.search` compared `datetime.date` to model-supplied ISO `str` for `start`/`end` → `TypeError`.
- **Fix:** `lme/s14_agent.py` `_as_date` / `_as_keywords` coerce in `Controller._run` before Store calls. Test: `test_search_accepts_iso_date_strings`.
- Restart lim15 after fix (new run dir).
