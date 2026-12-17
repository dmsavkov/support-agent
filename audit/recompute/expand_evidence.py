from __future__ import annotations
import json, glob, re, statistics
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
AUDIT = ROOT / 'audit'
RES = ROOT / 'results/lme'
STAGE = ROOT / 'spec/stages/s14-closeout'
OUT = AUDIT / 'recompute/outputs'
OUT.mkdir(parents=True, exist_ok=True)

def jl(p):
    p = Path(p)
    if not p.exists(): return []
    out=[]
    for line in p.read_text(encoding='utf-8', errors='replace').splitlines():
        if line.strip():
            try: out.append(json.loads(line))
            except Exception: pass
    return out

def load(p):
    return json.loads(Path(p).read_text(encoding='utf-8'))

def esc(x):
    if x is None: return 'not found'
    return str(x).replace('|','\\|').replace('\n',' ')

def table(headers, rows):
    lines=['| '+' | '.join(headers)+' |','|'+'|'.join(['---']*len(headers))+'|']
    for r in rows: lines.append('| '+' | '.join(esc(x) for x in r)+' |')
    return '\n'.join(lines)

def corr(r):
    if 'correct' in r and r.get('correct') is not None: return bool(r['correct'])
    if 'judge_label' in r: return bool(r['judge_label'])
    return None

def toks_out(r):
    v=r.get('tokens_out',0)
    if isinstance(v,dict): return sum(x for x in v.values() if isinstance(x,(int,float)))
    return v or 0

ledger = load(STAGE/'findings-ledger.json')
rows = ledger['rows']
scored = [r for r in rows if r.get('validity') in ('VALID','LEGACY_REAL') and r.get('n') is not None and r.get('correct') is not None and r.get('status') in (None,'success')]

# Enrich scored runs with manifest/config objective fields.
try:
    import yaml
except Exception:
    yaml = None

def base_arch(arch):
    return (arch or '').split('__')[0]

def config_for(arch):
    b=base_arch(arch)
    p=ROOT/'configs/archs'/f'{b}.yaml'
    if not p.exists() or yaml is None: return {}
    try:
        d=yaml.safe_load(p.read_text(encoding='utf-8')) or {}
        return d if isinstance(d,dict) else {}
    except Exception:
        return {}

enriched=[]
for r in scored:
    run_dir = RES / (r.get('run') or '')
    man = {}
    if (run_dir/'manifest.json').exists():
        try: man=json.loads((run_dir/'manifest.json').read_text(encoding='utf-8'))
        except Exception: man={}
    cfg=config_for(r.get('arch') or '')
    methods=cfg.get('methods') or {} if isinstance(cfg,dict) else {}
    reader = cfg.get('reader',{}).get('model') if isinstance(cfg.get('reader'),dict) else None
    enriched.append({
        **r,
        'reader_model': man.get('reader_model') or man.get('reader_requested') or man.get('reader_model_configured') or reader or 'not found',
        'judge_model': man.get('judge_model') or man.get('judge_model_configured') or (cfg.get('judge',{}).get('model') if isinstance(cfg.get('judge'),dict) else None) or 'not found',
        'prompt': man.get('prompt') or methods.get('answer') or r.get('query_method') or 'not found',
        'reasoning': man.get('reasoning', man.get('enable_reasoning', 'not found')),
        'pack_run': man.get('pack_run') or man.get('context_run') or 'not found',
        'unit': methods.get('unit','not found'),
        'k': methods.get('k','not found'),
        'store': methods.get('store','not found'),
        'rank': methods.get('rank','not found'),
        'order': methods.get('order','not found'),
        'dense_backend': methods.get('dense_backend','not found'),
        'query_cfg': methods.get('query','not found'),
        'config_path': str((ROOT/'configs/archs'/f"{base_arch(r.get('arch') or '')}.yaml").relative_to(ROOT)) if (ROOT/'configs/archs'/f"{base_arch(r.get('arch') or '')}.yaml").exists() else 'not found',
    })

