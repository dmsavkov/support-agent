"""Paper v1 scripted gates (0 LLM calls). Enhancement round: INFO-only printing replaced
by FAIL gates where the current draft is clean (trap word, forbidden phrases, held-out
count); any future hit fails the build until cleared in draft-v1-audit.md.

Checks draft-v1.md sections 1-7 (text before '## Appendix'):
- Q10 jargon grep (banned repo IDs, word-boundary) + trap word 'current' (both FAIL)
- Q11 forbidden-phrase grep (FAIL on hit) + held-out '110' mention count <= 2
  (Setup statement sentence + Table 1 label; statistics/examples still manual-checked)
- Q8 zero [TBD: ...] / [CITE: ...] placeholders in main text (2026-12-20: unrun cells are
  stated as not run in prose; any new placeholder fails). Citation keys must resolve to refs.bib
- Q2 abstract word count; every numeral in the abstract must also occur after the abstract
- Q12 ledger snapshot counts vs findings-ledger.json summary
- Q9 flip arithmetic recomputed from audit/recompute/outputs/stress_results.json (C2/C3)
  and reasoning rep counts recomputed from raw predictions (audit/p4-rescore cells)
- Q5 extraction notes-row counts via paper/data/numbers.json (gen_numbers.py output)
- Q13 case provenance: case qids present in visuals-and-cases.md (pack-render proof and
  verbatim-answer checks remain manual, recorded in draft-v1-audit.md)
Exit 1 if any BLOCKING check fails. Run: python paper/scripts/audit_paper.py
"""
from __future__ import annotations
import glob, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DRAFT = ROOT / "paper/draft-v1.md"
TODO = ROOT / "paper/docs/citations-todo.md"
CASES = ROOT / "paper/docs/visuals-and-cases.md"
failures = []

def check(name, ok, detail=""):
    print(f"{'PASS' if ok else 'FAIL'} {name} {detail}")
    if not ok:
        failures.append(name)

text = DRAFT.read_text(encoding="utf-8")
main, _, appendix = text.partition("## Appendix")
check("appendix-present", bool(appendix.strip()))

# Q10 jargon (sections before Appendix, incl. title/abstract/1-7/references)
banned = ["s14", "s15", "s16", "A72", "A75", "CUR", "TEMP", "SCRATCH", "WORDS",
          "FREE-COT", "G0", "G3", "X1", "X2", "union61", "fresh_v1", "fresh_v2"]
hits = []
for b in banned:
    for m in re.finditer(rf"\b{re.escape(b)}\b", main):
        line = main[:m.start()].count("\n") + 1
        hits.append(f"{b}@line{line}")
check("Q10-jargon-main", not hits, f"hits={hits[:12]}")

trap = [main[:m.start()].count("\n") + 1 for m in re.finditer(r"\bcurrent\b", main, re.I)]
check("Q10-trapword-current", not trap, f"lines={trap}")

# Q11 forbidden phrases: FAIL on any hit (negated uses must be reworded, see audit log)
for pat in [r"untouched", r"pristine", r"human-validated", r"human ground truth",
            r"state-of-the-art", r"\bSOTA\b"]:
    hs = [main[:m.start()].count("\n") + 1 for m in re.finditer(pat, main, re.I)]
    check(f"Q11-forbidden-{pat}", not hs, f"lines={hs}")
held = [main[:m.start()].count("\n") + 1 for m in re.finditer(r"110", main)]
check("Q11-heldout-mention-count", len(held) <= 2,
      f"lines={held} (Setup statement + Table 1 label only; no stats/examples)")

# Q8: zero TBD/CITE placeholders in main text (policy change 2026-12-20: unrun cells are
# stated as not run in prose instead of [TBD] slots); every [@key] must resolve to refs.bib.
tbds = re.findall(r"\[TBD:[^\]]*\]", main)
citekeys = set(re.findall(r"@([A-Za-z0-9_]+)", main))
bibtext = (ROOT / "paper/refs.bib").read_text(encoding="utf-8")
bibkeys = set(re.findall(r"@\w+\{([^,]+),", bibtext))
print(f"INFO TBD slots ({len(tbds)}): {sorted(set(tbds))}")
print(f"INFO citation keys in draft ({len(citekeys)}): {sorted(citekeys)}")
check("Q8-no-cite-placeholders", "[CITE:" not in main)
check("Q8-citation-keys-resolve", citekeys <= bibkeys,
      f"unresolved={sorted(citekeys - bibkeys)} bib_entries={len(bibkeys)}")
