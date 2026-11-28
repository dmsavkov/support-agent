#!/usr/bin/env python3
"""Zero-call: fresh-v1 report (SC8). Applies the frozen verdict rules to the six scored runs and writes blind-rater items.

Outputs (spec/stages/s13-reader-robustness/checks/): fresh-v1-report.{json,md}, fresh-v1-blind-items.json (no arm labels),
fresh-v1-blind-key.json (id -> qid, arms). Run again after the blind verdicts exist to add agreement:
`--agreement` reads fresh-v1-blind-verdicts.json -> fresh-v1-blind-agreement.json.
"""

from __future__ import annotations

import argparse
import json
import random
import statistics
import sys
from pathlib import Path

from loguru import logger

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

import s13_summarize as summ  # noqa: E402

CHECKS = ROOT / "spec/stages/s13-reader-robustness/checks"
SET = "fresh_v1"
RUN_ARMS = ["CUR-RERUN", "CUR-RERUN-2", "TEMP", "TEMP-2", "SCRATCH-ONLY", "TEMP-WORDS-ONLY"]
BLIND_SEED = 20261128


def ok(r: dict) -> bool:
    return r.get("correct") is True


def flips(a: dict, b: dict, qids: list[str]) -> int:
    return sum(ok(a[q]) != ok(b[q]) for q in qids)


def arm_stats(rows: dict[str, dict], qids: list[str], prim: list[str], pack: dict[str, str]) -> dict:
    allrows = [rows[q] for q in qids]
    answers = [len(str(r.get("answer") or "")) for r in allrows]
    b = summ.board(allrows, pack)
    pb = summ.board([rows[q] for q in prim], pack)
    return {
        "acc_all": f"{b['correct']}/{b['n']}",
        "acc_primary": f"{pb['correct']}/{pb['n']}",
        "abs_guard": {"abs_n": b["abs_n"], "abs_correct": b["abs_correct"], "over_ans": b["over_ans"]},
        "over_abstention_answerable": b["over_abs"],
        "median_answer_chars": statistics.median(answers),
        "median_len_ratio": b["median_len_ratio"],
        "parse_fail": b["parse_fail"],
        "truncated": b["truncated"],
    }


def paired_view(rows: dict, base: dict, prim: list[str], qids: list[str]) -> dict:
    p = summ.paired(rows, base, prim)
    a = summ.paired(rows, base, qids)
    return {"primary": {k: p[k] for k in ("wins", "losses", "net", "sign_p")},
            "all40": {k: a[k] for k in ("wins", "losses", "net", "sign_p")}}


