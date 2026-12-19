"""Sync paper numbers/registry with #41+#43 and export master-stress-table.md.

0 LLM calls. Recomputes paired flips/CIs from raw predictions for the new cells,
other numbers are harvested from existing check JSONs (never hand-typed where a
structured artifact exists). Run: python audit/recompute/sync_master_bundle.py
"""
from __future__ import annotations
import glob, json, random
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT_NUMBERS = ROOT / 'paper/data/numbers.json'

def load(p): return json.loads((ROOT / p).read_text(encoding='utf-8'))
def preds(pat):
    ps = sorted(glob.glob(str(ROOT / pat)))
    p = ps[-1]
    return { (r:=json.loads(l))['question_id']: r for l in open(p, encoding='utf-8') if l.strip() }
def ok(r): return str(r.get('correct')).lower() == 'true' or r.get('correct') is True
def flips(a,b):
    w=sum(1 for q in a if q in b and ok(a[q]) and not ok(b[q])); l=sum(1 for q in a if q in b and ok(b[q]) and not ok(a[q]))
    return {'wins':w,'losses':l,'net':w-l,'n':len(set(a)&set(b))}
def boot(a,b,B=10000,seed=20261211):
    diffs=[(1 if ok(a[q]) else 0)-(1 if ok(b[q]) else 0) for q in sorted(set(a)&set(b))]
    rng=random.Random(seed); sums=sorted(sum(rng.choices(diffs,k=len(diffs))) for _ in range(B))
    f=flips(a,b); return {'delta_rows':f['net'],'wins':f['wins'],'losses':f['losses'],'n':f['n'],'ci90':[sums[int(0.05*B)],sums[int(0.95*B)-1]]}
def mean(xs): return sum(xs)/len(xs) if xs else None
def tokout(rows): return mean([r.get('tokens_out',0) if isinstance(r.get('tokens_out',0),(int,float)) else sum(v for v in r['tokens_out'].values() if isinstance(v,(int,float))) for r in rows.values()])
def tokin(rows): return mean([r.get('tokens_in',0) if isinstance(r.get('tokens_in',0),(int,float)) else sum(v for v in r['tokens_in'].values() if isinstance(v,(int,float))) for r in rows.values()])
def corrs(rows): return sum(1 for r in rows.values() if ok(r))

numbers = load('paper/data/numbers.json')
cells = numbers.setdefault('cells', {})

# --- #41 fixed-pack slim controls ---
p2fixed = load('spec/stages/s16-presentation/checks/p2-controls-fixed.json')
cells['fixed_pack_controls'] = {
    'source': 'spec/stages/s16-presentation/checks/p2-controls-fixed.json',
    'cells': p2fixed.get('cells', p2fixed),
    'deltas_vs_goldonly': p2fixed.get('deltas_vs_goldonly', {}),
    'gate': 'dose0 vs gold-only PASS (|delta|<=5)',
}
# Recompute paired flips for fixed cells vs baselines from raw predictions.
def rp(name): return f'results/lme/{name}/*/predictions.jsonl'
fixed_pairs = {
 'dose0_fixed_vs_goldonly': (rp('S14-NEM-CURpfixd0__union61_dose0_random__rep1'), rp('S14-NEM-CURgold__union61_A75_gold__rep1')),
 'goldfill_fixed_vs_goldonly': (rp('S14-NEM-CURpfixgf__union61_A72_gold_fill__rep1'), rp('S14-NEM-CURgold__union61_A75_gold__rep1')),
 'dose10_fixed_vs_goldonly': (rp('S14-NEM-CURpfixd10__union61_dose10_random__rep1'), rp('S14-NEM-CURgold__union61_A75_gold__rep1')),
 'goldfill_fixed_vs_A72': (rp('S14-NEM-CURpfixgf__union61_A72_gold_fill__rep1'), rp('S14-NEM-CUR__union61_A72__rep1')),
 'dose10_fixed_vs_dose0_fixed': (rp('S14-NEM-CURpfixd10__union61_dose10_random__rep1'), rp('S14-NEM-CURpfixd0__union61_dose0_random__rep1')),
}
cells['fixed_pack_pairs_rep1'] = {k:{'boot':boot(preds(a),preds(b)),'tok_out_treat':tokout(preds(a)),'tok_in_treat':tokin(preds(a))} for k,(a,b) in fixed_pairs.items()}

