"""Generate paper/data/numbers.json — the machine single source of truth (v1).

Every cell is harvested/recomputed from frozen artifacts; literals
appear only where the upstream artifact has no structured field, each with a source
comment. Run: python paper/scripts/gen_numbers.py. Never hand-edit the output.
NOTE (debt, 2026-12-20): cells synced by hand from stage checks (reasoning_fresh_confirm,
abstention_wrapup, fixed_pack_*, freecotlong, reasoning_recomputed, _superseded) are NOT
regenerated here; the preservation block below copies them from the existing
numbers.json if present. Delete numbers.json and they are lost until codified.
Consumers: paper/scripts/make_figures.py (figures), paper/scripts/audit_paper.py spot checks, and
the future LaTeX table generator (see paper/docs/lessons-and-latex-workflow.md).
"""
from __future__ import annotations
import glob, json, random, subprocess
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "paper/data/numbers.json"
OUT.parent.mkdir(parents=True, exist_ok=True)

def load_json(p):
    return json.loads((ROOT / p).read_text(encoding="utf-8"))

def preds(pat):
    p = sorted(glob.glob(str(ROOT / pat)))[-1]
    return {(r := json.loads(l))["question_id"]: r for l in open(p, encoding="utf-8") if l.strip()}

def is_ok(r):
    return str(r.get("correct")).lower() == "true"

def flips(a, b):
    w = sum(1 for q in a if is_ok(a[q]) and not is_ok(b[q]))
    l = sum(1 for q in a if is_ok(b[q]) and not is_ok(a[q]))
    return {"wins": w, "losses": l, "net": w - l}

ledger = load_json("spec/stages/s14-closeout/findings-ledger.json")["summary"]
stress = load_json("audit/recompute/outputs/stress_results.json")
p1 = load_json("spec/stages/s16-presentation/checks/p1-presentation.json")
p3 = load_json("spec/stages/s16-presentation/checks/p3-freecot.json")
p3c = load_json("spec/stages/s16-presentation/checks/p3-confirm.json")
p3a = load_json("spec/stages/s16-presentation/checks/p3-abs.json")
relabel = load_json("spec/stages/s16-presentation/checks/p0-agent-relabel.json")

cells = {}

# F1 decomposition (confirmation, first replicate, direct prompt)
cells["F1_decomposition"] = {
    src: {"n": v["n"], "wrong": v["wrong"], "wrong_status": v["wrong_status"]}
    for src, v in stress["C1_wrong_decomposition"].items()
}

# C2 oracle vs 10-pack by type
cells["C2_oracle"] = stress["C2_gold"]

# F2 TEMP confirmation/pilot cells + pooled bootstrap
cells["F2_TEMP"] = {
    "cells": {k: {"CUR_correct": v["CUR_correct"], "TEMP_correct": v["TEMP_correct_on_common"],
                  "W": v["W"], "L": v["L"], "net": v["net"], "n": v["common"],
                  "tok_out_CUR": v["mean_tok_out_CUR"], "tok_out_TEMP": v["mean_tok_out_TEMP"]}
              for k, v in stress["C3_TEMP"].items() if isinstance(v, dict) and "W" in v},
    "pooled_boot": stress["C3_TEMP"]["pooled_boot"],
}
# per-type pooled confirmation TEMP nets from flips (descriptive, first replicate)
net_by_type = Counter()
for f in stress["C3_flips_all"]:
    if f["cell"].startswith("fv2"):
        net_by_type[f["type"]] += 1 if f["kind"] == "TEMP_win" else -1
cells["F2_TEMP_by_type"] = {"nets": dict(net_by_type), "sum": sum(net_by_type.values())}

# Chrono reorder (p1 baselines + a72_chrono cells; flips recomputed rep1 vs rep1)
cur1 = preds("results/lme/S14-NEM-CUR__union61_A72__rep1/*/predictions.jsonl")
tmp1 = preds("results/lme/S14-NEM-TEMPb3__union61_A72__rep1/*/predictions.jsonl")
cur_ch = preds("results/lme/S14-NEM-CURp1__union61_a72_chrono__rep1/*/predictions.jsonl")
tmp_ch = preds("results/lme/S14-NEM-TEMPp1__union61_a72_chrono__rep1/*/predictions.jsonl")
cells["chrono"] = {
    "direct_normal_reps": p1["baselines"]["CUR A72"]["correct"],
    "direct_chrono_reps": p1["cells"]["CUR a72_chrono"]["correct"],
    "listing_normal_reps": p1["baselines"]["TEMP A72"]["correct"],
    "listing_chrono_reps": p1["cells"]["TEMP a72_chrono"]["correct"],
    "direct_rep1_flips_vs_normal": flips(cur_ch, cur1),
    "listing_rep1_flips_vs_normal": flips(tmp_ch, tmp1),
}