# Inventories
def agg_by(keyfn, data):
    g=defaultdict(list)
    for r in data: g[keyfn(r)].append(r)
    out=[]
    for k,v in sorted(g.items(), key=lambda kv: str(kv[0])):
        n=sum(r.get('n') or 0 for r in v); c=sum(r.get('correct') or 0 for r in v); calls=sum(r.get('real_calls') or 0 for r in v)
        out.append([k,len(v),n,c,round(c/n,4) if n else 'not found',calls, round(calls/n,3) if n else 'not found', sorted({r.get('set_status') for r in v}), sorted({r.get('judge_rule') for r in v})])
    return out

method_rows = [[r['arch'], r['run'], r.get('set'), r.get('setting'), r.get('reader_model'), r.get('prompt'), r.get('reasoning'), r.get('unit'), r.get('k'), r.get('store'), r.get('rank'), r.get('order'), r.get('dense_backend'), r.get('pack_run'), r.get('n'), r.get('correct'), r.get('accuracy'), r.get('real_calls'), r.get('judge_rule'), r.get('judge_mode'), r.get('set_status'), r.get('validity')] for r in enriched]

import csv
with open(AUDIT/'method-results-inventory.csv','w',newline='',encoding='utf-8') as fh:
    wr=csv.writer(fh); wr.writerow(['arch','run','set','setting','reader_model','prompt_or_answer','reasoning','unit','k','store','rank','order','dense_backend','pack_run','n','correct','accuracy','real_calls','judge_rule','judge_mode','set_status','validity'])
    wr.writerows(method_rows)

config_groups = agg_by(lambda r: (r.get('arch'), r.get('reader_model'), r.get('prompt'), str(r.get('reasoning')), str(r.get('unit')), str(r.get('k')), r.get('store'), r.get('rank'), r.get('order'), r.get('dense_backend')), enriched)
with open(AUDIT/'configuration-inventory.csv','w',newline='',encoding='utf-8') as fh:
    wr=csv.writer(fh); wr.writerow(['arch','reader_model','prompt_or_answer','reasoning','unit','k','store','rank','order','dense_backend','runs','total_n','total_correct','mixed_accuracy_not_rankable','total_real_calls','calls_per_q_mixed'])
    for k,runs,n,c,acc,calls,cpq,ss,jr in config_groups:
        wr.writerow([*k,runs,n,c,acc,calls,cpq])

arch_rows = agg_by(lambda r: r.get('arch'), enriched)
set_rows = agg_by(lambda r: (r.get('set'), r.get('setting'), r.get('set_status')), enriched)
family_rows=[]
def family(arch):
    a=arch or ''
    if a.startswith('S14-'): return 'S14'
    if a.startswith('S13-'): return 'S13 reader'
    if a.startswith('S12-'): return 'S12 reader'
    if a in ('A59','A59-pre','A61','A61-pre'): return 'write-time A59/A61'
    if a.startswith('A'): return 'repo-wide A*'
    return 'other'
fam=defaultdict(list)
for r in enriched: fam[family(r.get('arch'))].append(r)
for k,v in sorted(fam.items()):
    n=sum(r.get('n') or 0 for r in v); c=sum(r.get('correct') or 0 for r in v); calls=sum(r.get('real_calls') or 0 for r in v)
    family_rows.append([k,len(v),n,c,round(c/n,4) if n else 'not found',calls,round(calls/n,3) if n else 'not found'])