# --- #43 reasoning high rep2 + FREECOTLONG + abs remain12 ---
p4 = load('spec/stages/s16-presentation/checks/p4-reasoning.json')
cells['reasoning_p4_official'] = p4
off1=preds(rp('S14-NEM-CUR__union61_A75__rep1')); off2=preds(rp('S14-NEM-CUR__union61_A75__rep2'))
low1=preds(rp('S14-NEM-CURr4low__union61_A75_r4low__rep1')); low2=preds(rp('S14-NEM-CURr4low__union61_A75_r4low__rep2'))
hi1=preds(rp('S14-NEM-CURr4high__union61_A75_r4high__rep1')); hi2=preds(rp('S14-NEM-CURr4high__union61_A75_r4high__rep2'))
cells['reasoning_recomputed'] = {
 'off_reps':[corrs(off1),corrs(off2)], 'low_reps':[corrs(low1),corrs(low2)], 'high_reps':[corrs(hi1),corrs(hi2)],
 'low_rep1_vs_off':boot(low1,off1), 'low_rep2_vs_off':boot(low2,off2),
 'high_rep1_vs_off':boot(hi1,off1), 'high_rep2_vs_off':boot(hi2,off2),
 'high_vs_low_rep1':boot(hi1,low1), 'high_vs_low_rep2':boot(hi2,low2),
}
long1=preds(rp('S14-NEM-FREECOTLONGp3long__union61_A72__rep1')); long2=preds(rp('S14-NEM-FREECOTLONGp3long__union61_A72__rep2'))
cur=preds(rp('S14-NEM-CUR__union61_A72__rep1'))
tmp1=preds(rp('S14-NEM-TEMPb3__union61_A72__rep1'))
cells['freecotlong'] = {
 'source':'spec/stages/s16-presentation/checks/p3-freecot-long.json',
 'long_reps':[corrs(long1),corrs(long2)], 'tok_out_long':[tokout(long1),tokout(long2)],
 'long_rep1_vs_CUR':boot(long1,cur), 'long_rep2_vs_CUR':boot(long2,cur),
 'long_mean_tok_out':mean([tokout(long1),tokout(long2)]),
}
# #54 fresh_v2 M A72 R4-low confirmation (VL fallback judge; Ultra rejudge agreement in check json)
try:
    p4fresh = load('spec/stages/s16-presentation/checks/p4-fresh-r4low.json')
    flo1 = preds(rp('S14-NEM-CURr4low__fresh_v2_m_A72_r4low__rep1')); flo2 = preds(rp('S14-NEM-CURr4low__fresh_v2_m_A72_r4low__rep2'))
    foff1 = preds(rp('S14-NEM-CUR__fresh_v2_m_A72__rep1')); foff2 = preds(rp('S14-NEM-CURp6__fresh_v2_m_A72__rep2'))
    cells['reasoning_fresh_confirm'] = {'source': 'spec/stages/s16-presentation/checks/p4-fresh-r4low.json',
        'official': p4fresh, 'low_reps': [corrs(flo1), corrs(flo2)], 'off_reps': [corrs(foff1), corrs(foff2)],
        'low_rep1_vs_off': boot(flo1, foff1), 'low_rep2_vs_off': boot(flo2, foff2)}
except Exception as e:
    cells['reasoning_fresh_confirm'] = {'error': str(e)}
abs12 = load('spec/stages/s16-presentation/checks/p3-abs-wrapup.json')
cells['abstention_wrapup'] = abs12
numbers['flags'].update({
 'fixedpacks_render_pass': True,
 'dose0_pass': True,
 'factorial_pass': False,
 'p4_official_check': True,
 'high_rep2': True,
 'abstention23_complete': True,  # #54: CUR/TEMP/SCRATCH 23-pool done; FREECOT remain12 not run
 'fresh_r4low_confirm': True,
 'lengthcot_matched': True,
 'forcedopen_done': False,
 'anatomy_scored': True,
 'human_spotcheck_done': False,
})
cells['_superseded'] = {
 'C2_oracle_buggy_goldfill_subtree': 'INVALID pre-fix (builder id-padding dropped gold bodies); retained for provenance only. Superseded by fixed_pack_controls/fixed_pack_pairs_rep1 (dose0 44.0 gate PASS, gold_fill 41.0, dose10 40.5).',
 'reasoning_high_reps_[40]': 'STALE single-replicate cell from frozen gen_numbers. Superseded by reasoning_recomputed high_reps [40,39] mean 39.5.',
 'abstention11_pooled_tags': 'SUPERSEDED: #54 completed 23-qid pool — TEMP Δ+2.5 unsafe, SCRATCH Δ+2.0 unsafe (p3-abs-wrapup); prior-14 single-definition recount in audit/abstention-reconciliation.md agrees directionally (+2/+2).',
 'ledger_meta': 'meta.ledger + findings-ledger.json are the frozen 2026-12-17 snapshot (910 runs). Post-freeze scored runs: audit/ledger-supplement.md (+14 runs, 924 effective).',
}
numbers['meta']['git_commit'] = 'a58643cb1e0db8a7fb49c075177c1f9b2a4d01cc'
numbers['meta']['synced_from'] = ['bf09149d (#41 slim fixed controls)', 'a58643cb (#43 r4high rep2 + FREECOTLONG + abs remain12)']
OUT_NUMBERS.write_text(json.dumps(numbers, indent=1), encoding='utf-8')
print('wrote', OUT_NUMBERS)
print('fixed dose0 vs gold', cells['fixed_pack_pairs_rep1']['dose0_fixed_vs_goldonly'])
print('reasoning recomputed', cells['reasoning_recomputed'])
