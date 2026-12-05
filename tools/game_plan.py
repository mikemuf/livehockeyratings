#!/usr/bin/env python3
"""tools/game_plan.py [DAY-OF-MONTH] [--strict] : THE SCORE-SOURCE PLAN. One row for EVERY game on our schedule for the day: where its score is read.
OWNER, Dec 4 2026 11:35 PM: "Every single game should have the scoring source before the games are played. And when the games come up, then you
execute. This should all be done during the week." A game with no source is a job to finish BEFORE the day, never a surprise after it.
Source of a game, in order: (1) the exact game page the research slate saved for it (player/build/helper/slate_*_grok.json: page, season);
(2) the event or league of its schedule section (KIND below); (3) nothing = NO SOURCE (printed, counted, and with --strict the exit code is 1).
Writes data/game_plan_<date>.json = {source: [[time, year, visitor, home, game page or '', section]...]} in start-time order, and prints the day's
read list: every source with its game count. The live check walks THAT list. tools/live_pub.sh runs --strict for tomorrow from Thursday on."""
import json,sys,re,glob,datetime,zoneinfo,collections
L='/home/claude/livehockeyratings/'
now=datetime.datetime.now(zoneinfo.ZoneInfo('America/Chicago'))
args=[a for a in sys.argv[1:] if not a.startswith('--')]; dom=int(args[0]) if args else now.day
W=json.load(open(L+'data/weekend_public.json'))
G='https://gamesheetstats.com/seasons/%s/games'
KIND=[(r'Hamilton Steel','https://hamiltonsteelhockeyclub.com/Tournaments/1235/Schedule/'),(r'Tier 1 Elite',G%'16077'),(r'USHL American Cup',G%'16635'),
 (r'International Silver Stick · Sarnia',G%'16776'),(r'Michigan December Showcase|^Michigan$',G%'15477'),(r'Silver Stick Regional · St\. Clair','https://silverstick.org/Tournaments/31979/Divisions/31980/'),
 (r'Florida Premier',G%'16750'),(r'#1 v #2 series',G%'15346'),(r'Dayton Silver Stick',G%'16996'),(r'Ontario: OMHA|OMHA 16U Showcase|OMHA AAA Showcase',G%'15488'),
 (r'Ontario: Alliance',G%'15447'),(r'Ontario: Toronto|Ontario: GTHL','https://gthlcanada.com/schedule/'),(r'Ontario: Ottawa area AA','https://heominoraa.ca/Groups/1045'),
 (r'Ontario: Ottawa area','https://heoaaaleague.ca'),(r'Eastern Hockey Federation',G%'15008'),(r'Atlantic league','https://atlantichockey.org'),(r'USA: EJEPL',G%'15109')]
STOPW={'jr','jr.','the','hockey','club','aaa','aa','elite','team','st','st.','u10','u11','u12','u13','u14','u15','u16','10u','11u','12u','13u','14u','15u','15o','16u','major','minor','academy'}
def words(s): return {('penguins' if w=='pens' else w) for w in re.sub(r'[^a-z0-9 ]',' ',s.lower()).split() if w not in STOPW and w!='ppe' and len(w)>2}
def same(x,y): return bool(x) and bool(y) and (x<=y or y<=x)   # one name's words inside the other's: 'Chicago Reapers' is NOT 'Chicago Mission' (a shared city word matched them, Dec 4)
SL=[]
try: TS=json.load(open(L+'data/team_sources.json'))['seasons']
except Exception: TS=[]
for f in sorted(glob.glob('/home/claude/player/build/helper/slate_*_grok.json')):
    try: SL+=json.load(open(f))
    except Exception: pass