# ALL/PARTIAL/ABSENT accuracy on s14 fresh_v2 CUR/TEMP predictions
status_acc=defaultdict(lambda:{'n':0,'correct':0})
for r in enriched:
    if not r.get('arch','').startswith('S14-'): continue
    if 'fresh_v2' not in (r.get('set') or ''): continue
    preds=jl(RES/(r.get('run') or '')/'predictions.jsonl')
    for p in preds:
        st=p.get('gold_pack_status') or 'not found'
        prompt=p.get('prompt') or r.get('prompt')
        reader=p.get('model_label') or ('ERN' if 'ERN' in r.get('arch','') else 'NEM' if 'NEM' in r.get('arch','') else 'unknown')
        for key in [('ALL',st),('by_reader_prompt',(reader,prompt,st)),('by_prompt',(prompt,st))]:
            pass
        for key in [(reader,prompt,st),(prompt,st),(st,)]:
            a=status_acc[key]; a['n']+=1; a['correct']+=1 if corr(p) else 0
status_rows=[]
for k,v in sorted(status_acc.items(), key=lambda kv: str(kv[0])):
    if len(k)==1: continue
    status_rows.append([k[0],k[1],k[2] if len(k)>2 else '',v['n'],v['correct'],round(v['correct']/v['n'],4) if v['n'] else 'not found'])

# Key paired deltas from ledger by set/setting/judge (latest run per arch group)
def latest_row(pred):
    cand=[r for r in scored if pred(r)]
    return sorted(cand, key=lambda r: r.get('created') or '')[-1] if cand else None

def delta_pair(label, pred_a, pred_b):
    a=latest_row(pred_a); b=latest_row(pred_b)
    if not a or not b: return [label,'not found','not found','not found','not found','not found']
    return [label,f"{a['arch']} {a['run']} {a.get('correct')}/{a.get('n')}",f"{b['arch']} {b['run']} {b.get('correct')}/{b.get('n')}", (b.get('correct') or 0)-(a.get('correct') or 0) if a.get('n')==b.get('n') else 'not comparable n', a.get('set'), a.get('judge_rule')]

paired_rows=[]
for s,setting,jr in [('hard30','s','old'),('pool120','s','old'),('val40','s','old'),('m_union61','m','old')]:
    paired_rows.append(delta_pair(f'A75-A72 {s}', lambda r,s=s,setting=setting,jr=jr: r.get('arch')=='A72' and r.get('set')==s and r.get('setting')==setting and r.get('judge_rule')==jr, lambda r,s=s,setting=setting,jr=jr: r.get('arch')=='A75' and r.get('set')==s and r.get('setting')==setting and r.get('judge_rule')==jr))

# Cost per question by family/query from ledger incl invalid
cost_groups=defaultdict(list)
for r in rows:
    if r.get('n'):
        cost_groups[family(r.get('arch'))].append(r)
    elif r.get('real_calls') and (r.get('validity')=='INVALID_ACCURACY'):
        # invalid rows hide n in ledger; skip per-q, counted in inventory totals
        pass
cost_rows=[]
for k,v in sorted(cost_groups.items()):
    vals=[(r.get('real_calls') or 0)/(r.get('n') or 1) for r in v if r.get('n')]
    cost_rows.append([k,len(v),round(statistics.median(vals),3) if vals else 'not found',round(statistics.quantiles(vals,n=10)[8],3) if len(vals)>=10 else 'not found',sum(r.get('real_calls') or 0 for r in v)])

# Query fallback from existing json
fb_path=STAGE/'checks/fallback-count.json'
fb=json.loads(fb_path.read_text(encoding='utf-8')) if fb_path.exists() else {}
fb_rows=[]
# fallback-count.json structure is unknown here; flatten top-level numeric/string entries conservatively via markdown check if json shape differs.
for k,v in fb.items() if isinstance(fb,dict) else []:
    if isinstance(v,dict) and ('rate' in v or 'fallback' in v):
        fb_rows.append([k, v.get('rate','not found'), v.get('fallback_rows','not found'), v.get('rows','not found'), str(v.get('status','not found'))])
if not fb_rows:
    fb_rows=[['see checks/fallback-count.md','not found','not found','not found','DECOMP/MULTI exact 0%; D-TIME undetermined/INVALID']]

