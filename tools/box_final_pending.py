#!/usr/bin/env python3
# tools/box_final_pending.py : every FINAL in data/gs_box.json dated inside this week goes into data/pending_games.json once,
# so a game followed live (tools/live_score.py, a club game outside any tournament) is counted in the ratings, the team's record and its Season game log.
# WHY (Dec 4 2026): Mission v Storm (2013, Dec 3) was final on Game Day but missing from the team page's game log and the ratings: only tournament finals were being added.
import json,datetime
W=json.load(open('data/weekend_public.json')); B=json.load(open('data/gs_box.json')); P=json.load(open('data/pending_games.json'))
try: R=json.load(open('/tmp/r_new.json'))
except Exception: R={}
lo=W['from']; hi=(datetime.date.fromisoformat(W['to'])+datetime.timedelta(days=1)).isoformat()
have={(g[0],g[1],tuple(sorted([g[2],g[4]]))) for g in P}; n=0
for k,x in B.items():
    if not str(x.get('st','')).startswith('FINAL'): continue
    d=x.get('date','')
    if not(lo<=d<=hi): continue
    div=x['div']; key=(div,d,tuple(sorted([x['v'],x['h']])))
    if key in have: continue
    if R and (x['v'] not in R.get(div,{}) or x['h'] not in R.get(div,{})): continue   # both teams must be rated names
    P.append([div,d,x['v'],int(x['vs']),x['h'],int(x['hs'])]); have.add(key); n+=1
if n: json.dump(P,open('data/pending_games.json','w'))
print('box finals added to pending:',n)