check("Q8-zero-tbd-placeholders", len(tbds) == 0, f"TBD slots={len(tbds)} {sorted(set(tbds))}")

# Q2 abstract
m = re.search(r"## Abstract\n(.*?)\n## 1\.", text, re.S)
abstract = m.group(1) if m else ""
words = len(abstract.split())
check("Q2-abstract-length", 130 <= words <= 230, f"words={words}")
body35 = main[m.end():] if m else main
abs_nums = set(re.findall(r"\d+(?:\.\d+)?", abstract))
missing_nums = [n for n in sorted(abs_nums) if n not in re.findall(r"\d+(?:\.\d+)?", body35)]
check("Q2-abstract-numerals-in-body-3-5", not missing_nums, f"missing={missing_nums}")

# Q12 ledger snapshot
led = json.loads((ROOT / "spec/stages/s14-closeout/findings-ledger.json").read_text(encoding="utf-8"))
s = led["summary"]
exp = {"910": s["n_runs"], "390": s["by_validity"]["VALID"]["runs"],
       "88": s["by_validity"]["LEGACY_REAL"]["runs"],
       "49": s["by_validity"]["INVALID_ACCURACY"]["runs"],
       "383": s["by_validity"]["EXCLUDED_NO_REAL_CALLS"]["runs"]}
for token, want in exp.items():
    check(f"Q12-ledger-{token}", want == int(token) and token in main, f"ledger={want}")

# Q9 flip arithmetic from stress recompute
stress = json.loads((ROOT / "audit/recompute/outputs/stress_results.json").read_text(encoding="utf-8"))
ok = all(v["W"] - v["L"] == v["net"] for v in stress["C3_TEMP"].values()
         if isinstance(v, dict) and "W" in v)
check("Q9-C3-flips", ok)
ok2 = (stress["C2_gold"]["NEM_goldonly_vs_A75method"]["W"] - stress["C2_gold"]["NEM_goldonly_vs_A75method"]["L"] == 13)
check("Q9-C2-flips", ok2)

# Q9 reasoning reps recomputed from raw predictions (p4-rescore cells)
def correct_counts(pat):
    p = sorted(glob.glob(str(ROOT / pat)))[-1]
    rows = [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]
    return sum(1 for r in rows if str(r.get("correct")).lower() == "true")
cells = {
    "off_rep1": "results/lme/S14-NEM-CUR__union61_A75__rep1/*/predictions.jsonl",
    "off_rep2": "results/lme/S14-NEM-CUR__union61_A75__rep2/*/predictions.jsonl",
    "low_rep1": "results/lme/S14-NEM-CURr4low__union61_A75_r4low__rep1/*/predictions.jsonl",
    "low_rep2": "results/lme/S14-NEM-CURr4low__union61_A75_r4low__rep2/*/predictions.jsonl",
}
counts = {}
for k, pat in cells.items():
    try:
        counts[k] = correct_counts(pat)
    except Exception as e:
        counts[k] = f"ERR {e}"
print(f"INFO reasoning recompute: {counts}")
check("Q9-reasoning-means", counts.get("off_rep1") == 32 and counts.get("off_rep2") == 30
      and counts.get("low_rep1") == 37 and counts.get("low_rep2") == 39,
      "(means 31.0 vs 38.0)")

# Q5 extraction notes rows via generated numbers.json
try:
    nums = json.loads((ROOT / "paper/data/numbers.json").read_text(encoding="utf-8"))
    ex = nums["cells"]["extraction"]
    check("Q5-extraction-notes-rows", ex["notes_rows_variantA"] == 30 and ex["notes_rows_variantB"] == 30,
          f"A={ex['notes_rows_variantA']} B={ex['notes_rows_variantB']} (metrics n=8 stale discarded)")
except Exception as e:
    check("Q5-extraction-notes-rows", False, f"numbers.json unreadable: {e} (run gen_numbers.py)")

# Q13 cases present in visuals file (pack-render proof manual, see audit log)
cases = CASES.read_text(encoding="utf-8")
for qid in ["9d25d4e0", "gpt4_4cd9eba1", "28dc39ac", "6456829e"]:
    check(f"Q13-case-{qid}", qid in cases)

print()
print("RESULT:", "FAIL " + ",".join(failures) if failures else "PASS")
sys.exit(1 if failures else 0)