def build() -> dict:
    qids = summ.set_qids(SET)
    pack = summ.load_pack(SET)
    data = {a: summ.latest_rows(a, SET, qids)[0] for a in RUN_ARMS}
    dirs = {a: summ.latest_rows(a, SET, qids)[1] for a in RUN_ARMS}
    prim = [q for q in qids if pack[q] == "ALL" and not q.endswith("_abs")]
    stats = {a: arm_stats(data[a], qids, prim, pack) for a in RUN_ARMS}

    vs_c1 = {a: paired_view(data[a], data["CUR-RERUN"], prim, qids) for a in RUN_ARMS if a != "CUR-RERUN"}
    vs_c2 = {a: paired_view(data[a], data["CUR-RERUN-2"], prim, qids) for a in RUN_ARMS if a != "CUR-RERUN-2"}
    t1 = vs_c1["TEMP"]["primary"]["net"]
    t2 = vs_c2["TEMP-2"]["primary"]["net"]

    # Rule 1: (a) both pairs net >= +1; (b) _abs OVER-ANS <= CUR + 1; (c) over-abstention <= CUR + 1; (d) no label-changing parse/trunc.
    def guard(arm: str, base: str) -> tuple[bool, bool]:
        return (stats[arm]["abs_guard"]["over_ans"] <= stats[base]["abs_guard"]["over_ans"] + 1,
                stats[arm]["over_abstention_answerable"] <= stats[base]["over_abstention_answerable"] + 1)
    g1, g2 = guard("TEMP", "CUR-RERUN"), guard("TEMP-2", "CUR-RERUN-2")
    bad_rows = [q for arm in ("TEMP", "TEMP-2") for q in qids
                if (data[arm][q].get("parse_fallback") or data[arm][q].get("finish_reason") == "length")
                and ok(data[arm][q]) != ok(data["CUR-RERUN"][q])]
    rule1 = {"a_net_ge_1_both": t1 >= 1 and t2 >= 1, "net_pair1": t1, "net_pair2": t2,
             "b_over_ans_ok_both": g1[0] and g2[0], "c_over_abstention_ok_both": g1[1] and g2[1],
             "d_no_label_changing_parse_or_trunc": not bad_rows, "bad_rows": bad_rows}
    keep_temp = rule1["a_net_ge_1_both"] and rule1["b_over_ans_ok_both"] and rule1["c_over_abstention_ok_both"] and rule1["d_no_label_changing_parse_or_trunc"]

    # Rule 2: driver.
    mean_temp = (t1 + t2) / 2
    s_net = vs_c1["SCRATCH-ONLY"]["primary"]["net"]
    w_net = vs_c1["TEMP-WORDS-ONLY"]["primary"]["net"]
    if not keep_temp:
        driver = "n/a (rule 1 = NO)"
    else:
        s_ok, w_ok = s_net >= 1 and s_net >= 0.7 * mean_temp, w_net >= 1 and w_net >= 0.7 * mean_temp
        driver = "both" if s_ok and w_ok else "scratchpad (S)" if s_ok else "temporal wording (W)" if w_ok else "bundle/interaction or noise"
    # Rule 3: noise floor.
    fl = {"CUR_pair": {"primary": flips(data["CUR-RERUN"], data["CUR-RERUN-2"], prim), "all40": flips(data["CUR-RERUN"], data["CUR-RERUN-2"], qids)},
          "TEMP_pair": {"primary": flips(data["TEMP"], data["TEMP-2"], prim), "all40": flips(data["TEMP"], data["TEMP-2"], qids)}}
    thresh = max(fl["CUR_pair"]["primary"], fl["TEMP_pair"]["primary"]) / 2
    noise = {"flips": fl, "threshold_half_max_flips_primary": thresh, "mean_temp_net": mean_temp,
             "above_noise": mean_temp > thresh,
             "net_swing_between_pairings": abs(t1 - t2),
             "acc_all40_cur_pair": [sum(ok(data[a][q]) for q in qids) for a in ("CUR-RERUN", "CUR-RERUN-2")],
             "acc_all40_temp_pair": [sum(ok(data[a][q]) for q in qids) for a in ("TEMP", "TEMP-2")]}

    qtype = {q: data["CUR-RERUN"][q].get("question_type") for q in qids}
    per_type = {}
    for q in prim:
        t = qtype[q]
        d = per_type.setdefault(t, {"n": 0, "TEMP-CUR": 0, "TEMP2-CUR2": 0, "SCRATCH-CUR": 0, "WORDS-CUR": 0})
        d["n"] += 1
        d["TEMP-CUR"] += ok(data["TEMP"][q]) - ok(data["CUR-RERUN"][q])
        d["TEMP2-CUR2"] += ok(data["TEMP-2"][q]) - ok(data["CUR-RERUN-2"][q])
        d["SCRATCH-CUR"] += ok(data["SCRATCH-ONLY"][q]) - ok(data["CUR-RERUN"][q])
        d["WORDS-CUR"] += ok(data["TEMP-WORDS-ONLY"][q]) - ok(data["CUR-RERUN"][q])

    discordant = [q for q in qids if len({ok(data[a][q]) for a in RUN_ARMS}) > 1]
    return {"set": SET, "n": len(qids), "n_primary": len(prim), "pack_status": {s: sum(v == s for v in pack.values()) for s in ("ALL", "PARTIAL", "ABSENT")},
            "run_dirs": dirs, "arms": stats, "vs_CUR-RERUN": vs_c1, "vs_CUR-RERUN-2": vs_c2,
            "rule1": rule1, "keep_temp": keep_temp, "driver": driver, "noise": noise, "per_type_primary": per_type,
            "discordant_qids": discordant}, data


