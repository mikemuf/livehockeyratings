#!/usr/bin/env python3
"""tools/mhr_fill_build.py YEAR [YEAR ...] -> data/games_mhr_fill.json (games from the outside site's season lists that we do not hold yet).
Rule (owner Nov 30 2026 2:00 PM): every team page shows the whole season; a game we already hold is never added twice.
A game seen from both teams' pages is ONE game; two games on one day between the same teams with the same score are TWO only when a page lists two.
Matching to what we hold: same two teams, same score, within one day. Same teams within one day at a DIFFERENT score = conflict, printed, not added."""
import json,re,sys,collections,datetime
o=json.load(open('data/mhr_fill_1130.json'));mp=json.load(open('data/mhr_fill_names.json'));h=open('index.html').read()
i=h.find('const BASE');B=json.loads(h[h.find('[',i):h.find(';\n',i)])
M=json.loads(re.search(r'const MHR\s*=\s*(\{.*?\});\n',h,re.S).group(1))
MON={m:k for k,m in enumerate(['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'],1)}
strip=lambda n:re.sub(r' (1[0-6]U|U1[0-6])( (AAA|AA|A|Tier 1|T1))?$','',re.sub(r' \([A-Z]{2}\)$','',n)).strip()
P='data/games_mhr_fill.json'
import os
old=json.load(open(P)) if os.path.exists(P) else []
years=[a for a in sys.argv[1:] if not a.startswith('--')]
# FIX Nov 30 2026 4:26 PM: BASE in the built page already contains the earlier fill. A year being rebuilt must not count its own earlier fill as
# 'held', or every fill game is found 'already held' and the year is written back EMPTY (this wiped the 2011 fill for a few minutes).
mine=collections.Counter(tuple(g) for g in old if g[0] in years);was=collections.Counter(g[0] for g in old if g[0] in years)
old=[g for g in old if g[0] not in years];out=[];rep=collections.Counter();conf=[]
for y in years:
    ours_n={re.sub(r'[^a-z0-9]+',' ',n.lower()):n for n in M.get(y,{})}
    def opp(n):
        if n in mp.get(y,{}): return mp[y][n]
        s=strip(n);k=re.sub(r'[^a-z0-9]+',' ',s.lower())
        return ours_n.get(k,s)
    views=collections.defaultdict(lambda:collections.Counter())  # game key -> {viewer: count}
    for key,t in o.items():
        if not key.startswith(y+'_'):continue
        for l in t.split('\n'):
            f=l.split('|')
            if f[1] not in mp[y]: rep['team not mapped']+=1;continue
            a=mp[y][f[1]];b=opp(f[3]);mo,d=f[2].split();m=MON[mo];date='%d-%02d-%02d'%(2026 if m>=7 else 2027,m,int(d))
            if date>datetime.date.today().isoformat() or a==b: continue
            ga,gb=int(f[6]),int(f[7])
            A,GA,Bn,GB=(a,ga,b,gb) if a<b else (b,gb,a,ga)
            views[(date,A,GA,Bn,GB)][a]+=1
    games=[]
    for k,v in views.items(): games+= [k]*max(v.values())
    held=collections.defaultdict(list)
    for g in B:
        if g[0]!=y: continue
        if mine[tuple(g[:6])]>0: mine[tuple(g[:6])]-=1; continue
        held[frozenset((g[2],g[4]))].append([g[1],{g[2]:g[3],g[4]:g[5]},False])
    dd=lambda a,b:abs((datetime.date.fromisoformat(a)-datetime.date.fromisoformat(b)).days)
    for date,A,GA,Bn,GB in sorted(games):
        hs=held.get(frozenset((A,Bn)),[])
        m=[x for x in hs if not x[2] and dd(x[0],date)<=1 and x[1].get(A)==GA and x[1].get(Bn)==GB]
        if not m: m=[x for x in hs if not x[2] and dd(x[0],date)<=5 and x[1].get(A)==GA and x[1].get(Bn)==GB]
        if m: m[0][2]=True;rep[y+' already held']+=1;continue
        c=[x for x in hs if not x[2] and dd(x[0],date)<=1]
        if c: c[0][2]=True;conf.append((y,date,A,GA,Bn,GB,'we hold',c[0][0],c[0][1]));rep[y+' score conflict']+=1;continue
        w=[A,GA,Bn,GB] if GA>=GB else [Bn,GB,A,GA]
        out.append([y,date]+w);rep[y+' ADD']+=1
    left=sum(1 for hs in held.values() for x in hs if not x[2]);rep[y+' ours not on the outside lists']=left
# ENFORCED CHECK: a rebuilt year may not shrink by more than a tenth without --force.
now=collections.Counter(g[0] for g in out)
bad=[y for y in years if was[y] and now[y]<0.9*was[y]]
if bad and '--force' not in sys.argv: print('STOP: fill would shrink for',[(y,was[y],now[y]) for y in bad],'- nothing written'); sys.exit(2)
json.dump(old+out,open(P,'w'),separators=(',',':'))
for k in sorted(rep):print(k,rep[k])
print('conflicts',len(conf));[print('  ',c) for c in conf[:15]]
json.dump(conf,open('data/mhr_fill_conflicts.json','w'),indent=0)

# one game once (Dec 1 2026): after any rebuild of the fill, run  python3 build/build.py && python3 tools/fill_dedupe.py && python3 build/build.py