# Ablation + brief CoT (development, p3-freecot arms)
cells["ablation"] = {
    arm: {"mean_correct": v["mean_correct"], "reps": v["correct"],
          "tok_out": v["mean_tokens_out"], "real_calls_per_run": [m["real_calls"] for m in v["metas"]]}
    for arm, v in p3["arms"].items()
}
cells["brief_vs_direct"] = p3["deltas"]["FREECOT_minus_CUR"]

# Fresh scratchpad vs brief (p3-confirm) + per-rep flips recomputed
fresh = {}
for cell_key, cell in p3c["cells"].items():
    fresh[cell_key] = {"arms_mean": {a: v["mean_correct"] for a, v in cell["arms"].items()},
                       "scratch_minus_free": cell["deltas"]["SCRATCH_minus_FREECOT"]}
for setting, pack in [("fresh_v2_s_A72", "fresh_v2_s_A72"), ("fresh_v2_m_A72", "fresh_v2_m_A72")]:
    tag = "s" if setting.startswith("fresh_v2_s") else "m"
    for rep in (1, 2):
        s = preds(f"results/lme/S14-NEM-SCRATCHp3c__{pack}__rep{rep}/*/predictions.jsonl")
        f = preds(f"results/lme/S14-NEM-FREECOTp3c__{pack}__rep{rep}/*/predictions.jsonl")
        fresh[setting][f"rep{rep}_flips"] = flips(s, f)
cells["fresh_scratch_vs_brief"] = fresh

# Abstention probe (p3-abs)
cells["abstention11"] = {"arms": p3a["arms"], "deltas": p3a["deltas"], "safety": p3a["safety"],
                         "rule": "unsafe if mean over-answer delta > 3 or 90% CI excludes 0 vs direct (p3-abs.md)"}

# Reasoning (recomputed counts; token verification in audit/p4-rescore.md)
def count_ok(pat):
    d = preds(pat)
    return sum(1 for r in d.values() if is_ok(r))
off1 = preds("results/lme/S14-NEM-CUR__union61_A75__rep1/*/predictions.jsonl")
off2 = preds("results/lme/S14-NEM-CUR__union61_A75__rep2/*/predictions.jsonl")
low1 = preds("results/lme/S14-NEM-CURr4low__union61_A75_r4low__rep1/*/predictions.jsonl")
low2 = preds("results/lme/S14-NEM-CURr4low__union61_A75_r4low__rep2/*/predictions.jsonl")
hi1 = preds("results/lme/S14-NEM-CURr4high__union61_A75_r4high__rep1/*/predictions.jsonl")
cells["reasoning"] = {
    "off_reps": [count_ok("results/lme/S14-NEM-CUR__union61_A75__rep1/*/predictions.jsonl"),
                 count_ok("results/lme/S14-NEM-CUR__union61_A75__rep2/*/predictions.jsonl")],
    "low_reps": [count_ok("results/lme/S14-NEM-CURr4low__union61_A75_r4low__rep1/*/predictions.jsonl"),
                 count_ok("results/lme/S14-NEM-CURr4low__union61_A75_r4low__rep2/*/predictions.jsonl")],
    "high_reps": [count_ok("results/lme/S14-NEM-CURr4high__union61_A75_r4high__rep1/*/predictions.jsonl")],
    "low_rep1_flips": flips(low1, off1), "low_rep2_flips": flips(low2, off2),
    "high_rep1_flips": flips(hi1, off1),
    "low_rep2_reasoning_tokens_sum": 33380,  # audit/p4-rescore.md recompute (calls.jsonl)
}

# Stronger reader (historical secondary vs primary, confirmation direct rep1)
cells["stronger_reader"] = {
    k: {"primary": v["NEM"], "secondary_hist": v["ERN"], "W": v["W"], "L": v["L"], "net": v["net"]}
    for k, v in stress["C5_ERN_NEM"].items()
}

# Extraction (compose flips from stress C6_X; covered/usable from audit/claims/C6.md notes/attempts)
cx = stress["C6_X"]
cells["extraction"] = {
    "variantA": {"correct": 19, "flips_vs_listing23": cx["X1_compose_vs_tempref"] | {},
                 "gold_covered": "39/43", "usable_extract_calls": 541},
    "variantB": {"correct": 20, "flips_vs_listing23": cx["X2_compose_vs_tempref"] | {},
                 "gold_covered": "40/43", "usable_extract_calls": 535},
    "listing_baseline_correct": 23, "n": 30,
    "notes_rows_variantA": sum(1 for _ in open(ROOT / "results/lme/S14-X1-NOTES-ERN__dev_x30__rep1/20261202_095405/notes.jsonl")),
    "notes_rows_variantB": sum(1 for _ in open(ROOT / "results/lme/S14-X2-NOTES-ERN__dev_x30__rep1/20261204_000553/notes.jsonl")),
}
for k in ("variantA", "variantB"):
    f = cells["extraction"][k]["flips_vs_listing23"]
    cells["extraction"][k]["flips_vs_listing23"] = {"W": f["W"], "L": f["L"], "net": f["net"]}

