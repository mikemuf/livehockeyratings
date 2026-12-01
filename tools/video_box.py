#!/usr/bin/env python3
"""Owner, Nov 30 2026 6:04 PM: "for every single game that you have in our database ... list players, goal scorers and assists"
and open it from the team's Season game log.  Games that already have a full box score keep that one.
Reads the player database (private repo) and the BUILT index.html (the games that are on team pages), writes vbox.json (loaded by the page in the background).
RULE (same message): a game that is not on the outside ranking list does not go on a team page - so this tool NEVER adds
a game; it only attaches scorers to games already on the pages, and reports how many of ours are not on the pages.
Only goals and assists go out (no ice time, plus/minus or anything else Premium sells)."""
import json,re,sys,datetime,collections
P='/home/claude/player/data/'
import os
if not os.path.exists(P+'box.json'): print('player database not here: vbox.json left as it is'); sys.exit(0)
box=json.load(open(P+'box.json'))['M']; want=json.load(open(P+'wanted.json')); teams=json.load(open(P+'teams.json'))
id2=collections.defaultdict(list)
for k,ids in want.items():
    if k in teams:
        for i in ids: id2[str(i)].append((str(teams[k]['yr']),teams[k]['name']))
h=open('index.html').read(); i=h.find('const BASE'); BASE=json.loads(h[h.find('[',i):h.find(';\n',i)])
idx=collections.defaultdict(list)
for g in BASE: idx[(g[0],frozenset((g[2],g[4])))].append(g)
def d(s): return datetime.date.fromisoformat(s)
out=[];st=collections.Counter();miss=[];used=set()
for m in box:
    hh=m.get('h','').split('~'); tl=m.get('tl') or []
    if len(hh)<4 or len(tl)<2: st['no header']+=1; continue
    try: dd,mm,yy=hh[0].split('.'); date=f'{yy}-{mm}-{dd}'; sa,sb=[int(x) for x in hh[2].split(':')]
    except Exception: st['bad header']+=1; continue
    A=id2.get(tl[0].split('=')[0]); B=id2.get(tl[1].split('=')[0])
    if not A or not B: st['a team we do not rate']+=1; continue
    pair=[(a,b) for a in A for b in B if a[0]==b[0]]
    if not pair: st['teams of different birth years']+=1; continue
    (div,na),(_,nb)=pair[0]
    c=[g for g in idx.get((div,frozenset((na,nb))),[]) if {g[2]:g[3],g[4]:g[5]}=={na:sa,nb:sb} and abs((d(g[1])-d(date)).days)<=1]
    c.sort(key=lambda g:abs((d(g[1])-d(date)).days))
    c=[g for g in c if (g[1],g[2],g[4],g[3],g[5]) not in used] or c
    if not c:
        st['ours, not on the team pages']+=1; miss.append([div,date,na,sa,nb,sb,m['id']]); continue
    g=c[0]; used.add((g[1],g[2],g[4],g[3],g[5]))
    sides=[[],[]];gs=[0,0]
    for p in m.get('P',[]):
        f=p.split('|'); s=int(f[0]); G=int(f[5] or 0); As=int(f[6] or 0); gs[s]+=G
        if (G or As) and f[3]!='GK' or (G or As): sides[s].append([f[1],f[2],G,As])
    if gs[0]>sa or gs[1]>sb: st['more goals named than scored (left out)']+=1; continue
    for s in sides: s.sort(key=lambda x:(-(x[2]+x[3]),-x[2],x[1]))
    out.append([div,g[1],na,sa,nb,sb,sides[0],sides[1],[sa-gs[0],sb-gs[1]]]); st['matched']+=1
out.sort(key=lambda x:(x[0],x[1]))
js=json.dumps(out,ensure_ascii=False,separators=(",",":"))
open("vbox.json","w").write(js); json.dump(miss,open('data/video_not_on_pages.json','w'),ensure_ascii=False)
print(dict(st)); print('bytes',len(js)); print(collections.Counter(x[0] for x in out)); print('not on pages by year',collections.Counter(x[0] for x in miss))
print('unnamed goals in matched games:',sum(1 for x in out if x[8][0] or x[8][1]))
