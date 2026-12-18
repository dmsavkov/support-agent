"""Generate the blinded human paired-flip labelling sheet (P13 preparation; 0 LLM calls).

Flips = questions where structured listing and direct answers disagree in judge label,
primary reader, confirmation cells (first replicate): S/M 5-session + M 10-session.
Sheet (paper/data/judge-flip-sheet.csv) withholds arm identity (A/B randomized per item);
key (paper/data/judge-flip-key.csv) maps item -> arm/qid/cell for later scoring.
Run: python paper/scripts/make_flip_sheet.py
"""
from __future__ import annotations
import csv, glob, json, random
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

def preds(pat):
    p = sorted(glob.glob(str(ROOT / pat)))[-1]
    return {(r := json.loads(l))["question_id"]: r for l in open(p, encoding="utf-8") if l.strip()}

def ok(r):
    return str(r.get("correct")).lower() == "true"

PAIRS = [
    ("conf_S_5pack", "results/lme/S14-NEM-CUR__fresh_v2_s_A72__rep1/*/predictions.jsonl",
     "results/lme/S14-NEM-TEMPp6hl1__fresh_v2_s_A72_temp__rep1/*/predictions.jsonl"),
    ("conf_M_5pack", "results/lme/S14-NEM-CUR__fresh_v2_m_A72__rep1/*/predictions.jsonl",
     "results/lme/S14-NEM-TEMPp6hl1__fresh_v2_m_A72_temp__rep1/*/predictions.jsonl"),
    ("conf_M_10pack", "results/lme/S14-NEM-CUR__fresh_v2_m_A75__rep1/*/predictions.jsonl",
     "results/lme/S14-NEM-TEMPp6hl1__fresh_v2_m_A75_temp__rep1/*/predictions.jsonl"),
]

items = []
for cell, cur_pat, tmp_pat in PAIRS:
    cur, tmp = preds(cur_pat), preds(tmp_pat)
    for qid in sorted(set(cur) & set(tmp)):
        if ok(cur[qid]) != ok(tmp[qid]):
            items.append({"qid": qid, "cell": cell,
                          "question": cur[qid]["question"], "gold": cur[qid]["gold"],
                          "direct": cur[qid]["answer"], "listing": tmp[qid]["answer"]})
rng = random.Random(20261217)
rng.shuffle(items)
assert 15 <= len(items) <= 25, len(items)

sheet_rows, key_rows = [], []
for i, it in enumerate(items, 1):
    item_id = f"F{i:02d}"
    listing_is_a = rng.random() < 0.5
    a_ans, b_ans = (it["listing"], it["direct"]) if listing_is_a else (it["direct"], it["listing"])
    sheet_rows.append({"item_id": item_id, "question": it["question"], "gold_answer": it["gold"],
                       "response_A": a_ans, "response_B": b_ans,
                       "A_correct_yes_no": "", "B_correct_yes_no": "", "notes": ""})
    key_rows.append({"item_id": item_id, "qid": it["qid"], "cell": it["cell"],
                     "A_is_listing": str(listing_is_a).lower(),
                     "direct_correct_judge": str(ok({"correct": True}) if False else "").strip() or "",
                     "listing_judge_correct": "", "direct_judge_correct": ""})

# fill judge labels properly from source preds
by_qid = {}
for cell, cur_pat, tmp_pat in PAIRS:
    cur, tmp = preds(cur_pat), preds(tmp_pat)
    for qid in set(cur) & set(tmp):
        by_qid[(cell, qid)] = (ok(cur[qid]), ok(tmp[qid]))
for kr in key_rows:
    d_ok, l_ok = by_qid[(kr["cell"], kr["qid"])]
    kr["direct_judge_correct"] = str(d_ok).lower()
    kr["listing_judge_correct"] = str(l_ok).lower()
    del kr["direct_correct_judge"]

for name, rows, fields in [
    ("judge-flip-sheet.csv", sheet_rows, ["item_id", "question", "gold_answer", "response_A", "response_B", "A_correct_yes_no", "B_correct_yes_no", "notes"]),
    ("judge-flip-key.csv", key_rows, ["item_id", "qid", "cell", "A_is_listing", "listing_judge_correct", "direct_judge_correct"]),
]:
    out = ROOT / "paper/data" / name
    with open(out, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)
    print(f"wrote {out} ({len(rows)} items)")
