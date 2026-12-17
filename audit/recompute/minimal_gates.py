"""Minimal post-execution validity gates (0 LLM calls).

Checks the LATEST rendered pack per family for empty session bodies.
Historical pre-fix packs (20261210/20261211 gold_fill/dose/factorial) remain
invalid for scoring; rebuilt packs (20261217_1008...) pass the render gate.
Exit code 1 if any BLOCKING gate fails for the latest packs listed in PACKS.
"""
from __future__ import annotations
import glob, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

PACKS = [
    ("s14 method A72", "results/lme/S14-PACK-A72-M__union61/*/prompts.md"),
    ("s14 gold-only", "results/lme/S14-PACK-A75-M__union61-gold/*/prompts.md"),
    ("s15 gold_fill", "results/lme/S15-PACK-A72-M__union61_A72_gold_fill/*/prompts.md"),
    ("s16 dose0", "results/lme/S16-PACK-A72-M__union61_dose0_random/*/prompts.md"),
    ("s16 pres_first_random", "results/lme/S16-PACK-A72-M__union61_pres_first_random/*/prompts.md"),
    ("s16 pres_last_random", "results/lme/S16-PACK-A72-M__union61_pres_last_random/*/prompts.md"),
    ("s16 A72 chrono reorder", "results/lme/S16-PACK-A72-M__union61_a72_chrono/*/prompts.md"),
]

def audit_prompts(path: Path):
    t = path.read_text(encoding='utf-8', errors='replace')
    parts = re.split(r'\n## (?=[0-9a-z_]+)', t)
    total = empty = 0
    examples = []
    for part in parts:
        m = re.search(r'<memory>(.*?)</memory>', part, re.S)
        body = m.group(1) if m else part
        segs = re.split(r'(\[id=[^\]]+\])', body)
        for i in range(1, len(segs), 2):
            total += 1
            content = segs[i+1].strip() if i+1 < len(segs) else ''
            if len(content) < 20:
                empty += 1
                if len(examples) < 3:
                    examples.append(segs[i])
    return total, empty, examples

def gold_low_index_count(pred_path: Path):
    rows = [json.loads(l) for l in pred_path.read_text(encoding='utf-8').splitlines() if l.strip()]
    affected = 0
    for r in rows:
        hist = r.get('history_session_ids') or []
        idx = {orig: i for i, orig in enumerate(hist)}
        if any(e in idx and idx[e] < 100 for e in (r.get('evidence_ids') or [])):
            affected += 1
    return affected

def main() -> int:
    print('# Minimal validity gates — rendered packs')
    print()
    print('| Pack | Sessions | Empty bodies | Questions with gold idx<100 | Gate |')
    print('|---|---:|---:|---:|---|')
    failures = 0
    for label, pat in PACKS:
        paths = sorted(glob.glob(str(ROOT / pat)))
        if not paths:
            print(f'| {label} | not found | not found | not found | FAIL |')
            failures += 1
            continue
        p = Path(paths[-1])  # latest rebuilt pack per family
        total, empty, ex = audit_prompts(p)
        pred = p.with_name('predictions.jsonl')
        low = gold_low_index_count(pred) if pred.exists() else 'not found'
        gate = 'PASS' if empty == 0 else 'FAIL'
        if empty:
            failures += 1
        print(f'| {label} | {total} | {empty} | {low} | {gate} examples={ex} |')
    print()
    if failures:
        print(f'RESULT: FAIL ({failures} blocking pack gate(s))')
        return 1
    print('RESULT: PASS')
    return 0

if __name__ == '__main__':
    sys.exit(main())
