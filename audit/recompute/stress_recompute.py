from __future__ import annotations
import json, glob, math, random, statistics
from collections import defaultdict, Counter
from pathlib import Path

ROOT=Path('.')
RES=ROOT/'results/lme'
STAGE=ROOT/'spec/stages/s14-closeout'
OUT=ROOT/'analysis/_scratch/stress'
OUT.mkdir(parents=True, exist_ok=True)

def jl(p):
    p=Path(p)
    if not p.exists(): return []
    out=[]
    for line in p.read_text(encoding='utf-8',errors='replace').splitlines():
        if line.strip():
            try: out.append(json.loads(line))
            except Exception: pass
    return out

def latest(arch):
    ps=sorted(glob.glob(str(RES/arch/'*/predictions.jsonl')))
    return Path(ps[-1]) if ps else None

def load_run(run):
    # run can be arch with __ in middle: RES/<arch>/<ts>/predictions.jsonl ; arch string is folder name
    ps=sorted(glob.glob(str(RES/run/'*/predictions.jsonl')))
    if not ps: return {}
    rows=jl(ps[-1])
    return {r.get('question_id'):r for r in rows if r.get('question_id')}

def load_run_ts(path):
    return {r.get('question_id'):r for r in jl(path) if r.get('question_id')}

def toks(r):
    v=r.get('tokens_out',0)
    if isinstance(v,dict): return sum(x for x in v.values() if isinstance(x,(int,float)))
    return v or 0

def toks_in(r):
    v=r.get('tokens_in',0)
    if isinstance(v,dict): return sum(x for x in v.values() if isinstance(x,(int,float)))
    return v or 0

def correct_of(r):
    if r is None: return None
    if 'correct' in r and r.get('correct') is not None: return bool(r['correct'])
    if 'judge_label' in r: return bool(r['judge_label'])
    return None

def paired(a,b):
    common=[q for q in a if q in b and correct_of(a[q]) is not None and correct_of(b[q]) is not None]
    w=sum(1 for q in common if correct_of(a[q]) and not correct_of(b[q]))
    l=sum(1 for q in common if correct_of(b[q]) and not correct_of(a[q]))
    return common,w,l,w-l

def mean_tok(rows, key='tokens_out'):
    vals=[]
    for r in rows.values():
        v=toks(r) if key=='tokens_out' else toks_in(r)
        vals.append(v)
    return statistics.mean(vals) if vals else None

results={}

# ---------- C1 wrong decomposition ----------
def gold_status_old(r):
    ev=set(r.get('evidence_ids') or [])
    ctx=set(r.get('reader_context_ids') or r.get('retrieved_session_ids') or [])
    if not ev: return 'NO_EVIDENCE_IDS'
    if ev.issubset(ctx): return 'ALL'
    if ev & ctx: return 'PARTIAL'
    return 'ABSENT'

c1={}
# S14 fresh_v2 CUR rep1 runs: use gold_pack_status field
for arch in ['S14-NEM-CUR__fresh_v2_s_A72__rep1','S14-NEM-CUR__fresh_v2_m_A72__rep1','S14-NEM-CUR__fresh_v2_m_A75__rep1','S14-ERN-CUR__fresh_v2_s_A72__rep1','S14-ERN-CUR__fresh_v2_m_A72__rep1','S14-ERN-CUR__fresh_v2_m_A75__rep1']:
    rows=load_run(arch)
    wrong={q:r for q,r in rows.items() if correct_of(r) is False}
    cnt=Counter(r.get('gold_pack_status') or 'not found' for r in wrong.values())
    cnt_all=Counter(r.get('gold_pack_status') or 'not found' for r in rows.values())
    c1[arch]={'n':len(rows),'wrong':len(wrong),'all_status':dict(cnt_all),'wrong_status':dict(cnt),
              'wrong_ALL_share': cnt.get('ALL',0)/len(wrong) if wrong else None,
              'nonabs_wrong_ALL_share': None}
    # non-abs
    wrong_na={q:r for q,r in wrong.items() if not q.endswith('_abs')}
    cntna=Counter(r.get('gold_pack_status') or 'not found' for r in wrong_na.values())
    c1[arch]['nonabs_wrong']=len(wrong_na); c1[arch]['nonabs_wrong_status']=dict(cntna)
    c1[arch]['nonabs_wrong_ALL_share']=cntna.get('ALL',0)/len(wrong_na) if wrong_na else None

