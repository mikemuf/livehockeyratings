#!/usr/bin/env python3
"""tools/box_gap.py : games on team pages with no "Who scored" box, by birth year. Printed at every publish (live_pub.sh)
and carried in the CEO morning report until it stops falling. Writes data/box_gap.json. Why: PREVENTION.md, Dec 1 2026."""
import json,collections,datetime
s=open('index.html').read(); i=s.find('const BASE = '); j=s.find('];\n',i); B=json.loads(s[i+13:j+1])
have=set()
for v in json.load(open('vbox.json')): have.add((v[0],v[1][:7],frozenset((v[2],v[4]))))
for v in json.load(open('data/gs_box.json')).values(): have.add((v['div'],v['date'][:7],frozenset((v['v'],v['h']))))
n=collections.Counter(); c=collections.Counter()
for x in B:
    n[x[0]]+=1; c[x[0]]+=(x[0],x[1][:7],frozenset((x[2],x[4]))) in have
out={y:{'games':n[y],'no_box':n[y]-c[y]} for y in sorted(n) if y.isdigit()}
json.dump({'at':datetime.datetime.now().isoformat(timespec='minutes'),'by_year':out},open('data/box_gap.json','w'),indent=1)
print('games with no box score:',sum(v['no_box'] for v in out.values()),'of',sum(v['games'] for v in out.values()),'|',' '.join('%s:%d'%(y,v['no_box']) for y,v in out.items()))
