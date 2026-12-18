# support-agent

> **Front door (whole project, start here):** `front-door/README.md` — clean pack in reading order: story → results table → paper draft → claims/evidence/checks, with hash manifest `front-door/MANIFEST.md`. Canonical sources remain in `audit/`, `analysis/`, `paper/`, `spec/stages/`; refresh copies with `python audit/recompute/build_front_door_pack.py`.

## Paper (SPbU practice report, 2026 fall)

[![paper-ci](https://github.com/dmsavkov/support-agent/actions/workflows/paper-ci.yml/badge.svg)](https://github.com/dmsavkov/support-agent/actions/workflows/paper-ci.yml)

Empirical diagnostic paper on LongMemEval long-conversation memory (error-budget
decomposition for budget/free-tier readers). Living sources in `paper/`:

- **Start here:** `paper/PAPER-CONTEXT.md` (compact spec, ~1.9k tokens) — full text is
  `paper/draft-v1.md`; numbers SSOT is generated `paper/data/numbers.json`.
- **Paper Name → Repo ID map:** Appendix A of the draft (`paper/draft-v1.md`), mirrored
  in `paper/docs/notation-and-names.md`. Held-out 110 was reserved and **never opened**.
- **Rebuild (0 LLM calls):** `python paper/scripts/build_paper.py` (numbers → figures →
  HTML/TeX/Typst-PDF + slides), verify with `python paper/scripts/audit_paper.py` and
  `python audit/recompute/minimal_gates.py`.
- **Submission:** `paper/docs/submission-checklist.md` (Typst Russian final build in
  `paper/ru/report-ru.typ` after experiment freeze; defense deck in `paper/slides/`).

Current stage: **paper freeze candidate** (audit-closed s14–s16 evidence at master
`c02f9203`; pending only the bundled reruns in `paper/PAPER-CONTEXT.md`). Use `uv sync --extra dev` / `uv run` (not pip/venv) for the harness below.

LongMemEval harness (historical stage notes):

- **Domain contract:** `context/v2/` (`spec-v3.html`, `METHODS-v0.2.md`); method cards `context/v3/method-cards.md`; v1 kept in `context/v1/`
- **Process / stages:** `spec/` (`PROJECT.md`, `ARCHITECTURE.md`, `EXPERIMENTS.md`, `.cursor/rules/spec.mdc`)
- **Current:** `spec/stages/s13-reader-robustness/` (`brief.md`, `plan.md`, `orchestration.md`, `method-cards.md`, `fix_plan.md`); prior closed: `s12-reader-fix`, `s11-m-eval`
- **Recent closed:** `s10-error-analysis`, `s09-new-runs` (hard-set screen), `s08-minor-issues-and-run`, `s02-debug-gate-s`, `s01-debug-gate-oracle`
- **Audits:** `.cursor/agents/audit-*.md` (init submodule: `git submodule update --init .cursor`) → `spec/stages/<stage>/audits/`

```bash
uv sync --extra dev   # legacy alternative: python3 -m venv .venv && .venv/bin/pip install -e ".[dev]"
.venv/bin/pytest
.venv/bin/python -m lme.runner --arch A02 --mode fake          # plumbing, 0 calls
.venv/bin/python -m lme.runner --arch A02 --mode real          # real calls, budget-guarded
.venv/bin/python -m lme.runner --arch A72 --mode proxy         # EVREC screen, 0 calls
.venv/bin/python -m lme.runner --arch A44 --mode real --qid 3d86fd0a   # 1-question canary
.venv/bin/python scripts/check_gate.py --group G9 --canary     # gate checks on pinned runs
.venv/bin/python -m analysis.report --group gate_s02            # HTML report + plots
.venv/bin/python -m analysis.plot_lint --report <id>           # plot rules incl. text overlap
.venv/bin/python -m analysis.leaderboard
.venv/bin/python -m analysis.dashboard.server
.venv/bin/python scripts/build_story.py
```

The oracle/S files belong in `data/` and are not committed. Run folders under `results/lme/` are committed. Audit reports live under `spec/stages/<stage>/audits/`. `OPENROUTER_API_KEY` comes from the environment.

Budget: real calls per UTC day are counted in `results/lme/_budget/budget_day.json`. Above 750/day a run refuses to start unless `results/lme/_budget/approvals.json` holds today's cap (added only after a human approval line in the stage `fix_plan.md`); hard cap is 1000/day (s11). Caps live in the `budget:` block of `configs/base.yaml`.

M data: download `longmemeval_m_cleaned.json` into `data/` (sha `9d79e552…`). Build sets/benches with `python3 scripts/s11_build_m_sets_benches.py` (needs `ijson`). M runs: `python3 scripts/run_variant.py --arch A72 --mode real --setting m --history data/bench/m_smoke3.json --set sets/m_smoke3.json --variant m_smoke3`. Day-3 helpers (0 LLM): `python3 scripts/s11_day3_ready.py` (gate before spend); after A74 real, add `MPin` in `analysis/s11/pins.py` then `python3 scripts/s11_pin_m_union61.py`; for S6 scale gate `python3 scripts/s11_compare_debug8.py --run results/lme/<arch>__m_debug8/<ts>` (must beat A72 5/8).
s13 reader replay (saved packs only, reader/judge `:free`, `LME_ALLOW_PAID=0`): `python3 scripts/s13_replay.py --arm {CUR-RERUN,TEMP,SCRATCH-SOFT,REASON-CUE,CON,COMB,E2,D2} --set {smoke3,debug8,val40,m_union61,m_union61_a75,m_union61_a82,deep_gold_a75} [--fake|--dry-run|--limit N]` (fresh40 needs `--allow-fresh40`; held-out 110 is refused; `LME_REPLAY=1` is refused). Zero-call helpers: `scripts/s13_m_gold_status.py` (ALL/PARTIAL/ABSENT on M packs), `scripts/s13_deep_gold.py` (D2 subset). Paired verdicts: `python3 scripts/s13_summarize.py --set <set> --arms CUR-RERUN TEMP ... --tag <tag> [--baseline-saved]` → `spec/stages/s13-reader-robustness/checks/<tag>-summary.{json,md}`. E2/D2 logic lives in `lme/s13_methods.py`. Tests: `pytest tests/test_s13_*.py`. Leak guard (0 calls): `python3 scripts/s13_leak_guard.py --all --out spec/stages/s13-reader-robustness/checks/leak-guard-report.json` (matrix of every s12-s13 set against pool120/hard30/mini/val40/union61/held-out 110), `--set NAME` or `--file PATH` to check one set (exit 1 on overlap); logic in `lme/leak_guard.py`; `scripts/s13_replay.py` calls it for any `fresh*` set (so `--set fresh40` is now refused). `python3 scripts/s13_pooled.py` writes the TEMP-vs-CUR pooled table (`checks/pooled-temp-vs-cur.{json,md}`); `python3 scripts/s13_fresh_n.py` counts fresh candidates with saved packs (`checks/fresh-n-report.json`; writes a set only when N >= 25). Close-out confirmation (fresh-v1, retired after one use): `python3 scripts/s13_fresh_v1_select.py` (seeded, outcome-blind 40-question draw from guard-passing questions), build packs with `python3 -m lme.runner --arch A72 --mode real --set spec/stages/s13-reader-robustness/artifacts/fresh_v1_qids.json --batch-judge 8` (needs a clean git tree), `python3 scripts/s13_fresh_v1_pack_status.py` (gold status + replay set), replay arms `CUR-RERUN CUR-RERUN-2 TEMP TEMP-2 SCRATCH-ONLY TEMP-WORDS-ONLY` with `--set fresh_v1` (`checks/fresh-v1-run.sh` runs all six), then `python3 scripts/s13_fresh_v1_report.py` (frozen SC8 verdict rules, blind-rater items; `--agreement` after `checks/fresh-v1-blind-verdicts.json` exists). Result and verdict: `spec/stages/s13-reader-robustness/reader-close-note.md`.

s14 close-out (`spec/stages/s14-closeout/`, plan frozen; reader/judge `:free`, `LME_ALLOW_PAID=0`; never read the held-out 110). Zero-call tools: `python3 scripts/s14_build_fresh_v2.py [--check]` (the 70-question headline set, now banned), `python3 scripts/s14_build_m_fresh_v2.py [--check]` (streams the 2.7 GB M file to `data/bench/m_fresh_v2.json`), `python3 scripts/s14_build_dev_sets.py [--check]` (`overabs23`, `dev_x30`), `python3 scripts/s14_pack_builder.py {reproduce,build} --arch S14-PACK-<A72-S|A72-M|A75-M> --qids FILE --set-name NAME --mode {method,oracle,noise30k,noise100k}` (packs with no model call; `reproduce` must be byte-identical first), `python3 scripts/s14_reports.py` (per-type/`_abs` report, recall curves), `python3 scripts/s14_judge_packet.py {build,score}` (V11 blind-rater packet), `python3 scripts/s14_plant_check.py` (the ten planted bugs must all be caught), `python3 scripts/s14_method_status.py` (fix_plan §F covers every methods.md id). Paid-quota path: `python3 scripts/s14_preflight.py --step ID --estimate N [--check-ernie]` first, then `python3 scripts/s14_replay.py {run,probe} ...` (arms CUR/TEMP, models NEM/ERN; resumes from `checkpoint.json`), then `python3 scripts/s14_summarize.py RUN... [--baseline RUN] --out STEM` (STD-ACC + STD-COST tables). Reports: `python3 scripts/s14_s2_report.py {NEM,ERN}` (oracle-vs-method saturation), `python3 scripts/s14_s3_report.py {NEM,ERN}` (noise-curve harm). Extraction arms (X1/X2): `python3 scripts/s14_extract_run.py --variant X1 --pack-run PACK --history data/bench/m_union61.json --set-name NAME --set-status diagnostic --qids-file FILE` writes a notes pack (`prompts.md`) that the composer reads through `s14_replay.py run --pack-run <notes folder>`. Tests: `python3 -m pytest -q tests`.
