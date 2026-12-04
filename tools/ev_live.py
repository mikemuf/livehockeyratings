#!/usr/bin/env python3
# tools/ev_live.py DIV SEASON "id~Visitor~Home~vs~hs~STATUS ## ..." [--date 2026-12-04]
# Live and final scores for ANY tournament that has a page on the site (not only the marquee one). WHY (Dec 4 2026, owner 9:51 AM): the 2013 Tier 1 Elite
# games showed "Started" with no score while Sarnia had scores: only the marquee tournament was being read.
# The rows come from the tournament's Games tab (see data/WEEKEND_SOURCES.md, "EVERY TOURNAMENT IS READ LIVE"). Each row is matched to one of the event's
# games of that day by the two team names (the list's spelling differs from ours), then handed to tools/live_score.py with OUR names and the game's start time.
import json,sys,re,difflib,subprocess,datetime,zoneinfo
div,season,rows=sys.argv[1],sys.argv[2],[r.strip() for r in sys.argv[3].split('##') if r.strip()]
day=sys.argv[sys.argv.index('--date')+1] if '--date' in sys.argv else datetime.datetime.now(zoneinfo.ZoneInfo('America/Chicago')).date().isoformat()
W=json.load(open('data/weekend_public.json'))
G=[g for e in (W.get('evs') or {}).get(div,[]) for g in e.get('games',[]) if g.get('date')==day]
DROP={'jr','jr.','aaa','elite','hockey','club','the','junior'}
def n(s): return ''.join(w for w in re.sub(r'[^a-z0-9 ]',' ',s.lower().replace('little caps','little capitals').replace('nj ','north jersey ').replace('st louis','st louis').replace('blue jackets','bluejackets').replace('young nationals','nationals').replace('bk selects','bishop kearney selects').replace('philadelphia hc','philadelphia hockey club').replace('guelph gryphons','guelph gryphons')).split() if w not in DROP)
def sim(a,b): return difflib.SequenceMatcher(None,n(a),n(b)).ratio()
out=[];bad=[]
MN=['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec']; d=datetime.date.fromisoformat(day)
for r in rows:
    p=r.split('~')
    if len(p)<6: continue
    i,v,h,vs,hs,st=p[:6]; best=None
    for g in G:
        for (a,b) in ((g['a'],g['b']),(g['b'],g['a'])):
            s=min(sim(v,a),sim(h,b))
            if best is None or s>best[0]: best=(s,a,b,g)
    if not best or best[0]<0.72: bad.append((r,best and (round(best[0],2),best[1],best[2]))); continue
    _,a,b,g=best; ct=g.get('ct0') or g.get('ct')
    out.append(f"{i}~{season}~{a}~{b}~{MN[d.month-1]} {d.day}, {d.year}, {ct}~{g.get('rink','')}~{vs}~{hs}~{st}")
print('matched',len(out),'of',len(rows))
for b in bad: print('  NOT MATCHED',b)
if out: print(subprocess.run(['python3','tools/live_score.py',div,' ## '.join(out)],capture_output=True,text=True).stdout.strip()[:600])