# older A72/A75/A82 union61 + pool120
for name,path in [
 ('A72_pool120_old','results/lme/A72/20261105_131455/predictions.jsonl'),
 ('A72_val40_old','results/lme/A72/20261101_163235/predictions.jsonl'),
 ('A72_m_union61_old','results/lme/A72__m_union61/20261121_204850/predictions.jsonl'),
 ('A75_m_union61_old','results/lme/A75__m_union61/20261121_224720/predictions.jsonl'),
 ('A82_m_union61_old','results/lme/A82__m_union61/20261122_000607/predictions.jsonl'),
]:
    rows=load_run_ts(ROOT/path)
    if not rows: continue
    wrong={q:r for q,r in rows.items() if correct_of(r) is False}
    cnt=Counter(gold_status_old(r) for r in wrong.values()); cntall=Counter(gold_status_old(r) for r in rows.values())
    wrong_na={q:r for q,r in wrong.items() if not q.endswith('_abs')}
    cntna=Counter(gold_status_old(r) for r in wrong_na.values())
    c1[name]={'n':len(rows),'wrong':len(wrong),'all_status':dict(cntall),'wrong_status':dict(cnt),'wrong_ALL_share':cnt.get('ALL',0)/len(wrong) if wrong else None,'nonabs_wrong':len(wrong_na),'nonabs_wrong_status':dict(cntna),'nonabs_wrong_ALL_share':cntna.get('ALL',0)/len(wrong_na) if wrong_na else None}
results['C1_wrong_decomposition']=c1

# ---------- C2 gold-only / gold_fill ----------
def runmap(arch): return load_run(arch)
methodA75=runmap('S14-NEM-CUR__union61_A75__rep1')
methodA72=runmap('S14-NEM-CUR__union61_A72__rep1')
goldonly=runmap('S14-NEM-CURgold__union61_A75_gold__rep1')
goldfill_cur1=runmap('S14-NEM-CURb2__union61_A72_gold_fill__rep1')
goldfill_cur2=runmap('S14-NEM-CURb2__union61_A72_gold_fill__rep2')
goldfill_tmp1=runmap('S14-NEM-TEMPb2__union61_A72_gold_fill__rep1')
goldfill_tmp2=runmap('S14-NEM-TEMPb2__union61_A72_gold_fill__rep2')
tempA75=runmap('S14-NEM-TEMP__union61_A75_temp__rep1')
ern_methodA75=runmap('S14-ERN-CUR__union61_A75__rep1')
ern_gold=runmap('S14-ERN-CURgold__union61_A75_gold__rep1')

def type_share(base,arm):
    common,w,l,net=paired(arm,base)
    by=defaultdict(lambda:[0,0,0])
    for q in common:
        t=base[q].get('question_type') or arm[q].get('question_type')
        by[t][2]+=1
        if correct_of(arm[q]) and not correct_of(base[q]): by[t][0]+=1
        if correct_of(base[q]) and not correct_of(arm[q]): by[t][1]+=1
    out={}
    for t,(ww,ll,n) in by.items(): out[t]={'n':n,'W':ww,'L':ll,'net':ww-ll,'share':(ww-ll)/net if net else None}
    ms=sum(out.get(t,{}).get('net',0) for t in ['multi-session','temporal-reasoning'])
    return {'W':w,'L':l,'net':net,'by_type':out,'MS_TR_net':ms,'MS_TR_share':ms/net if net else None}

