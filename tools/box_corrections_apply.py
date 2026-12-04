#!/usr/bin/env python3
# tools/box_corrections_apply.py : re-apply every correction in data/box_corrections.json to data/gs_box.json.
# WHY (Dec 4 2026): a correction was a note ("re-apply after any re-read of this box"); a live game is re-read every 15 minutes, so a hand fix was wiped
# by the next read. Now tools/live_pub.sh runs this before every build, so a correction survives any re-read.
# A correction: {"key": "<div>|<season>|<game>", "goal": "<PERIOD> <M:SS> ...", "was": [[num,name,null],...], "now": [[...]], "why": "..."}.
# It is applied when the goal at that period and clock still lists exactly the "was" players; if the goal already equals "now" nothing happens;
# if it is something else, the line is printed as CHECK and left alone (the source changed: a person must look).
import json
B=json.load(open('data/gs_box.json')); C=json.load(open('data/box_corrections.json')); n=0
norm=lambda t:t.lstrip('0') or '0'
ppl=lambda L:[[str(p[0]),p[1]] for p in L]
for c in C:
    g=B.get(c['key'])
    if not g: continue
    per,clk=c['goal'].split()[:2]
    hit=[x for x in g.get('goals',[]) if x[0]==per and norm(x[1])==norm(clk)]
    if not hit: print('CHECK no goal at',c['key'],c['goal']); continue
    x=hit[0]
    if ppl(x[3])==ppl(c['now']): continue
    if ppl(x[3])==ppl(c['was']): x[3]=c['now']; n+=1
    else: print('CHECK source changed',c['key'],c['goal'],x[3])
if n: json.dump(B,open('data/gs_box.json','w'),ensure_ascii=False)
print('box corrections applied:',n,'of',len(C))
