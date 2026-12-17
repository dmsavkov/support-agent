from pathlib import Path
bad=[]
for p in Path('audit').rglob('*.md'):
    lines=p.read_text(encoding='utf-8').splitlines(); i=0
    while i<len(lines):
        if lines[i].startswith('|') and i+1<len(lines) and lines[i+1].startswith('|---'):
            n=len(lines[i].strip().strip('|').split('|')); j=i+2
            while j<len(lines) and lines[j].startswith('|'):
                c=len(lines[j].strip().strip('|').split('|'))
                if c!=n: bad.append((str(p),j+1,n,c,lines[j][:200]))
                j+=1
            i=j
        else: i+=1
print('bad',len(bad))
for b in bad[:30]: print(b)
