#!/usr/bin/env python3
# tools/top_audit.py [N=10] [--strict] : START FROM THE TEAMS. For the top N of every birth year: what does the week's list hold for it?
# Flags: NOTHING (no game listed), UNRATED-ONLY (every listed game is against a team with no rating: usually a wrong team or wrong age).
# WHY (Dec 4 2026): #1 v #2 in the 2014 birth year played a four-game series that was not on the site; #1 showed "No games listed" and #2 showed one game
# against "Novi Fire Cats 14", a 14-and-under team filed under the 2014 birth year. Nobody asked why the top two teams had nothing real listed.
# --strict exits 1 unless every flagged team is acknowledged in data/top_audit_ok.json ({"2014|Team": "idle this week, club site checked Dec 3"}).
import json,sys
N=int(sys.argv[1]) if len(sys.argv)>1 and sys.argv[1].isdigit() else 10
W=json.load(open('data/weekend_public.json')); R=json.load(open('/tmp/r_new.json'))
try: OK=json.load(open('data/top_audit_ok.json'))
except Exception: OK={}
bad=[]
for div in sorted(W.get('divs',{})):
    if div not in R: continue
    D=W['divs'][div]; G={}
    for k in (D.get('nextwk') or {}).get('kinds',[]):
        for d in k['days']:
            for g in d['g']:
                for a,b in ((g[1],g[2]),(g[2],g[1])): G.setdefault(a,[]).append((b,k['name']))
    for e in (W.get('evs') or {}).get(div,[]):
        for g in e.get('games',[]):
            for a,b in ((g['a'],g['b']),(g['b'],g['a'])): G.setdefault(a,[]).append((b,(e.get('fmt') or {}).get('name','')))
    top=sorted(((v.get('na') or 9999,t) for t,v in R[div].items() if v.get('na')))[:N]
    for na,t in top:
        gs=G.get(t,[])
        flag='NOTHING' if not gs else ('UNRATED-ONLY' if all(o not in R[div] or not R[div][o].get('rating') for o,_ in gs) else '')
        if flag and f'{div}|{t}' not in OK: bad.append(f'{div} #{na} {t}: {flag}'+(' ('+'; '.join(sorted({o for o,_ in gs}))[:60]+')' if gs else ''))
print('top-%d audit: %d teams with nothing real listed'%(N,len(bad)))
for b in bad: print('  ',b)
if bad and '--strict' in sys.argv: sys.exit(1)
