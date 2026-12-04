#!/usr/bin/env python3
# tools/results_gap_check.py [--ack "reason"] : stops a publish when a game on this week's schedule list was played on an EARLIER day,
# both teams are rated, and no result is on file. WHY (Dec 4 2026): Thursday's league games sat on Game Day with no result until the owner asked.
# A game with no place to read it from is acknowledged once with a reason (--ack writes every current gap into data/results_gap_ok.json); it is then listed, not blocking.
import json,sys,datetime,zoneinfo
W=json.load(open('data/weekend_public.json')); P=json.load(open('data/pending_games.json'))
try: R=json.load(open('/tmp/r_new.json'))
except Exception: R={}
try: OK=json.load(open('data/results_gap_ok.json'))
except Exception: OK={}
today=datetime.datetime.now(zoneinfo.ZoneInfo('America/Chicago')).date(); yr=int(W['from'][:4])
MN={m:i+1 for i,m in enumerate(['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'])}
have={(g[0],g[1],frozenset([g[2],g[4]])) for g in P}; gaps=[]
for div,D in W.get('divs',{}).items():
    for k in (D.get('nextwk') or {}).get('kinds',[]):
        for d in k.get('days',[]):
            p=str(d.get('d','')).split()
            if len(p)<3 or p[1] not in MN: continue
            dt=datetime.date(yr,MN[p[1]],int(p[2]))
            if not(dt<today): continue
            for g in d.get('g',[]):
                a,b=g[1],g[2]
                if R and (a not in R.get(div,{}) or b not in R.get(div,{})): continue
                if (div,dt.isoformat(),frozenset([a,b])) in have: continue
                gaps.append(f"{div}|{dt.isoformat()}|{a}|{b}|{k.get('name','')}")
if '--ack' in sys.argv:
    why=sys.argv[sys.argv.index('--ack')+1]
    for x in gaps: OK.setdefault(x,why)
    json.dump(OK,open('data/results_gap_ok.json','w'),indent=1,ensure_ascii=False)
bad=[x for x in gaps if x not in OK]
print('results gap: %d played games with no result (%d acknowledged)'%(len(gaps),len(gaps)-len(bad)))
for x in bad: print('  NO RESULT',x)
if bad: print('PUBLISH STOPPED: run the results sweep (data/WEEKEND_SOURCES.md, last section) or acknowledge with --ack "reason"'); sys.exit(1)