c2={
 'NEM_goldonly_vs_A75method':type_share(methodA75,goldonly),
 'ERN_goldonly_vs_A75method':type_share(ern_methodA75,ern_gold),
 'NEM_goldonly_vs_A72method':type_share(methodA72,goldonly),
 'NEM_goldfillCUR_mean_vs_A72':{'r1_vs_A72':type_share(methodA72,goldfill_cur1),'r2_vs_A72':type_share(methodA72,goldfill_cur2)},
 'NEM_goldfillCUR_vs_goldonly':{'r1':type_share(goldonly,goldfill_cur1),'r2':type_share(goldonly,goldfill_cur2)},
 'tokens_mean':{
   'methodA72_CUR':{'in':mean_tok(methodA72,'tokens_in'),'out':mean_tok(methodA72,'tokens_out')},
   'methodA75_CUR':{'in':mean_tok(methodA75,'tokens_in'),'out':mean_tok(methodA75,'tokens_out')},
   'goldonlyA75_CUR':{'in':mean_tok(goldonly,'tokens_in'),'out':mean_tok(goldonly,'tokens_out')},
   'goldfillCUR_r1':{'in':mean_tok(goldfill_cur1,'tokens_in'),'out':mean_tok(goldfill_cur1,'tokens_out')},
   'goldfillTEMP_r1':{'in':mean_tok(goldfill_tmp1,'tokens_in'),'out':mean_tok(goldfill_tmp1,'tokens_out')},
 }
}
results['C2_gold']=c2

# gold position in gold_fill pack (pack predictions file)
pack_pred=ROOT/'results/lme/S15-PACK-A72-M__union61_A72_gold_fill/20261210_230436/predictions.jsonl'
pos_counts=[]
if pack_pred.exists():
    for r in jl(pack_pred):
        q=r['question_id']; ev=r.get('evidence_ids') or []
        ctx=r.get('reader_context_ids') or r.get('retrieved_session_ids') or []
        # remapped? reader_context_ids may be s ids; pack predictions inspect keys in output separately below
        pos_counts.append({'qid':q,'type':r.get('question_type'),'n_ctx':len(ctx),'ev':ev,'ctx_head':ctx[:3],'keys':list(r.keys())[:20]})
results['C2_goldfill_pack_sample']=pos_counts[:3]