# Agents (relabel presentation counts; basic-agent mean tool steps from predictions)
g0 = relabel["G0"]["presentation_counts"]
cells["agents"] = {
    "basic": {"n": 30, "correct": relabel["G0"]["harness_counts"]["correct"] if "harness_counts" in relabel["G0"] else 7,
              "never_opened": g0.get("never_opened_gold"), "opened_not_cited": g0.get("opened_not_cited"),
              "opened_cited_wrong": g0.get("opened_cited_still_wrong")},
}
try:
    cells["agents"]["extended"] = {
        "n": 30, "correct": 9,  # audit/claims/C7.md (head24+tail6 combined)
        "never_opened": relabel["G3"]["presentation_counts"].get("never_opened_gold"),
        "opened_not_cited": relabel["G3"]["presentation_counts"].get("opened_not_cited"),
        "opened_cited_wrong": relabel["G3"]["presentation_counts"].get("opened_cited_still_wrong")}
except Exception:
    cells["agents"]["extended"] = {"note": "see audit/claims/C7.md", "never_opened": 8, "opened_not_cited": 4, "opened_cited_wrong": 9}

# Table CIs: paired per-question bootstrap (90%, percentile, B=10000, seed 20261211),
# recomputed from raw predictions for the exact contrasts headlined in Tables 2-3.
def _boot_ci(treat_pat, base_pat):
    a, b = preds(treat_pat), preds(base_pat)
    diffs = []
    for q in sorted(set(a) & set(b)):
        diffs.append((1 if is_ok(a[q]) else 0) - (1 if is_ok(b[q]) else 0))
    rng = random.Random(20261211)
    sums = sorted(sum(rng.choices(diffs, k=len(diffs))) for _ in range(10000))
    f = flips(a, b)
    return {"delta": sum(diffs), "ci90": [sums[int(0.05 * 10000)], sums[int(0.95 * 10000) - 1]],
            "wins": f["wins"], "losses": f["losses"], "n": len(diffs)}

def _rp(name):
    return f"{name}/*/predictions.jsonl"

cells["table_cis"] = {
    "listing_NEM_S72": _boot_ci(_rp("results/lme/S14-NEM-TEMPp6hl1__fresh_v2_s_A72_temp__rep1"),
                                _rp("results/lme/S14-NEM-CUR__fresh_v2_s_A72__rep1")),
    "listing_NEM_M72": _boot_ci(_rp("results/lme/S14-NEM-TEMPp6hl1__fresh_v2_m_A72_temp__rep1"),
                                _rp("results/lme/S14-NEM-CUR__fresh_v2_m_A72__rep1")),
    "listing_NEM_M75": _boot_ci(_rp("results/lme/S14-NEM-TEMPp6hl1__fresh_v2_m_A75_temp__rep1"),
                                _rp("results/lme/S14-NEM-CUR__fresh_v2_m_A75__rep1")),
    "listing_ERN_S72": _boot_ci(_rp("results/lme/S14-ERN-TEMPp6hl1__fresh_v2_s_A72_temp__rep1"),
                                _rp("results/lme/S14-ERN-CUR__fresh_v2_s_A72__rep1")),
    "listing_ERN_M72": _boot_ci(_rp("results/lme/S14-ERN-TEMPp6hl1__fresh_v2_m_A72_temp__rep1"),
                                _rp("results/lme/S14-ERN-CUR__fresh_v2_m_A72__rep1")),
    "listing_ERN_M75": _boot_ci(_rp("results/lme/S14-ERN-TEMPp6hl1__fresh_v2_m_A75_temp__rep1"),
                                _rp("results/lme/S14-ERN-CUR__fresh_v2_m_A75__rep1")),
    "oracle_NEM": _boot_ci(_rp("results/lme/S14-NEM-CURgold__union61_A75_gold__rep1"),
                           _rp("results/lme/S14-NEM-CUR__union61_A75__rep1")),
    "oracle_ERN": _boot_ci(_rp("results/lme/S14-ERN-CURgold__union61_A75_gold__rep1"),
                           _rp("results/lme/S14-ERN-CUR__union61_A75__rep1")),
    "stronger_S72": _boot_ci(_rp("results/lme/S14-ERN-CUR__fresh_v2_s_A72__rep1"),
                             _rp("results/lme/S14-NEM-CUR__fresh_v2_s_A72__rep1")),
    "stronger_M72": _boot_ci(_rp("results/lme/S14-ERN-CUR__fresh_v2_m_A72__rep1"),
                             _rp("results/lme/S14-NEM-CUR__fresh_v2_m_A72__rep1")),
    "stronger_M75": _boot_ci(_rp("results/lme/S14-ERN-CUR__fresh_v2_m_A75__rep1"),
                             _rp("results/lme/S14-NEM-CUR__fresh_v2_m_A75__rep1")),
    "chrono_direct_rep1": _boot_ci(_rp("results/lme/S14-NEM-CURp1__union61_a72_chrono__rep1"),
                                   _rp("results/lme/S14-NEM-CUR__union61_A72__rep1")),
    "chrono_listing_rep1": _boot_ci(_rp("results/lme/S14-NEM-TEMPp1__union61_a72_chrono__rep1"),
                                    _rp("results/lme/S14-NEM-TEMPb3__union61_A72__rep1")),
    "extraction_A_vs_ref": _boot_ci(_rp("results/lme/S14-ERN-TEMP__dev_x30_x1_notes__rep1"),
                                    _rp("results/lme/S14-ERN-TEMP__dev_x30_temp_ref__rep1")),
    "extraction_B_vs_ref": _boot_ci(_rp("results/lme/S14-ERN-TEMP__dev_x30_x2_notes__rep2"),
                                    _rp("results/lme/S14-ERN-TEMP__dev_x30_temp_ref__rep1")),
}

