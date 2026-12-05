#!/usr/bin/env python3
"""tools/day_sources.py [DAY] : every score source that has games on the day (default today), from data/nextwk/<week>/sources.json,
with the number of games each holds. THE LIVE CHECK READS EVERY ONE OF THESE, not a list kept in Claude's head (owner Dec 4 2026 11:30 PM:
"How does a game like the Reapers not have a live scoring?" Its season, 15356, was in this file with a game on the day; nothing made the check open it)."""
import json,sys,glob,datetime,zoneinfo
d=sys.argv[1] if len(sys.argv)>1 else str(datetime.datetime.now(zoneinfo.ZoneInfo('America/Chicago')).day)
f=sorted(glob.glob('/home/claude/livehockeyratings/data/nextwk/*/sources.json'))[-1]; S=json.load(open(f))
rows=sorted(((v.get(d,0),u) for u,v in S.items() if v.get(d)),reverse=True)
print('day',d,'|',len(rows),'sources |',sum(n for n,_ in rows),'games | from',f.split('/')[-2])
for n,u in rows: print('%4d  %s'%(n,u))
