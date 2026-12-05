#!/usr/bin/env python3
"""tools/cmp2full.py FILE : box scores read with the browser's compact reader (localStorage.__mpd_rdid + __mpd_cmp) -> the site.
One game per line:  ID~SEASON~DIV~Mon D, YYYY, TIME~OurVisitor~OurHome~SRC VISITOR NAME (as the page prints it, upper case)~vs~hs~STATUS~RAW
RAW is the reader's text: "1ST|14:40|#97 NAME|#18 NAME|TEAM NAME|02:21|PP|#26 NAME|TEAM|2ND|..." (a period with 'No Goals' is fine). Add --boxonly when the game already exists. Creates the game (tools/live_score.py) and its goals (tools/live_full.py).
Built Dec 5 2026 so a box read by game id needs no hand typing of goal lines."""
import sys,re,subprocess,collections
L='/home/claude/livehockeyratings/'; per={'1ST':'1','2ND':'2','3RD':'3','OT':'O','OT1':'O','SO':'S'}
by=collections.defaultdict(list); full=[]
for ln in open(sys.argv[1]):
    ln=ln.rstrip('\n')
    if not ln.strip(): continue
    gid,season,div,when,V,H,srcv,vs,hs,status,raw=ln.split('~',10)
    toks=[t.strip() for t in raw.split('|') if t.strip()]; p=None; goals=[]; i=0; cnt={'v':0,'h':0}
    while i<len(toks):
        t=toks[i]
        if t.upper() in per: p=per[t.upper()]; i+=1; continue
        if re.match(r'^\d\d:\d\d$',t):
            tm=t; i+=1; fl=[]; pl=[]
            while i<len(toks) and toks[i] in ('PP','SH','GWG','EN','PS'): fl.append(toks[i]); i+=1
            while i<len(toks) and toks[i].startswith('#'): pl.append(toks[i][1:].strip()); i+=1
            team=toks[i] if i<len(toks) else ''; i+=1
            side='v' if team.upper().startswith(srcv.upper()) else 'h'; cnt[side]+=1
            goals.append(f"{p}{tm}{side}:{'/'.join(pl)}"+(('['+','.join(fl)+']') if fl else ''))
            continue
        i+=1
    if (cnt['v'],cnt['h'])!=(int(vs),int(hs)) and 'SO' not in status: print('*** GOAL COUNT',gid,cnt,'score',vs,hs,'-> NOT IMPORTED'); continue
    by[div].append(f"{gid}~{season}~{V}~{H}~{when}~~{vs}~{hs}~{status}"); full.append(f"{gid} {status} {vs}-{hs} G [] :: "+';'.join(goals))
BOXONLY='--boxonly' in sys.argv   # Dec 5 2026: games already created by another importer (ev_live.py): file the goals only
for div,rs in ({} if BOXONLY else by).items():
    r=subprocess.run(['python3',L+'tools/live_score.py',div,' ## '.join(rs)],capture_output=True,text=True,cwd=L); print(div,(r.stdout.strip().split('\n') or [''])[-1][:160],r.stderr[-200:])
open('/tmp/cmp_full.txt','w').write('\n'.join(full)+'\n')
r=subprocess.run(['python3',L+'tools/live_full.py','/tmp/cmp_full.txt'],capture_output=True,text=True,cwd=L); print((r.stdout.strip().split('\n') or [''])[-1][:200],r.stderr[-200:])
