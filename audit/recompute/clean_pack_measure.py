"""Measure pack tiers from tracked files. 0 LLM calls.

Tiers: T0 story (newcomer reading path), T1 evidence (verify any number),
T2 frozen history / derivable (provenance, superseded, exact duplicates).
Run: python audit/recompute/clean_pack_measure.py
"""
import hashlib, subprocess
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
files = subprocess.check_output(
    ['git', 'ls-files', 'audit', 'analysis', 'paper', 'spec/stages'],
    text=True, cwd=ROOT).splitlines()

TIER0 = {
    'audit/START-HERE-newcomer.md', 'audit/CLEAN-PACK.md', 'audit/TOTAL-PACK-INDEX.md',
    'audit/master-stress-table.md', 'audit/registry.md',
    'audit/registry-insights.csv', 'audit/registry-artifacts.csv',
    'paper/draft-v1.md', 'paper/data/numbers.json', 'paper/refs.bib',
    'paper/data/citations-registry.csv', 'audit/00-summary.md',
}

def tier(f):
    if f in TIER0:
        return 'T0 story (read)'
    if (f.startswith(('audit/claims/', 'audit/recompute/'))
            or f in ('audit/evidence-inventory.md', 'audit/method-results-inventory.csv',
                     'audit/configuration-inventory.csv', 'audit/evidence-index.csv',
                     'audit/minimal-audit-gates.md', 'audit/s15-s16-review.md',
                     'audit/post-s16-addendum.md')
            or f == 'spec/stages/s14-closeout/findings-ledger.json'
            or f.startswith(('spec/stages/s16-presentation/checks/p2-controls-fixed',
                             'spec/stages/s16-presentation/checks/p3-',
                             'spec/stages/s16-presentation/checks/p4-reasoning',
                             'analysis/results_inventory/', 'analysis/judge_validity/',
                             'paper/figures/', 'paper/scripts/'))
            or f == 'analysis/repo-report.md'):
        return 'T1 evidence (verify)'
    return 'T2 frozen history / derivable'

agg = defaultdict(lambda: [0, 0])
for f in files:
    p = ROOT / f
    t = tier(f)
    agg[t][0] += 1
    agg[t][1] += p.stat().st_size if p.exists() else 0
tot = sum(s for _, s in agg.values())
for t, (n, s) in sorted(agg.items()):
    print(f'{t}: {n} files ({n/len(files):.1%}), {s/1e6:.2f} MB ({s/tot:.1%})')
print(f'TOTAL: {len(files)} files, {tot/1e6:.1f} MB')

hashes = defaultdict(list)
for f in files:
    p = ROOT / f
    if p.exists():
        hashes[hashlib.sha256(p.read_bytes()).hexdigest()].append(f)
dups = [(h, fs) for h, fs in hashes.items() if len(fs) > 1]
print(f'exact-duplicate groups: {len(dups)}')
for _, fs in dups:
    if 'leaderboard' in fs[0]:
        print(' headline duplicate:', fs)
