#!/usr/bin/env python3
"""Regression fixture from the brief: Sarnia 2016 Pool D, snapshot Fri Dec 4 2026 12:02 PM CT."""
import sys;sys.path.insert(0,'tools/scenario')
from engine import *
T=['Vaughan','Sarnia','Toronto','Buffalo','Detroit'];R=dict(win=2,tie=1,loss=0,advance=2)
F=[('Buffalo','Vaughan',1,1),('Toronto','Detroit',5,4),('Vaughan','Detroit',5,4),('Sarnia','Toronto',2,1)]
G=[('Detroit','Buffalo'),('Toronto','Vaughan'),('Sarnia','Buffalo'),('Detroit','Sarnia'),('Toronto','Buffalo'),('Vaughan','Sarnia')]
p=points(T,F,R);assert dict(p)=={'Vaughan':3,'Sarnia':2,'Toronto':2,'Buffalo':1,'Detroit':0},p
S={t:status(t,T,F,G,R) for t in T}
d=S['Detroit'];assert (d['total'],d['in'],d['tie'],d['out'])==(729,1,43,685),d
assert set(d['must'])=={('Detroit','Buffalo'),('Detroit','Sarnia')},d['must']
assert all(S[t]['label'] not in ('Clinched','Eliminated') for t in T)
# the one outright path
co=[c for c,pp in branches(T,F,G,R) if classify('Detroit',pp,2)=='in'][0];assert co==('A','B','T','A','T','A'),co
# winning out puts each of the other four in on points
for t in ('Vaughan','Sarnia','Toronto','Buffalo'):
    pk={g:('A' if g[0]==t else 'B') for g in G if t in g};s=status(t,T,F,G,R,pk);assert s['tie']==0 and s['out']==0,(t,s)
# a tie gives one point to each side; home/away reversed gives the same answer
assert points(T,[('Buffalo','Vaughan',1,1)],R)['Buffalo']==1==points(T,[('Vaughan','Buffalo',1,1)],R)['Vaughan']
G2=[(b,a) for a,b in G];d2=status('Detroit',T,F,G2,R);assert (d2['in'],d2['tie'],d2['out'])==(1,43,685)
# a game listed twice is refused
try: list(branches(T,F,G+[('Buffalo','Detroit')],R));raise SystemExit('duplicate not caught')
except AssertionError: pass
# historical rate example from the brief (0.5-1 band)
n,w,t,l=1628,947,167,514;assert (round(100*t/n,1),round(100*l/n,1),round(100*(t+l)/n,1))==(10.3,31.6,41.8)
print('Pool D fixture: ALL CHECKS PASS');[print(' ',t,S[t]['label'],{k:S[t][k] for k in ('in','tie','out')},'must win:',S[t]['must']) for t in T]
