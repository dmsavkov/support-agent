"""Abstention reconciliation: ONE definition, published qid lists. 0 LLM calls.

Over-answer = the model's parsed answer is NOT an abstention (it answered
substantively where 'insufficient information' is correct). Abstention detect:
predicted_answer contains 'don\'t have enough information' (the prompt's exact
refusal string, case-insensitive) OR answer=='' handled as abstained=False?
We report both: abstained_by_string and correct flag, and define over-answer
strictly by the string rule, matching the stage checks' intent. Pools:
PRIOR = reused runs from p3-abs.json; safe11 = intersection of _abs qids
present in ALL prior arm runs (this reproduces the 'safe' idea transparently);
ALLABS = union. WRAP = remain12 runs (CUR x2, TEMP partial).
Run: python audit/recompute/abstention_reconcile.py
"""
import glob, json
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ABSTAIN = "don't have enough information"

def rows(run):
    ps = sorted(glob.glob(str(ROOT / 'results/lme' / run / '*' / 'predictions.jsonl')))
    if not ps:
        return {}
    out = {}
    for l in open(ps[-1], encoding='utf-8'):
        if l.strip():
            r = json.loads(l)
            out[r['question_id']] = r
    return out

def is_abs(q):
    return q.endswith('_abs')

def over(r):
    # predictions carry an explicit abstained flag (parsed answer == refusal string)
    if 'abstained' in r:
        return not bool(r['abstained'])
    txt = str(r.get('answer', '')).lower()
    return ABSTAIN not in txt

# inspect fields once
sample = next(iter(rows('S14-NEM-CUR__union61_A72__rep1').values()))
print('prediction fields:', sorted(sample.keys()))

prior = json.loads((ROOT / 'spec/stages/s16-presentation/checks/p3-abs.json').read_text(encoding='utf-8'))
arms = {}
for arm, runids in prior['reused_run_ids'].items():
    per_q = defaultdict(list)
    for rid in runids:
        for q, r in rows(rid).items():
            if is_abs(q):
                per_q[q].append(1 if over(r) else 0)
    arms[arm] = {q: sum(v) / len(v) for q, v in per_q.items()}  # mean over reps present

allq = sorted(set().union(*[set(a) for a in arms.values()]))
safeq = sorted(set.intersection(*[set(a) for a in arms.values()]))
print(f'PRIOR union _abs qids: {len(allq)}  safe(intersection all arms): {len(safeq)}')
print('safe qids:', safeq)
for arm in ['CUR', 'TEMP', 'SCRATCH', 'FREECOT']:
    for name, qs in [('safe', safeq), ('union', allq)]:
        m = sum(arms[arm][q] for q in qs)
        print(f'{arm:8s} {name:5s} n={len(qs)} sum_over={m:.1f} delta_vs_CUR={m - sum(arms["CUR"][q] for q in qs):+.1f}')

print('\nWRAP remain12:')
wrap_runs = {'CUR': ['S14-NEM-CURabs12__s16_abs_remain12__rep1', 'S14-NEM-CURabs12__s16_abs_remain12__rep2'],
             'TEMP': ['S14-NEM-TEMPabs12__s16_abs_remain12__rep1']}
for arm, rids in wrap_runs.items():
    for rid in rids:
        rr = rows(rid)
        qs = [q for q in rr if is_abs(q)]
        print(f'{rid}: n_abs_rows={len(qs)} over={sum(1 for q in qs if over(rr[q]))} correct={sum(1 for q in qs if str(rr[q].get("correct")).lower()=="true")}')

# ledger missing runs: predictions dirs not in ledger run_ids
led = json.loads((ROOT / 'spec/stages/s14-closeout/findings-ledger.json').read_text(encoding='utf-8'))
print('ledger top keys:', list(led.keys()) if isinstance(led, dict) else type(led))
rows_led = led.get('runs', led) if isinstance(led, dict) else led
if isinstance(rows_led, dict):
    # maybe {'runs': [...]} nested one more level
    for k, v in rows_led.items():
        if isinstance(v, list) and v and isinstance(v[0], dict):
            rows_led = v
            print('using ledger list at key:', k)
            break
ids = set()
if isinstance(rows_led, list):
    ids = {r.get('run_id') or r.get('id') for r in rows_led}
print('\nledger rows:', len(rows_led), 'ids sample:', sorted(x for x in ids if x)[:3])
missing = []
for p in sorted((ROOT / 'results/lme').glob('*/*')):
    if p.is_dir() and (p / 'predictions.jsonl').exists():
        fam = p.parent.name
        if fam not in ids and not any(fam == i or fam.startswith(str(i)) for i in ids if i):
            missing.append(str(p.relative_to(ROOT)))
print('prediction dirs whose family not obviously in ledger ids:', len(missing))
for m in missing[:40]:
    print(' ', m)
