#!/usr/bin/env python3
"""desk_ingest.py FILE  - import a SCORES-A desk document (text pasted from Drive).
Lines: SEASON~GAME~AGE~V~H~vs~hs~LIVE|FINAL then GOAL~period~mm:ss~V|H~#N NAME~#N A1~#N A2~flags
Scores go through ev_live.py (per age), boxes of FINAL games through live_full.py.
Dec 4 2026: built so a helper desk's reading goes on the site without the lead re-reading it."""
import sys,re,subprocess,collections
AGE={'13O':2013,'13U':2013,'14U':2012,'15O':2011,'12U':2014,'11U':2015,'10U':2016,'9U':2017}  # Dec 5 2026 3:45 PM: 10U was missing, so Sarnia 3204945's final was silently dropped for 90 minutes
t=open(sys.argv[1]).read().replace('\\','')
games=[];cur=None
for ln in t.split('\n'):
    p=[x.strip() for x in ln.strip().split('~')]
    if len(p)>=8 and p[0].isdigit() and len(p[0])>=4 and p[1].isdigit():
        cur=dict(season=p[0],id=p[1],age=p[2],v=p[3],h=p[4],vs=p[5],hs=p[6],st=p[7].upper(),goals=[]); games.append(cur)
    elif cur and len(p)>=5 and p[0].isdigit() and len(p[0])<3 and p[3].upper() in ('V','H'):
        p=['GOAL']+p[1:]   # Dec 4 2026: one desk numbers its goal lines (1~period~time~side~...) instead of writing GOAL
    if p[0]=='GOAL' and cur and len(p)>=5 and not (len(p)>=8 and p[1].isdigit() and len(p[1])>5):
        per={'OT':'4','SO':'5'}.get(p[1].upper(),p[1]); side=p[3].lower()
        nm=lambda s: re.sub(r'^#0*(\d)',r'\1',s).lstrip('#').strip()
        who='/'.join(nm(x) for x in p[4:7] if x)
        fl=(p[7] if len(p)>7 else '').replace(',','][')
        cur['goals'].append(f"{per}{p[2]}{side}:{who}"+(f"[{fl}]" if fl else ''))
by=collections.defaultdict(list)
for g in games:
    if g['age'] not in AGE: continue
    by[(AGE[g['age']],g['season'])].append(f"{g['id']}~{g['v']}~{g['h']}~{g['vs']}~{g['hs']}~"+('FINAL' if g['st'].startswith('FINAL') else 'IN PROGRESS'))
for (yr,se),rows in by.items():
    r=subprocess.run(['python3','tools/ev_live.py',str(yr),se,' ## '.join(rows)],capture_output=True,text=True)
    print(yr,se,len(rows),'rows ->',(r.stdout.strip().split('\n') or [''])[-1][:160],r.stderr[-200:])
def _ok(g):   # Dec 4 2026: a shootout final ('FINAL SO') has one goal line fewer than the score (the deciding goal has no line)
    d=int(g['vs'])+int(g['hs'])-len(g['goals']); return d==0 or (d==1 and 'SO' in g['st'])
box=[f"{g['id']} {'FINAL (OT/SO)' if ('SO' in g['st'] or 'OT' in g['st']) else 'FINAL'} {g['vs']}-{g['hs']} G [] :: "+';'.join(g['goals']) for g in games if g['st'].startswith('FINAL') and g['goals'] and g['age'] in AGE and _ok(g)]
skipped=[g['id'] for g in games if g['st'].startswith('FINAL') and g['age'] in AGE and not _ok(g)]
open('/tmp/gs/desk_box.txt','w').write('\n'.join(box)+'\n')
if box:
    r=subprocess.run(['python3','tools/live_full.py','/tmp/gs/desk_box.txt'],capture_output=True,text=True)
    print('boxes',len(box),(r.stdout.strip().split('\n') or [''])[-1][:300],r.stderr[-300:])
print('goal count did not match score (box not imported):',skipped)
