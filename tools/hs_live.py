#!/usr/bin/env python3
# tools/hs_live.py "8:00 AM~U13~Visitor~Home~3-1~U13-1 ## ..." [--date 2026-12-04]
# Hamilton Steel Classic (club site, hamiltonsteelhockeyclub.com/Tournaments/1235/Schedule/): rows from window.__hs() (localStorage.__mpd_hs), times Eastern.
# A row with a score is FINAL once 70 minutes have passed since its start, otherwise IN PROGRESS. Ids are made up: 9 + age + game number (U13-1 -> 9013001).
import sys,subprocess,datetime,zoneinfo,collections
AGE={'U15':'2012','U14':'2013','U13':'2014','U12':'2015','U11':'2016','U10':'2017'}
day=sys.argv[sys.argv.index('--date')+1] if '--date' in sys.argv else datetime.datetime.now(zoneinfo.ZoneInfo('America/Toronto')).date().isoformat()
now=datetime.datetime.now(zoneinfo.ZoneInfo('America/Toronto')); by=collections.defaultdict(list)
for r in [x.strip() for x in sys.argv[1].split('##') if x.strip()]:
    t,age,v,h,sc,no=(r.split('~')+['']*6)[:6]
    if not sc or age not in AGE: continue
    st=datetime.datetime.strptime(day+' '+t,'%Y-%m-%d %I:%M %p').replace(tzinfo=zoneinfo.ZoneInfo('America/Toronto'))
    vs,hs=sc.split('-'); gid=9000000+int(age[1:])*1000+int(no.split('-')[1])
    by[AGE[age]].append(f"{gid}~{v}~{h}~{vs}~{hs}~{'FINAL' if (now-st).total_seconds()>=70*60 else 'IN PROGRESS'}")
for div,rows in sorted(by.items()):
    print(div, subprocess.run(['python3','tools/ev_live.py',div,'91235',' ## '.join(rows),'--date',day],capture_output=True,text=True).stdout.strip()[:900])
