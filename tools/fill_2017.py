#!/usr/bin/env python3
"""tools/fill_2017.py  (Dec 2 2026, owner: "finish the 2017s")
data/mhr_fill_2017.json {usa: lines, can: lines} ("rank|team|Mon D|opponent|flag|W/L/T|for|against|OT") + the games we hold ourselves
-> data/games_video_2017.json (the file build.py reads for 2017 season games).
2017 = USA 9U and Ontario U10. An opponent is OUR 2017 team only when its name carries the same age tag (9U... / U10...) and the rest matches a rated name;
a 10U or U11 opponent is an older team and keeps its full name (shown unranked), never the 9U namesake. One game once; a game we hold is not added twice."""
import json,re,collections,datetime,sys
h=open('index.html').read()
M=json.loads(re.search(r'const MHR\s*=\s*(\{.*?\});\n',h,re.S).group(1))['2017']
R=json.load(open('/home/claude/player/data/ratings.json')).get('2017',{})
o=json.load(open('data/mhr_fill_2017.json'))
MON={m:k for k,m in enumerate(['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'],1)}
norm=lambda s:re.sub(r'[^a-z0-9]+',' ',s.lower()).strip()
ours={norm(n):n for n in M}
TAG={'usa':r' 9U( AAA| AA| A| Tier 1| T1)?$','can':r' U10( AAA| AA| A)?$'}
def own(n,pool):
    n=re.sub(r' \([A-Z]{2}\)$','',n).strip()
    if norm(n) in ours: return ours[norm(n)]
    for p in ((pool,)+tuple(k for k in TAG if k!=pool)):
        s=re.sub(TAG[p],'',n)
        if s!=n and norm(s) in ours: return ours[norm(s)]
    return None
views=collections.defaultdict(collections.Counter);rep=collections.Counter();unm=collections.Counter();today=datetime.date.today().isoformat()
for pool,t in o.items():
    for l in t.split('\n'):
        f=l.split('|')
        if len(f)<8: continue
        a=own(f[1],pool)
        if not a: unm[f[1]]+=1;continue
        b=own(f[3],pool) or re.sub(r' \([A-Z]{2}\)$','',f[3]).strip()
        mo,d=f[2].split();m=MON[mo];date='%d-%02d-%02d'%(2026 if m>=7 else 2027,m,int(d))
        if date>today or a==b: continue
        ga,gb=int(f[6]),int(f[7]);A,GA,B,GB=(a,ga,b,gb) if a<b else (b,gb,a,ga)
        views[(date,A,GA,B,GB)][a]+=1
games=[]
for k,v in views.items(): games+=[k]*max(v.values())
# games we hold ourselves (written earlier today): keep any the lists do not have (same teams, same score, within one day = same game)
held=json.load(open('data/games_video_held_2017.json'))
idx=collections.defaultdict(list)
for (date,A,GA,B,GB) in games: idx[(A,B)].append((date,GA,GB))
D=lambda s:datetime.date.fromisoformat(s)
add=0
for g in held:
    a,ga,b,gb=g[2],g[3],g[4],g[5];A,GA,B,GB=(a,ga,b,gb) if a<b else (b,gb,a,ga)
    if any(abs((D(x[0])-D(g[1])).days)<=1 and x[1]==GA and x[2]==GB for x in idx[(A,B)]): rep['held, also on the lists']+=1;continue
    games.append((g[1],A,GA,B,GB));add+=1
out=[['2017',d,A,GA,B,GB] if GA>=GB else ['2017',d,B,GB,A,GA] for (d,A,GA,B,GB) in sorted(games)]
json.dump(out,open('data/games_video_2017.json','w'),ensure_ascii=False,indent=0)
tc=collections.Counter()
for g in out:
    for t in (g[2],g[4]):
        if t in M: tc[t]+=1
both=sum(1 for g in out if g[2] in M and g[4] in M)
print('games',len(out),'| both teams rated',both,'| held-only kept',add,dict(rep),'| rated teams with a game',len(tc),'of',len(M))
print('list teams not matched to ours:',len(unm),unm.most_common(12))
print('rated teams with no game:',[t for t in M if t not in tc][:15])