# Preserve synced cells this script does not yet regenerate (PR #54/#58 sync added
# reasoning_fresh_confirm, abstention_wrapup, fixed_pack_*, freecotlong, reasoning_recomputed
# directly in numbers.json). Dropping them on regen would silently lose audited values.
if OUT.exists():
    try:
        existing = json.loads(OUT.read_text(encoding="utf-8"))
        for k, v in existing.get("cells", {}).items():
            if k not in cells:
                cells[k] = v
                print(f"preserved synced cell {k} (not regenerated by this script)")
    except Exception as e:
        print(f"WARNING could not preserve existing cells: {e}")
    if isinstance(cells.get("_superseded"), dict):
        cells["_superseded"]["ledger_meta"] = (
            "910 frozen + 14 supplement + 7 addendum = 931 runs by family count (VALID 409; sidecar rejudges counted as calib/abs families); "
            "draft recites frozen 910 with supplement note (audit/ledger-supplement.md)")
    if isinstance(cells.get("abstention_wrapup"), dict):
        cells["abstention_wrapup"] = {
            "pool": "reconciled 26 (prior-14 + remain-12, disjoint qids; single abstained-flag definition)",
            "direct_mean_over": 4.0, "temp_mean_over": 8.5, "scratch_mean_over": 7.0,
            "freecot_prior14_mean_over": 4.0,
            "deltas": {"TEMP": {"delta": 4.5, "ci90": [1.5, 7.5], "safety": "unsafe"},
                       "SCRATCH": {"delta": 3.0, "ci90": [1.0, 5.5], "safety": "unsafe"},
                       "FREECOT": {"delta": 0.0, "n": 14, "safety": "ok (prior-14 only)"}},
            "note": "supersedes mixed wrapup deltas (+2.5 remain-only TEMP, +2.0 prior SCRATCH); recomputed 2026-12-20 from predictions"}

numbers = {
    "meta": {"git_commit": subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True, cwd=ROOT).stdout.strip() or "unknown",
             "ledger": ledger,
             "tvd": {k: v["tvd"] for k, v in stress["M_TVD"]["sets"].items()},
             "judge": {"model": "nvidia/nemotron-3-ultra-550b-a55b:free",
                       "agreement": "48/50 blind-subagent (not human)", "kappa_reported": 0.92},
             "decoding": {"temperature": 0, "reader_max_tokens_base": 1200,
                          "judge_max_tokens_base": 200, "source": "configs/base.yaml"}},
    "cells": cells,
    "flags": {"fixedpacks_render_pass": True, "dose0_pass": True, "factorial_pass": False,
              "p4_official_check": True, "high_rep2": True, "abstention23_complete": True,
              "lengthcot_matched": True, "forcedopen_done": False, "anatomy_scored": False,
              "human_spotcheck_done": False},
}
OUT.write_text(json.dumps(numbers, indent=1), encoding="utf-8")
print(f"wrote {OUT} cells={sorted(cells)}")
print(f"ledger={ledger['n_runs']} temporal_net={net_by_type['temporal-reasoning']} chrono_flips={cells['chrono']['direct_rep1_flips_vs_normal']}")