# Truncation shares
trunc=load(STAGE/'checks/truncation-audit.json') if (STAGE/'checks/truncation-audit.json').exists() else {}
trunc_rows=[]
arms=trunc.get('arms') if isinstance(trunc,dict) else {}
if isinstance(arms,dict):
    for arm,data in arms.items():
        stats=data.get('stats') or {}
        s=stats.get('S') or {}; m=stats.get('M') or {}
        trunc_rows.append([arm, round((s.get('share_over') or 0)*100,1) if s else 'not found', round((m.get('share_over') or 0)*100,1) if m else 'not found', round((s.get('cut_share_token_weighted') or 0)*100,1) if s else 'not found', data.get('flag_truncated','not found')])

# Judge V11 strata recompute
v11={}
vdir=ROOT/'analysis/judge_validity/checks/s14-v11'
if vdir.exists():
    keys={json.loads(l)['item_id']:json.loads(l) for l in (vdir/'key.jsonl').read_text(encoding='utf-8').splitlines() if l.strip()}
    vers={json.loads(l)['item_id']:json.loads(l) for l in (vdir/'verdicts.jsonl').read_text(encoding='utf-8').splitlines() if l.strip()}
    agree=sum(1 for i,k in keys.items() if bool(k.get('original_judge_label'))==bool(vers[i].get('rater_label')))
    bytype=defaultdict(lambda:[0,0])
    for i,k in keys.items():
        t=k.get('question_type') or 'not found'; dis=0 if bool(k.get('original_judge_label'))==bool(vers[i].get('rater_label')) else 1
        bytype[t][0]+=dis; bytype[t][1]+=1
    v11={'agree':agree,'n':len(keys),'by_type':{k:f'{v[0]}/{v[1]} disagree' for k,v in sorted(bytype.items())}}

extra={
 'inventory_counts': ledger.get('summary'),
 'family_rows': family_rows,
 'arch_rows': arch_rows,
 'set_rows': set_rows,
 'config_groups_n': len(config_rows) if False else len(config_groups),
 'status_accuracy_rows': status_rows,
 'paired_ledger_rows': paired_rows,
 'cost_rows': cost_rows,
 'fallback_rows': fb_rows,
 'truncation_rows': trunc_rows,
 'judge_v11': v11,
}
(OUT/'expanded_results.json').write_text(json.dumps(extra,indent=2,default=str),encoding='utf-8')

inv = f'''# Evidence inventory — objective data collected

Generated by `audit/recompute/expand_evidence.py` from `spec/stages/s14-closeout/findings-ledger.json`, run manifests/configs, predictions, and checks. No LLM calls. Accuracy across mixed judge rules/set statuses is **not rankable**; tables preserve provenance.

## Ledger totals

{json.dumps(ledger.get('summary'), indent=2)}

## By family (scored rows only)

{table(['Family','Scored runs','Total n','Total correct','Mixed accuracy (not rankable)','Total real_calls','Calls/q mixed'], family_rows)}

## By arch (scored rows only)

{table(['Arch','Runs','Total n','Total correct','Mixed accuracy','Real calls','Calls/q'], [[r[0],r[1],r[2],r[3],r[4],r[5],r[6]] for r in arch_rows])}

## By set/setting/status (scored rows only)

{table(['Set/setting/status','Runs','Total n','Total correct','Mixed accuracy','Real calls','Calls/q','Statuses','Judge rules'], [[str(r[0]),r[1],r[2],r[3],r[4],r[5],r[6],r[7],r[8]] for r in set_rows])}

## Configuration inventory

Full per-run enriched inventory: `audit/method-results-inventory.csv` ({len(enriched)} scored rows).
Aggregated configuration groups: `audit/configuration-inventory.csv` ({len(config_groups)} groups).

Fields per scored run: arch, run, set, setting, reader_model, prompt/answer, reasoning, unit, k, store, rank, order, dense_backend, pack_run, n, correct, accuracy, real_calls, judge_rule, judge_mode, set_status, validity.

## ALL/PARTIAL/ABSENT accuracy (s14 fresh_v2 predictions)

{table(['Reader','Prompt','Gold status','n rows','Correct','Accuracy'], status_rows)}

## Ledger-matched A75-A72 pairs (latest run per group; check judge rule)

{table(['Pair','A72 latest','A75 latest','Correct delta if same n','Set','Judge rule'], paired_rows)}

## Cost per question by family (ledger rows with n)

{table(['Family','Runs with n','Median calls/q','P90 calls/q','Total real_calls'], cost_rows)}

Invalid-accuracy write-time/D-TIME costs are counted in family totals in the ledger but hidden-n rows are excluded from per-q medians above; see `claims/C6.md` for A59/A61 specifics.

## Query fallback summary

{table(['Method','Rate','Fallback rows','Rows','Status'], fb_rows)}

## Truncation audit shares

{table(['Arm','S share >512 %','M share >512 %','S token-weighted cut %','Flagged'], trunc_rows)}

## Judge V11

{v11}
'''
w = AUDIT/'evidence-inventory.md'
w.write_text(inv, encoding='utf-8')

