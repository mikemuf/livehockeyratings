#!/usr/bin/env python3
"""tools/sheet_todo.py : from data/sheetlinks_*.txt (year|date|team|score|opp|score|season|game id, collected by research from the
ranking site's game rows) list the sheets still to READ: the link's game must match exactly one game on our pages (birth year,
date +-1 day, both names) and that page game must have no box yet. Writes data/sheet_todo.json. Dec 1 2026."""
import json,re,collections,datetime,glob
src=open('tools/gs_batch.py').read(); ns={'re':re}; exec(src[src.index('STOP={'):src.index('G=[];L={}')],ns); same=ns['same']
s=open('index.html').read(); i=s.find('const BASE = '); j=s.find('];\n',i); B=json.loads(s[i+13:j+1])
vb=json.load(open('vbox.json')); gb=json.load(open('data/gs_box.json'))
have=set()
for v in vb: have.add((v[0],v[1],frozenset((v[2],v[4]))))
for v in gb.values(): have.add((v['div'],v['date'],frozenset((v['v'],v['h']))))
done_ids={k.split('|')[2] for k in gb}
idx=collections.defaultdict(list)
for x in B: idx[(x[0],x[1])].append(x)
st=collections.Counter(); need=[]; seas=collections.Counter(); bys=collections.Counter(); seen=set(); miss=collections.Counter()
strip=lambda t: re.sub(r'\*','',re.sub(r'\s+(\d\dU|U\d\d)( AAA| AA| A| Prep| Tier 1)?\*?$','',t)).strip()
for fn in sorted(glob.glob('data/sheetlinks_*.txt')):
  for l in open(fn):
    y,d,t,ts,o,os_,season,gid=l.rstrip('\n').split('|'); t,o=strip(t),strip(o); seas[season]+=1
    if gid in seen: continue
    seen.add(gid)
    if gid in done_ids: st['sheet already read']+=1; continue
    m=lambda x:(same(t,x[2]) and same(o,x[4])) or (same(t,x[4]) and same(o,x[2]))
    c=[x for x in idx[(y,d)] if m(x)]
    if not c:
        dd=datetime.date.fromisoformat(d)
        for k in (-1,1): c+=[x for x in idx[(y,str(dd+datetime.timedelta(days=k)))] if m(x)]
    if len(c)>1:   # same two teams twice in a day (or on back-to-back days): the score tells the games apart
        c2=[x for x in c if (same(t,x[2]) and (str(x[3]),str(x[5]))==(ts,os_)) or (same(t,x[4]) and (str(x[5]),str(x[3]))==(ts,os_))]
        if len(c2)==1: c=c2; st['told apart by score']+=1
    if len(c)!=1: st['two page games fit, same score' if c else 'no page game']+=1; miss[(y,t)]+=1; continue
    x=c[0]
    if (x[0],x[1],frozenset((x[2],x[4]))) in have: st['page game has a box']+=1; continue
    st['to read']+=1; bys[y]+=1; need.append([season,gid,y,x[1],x[2],x[3],x[4],x[5]])
print(dict(st)); print('to read by year',dict(sorted(bys.items()))); print('accounts in the links',len(seas),seas.most_common(10))
print('most unmatched teams',miss.most_common(14))
json.dump(need,open('data/sheet_todo.json','w')); json.dump(dict(seas),open('data/sheetlink_seasons.json','w'))