def write_blind(res: dict, data: dict) -> None:
    rng = random.Random(BLIND_SEED)
    items, key = [], []
    n = 0
    for q in res["discordant_qids"]:
        base = data["CUR-RERUN"][q]
        by_answer: dict[str, list[str]] = {}
        for a in RUN_ARMS:
            by_answer.setdefault(str(data[a][q].get("answer") or "").strip(), []).append(a)
        for ans, arms in by_answer.items():
            n += 1
            items.append({"id": f"F{n:03d}", "question": base["question"], "gold": base["gold"], "answer": ans})
            key.append({"id": f"F{n:03d}", "qid": q, "arms": arms, "judge": {a: ok(data[a][q]) for a in arms}})
    order = list(range(len(items)))
    rng.shuffle(order)
    shuffled = [items[i] for i in order]
    (CHECKS / "fresh-v1-blind-items.json").write_text(json.dumps(shuffled, indent=1) + "\n", encoding="utf-8")
    (CHECKS / "fresh-v1-blind-key.json").write_text(json.dumps(key, indent=1) + "\n", encoding="utf-8")
    logger.info("blind items: {} answers over {} discordant qids", len(items), len(res["discordant_qids"]))


def agreement() -> None:
    key = {k["id"]: k for k in json.loads((CHECKS / "fresh-v1-blind-key.json").read_text(encoding="utf-8"))}
    verdicts = json.loads((CHECKS / "fresh-v1-blind-verdicts.json").read_text(encoding="utf-8"))
    vmap = {v["id"]: v["correct"] for v in verdicts}
    assert set(vmap) == set(key), "verdicts must cover exactly the blind items"
    rows, per_arm = [], {}
    for i, k in key.items():
        blind = bool(vmap[i])
        # Identical answer text can get different judge labels from different arms (judge noise): compare to each.
        agree = all(bool(j) == blind for j in k["judge"].values())
        rows.append({"id": i, "qid": k["qid"], "arms": k["arms"], "judge": k["judge"], "blind": blind, "agree": agree})
        for a, j in k["judge"].items():
            d = per_arm.setdefault(a, {"blind_correct": 0, "judge_correct": 0, "n": 0})
            d["n"] += 1
            d["blind_correct"] += blind
            d["judge_correct"] += bool(j)
    out = {"n_answers": len(rows), "agree": sum(r["agree"] for r in rows),
           "disagreements": [r for r in rows if not r["agree"]], "per_arm_on_discordant_qids": per_arm}
    (CHECKS / "fresh-v1-blind-agreement.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    logger.info("blind agreement {}/{}", out["agree"], out["n_answers"])


def md(res: dict) -> str:
    L = [f"# fresh-v1 report (n={res['n']}, primary board n={res['n_primary']}, pack {res['pack_status']})", "",
         "| arm | acc 40 | acc primary | _abs over-ans | over-abstain | median chars | parse/trunc | vs CUR-RERUN (primary W/L net p) | vs CUR-RERUN-2 |", "|---|---|---|---|---|---|---|---|---|"]
    for a, s in res["arms"].items():
        c1 = res["vs_CUR-RERUN"].get(a, {}).get("primary")
        c2 = res["vs_CUR-RERUN-2"].get(a, {}).get("primary")
        f = lambda c: "-" if not c else f"{c['wins']}/{c['losses']} {c['net']:+d} p={c['sign_p']:.2f}"  # noqa: E731
        L.append(f"| {a} | {s['acc_all']} | {s['acc_primary']} | {s['abs_guard']['over_ans']}/{s['abs_guard']['abs_n']} | {s['over_abstention_answerable']} | {s['median_answer_chars']} | {s['parse_fail']}/{s['truncated']} | {f(c1)} | {f(c2)} |")
    L += ["", f"Rule 1 (keep TEMP): **{'YES' if res['keep_temp'] else 'NO'}** {json.dumps(res['rule1'])}", f"Driver: **{res['driver']}**",
          f"Noise: {json.dumps(res['noise'])}", "", "Per type on primary board (net vs CUR): " + json.dumps(res["per_type_primary"]),
          f"Discordant qids: {len(res['discordant_qids'])}"]
    return "\n".join(L) + "\n"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--agreement", action="store_true")
    if ap.parse_args().agreement:
        agreement()
        return
    res, data = build()
    (CHECKS / "fresh-v1-report.json").write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8")
    (CHECKS / "fresh-v1-report.md").write_text(md(res), encoding="utf-8")
    write_blind(res, data)
    logger.info("keep_temp={} driver={} above_noise={}", res["keep_temp"], res["driver"], res["noise"]["above_noise"])


if __name__ == "__main__":
    main()
