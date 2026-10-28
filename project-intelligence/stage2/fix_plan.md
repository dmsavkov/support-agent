# fix_plan

Stage 2 only. Contract: `project-intelligence/stage2/STAGE.md`. Spec: `context/v1/spec.html`. Stage 1 is frozen in `project-intelligence/stage1/`.

1. [next] Phase A. S file downloaded. `setting` on the config, the manifest, and the cache key. Fake client prints the call estimate and a real start refuses to cross 950 calls in a UTC day.
2. [ ] Judge id in `configs/base.yaml` is `poolside/laguna-s-2.1:free`. Fallback on a transport or billing error is the paid id of the same model, `poolside/laguna-s-2.1`.
3. [ ] Re-judge the eight stored A02 answers with the free judge. No new reader calls. Write the labels next to `results/lme/A02/20261028_165357/` without replacing the original predictions.
4. [ ] Phase B. Gate 0: fake-LLM run of A01–A46 on `debug8`, 0 real calls.
5. [ ] Phase C. Gate 1: real `debug8` on S for A01 and A03–A46. A02 is the existing oracle run, re-judged only.
6. [ ] Analyst report saved as `analyst.md` inside each real run folder. Planner report saved under `results/planner/` after every fourth real run and at the end of each phase.
7. [ ] Phase D. `analysis/story/index.html` opens from disk and matches the committed JSON.

SPEC-CHANGE? open, accepted for this stage, spec files not edited:

- A03 context is S (full history + Chain-of-Note + JSON). Catalogue says oracle.
- A45 setting is S (cheap-write full system). Catalogue says M.