MN={m:i+1 for i,m in enumerate(['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'])}
plan=collections.defaultdict(list); nosrc=[]; total=0; date=None
for div,D in W.get('divs',{}).items():
    for k in (D.get('nextwk') or {}).get('kinds',[]):
        for d in k.get('days',[]):
            p=str(d.get('d','')).split()
            if len(p)<3 or p[1] not in MN or int(p[2])!=dom: continue
            date=datetime.date(int(W['from'][:4]),MN[p[1]],dom).isoformat()
            for g in d.get('g',[]):
                total+=1; t,a,b=g[0],g[1],g[2]; wa,wb=words(a),words(b); page='';src=''
                c=[r for r in SL if r.get('y')==div and str(r.get('d'))==str(dom) and r.get('page') and ((same(wa,words(r['v'])) and same(wb,words(r['h']))) or (same(wa,words(r['h'])) and same(wb,words(r['v']))))]
                tm=lambda x: re.sub(r'\s','',str(x))[:7].upper()
                if len({r['page'] for r in c})>1: c=[r for r in c if tm(r.get('t'))==tm(t)]   # the same pair twice in a day: the start time picks the page
                if not c:   # names written differently (Pens/Penguins, a colour word): same start time, and each side shares a word
                    c=[r for r in SL if r.get('y')==div and str(r.get('d'))==str(dom) and r.get('page') and tm(r.get('t'))==tm(t) and ((wa&words(r['v']) and wb&words(r['h'])) or (wa&words(r['h']) and wb&words(r['v'])))]
                if len(c)>=1 and len({r['page'] for r in c})==1:
                    page=c[0]['page']; src=c[0].get('season') or re.sub(r'/Games/\d+/?$','',page)
                    src=re.sub(r'\?.*$','',src); src=re.sub(r'(seasons/\d+)$',r'\1/games',src)
                    m_=re.search(r'(https://gamesheetstats\.com/seasons/\d+)',src); src=(m_.group(1)+'/games') if m_ else re.sub(r'/games/\d+/preview/?$','',src)
                if not src:
                    for rx,u in KIND:
                        if re.search(rx,k.get('name','')): src=u; break
                how='game page' if page else ('section' if src else '')
                if not src:   # the team directory: data/team_sources.json (a club's own season holds its HOME games)
                    hm=[S_ for S_ in TS if S_.get('home_only') and any(c in b.lower() for c in [x.lower() for x in S_.get('clubs',[])])]   # the HOME club's own season first
                    lg=[S_ for S_ in TS if not S_.get('home_only') and S_.get('clubs') and any(c in a.lower() for c in [x.lower() for x in S_['clubs']]) and any(c in b.lower() for c in [x.lower() for x in S_['clubs']])]   # a league only when BOTH teams are in it
                    for S_ in hm[:1]+lg[:1]:
                        if S_.get('url'): src=S_['url'].split('?')[0]; how='team directory'; break
                if not src and re.search(r'^New England$',k.get('name','')): src=G%'15008'; how='league guess: confirm'
                row=[t,div,a,b,page,k.get('name',''),how]
                if src: plan[src].append(row)
                else: nosrc.append(row)
def tkey(r):
    m=re.match(r'(\d+):(\d+) ([AP])M',str(r[0])); return ((int(m.group(1))%12)+(12 if m.group(3)=='P' else 0))*60+int(m.group(2)) if m else 9999
for s in plan: plan[s].sort(key=tkey)
nosrc.sort(key=tkey)
if date: json.dump({'date':date,'total':total,'sources':plan,'no_source':nosrc},open(L+f'data/game_plan_{date}.json','w'),indent=0,ensure_ascii=False)
import signal; signal.signal(signal.SIGPIPE, signal.SIG_DFL)
print(f'GAME PLAN {date}: {total} games | {total-len(nosrc)} have a score source | {len(nosrc)} have NONE | {len(plan)} sources to read')
for s,r in sorted(plan.items(),key=lambda x:-len(x[1])): print('%4d  %s  (first %s, last %s)%s'%(len(r),s,r[0][0],r[-1][0],'  [%d by guess]'%sum(1 for x in r if 'guess' in x[6]) if any('guess' in x[6] for x in r) else ''))
if nosrc:
    print('NO SOURCE (find one before the game):')
    for r in nosrc: print('   ',r[0],r[1],r[2],'v',r[3],'|',r[5])
if '--strict' in sys.argv and nosrc: sys.exit(1)
