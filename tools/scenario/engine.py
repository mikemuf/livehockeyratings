#!/usr/bin/env python3
"""Playoff scenario engine (owner's brief, Dec 4 2026). Pure standings math, no page, no odds.
rules: {'win':2,'tie':1,'loss':0,'advance':2}. finals: [(a,b,ga,gb)]. remaining: [(a,b)] each once. picks: {(a,b):'A'|'T'|'B'} fixes a game.
status(team) -> counts over every branch: in (in on points), tie (tied across the cut-off, tiebreak needed), out; plus must-win games."""
import itertools,collections
def points(teams,finals,rules):
    p=collections.Counter({t:0 for t in teams})
    for a,b,ga,gb in finals:
        if ga>gb: p[a]+=rules['win'];p[b]+=rules['loss']
        elif gb>ga: p[b]+=rules['win'];p[a]+=rules['loss']
        else: p[a]+=rules['tie'];p[b]+=rules['tie']
    return p
def branches(teams,finals,remaining,rules,picks=None):
    picks=picks or {}; base=points(teams,finals,rules)
    seen=set()
    for g in remaining:
        k=frozenset(g); assert k not in seen,'same game listed twice'; seen.add(k)
    opts=[[picks[g]] if g in picks else ['A','T','B'] for g in remaining]
    for combo in itertools.product(*opts):
        p=collections.Counter(base)
        for (a,b),o in zip(remaining,combo):
            if o=='A': p[a]+=rules['win'];p[b]+=rules['loss']
            elif o=='B': p[b]+=rules['win'];p[a]+=rules['loss']
            else: p[a]+=rules['tie'];p[b]+=rules['tie']
        yield combo,p
def classify(team,p,n):
    above=sum(1 for t in p if p[t]>p[team]); tied=sum(1 for t in p if p[t]==p[team])
    if above>=n: return 'out'
    if above+tied<=n: return 'in'
    return 'tie'
def status(team,teams,finals,remaining,rules,picks=None):
    c=collections.Counter(); alive=[]
    for combo,p in branches(teams,finals,remaining,rules,picks):
        r=classify(team,p,rules['advance']); c[r]+=1
        if r!='out': alive.append(combo)
    total=sum(c.values()); must=[]
    for i,(a,b) in enumerate(remaining):
        if team not in (a,b) or not alive: continue
        need='A' if team==a else 'B'
        if all(co[i]==need for co in alive): must.append((a,b))
    label='Clinched' if c['in']==total else 'Eliminated' if c['out']==total else ('Must win' if must else 'Still alive')
    return dict(team=team,total=total,**{k:c[k] for k in ('in','tie','out')},must=must,label=label,alive=alive)
