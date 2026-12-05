#!/usr/bin/env python3
"""tools/plan_import.py SEASON "id~Visitor~Home~vs-hs~LIVE|FINAL[ OT|SO] ## ..." [DAY] : import scores read from ONE source's game list, for ANY game.
Each row is matched to the day's GAME PLAN rows of that source only (data/game_plan_<date>.json, made by tools/game_plan.py), so the team names
come out as OUR names and the birth year is the plan's. A row that matches no plan row, or two, is printed and NOT imported. Then tools/live_score.py.
Built Dec 4 2026 (owner 11:35 PM: a source and an executable plan for every single game). Game details: tools/live_full.py as before."""
import json,sys,re,subprocess,datetime,zoneinfo,collections
L='/home/claude/livehockeyratings/'; season=sys.argv[1]; rows=[r.strip() for r in sys.argv[2].split('##') if r.strip()]
now=datetime.datetime.now(zoneinfo.ZoneInfo('America/Chicago')); dom=int(sys.argv[3]) if len(sys.argv)>3 else now.day
date=now.replace(day=dom).date(); PL=json.load(open(L+f'data/game_plan_{date.isoformat()}.json'))
cand=[r for s,rs in PL['sources'].items() if ('/seasons/'+season+'/') in s+'/' or s.rstrip('/').endswith(season) for r in rs]
STOPW={'jr','jr.','the','hockey','club','aaa','aa','elite','team','st','st.','major','minor','academy','u10','u11','u12','u13','u14','u15','u16','10u','11u','12u','13u','14u','15u','15o','16u','18u'}
def words(s): return {w for w in re.sub(r'[^a-z0-9 ]',' ',s.lower()).split() if w not in STOPW and len(w)>2}
AGE={'2011':r'15o|15u|u16|2011|15 only','2012':r'14u|u15|2012|bantam major','2013':r'13u|13o|u14|2013|bantam minor|13 only','2014':r'12u|u13|2014|peewee major','2015':r'11u|u12|2015|peewee minor','2016':r'10u|u11|2016|squirt major','2017':r'9u|u10|2017|squirt minor'}
out=collections.defaultdict(list); bad=[]
for r in rows:
    f=r.split('~')
    if len(f)<5: bad.append(('BAD ROW',r)); continue
    gid,v,h,sc,st=f[:5]; m=re.match(r'(\d+)-(\d+)',sc)
    if not m: continue
    wv,wh=words(v),words(h); hit=[]
    for c in cand:
        t,div,a,b=c[:4]; wa,wb=words(a),words(b)
        same=lambda x,y: bool(x) and bool(y) and (x<=y or y<=x)
        fw=(same(wv,wa) and same(wh,wb)); rv=(same(wv,wb) and same(wh,wa))
        if not(fw or rv): continue
        if c[4] and ('/'+gid) in c[4]: hit=[(c,bool(fw))]; break
        hit.append((c,bool(fw)))
    if len(hit)>1:   # same clubs at two ages on one list: the row's own age words decide
        k=[x for x in hit if re.search(AGE.get(x[0][1],'$^'),(v+' '+h).lower())]
        if len(k)==1: hit=k
    if len(hit)!=1: bad.append(('NO PLAN ROW' if not hit else 'TWO PLAN ROWS',r)); continue
    c,fw=hit[0]; t,div,a,b=c[:4]; vs,hs=m.group(1),m.group(2)
    V,H,VS,HS=(a,b,vs,hs) if fw else (b,a,vs,hs)   # visitor/home as the SOURCE lists them, names as ours
    if not fw: V,H=b,a
    status='IN PROGRESS' if 'LIVE' in st.upper() else ('FINAL'+(' OT' if re.search(r'\bOT\b',st+sc) else '')+(' SO' if re.search(r'\bSO\b',st+sc) else ''))
    out[div].append(f"{gid}~{season}~{V}~{H}~{date.strftime('%b')} {date.day}, {date.year}, {t}~~{VS}~{HS}~{status}")
for div,rs in out.items():
    p=subprocess.run(['python3',L+'tools/live_score.py',div,' ## '.join(rs)],capture_output=True,text=True,cwd=L)
    print(div,(p.stdout.strip().split('\n') or [''])[-1][:300],p.stderr.strip()[-200:])
for b in bad: print('   ***',b[0],':',b[1])
print('plan rows for this source:',len(cand),'| rows given:',len(rows),'| imported:',sum(len(x) for x in out.values()),'| not matched:',len(bad))
