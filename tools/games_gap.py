#!/usr/bin/env python3
# tools/games_gap.py [PREFIX=dec02] [N=30] : START FROM THE RECORD. For the top N USA teams of each birth year, compare the games we hold (through the
# anchor date) with the games-played total in the weekly rank file (W-L-T). A team we hold FEWER games for has games we never captured.
# WHY (Dec 4 2026, owner 3:52 PM: "Storm versus Fury from last week is missing ... seems to be a systemic problem"): every other check starts from a game
# we already listed (missing.py, results_gap_check.py). A game that was never listed, in no swept league and no tournament, is invisible to them.
# Output: data/games_gap.json + a printed list. "held 0" usually means the team's name differs between the rank file and our games: fix the name first.
import re,json,collections,sys
pre=sys.argv[1] if len(sys.argv)>1 else 'dec02'; N=int(sys.argv[2]) if len(sys.argv)>2 else 30
h=open('index.html').read(); thru=re.search(r"MHR_THROUGH='([^']+)'",h).group(1)
gs=set(re.findall(r'\["(20\d\d)", ?"(2026-\d\d-\d\d|2027-\d\d-\d\d)", ?"([^"]+)", ?(\d+), ?"([^"]+)", ?(\d+)',h))
cnt=collections.Counter()
for y,d,a,ga,b,gb in gs:
    if d<=thru: cnt[(y,a)]+=1; cnt[(y,b)]+=1
out=[]
for nn in (15,14,13,12,11,10):
    y=str(2026-nn)
    try: rows=[l.strip().split('|') for l in open(f'data/{pre}_usa{nn}.txt') if '|' in l][:N]
    except FileNotFoundError: continue
    for rk,r in enumerate(rows,1):
        try: gp=sum(map(int,r[1].split('-')[:3]))
        except Exception: continue
        have=cnt[(y,r[0])]
        if have<gp: out.append({'year':y,'rank':rk,'team':r[0],'held':have,'played':gp,'short':gp-have,'kind':'NAME?' if have==0 else 'GAMES'})
json.dump({'through':thru,'rows':out},open('data/games_gap.json','w'),indent=0)
real=[o for o in out if o['kind']=='GAMES']; nm=[o for o in out if o['kind']=='NAME?']
print(f"through {thru}: {len(real)} teams short of games ({sum(o['short'] for o in real)} games), {len(nm)} teams to name-match first")
for o in sorted(real,key=lambda o:-o['short'])[:25]: print(f"  {o['year']} #{o['rank']} {o['team']}: hold {o['held']} of {o['played']}")
