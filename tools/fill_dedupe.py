#!/usr/bin/env python3
"""tools/fill_dedupe.py [--check] : one game must be on our pages ONCE.
THE BUG (found Dec 1 2026, 5 AM, through the game-sheet links): the season fill brought some opponents in under the outside list's long
name ("Alaska Oilers 12U AA") while the same team was already on our pages as "Alaska Oilers", so the same game sat on the pages twice
and counted twice in the live ratings of 2014 and 2015 (575 games in 2014, 2015, 2016).
RULE: a name that ends in an age level (12U AA, 11U A, U13 AAA ...) is THE SAME TEAM as the name without it when at least two of its
games are exact copies (date, opponent, both scores) of the short name's games. Then every game under the long name is renamed to the
short one and exact copies are dropped (a true doubleheader with the same score twice is kept: copies are only dropped beyond the
largest number listed under any one spelling). A long name with no such evidence is left alone (it may be a different team, e.g. a
club's AA team). --check only counts and exits 1 when a copy is on the pages (run in live_pub.sh after the build)."""
import json,re,sys,collections
SUF=re.compile(r'\s+(\d\dU|U\d\d)( AAA| AA| A| Prep| Tier 1)?$')
base=lambda t: SUF.sub('',t).strip()
def gkey(x,al={}):
    a,b=(al.get((x[0],x[2]),x[2]),x[3]),(al.get((x[0],x[4]),x[4]),x[5]); return (x[0],x[1])+tuple(sorted([a,b]))
def aliases(G):
    ev=collections.Counter(); names=collections.defaultdict(set)
    for x in G: names[x[0]].update((x[2],x[4]))
    cand={(d,t):base(t) for d in names for t in names[d] if SUF.search(t) and base(t) in names[d]}
    seen=collections.defaultdict(set)
    for x in G: seen[gkey(x,cand)].add(frozenset((x[2],x[4])))
    for x in G:
        for t in (x[2],x[4]):
            if (x[0],t) in cand and len(seen[gkey(x,cand)])>1: ev[(x[0],t)]+=1
    return {k:cand[k] for k in cand if ev[k]>=2}
def copies(G):
    al=aliases(G); raw=collections.defaultdict(collections.Counter)
    for x in G: raw[gkey(x,al)][frozenset((x[2],x[4]))]+=1
    return al,sum(sum(c.values())-max(c.values()) for c in raw.values() if len(c)>1),raw
if __name__=='__main__':
    s=open('index.html').read(); i=s.find('const BASE = '); j=s.find('];\n',i); B=json.loads(s[i+13:j+1])
    al,n,raw=copies(B)
    if '--check' in sys.argv:
        print('same game twice on the pages:',n,'| long names proven to be a short-name team:',len(al)); sys.exit(1 if n else 0)
    F=json.load(open('data/games_mhr_fill.json')); json.dump(F,open('data/games_mhr_fill.before_dedupe.json','w'))
    fill=collections.Counter(tuple(g) for g in F)
    rest=collections.Counter(tuple(x) for x in B); rest.subtract(fill)          # games on the pages that are NOT from the fill
    have=collections.Counter()
    for x,c in rest.items():
        if c>0: have[gkey(list(x),al)]+=c
    out=[]; dropped=0; renamed=0
    allow={k:max(c.values()) for k,c in raw.items()}
    for g in F:
        g2=list(g)
        for p in (2,4):
            if (g[0],g[p]) in al: g2[p]=al[(g[0],g[p])]; renamed+=1
        k=gkey(g2)
        if have[k]>=allow.get(k,1): dropped+=1; continue
        have[k]+=1; out.append(g2)
    json.dump(out,open('data/games_mhr_fill.json','w'))
    print('copies on the pages',n,'| names merged',len(al),'| fill games',len(F),'->',len(out),'dropped',dropped,'renamed sides',renamed)
    for (d,t),b in sorted(al.items())[:12]: print('  ',d,t,'->',b)