# ---------- C3 TEMP packs ----------
# map cells using known run folders from ledger / checks
cells={
 'fv1_NEM':('S13-CUR-RERUN__fresh_v1','S13-TEMP__fresh_v1'),
 'fv2_NEM_S72':('S14-NEM-CUR__fresh_v2_s_A72__rep1','S14-NEM-TEMPp6hl1__fresh_v2_s_A72_temp__rep1'),
 'fv2_NEM_M72':('S14-NEM-CUR__fresh_v2_m_A72__rep1','S14-NEM-TEMPp6hl1__fresh_v2_m_A72_temp__rep1'),
 'fv2_NEM_M75':('S14-NEM-CUR__fresh_v2_m_A75__rep1','S14-NEM-TEMPp6hl1__fresh_v2_m_A75_temp__rep1'),
 'fv2_ERN_S72':('S14-ERN-CUR__fresh_v2_s_A72__rep1','S14-ERN-TEMPp6hl1__fresh_v2_s_A72_temp__rep1'),
 'fv2_ERN_M72':('S14-ERN-CUR__fresh_v2_m_A72__rep1','S14-ERN-TEMPp6hl1__fresh_v2_m_A72_temp__rep1'),
 'fv2_ERN_M75':('S14-ERN-CUR__fresh_v2_m_A75__rep1','S14-ERN-TEMPp6hl1__fresh_v2_m_A75_temp__rep1'),
}
c3={}
pooled_rows=defaultdict(list)  # qid -> list of diffs TEMP-CUR per cell
flip_examples=[]
length_by_cell={}
for cell,(ca,ta) in cells.items():
    cur=load_run(ca); tmp=load_run(ta)
    common,w,l,net=paired(tmp,cur)
    c3[cell]={'CUR_n':sum(1 for r in cur.values() if correct_of(r) is not None),'CUR_correct':sum(1 for r in cur.values() if correct_of(r)),'TEMP_correct_on_common':sum(1 for q in common if correct_of(tmp[q])),'common':len(common),'W':w,'L':l,'net':net,'mean_tok_out_CUR':mean_tok(cur),'mean_tok_out_TEMP':mean_tok(tmp),'mean_tok_in_CUR':mean_tok(cur,'tokens_in'),'mean_tok_in_TEMP':mean_tok(tmp,'tokens_in')}
    for q in common:
        d=(1 if correct_of(tmp[q]) else 0)-(1 if correct_of(cur[q]) else 0)
        pooled_rows[q].append(d)
    # length within arm: accuracy by tokens_out quartile for TEMP
    for arm_name,rows in [('CUR',cur),('TEMP',tmp)]:
        vals=sorted((toks(r), q, correct_of(r)) for q,r in rows.items() if correct_of(r) is not None)
        if vals:
            qs=[]
            n=len(vals)
            for k in range(4):
                seg=vals[k*n//4:(k+1)*n//4]
                qs.append({'q':k,'tok_mean':statistics.mean(x[0] for x in seg),'acc':sum(x[2] for x in seg)/len(seg),'n':len(seg)})
            length_by_cell[f'{cell}_{arm_name}']=qs
    # flips sample
    for q in common:
        if correct_of(tmp[q]) and not correct_of(cur[q]):
            flip_examples.append({'cell':cell,'qid':q,'kind':'TEMP_win','CUR_tok_out':toks(cur[q]),'TEMP_tok_out':toks(tmp[q]),'CUR_answer':str(cur[q].get('answer'))[:160],'TEMP_answer':str(tmp[q].get('answer'))[:160],'gold':str(tmp[q].get('gold'))[:120],'type':tmp[q].get('question_type')})
        elif correct_of(cur[q]) and not correct_of(tmp[q]):
            flip_examples.append({'cell':cell,'qid':q,'kind':'TEMP_loss','CUR_tok_out':toks(cur[q]),'TEMP_tok_out':toks(tmp[q]),'CUR_answer':str(cur[q].get('answer'))[:160],'TEMP_answer':str(tmp[q].get('answer'))[:160],'gold':str(tmp[q].get('gold'))[:120],'type':tmp[q].get('question_type')})

# bootstrap pooled
def boot_pool(qids, B=20000, seed=20261207):
    rng=random.Random(seed)
    vals=[]
    arr=[pooled_rows[q] for q in qids]
    total=sum(sum(x) for x in arr)
    for _ in range(B):
        s=0
        for _i in range(len(arr)):
            s += sum(arr[rng.randrange(len(arr))])
        vals.append(s)
    vals.sort()
    return {'net':total,'n_qids':len(qids),'n_rows':sum(len(x) for x in arr),'p5':vals[int(0.05*B)],'p95':vals[int(0.95*B)-1]}
fv1_qids=list(load_run(cells['fv1_NEM'][0]).keys())
fv2_qids=sorted(set().union(*[set(load_run(ca).keys()) for k,(ca,ta) in cells.items() if k.startswith('fv2')]))
pooled={
 'fv1_only':boot_pool(fv1_qids),
 'fv2_only':boot_pool(fv2_qids),
 'v1+v2':boot_pool(sorted(set(fv1_qids)|set(fv2_qids))),
}
# abstention behaviour
def abs_stats(rows):
    a=[r for q,r in rows.items() if q.endswith('_abs')]
    return {'n_abs':len(a),'correct':sum(1 for r in a if correct_of(r)),'abstained':sum(1 for r in a if r.get('abstained')),'over_ans':sum(1 for r in a if not r.get('abstained'))}
abs_by={}
for cell,(ca,ta) in cells.items(): abs_by[cell]={'CUR':abs_stats(load_run(ca)),'TEMP':abs_stats(load_run(ta))}

c3['pooled_boot']=pooled; c3['abs']=abs_by; c3['length_by_cell']=length_by_cell
results['C3_TEMP']=c3
results['C3_flips_sample']=flip_examples[:60]
results['C3_flips_all']=flip_examples

# ---------- C3/C4 overlap TEMP vs reasoning ----------
curA75=methodA75; tempA75=tempA75; r4low=load_run('S14-NEM-CURr4low__union61_A75_r4low__rep1'); r4high=load_run('S14-NEM-CURr4high__union61_A75_r4high__rep1')
def gain_set(base,arm): return {q for q in base if q in arm and correct_of(arm[q]) and not correct_of(base[q])}
def lose_set(base,arm): return {q for q in base if q in arm and correct_of(base[q]) and not correct_of(arm[q])}
overlap={}
for name,arm in [('TEMP',tempA75),('R4low',r4low),('R4high',r4high)]:
    overlap[name]={'gain_vs_CUR':sorted(gain_set(curA75,arm)),'loss_vs_CUR':sorted(lose_set(curA75,arm)),'net':len(gain_set(curA75,arm))-len(lose_set(curA75,arm))}
inter=gain_set(curA75,tempA75)&gain_set(curA75,r4low)
union=gain_set(curA75,tempA75)|gain_set(curA75,r4low)
overlap['TEMP_R4low_gain_jaccard']={'inter':sorted(inter),'jaccard':len(inter)/len(union) if union else None,'union_n':len(union)}
# TEMP+R4 fresh_v2 vs TEMP
tr4={}
for pack in ['s_A72','m_A72','m_A75']:
    reader='NEM'
    # find arch names dynamically from ledger later; use known checks print by glob
    tmp_files=sorted(glob.glob(str(RES/f'S14-NEM-TEMPp6hl1__fresh_v2_{pack}_temp__rep1/*/predictions.jsonl')))
    tr_files=sorted(glob.glob(str(RES/f'S14-NEM-TEMPp6tr4__fresh_v2_{pack}_tempr4low__rep1/*/predictions.jsonl')))
    if tmp_files and tr_files:
        a=load_run_ts(tmp_files[0]); b=load_run_ts(tr_files[0]); common,w,l,net=paired(b,a); tr4[pack]={'TEMP':sum(1 for r in a.values() if correct_of(r)),'TEMP_R4':sum(1 for r in b.values() if correct_of(r)),'W':w,'L':l,'net':net}
results['C4_overlap_TEMPR4']={'union61A75':overlap,'fresh_TEMPR4_vs_TEMP':tr4}

# ---------- C4 reasoning verification ----------
def verify_reasoning_runs(patterns):
    out=[]
    seen=set()
    for pat in patterns:
        for mp in sorted(glob.glob(str(RES/pat/'*/manifest.json'))):
            run_dir=Path(mp).parent
            key=str(run_dir)
            if key in seen: continue
            seen.add(key)
            manifest=json.loads((run_dir/'manifest.json').read_text(encoding='utf-8'))
            calls=jl(run_dir/'calls.jsonl')
            read_calls=[c for c in calls if c.get('role') in ('read','reader') or c.get('role')=='read']
            # actually role field read
            read_calls=[c for c in calls if c.get('role')=='read']
            pred=jl(run_dir/'predictions.jsonl')
            out.append({
              'run':str(run_dir.relative_to(ROOT)).replace('\\','/'),
              'manifest_reasoning':manifest.get('reasoning'),
              'manifest_enable_reasoning':manifest.get('enable_reasoning'),
              'n_calls_logged':len(calls),'n_read_calls':len(read_calls),
              'read_reasoning_requested':dict(Counter(str(c.get('reasoning_requested')) for c in read_calls)),
              'read_reasoning_tokens_sum':sum(c.get('reasoning_tokens') or 0 for c in read_calls if isinstance(c.get('reasoning_tokens'),(int,float))),
              'read_reasoning_tokens_nonzero':sum(1 for c in read_calls if isinstance(c.get('reasoning_tokens'),(int,float)) and c.get('reasoning_tokens')>0),
              'read_reasoning_body_dropped':sum(1 for c in read_calls if c.get('reasoning_body_dropped') is True),
              'read_text_source':dict(Counter(str(c.get('text_source')) for c in read_calls)),
              'pred_reasoning_tokens_sum':sum(r.get('reasoning_tokens') or 0 for r in pred if isinstance(r.get('reasoning_tokens'),(int,float))),
              'pred_reasoning_nonzero':sum(1 for r in pred if isinstance(r.get('reasoning_tokens'),(int,float)) and r.get('reasoning_tokens')>0),
              'pred_n':len(pred),
              'correct':sum(1 for r in pred if correct_of(r)),
            })
    return out
reason_runs=verify_reasoning_runs(['S14-NEM-CURr4low__*','S14-NEM-CURr4high__*','S14-NEM-CURr4low50__*','S14-NEM-TEMPp6tr4__*','S14-R3-probe','S12-REASON-CUE__*','S12-REASON-CUR__*','S13-REASON-CUE__*'])
results['C4_reasoning_verification']=reason_runs

# ---------- C5 ERN vs NEM per type ----------
c5={}
for pack,ca,ea in [('S_A72','S14-NEM-CUR__fresh_v2_s_A72__rep1','S14-ERN-CUR__fresh_v2_s_A72__rep1'),('M_A72','S14-NEM-CUR__fresh_v2_m_A72__rep1','S14-ERN-CUR__fresh_v2_m_A72__rep1'),('M_A75','S14-NEM-CUR__fresh_v2_m_A75__rep1','S14-ERN-CUR__fresh_v2_m_A75__rep1')]:
    n=load_run(ca); e=load_run(ea)
    common,w,l,net=paired(e,n)
    by={}
    for t in sorted({r.get('question_type') for r in n.values()}):
        qs=[q for q in common if n[q].get('question_type')==t]
        ww=sum(1 for q in qs if correct_of(e[q]) and not correct_of(n[q])); ll=sum(1 for q in qs if correct_of(n[q]) and not correct_of(e[q]))
        by[t]={'n':len(qs),'ERNwinNEMloss':ww,'NEMwinERNloss':ll,'net':ww-ll}
    c5[pack]={'NEM':sum(1 for r in n.values() if correct_of(r)),'ERN':sum(1 for r in e.values() if correct_of(r)),'W':w,'L':l,'net':net,'by_type':by}
results['C5_ERN_NEM']=c5

# ---------- C6 extraction ----------
def x_metrics(arch):
    # arch folder may contain extract-metrics.json
    ms=sorted(glob.glob(str(RES/arch/'*/extract-metrics.json')))
    if ms: return json.loads(Path(ms[0]).read_text(encoding='utf-8'))
    mm=sorted(glob.glob(str(RES/arch/'*/metrics.json')))
    return json.loads(Path(mm[0]).read_text(encoding='utf-8')) if mm else {}
x1notes=load_run('S14-X1-NOTES-ERN__dev_x30__rep1')
x2notes=load_run('S14-X2-NOTES-ERN__dev_x30__rep1')
x1comp=load_run('S14-ERN-TEMP__dev_x30_x1_notes__rep1')
x2comp=load_run('S14-ERN-TEMP__dev_x30_x2_notes__rep2')
tempref_files=sorted(glob.glob(str(RES/'S14-ERN-TEMP__dev_x30_temp_ref__rep1/*/predictions.jsonl')))
tempref=load_run_ts(tempref_files[0]) if tempref_files else {}
results['C6_X']={
 'X1_extract_metrics':x_metrics('S14-X1-NOTES-ERN__dev_x30__rep1'),
 'X2_extract_metrics':x_metrics('S14-X2-NOTES-ERN__dev_x30__rep1'),
 'X1_compose_vs_tempref':type_share(tempref,x1comp) if tempref and x1comp else 'not found tempref/x1comp',
 'X2_compose_vs_tempref':type_share(tempref,x2comp) if tempref and x2comp else 'not found tempref/x2comp',
 'tempref_n':len(tempref),'x1comp_n':len(x1comp),'x2comp_n':len(x2comp),
}
# attempts sums for extract arms
attempt_agg=defaultdict(lambda:{'attempts':0,'attempts_429':0,'usable':0,'rows':0})
for p in sorted(glob.glob('spec/stages/s14-closeout/checks/attempts-*.jsonl'))+sorted(glob.glob('spec/stages/s14-closeout/checks/attempts-*.jsonl')):
    for r in jl(p):
        a=r.get('arm')
        if a in ('S14-ERN-X1EXTRACT','S14-ERN-X2EXTRACT'):
            attempt_agg[a]['attempts']+=r.get('attempts',0); attempt_agg[a]['attempts_429']+=r.get('attempts_429',0); attempt_agg[a]['usable']+=r.get('usable',0); attempt_agg[a]['rows']+=1
results['C6_attempts_extract']=dict(attempt_agg)

# ---------- C7 agents ----------
def agent_summary(arch):
    out=[]
    for ap in sorted(glob.glob(str(RES/arch/'*/agent.jsonl'))):
        run_dir=Path(ap).parent
        rows=jl(ap); preds=jl(run_dir/'predictions.jsonl')
        buckets=Counter(r.get('bucket') for r in rows)
        tool_counts=Counter(); steps=[]
        for r in rows:
            st=r.get('steps') or []
            steps.append(len(st))
            for s in st:
                if isinstance(s,dict): tool_counts[s.get('tool') or s.get('name') or 'unknown']+=1
        out.append({'run':str(run_dir.relative_to(ROOT)).replace('\\','/'),'pred_n':len(preds),'correct':sum(1 for r in preds if correct_of(r)),'agent_rows':len(rows),'buckets':dict(buckets),'tool_counts':dict(tool_counts),'mean_steps':statistics.mean(steps) if steps else None,'sample_agent_row':rows[0] if rows else None})
    return out
results['C7_agents']={'G0':agent_summary('S14-G0-NEM__*'),'G3':agent_summary('S14-G3-NEM__*')}
# G3 opened gold still failed: use pack predictions evidence + agent steps open_session args if present
# Inspect first agent row steps structure in results above.

# ---------- C8 fallback ----------
def fallback_for_arch(arch):
    out=[]
    for qp in sorted(glob.glob(str(RES/arch/'*/query.jsonl'))):
        run_dir=Path(qp).parent; preds={r['question_id']:r for r in jl(run_dir/'predictions.jsonl') if r.get('question_id')}
        rows=jl(qp); exact=0; noop=0; total=0
        for r in rows:
            q=r.get('qid'); orig=(preds.get(q) or {}).get('question') or ''
            qs=r.get('queries') or []
            total+=1
            if qs==[orig]: exact+=1
            elif qs and orig and all(x==orig for x in qs): noop+=1
            elif qs and len(qs)==1: exact+=1  # single raw-ish if no orig match? marked ambiguous below
        out.append({'run':str(run_dir.relative_to(ROOT)).replace('\\','/'),'n_query_rows':total,'exact_single_count':exact,'noop_all_orig':noop,'sample':rows[:1]})
    return out
results['C8_fallback_recompute']={
 'D-DECOMP_A30':fallback_for_arch('A30__m_union61'),
 'D-MULTI_A31':fallback_for_arch('A31*'),
 'D-HYDE_A29':fallback_for_arch('A29*'),
}

# ---------- Methodological ----------
# B1 noctx
b1=load_run('S14-NEM-CURb1__union61_noctx__rep1')
results['M_B1_noctx']={'n':len(b1),'correct':sum(1 for r in b1.values() if correct_of(r)),'nonabs_correct':sum(1 for q,r in b1.items() if not q.endswith('_abs') and correct_of(r)),'nonabs_n':sum(1 for q in b1 if not q.endswith('_abs')),'abs_correct':sum(1 for q,r in b1.items() if q.endswith('_abs') and correct_of(r)),'abs_n':sum(1 for q in b1 if q.endswith('_abs'))}
# TVD streamed natural types
try:
    import ijson
    natural=Counter(); qtype={}
    with open(ROOT/'data/longmemeval_s_cleaned.json','rb') as fh:
        for row in ijson.items(fh,'item'):
            natural[row['question_type']]+=1; qtype[row['question_id']]=row['question_type']
    total=sum(natural.values()); natshare={k:v/total for k,v in natural.items()}
    def load_ids(p):
        d=json.loads(Path(p).read_text(encoding='utf-8'))
        if isinstance(d,dict): d=d.get('items') or d.get('ids') or d.get('question_ids') or []
        return [x['qid'] if isinstance(x,dict) else x for x in d]
    tvd={}
    for name,p in [('fresh_v1','spec/stages/s13-reader-robustness/artifacts/fresh_v1_qids.json'),('fresh_v2','spec/stages/s14-closeout/artifacts/fresh_v2_qids.json'),('union61','sets/m_union61.json')]:
        ids=load_ids(ROOT/p); cnt=Counter(qtype.get(q) for q in ids); shares={k:cnt.get(k,0)/len(ids) for k in natshare}
        tvd[name]={'n':len(ids),'tvd':0.5*sum(abs(shares[k]-natshare[k]) for k in natshare),'shares':shares}
    results['M_TVD']={'natural_n':total,'natural_counts':dict(natural),'sets':tvd}
except Exception as e:
    results['M_TVD']={'error':str(e)}
# Judge V11
vdir=ROOT/'analysis/judge_validity/checks/s14-v11'
if vdir.exists():
    items={json.loads(l)['item_id']:json.loads(l) for l in (vdir/'items.jsonl').read_text(encoding='utf-8').splitlines() if l.strip()}
    keys={json.loads(l)['item_id']:json.loads(l) for l in (vdir/'key.jsonl').read_text(encoding='utf-8').splitlines() if l.strip()}
    verdicts={json.loads(l)['item_id']:json.loads(l) for l in (vdir/'verdicts.jsonl').read_text(encoding='utf-8').splitlines() if l.strip()}
    agree=0; denom=0; dis=[]
    # confusion judge vs rater; verdicts fields inspect generically
    for iid,k in keys.items():
        v=verdicts.get(iid)
        if not v: continue
        judge=k.get('judge_label'); rater=v.get('rater_label') or v.get('label') or v.get('verdict')
        if judge is None or rater is None: continue
        denom+=1
        if bool(judge)==bool(rater): agree+=1
        else: dis.append({'item':iid,'judge':judge,'rater':rater,'key':k,'verdict':v})
    results['M_judgeV11']={'denom':denom,'agree':agree,'disagree_sample':dis[:5],'verdict_sample':list(verdicts.values())[:2],'key_sample':list(keys.values())[:2]}
# replicate noise pairs known
rep_pairs=[
 ('ERN_CUR_freshS','S14-ERN-CUR__fresh_v2_s_A72__rep1','S14-ERN-CUR__fresh_v2_s_A72__rep2'),
 ('ERN_CUR_freshM72','S14-ERN-CUR__fresh_v2_m_A72__rep1','S14-ERN-CUR__fresh_v2_m_A72__rep2'),
 ('ERN_CUR_freshM75','S14-ERN-CUR__fresh_v2_m_A75__rep1','S14-ERN-CUR__fresh_v2_m_A75__rep2'),
 ('NEM_CUR_freshS','S14-NEM-CUR__fresh_v2_s_A72__rep1','S14-NEM-CURp6__fresh_v2_s_A72__rep2'),
 ('TEMP_NEM_freshS','S14-NEM-TEMPp6hl1__fresh_v2_s_A72_temp__rep1','S14-NEM-TEMPp6hl1__fresh_v2_s_A72_temp__rep2'),
 ('TEMP_ERN_freshS','S14-ERN-TEMPp6hl1__fresh_v2_s_A72_temp__rep1','S14-ERN-TEMPp6hl1__fresh_v2_s_A72_temp__rep2'),
]
rep_noise={}
for name,a,b in rep_pairs:
    ra=load_run(a); rb=load_run(b)
    common=[q for q in ra if q in rb]
    flips=sum(1 for q in common if correct_of(ra[q])!=correct_of(rb[q]))
    rep_noise[name]={'n_common':len(common),'correct_a':sum(1 for r in ra.values() if correct_of(r)),'correct_b':sum(1 for r in rb.values() if correct_of(r)),'score_diff':sum(1 for r in rb.values() if correct_of(r))-sum(1 for r in ra.values() if correct_of(r)),'flips':flips}
results['M_replicate_noise']=rep_noise
# forking paths count distinct archs on dev sets real
ledger=json.loads((STAGE/'findings-ledger.json').read_text(encoding='utf-8'))
dev_sets={'pool120','hard30','mini','val40','union61','m_union61','debug8','m_debug8','smoke3','m_smoke3'}
dev_archs=sorted({r['arch'] for r in ledger['rows'] if r.get('set') in dev_sets and (r.get('real_calls') or 0)>0})
results['M_forking_dev_arch_count']={'n_dev_arches_real':len(dev_archs),'arches':dev_archs[:200]}
# truncation audit summary read
trunc=STAGE/'checks/truncation-audit.json'
results['M_truncation_audit_file']=json.loads(trunc.read_text(encoding='utf-8')) if trunc.exists() else 'not found'

(OUT/'stress_results.json').write_text(json.dumps(results,indent=2,default=str),encoding='utf-8')
print('wrote',OUT/'stress_results.json')
print(json.dumps(results['C1_wrong_decomposition'],indent=2)[:4000])
print(json.dumps(results['C3_TEMP']['pooled_boot'],indent=2))
print(json.dumps(results['C2_gold']['NEM_goldonly_vs_A75method'],indent=2)[:3000])