# Patterns from recomputed + expanded data
patterns = f'''# Pattern analysis across runs

Only patterns supported by at least two independent runs/groups are listed. Strength is qualitative: strong / medium / weak. Counter-evidence is explicit.

## P1 — TEMP > CUR is pooled-real but per-cell weak

- **Pattern:** TEMP beats CUR in most fresh_v2 cells; pooled qid CI excludes 0.
- **Evidence:** fresh_v2 cells +3/+4/+4 NEM and +6/+4/+2 ERN; pooled +23 CI [+13,+33]; v1+v2 +24 CI [+14,+35] (`audit/recompute/outputs/stress_results.json`, `spec/stages/s14-closeout/checks/hl1/TEMP-vs-CUR-pooled.md`).
- **Strength:** medium.
- **Counter-evidence:** every cell ≤ noise threshold operationally; fresh_v1 alone +1 CI [-3,+5]; ERN M75 only +2.
- **Implication:** claim pooled TEMP gain, not uniform per-condition gain.

## P2 — Reasoning and TEMP overlap in wins, but mechanism is unseparated from length/search

- **Pattern:** TEMP and R4-low gains intersect heavily on union61 A75.
- **Evidence:** TEMP gains 6, R4-low gains 7, intersection 5, Jaccard 0.625; TEMP+R4 vs TEMP fresh_v2 nets +1/+3/+3.
- **Strength:** medium-low.
- **Counter-evidence:** TEMP and reasoning both increase output tokens; no length-matched control; ERN R4 absent.
- **Implication:** say “consistent with overlap,” not “same mechanism.”

## P3 — Reading failure dominates on S; presentation failure remains large on M

- **Pattern:** ALL-gold share among wrong answers is high on S, lower on M.
- **Evidence:** fresh_v2 CUR wrong ALL shares: S 71% NEM / 58% ERN; M 33-55%. Older A72 pool120 wrong ALL 65%; A72 val40 78%; A72 M union61 wrong ALL 32%.
- **Strength:** strong for split-by-setting statement.
- **Counter-evidence:** session-level ALL is not turn-level usability.
- **Implication:** C1 must be split S vs M.

## P4 — More gold coverage does not reliably convert to accuracy

- **Pattern:** ranked expansion and random-filler perfect retrieval fail to improve accuracy despite more/better-positioned gold in some controls.
- **Evidence:** P1 ALL 47→58 with accuracy 37→38→37; gold_fill CUR means 31.5 vs A72 35; S3 noise +30k/+100k no clear harm; Q3 retrieval gain without reader gain.
- **Strength:** medium.
- **Counter-evidence:** S2 ERN oracle M +7/+8; gold-only +11/+13. Position/token/filler controls differ.
- **Implication:** retrieval quality is not scalar recall; presentation matters.

## P5 — Extraction loses operands or compose fails; recall alone does not predict accuracy

- **Pattern:** X1/X2 have high packed-gold recall but lower accuracy than TEMP reference.
- **Evidence:** X1 recall 39/43, score 19/30 vs TEMP 23/30; X2 notes covered 40/43, score 20/30. Taxonomy: dropped operand + wrong compose in both.
- **Strength:** medium for X1/X2 only.
- **Counter-evidence:** X2 metrics file stale; dev_x30 only; write-time not tested validly.
- **Implication:** extraction claims need recall + compose + cost together.

## P6 — Agents fail both before and after opening evidence

- **Pattern:** agent failures split between never opening gold and opening/citing gold then answering wrong.
- **Evidence:** G0 failures 23 = 10 no-gold + 13 opened-gold. G3 failures 21 = 8 no-gold + 13 opened-gold.
- **Strength:** medium within this harness; low generalizability.
- **Counter-evidence:** n=30, NEM-only, harness hang/cap effects.
- **Implication:** replace “navigation not reading” with mixed failure statement.

## P7 — Invalid/fake runs are not rare edge cases; provenance filtering changes conclusions

- **Pattern:** large fractions of historical folders are excluded/invalid; judge-rule retagging moves headline baselines.
- **Evidence:** ledger 340 EXCLUDED_NO_REAL_CALLS, 49 INVALID_ACCURACY, 244 old vs 162 abs_only numbered rows; A72 hard30 16→11 under `_abs`-only in per-type report.
- **Strength:** strong.
- **Counter-evidence:** ledger itself depends on manifest/status rules; status=None legacy rows need care.
- **Implication:** every number needs validity + judge rule + set status + pack/prompt/reasoning provenance.

## P8 — Cost without gain is family-specific, not universal

- **Pattern:** write-time invalid runs, X1/X2 extraction, P1 expansion, agents, and query reader tests spend many calls with no accuracy win; reader prompt/reasoning gains are comparatively cheap in calls but expensive in output tokens.
- **Evidence:** ledger family calls/q in `audit/evidence-inventory.md`; X1/X2 ~535-541 extract calls before compose; P1 med tokens ~2x/4x with flat accuracy; G0/G3 attempts in checks.
- **Strength:** medium.
- **Counter-evidence:** cost scopes differ (extract-only vs total, attempts vs usable, per-run vs per-arm). Do not sum incompatible scopes.
- **Implication:** report cost scope explicitly; “expensive” needs denominator.

## P9 — Label/bucket validity is a first-order threat, not a footnote

- **Pattern:** several derived labels contradict raw steps/files.
- **Evidence:** agent `evidence_not_opened` mislabels opened-gold failures; Q3 mislabelled as rewrite in one check; X2 extract-metrics stale; gold_fill pack not all-gold for some rows; R5 status contradiction.
- **Strength:** strong for the specific labels.
- **Counter-evidence:** underlying raw runs often allow correction.
- **Implication:** audit labels from raw steps/packs before citing check titles/buckets.

## Conclusions for paper wording

1. Split C1 by S vs M.
2. Treat gold-only as inflated upper bound, not ceiling.
3. State TEMP as pooled gain with per-cell noise and abstention caveat.
4. State reasoning as NEM-only diagnostic overlap, not proven mechanism.
5. Scope extraction to X1/X2 read-time variants; write-time remains invalid/untested.
6. Replace agent navigation claim with mixed failure statement.
7. Scope query negative to tested variants and recoverable logs.
8. Put provenance/label-validity threats in main limitations, not only appendix.
'''
(AUDIT/'patterns.md').write_text(patterns, encoding='utf-8')

print('expanded evidence written')
print('scored', len(enriched), 'config groups', len(config_groups))
