# fix_plan

Stage 2 only. Contract: `project-intelligence/stage2/STAGE.md`. Spec: `context/v1/spec.html`. Stage 1 is frozen in `project-intelligence/stage1/`.

1. [done] Phase A. S file downloaded (local `data/`, gitignored). `setting` on the config, the manifest, and the cache key. Fake client prints the call estimate. Daily cap refuses starts that would exceed 950 UTC-day calls (room estimate shrinks when write cache is warm).
2. [done] Judge id in `configs/base.yaml` is `poolside/laguna-s-2.1:free`. Fallback is `poolside/laguna-s-2.1`.
3. [done] Re-judged the eight stored A02 answers with the free judge → `results/lme/A02/20261028_165357/rejudge_free.json` (accuracy 0.75). Original predictions kept.
4. [done] Phase B. Gate 0: fake-LLM run of A01–A46 on `debug8`, 0 real calls.
5. [done] Phase C. Gate 1 real `debug8` on S for A01 and A03–A46. A02 oracle + free rejudge. Live reader/judge closeout: A26 `20261029_001443`, A43 `20261029_005326`, A44 `20261029_005031`.
6. [done] Analyst report saved as `analyst.md` inside each latest real S run folder. Planner reports: `results/planner/20261028_225800.md`, `results/planner/20261029_005400.md`.
7. [done] Phase D. `analysis/story/index.html` opens from disk (`scripts/build_story.py`).

SPEC-CHANGE? open, accepted for this stage, spec files not edited:

- A03 context is S (full history + Chain-of-Note + JSON). Catalogue says oracle.
- A45 setting is S (cheap-write full system). Catalogue says M.
