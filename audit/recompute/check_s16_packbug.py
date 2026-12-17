import re,glob
from pathlib import Path

def audit(path):
    t=Path(path).read_text(encoding='utf-8',errors='replace')
    # split by question headers ## <qid>
    parts=re.split(r'\n## (?=[0-9a-z_]+)',t)
    empty=0; total=0; examples=[]
    for part in parts:
        # memory body between <memory> and </memory> if present else part
        m=re.search(r'<memory>(.*?)</memory>',part,re.S)
        body=m.group(1) if m else part
        segs=re.split(r'(\[id=[^\]]+\])',body)
        # segs alternate text/header/text...
        for i in range(1,len(segs),2):
            total+=1
            content=segs[i+1].strip() if i+1<len(segs) else ''
            if len(content)<20:
                empty+=1
                if len(examples)<3: examples.append((segs[i],repr(content[:80])))
    return total,empty,examples

for label,pat in [
 ('s15 gold_fill','results/lme/S15-PACK-A72-M__union61_A72_gold_fill/*/prompts.md'),
 ('s14 goldonly','results/lme/S14-PACK-A75-M__union61-gold/*/prompts.md'),
 ('s14 A72 method','results/lme/S14-PACK-A72-M__union61/*/prompts.md'),
 ('s16 dose0_random','results/lme/S16-PACK-A72-M__union61_dose0_random/*/prompts.md'),
 ('s16 chrono_reorder? a72_chrono','results/lme/S16-PACK-A72-M__union61_a72_chrono/*/prompts.md'),
]:
    for p in sorted(glob.glob(pat))[:1]:
        total,empty,ex=audit(p)
        print(label,p,'sessions',total,'empty<20chars',empty,'examples',ex)
for pat in sorted(glob.glob('results/lme/S16-PACK-A72-M__union61_pres_*/prompts.md'))[:8]:
    total,empty,ex=audit(pat)
    print(pat,'sessions',total,'empty',empty,'ex',ex[:1])

# Mechanism: builder maps history index i -> f"s{i}", but store keys are zero-padded s000...
# Count questions whose gold evidence history index is <100 (unpadded id misses store/dates).
import json
for label,path in [
 ('gold_fill','results/lme/S15-PACK-A72-M__union61_A72_gold_fill/20261210_230436/predictions.jsonl'),
 ('dose0','results/lme/S16-PACK-A72-M__union61_dose0_random/20261211_111146/predictions.jsonl'),
]:
    rows=[json.loads(l) for l in open(path,encoding='utf-8') if l.strip()]
    affected=[]
    for r in rows:
        hist=r.get('history_session_ids') or []
        idx={orig:i for i,orig in enumerate(hist)}
        low=[idx[e] for e in (r.get('evidence_ids') or []) if e in idx and idx[e] < 100]
        if low: affected.append((r['question_id'],low))
    print(label,'questions with gold history index <100:',len(affected),'examples',affected[:5])
