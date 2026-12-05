"""Full tournament page for an event, from the weekend planner's data (owner Dec 2 2026 10:51 PM: every big tournament opens its own page built on the
Whitby template: pools, rules, schedule, standings, what each team needs, players to watch).
  python3 tools/next_weekend.py data/nextwk/<thu> ; python3 tools/event_ss.py ; tools/live_pub.sh "..."
Writes W['ss'][year] for each event in EVENTS below (pools, games, ptw, watch, circle, fmt). Whatever differs from Whitby is in fmt (see ssF in build/weekend.js).
It ADDS or replaces only its own years; other years' W['ss'] entries are left alone. To add a tournament: add an entry to EVENTS (data, no code)."""
import json,re,collections
W=json.load(open('data/weekend_public.json'))
R=json.load(open('/home/claude/player/data/ratings.json'))
db=json.load(open('/home/claude/player/data/db.json')); T=json.load(open('/home/claude/player/data/teams.json'))
key={(str(v['yr']),v['name']):k for k,v in T.items()}
byteam=collections.defaultdict(list)
for s in db['S']: byteam[s[0]].append(s)
DATES={'Thu Dec 3':'2026-12-03','Fri Dec 4':'2026-12-04','Sat Dec 5':'2026-12-05','Sun Dec 6':'2026-12-06','Mon Dec 7':'2026-12-07'}
T1='3 regulation win · 2 overtime or shootout win · 1 overtime or shootout loss'
EVENTS=[{'year':'2016','match':'International Silver Stick · Sarnia','fmt':{
  'name':'International Silver Stick','place':'Sarnia, Ontario','dates':'Thu–Sun, Dec 3–6','url':'https://silverstick.org/Tournaments/31385/Divisions/31386/','gp':4,'wc':4,'tb':'share','tbs':['h2h','gpct'],
  'qf':[['A1','C2'],['C1','A2'],['B1','D2'],['D1','B2']],'qfnote':'First in Pool A plays second in Pool C, first in C plays second in A. Same for Pools B and D.',
  'rules':[['Pool play','4 games each, Thu to Sat'],['Points','Win 2 · Tie 1 · no overtime in pool play'],['Who advances','The top two teams in each pool: 8 of the 20'],
           ['Teams level on points','1 Head-to-head (two teams tied) · 2 Goal share: goals for ÷ all goals in your games · 3 Fewest penalty minutes · 4 Fastest goal in the first game'],
           ['Quarterfinals','Sat evening · A1 v C2 · C1 v A2 · B1 v D2 · D1 v B2'],['Semifinals','Sun morning · the A/C winners meet, the B/D winners meet'],['Playoff overtime','3 on 3, 15 minutes, next goal wins'],['Final','Sun 1:00 PM']]}},
 {'year':'2014','match':'Tier 1 Elite Youth Championships','fmt':{
  'name':'Tier 1 Elite Youth Championships','place':'Detroit, Michigan','dates':'Sat–Mon, Dec 5–7','url':'https://t1ehl.com/','gword':'Group','gp':3,'wc':99,'nosim':1,'pts3':1,'scen':{'pools':['DeBrincat A','DeBrincat B','Jones A','Jones B','Tkachuk A','Tkachuk B'],'gp':3,'ot':1},'next':'flight semifinals',
  'chips':['24 teams','3 flights','6 groups of 4','Top 2 in each group advance'],
  'rules':[['Format','Three flights of eight teams: DeBrincat, Jones and Tkachuk. Each flight has a Group A and a Group B of four.'],['Group games','3 each: every team in your group, Sat and Sun'],['Points',T1],
           ['Who advances','The top two in each group go to their flight\'s semifinals Sun evening: A1 v B2 and A2 v B1'],['Everyone else','A3 v B4 and A4 v B3 start the consolation side'],
           ['Monday','Each flight plays a championship game, a 3rd place game and two consolation games']]}},
 {'year':'2013','match':'Tier 1 Elite Youth Championships','fmt':{
  'name':'Tier 1 Elite Youth Championships','place':'Detroit, Michigan','dates':'Fri–Sun, Dec 4–6','url':'https://t1ehl.com/','gword':'Group','wc':99,'nosim':1,'pts3':1,'scen':{'pools':['Connor A','Connor B','Larkin A','Larkin B'],'gp':3,'ot':1},
  'chips':['3 flights','5 groups','Group games Fri and Sat'],
  'rules':[['Format','Three flights: Connor (two groups of six), Larkin (two groups of four) and Slavin (one group of ten).'],['Group games','Fri and Sat'],['Points',T1],
           ['Connor and Larkin','Sat night: first in one group plays second in the other. Those are the semifinals. The rest play placement games.'],
           ['Sunday','Each flight plays a championship game, a 3rd place game and consolation games']]}}]
def ct(t):   # Eastern clock text -> Central clock text + sort minutes (the page adds the event's hour back)
    m=re.match(r'(\d+):(\d+) (AM|PM)',t); h=(int(m.group(1))%12)+(12 if m.group(3)=='PM' else 0)-1
    return '%d:%s %s'%((h+11)%12+1,m.group(2),'PM' if h>=12 else 'AM'),h*60+int(m.group(2))
W.pop('ssx',None);W['evs']={}   # W['ss'] stays as it is (this week's event from the older script); the page reads both (ssAll in build/weekend.js)
if 'fmt' in W.get('ss',{}).get('2016',{}): del W['ss']['2016']
for E in EVENTS:
    y=E['year']; k=[k for k in W['divs'][y]['nextwk']['kinds'] if E['match'] in k['name']]
    assert len(k)==1,('event not in the planner',E['match']); k=k[0]
    pools=k.get('pools') or k['groups']; pof={t:p for p,ts in pools.items() for t in ts}; games=[]; play=[]
    for di,d in enumerate(k['days']):
        for tm,a,b,lab in d['g']:
            c,srt=ct(tm); rink=lab.split(' · ',1)[1] if ' · ' in lab else lab; l0=lab.split(' · ',1)[0]
            if a in pof and b in pof and pof[a]==pof[b]: games.append({'p':pof[a],'day':d['d'][:3],'date':DATES[d['d']],'ct':c,'sort':di*10000+srt,'rink':rink,'a':a,'b':b})
            else:
                sl=lambda x:re.sub(r'^(1st|2nd) Place Pool ([A-Z])$',lambda m:('First' if m.group(1)=='1st' else 'Second')+' in Pool '+m.group(2),x)
                m2=re.search(r'([A-Z]/[A-Z]) QF winners',a)
                if m2: a,b='Semifinal','the two '+m2.group(1)+' quarterfinal winners'
                elif a=='Semifinal winner' and l0 in ('Playoff','Pool ?'): a,b='Championship','the two semifinal winners'
                elif 'Pool' in a+b: a,b=sl(b),sl(a)   # first-place team named first
                else: a,b=l0[:1].upper()+l0[1:],('the two semifinal winners' if a=='Semifinal winner' else 'the two semifinal losers' if a=='Semifinal loser' else '' if a in ('To be decided','Consolation bracket') else a+' v '+b)
                play.append([d['d'][:3],tm,a,b,rink])
    if not E['fmt'].get('nosim'):
        n=len(pools[list(pools)[0]]); assert len(games)==len(pools)*n*(n-1)//2,('pool games',len(games))
    print('  not in ratings:',[t for t in pof if t not in R[y]])
    ptw={}
    for t in pof:
        sk=sorted([s for s in byteam.get(key.get((y,t)),[]) if s[5]>=5 and s[3]!='G'],key=lambda s:-s[8]/s[5])[:3]
        if sk: ptw[t]=[[s[2],s[6],s[7],s[5]] for s in sk]
    watch={p:[[v[0],t,v[1],v[2],v[3]] for _,v,t in sorted([((v[1]+v[2])/v[3],v,t) for t in ts for v in [x for x in ptw.get(t,[]) if x[3]>=8][:2]],key=lambda x:-x[0])[:3]] for p,ts in pools.items()}
    rk=lambda t:R[y].get(t,{}).get('rank') or 999
    circ=sorted([g for g in games if rk(g['a'])<=30 and rk(g['b'])<=30],key=lambda g:rk(g['a'])+rk(g['b']))[:5]
    f=dict(E['fmt']); f['playoffs']=play
    f['slug']=re.sub(r'[^a-z0-9]+','-',(f['name']+' '+f['place'].split(',')[0]).lower()).strip('-')
    W['evs'].setdefault(y,[]).append({'pools':pools,'games':games,'ptw':ptw,'circle':[[g['a'],g['b']] for g in circ],'watch':watch,'fmt':f})
    print(y,E['fmt']['name'],E['fmt']['place'],len(games),'pool games',len(play),'playoff games',len(ptw),'teams with players','circle',[(g['a'],g['b']) for g in circ])
# EVERY OTHER TOURNAMENT gets its own page too (owner Dec 3 2026 7:16 AM: "Every tournament should have its own dedicated page"). Any Tournament entry of the planner
# with 12 or more games, Eastern time, that is not one of the hand-described EVENTS above: groups are worked out from who plays whom (teams that are linked by games form a group),
# named Group 1, 2, ... (NOT the event's own pool letters, which we have not read), no chances, rules row says they are not on the page yet. fmt.minor = it never takes over Game Day.
done={(E['year'],E['match']) for E in EVENTS}
for y,D in W['divs'].items():
    for k in (D.get('nextwk') or {}).get('kinds',[]):
        if k['kind']!='Tournament' or k['n']<12 or not str(k.get('tz','')).startswith('Eastern') or any(yy==y and m in k['name'] for yy,m in done): continue
        adj=collections.defaultdict(set);rows=[];play=[]
        for di,d in enumerate(k['days']):
            for tm,a,b,lab in d['g']:
                if re.search(r'Place|Seed|winner|loser|TBD|To be decided|bracket',a+b,re.I): play.append([d['d'][:3],tm,lab.split(' · ')[0],a+' v '+b,'']);continue
                adj[a].add(b);adj[b].add(a);rows.append((di,d['d'],tm,a,b,lab))
        seen=set();comps=[]
        for t in sorted(adj):
            if t in seen: continue
            st=[t];c=set()
            while st:
                x=st.pop()
                if x in c: continue
                c.add(x);st+=list(adj[x]-c)
            seen|=c;comps.append(sorted(c,key=lambda t:(R[y].get(t,{}).get('na') or 999,t)))
        comps.sort(key=lambda c:(R[y].get(c[0],{}).get('na') or 999))
        pools={('Group %d'%(i+1) if len(comps)>1 else 'All teams'):c for i,c in enumerate(comps)};pof={t:p for p,ts in pools.items() for t in ts}
        # HAMILTON STEEL CLASSIC, real division letters and who advances (RULES-A-1807, Muse, read from the event's rules PDF and division pages Dec 4 2026).
        # Only the age groups where "top N of each division advance" is the whole rule: U10 (2017), U12 (2015), U13 (2014) top two; U14 (2013) top three.
        # U11 (2016, cross-division play + wild cards) and U15 (2012, winners + three wild cards) are NOT simple and stay without a checker until that is coded.
        HAM={'2017':(2,{'Saints Hockey Club':'A','Hamilton Steel':'B'},'Top two in each division go to the semifinals: 1A v 2B and 2A v 1B.'),
             '2015':(2,{'Hamilton Steel':'A','Markham Majors':'B','Mississauga Senators':'C'},'The top two in each division go on. The three division winners are ranked 1 to 3 and the second-place teams 4 to 6; ranks 1 and 2 go straight to the semifinals, 3 to 6 play quarterfinals.'),
             '2014':(2,{'London Jr Knights':'A','Brantford 99ers':'B','Central Ontario Wolves':'C','Hamilton Steel':'D'},'The top two in each division go to the quarterfinals. Division winners are ranked 1 to 4, second-place teams 5 to 8: 1 v 8, 4 v 5, 2 v 7, 3 v 6.'),
             '2013':(3,{'Hamilton Steel':'A','Brantford 99ers':'B'},'The top three in each division go on. The two division winners go straight to the semifinals; second and third play quarterfinals.')}
        hamX=None
        if 'Hamilton Steel' in k['name'] and y in HAM:
            n_,key_,adv_=HAM[y]; ren={}
            for pn,ts in pools.items():
                L=[key_[t] for t in ts if t in key_]
                if len(L)==1: ren[pn]='Division '+L[0]
            if len(ren)==len(pools)==len(key_):
                pools={ren[pn]:ts for pn,ts in sorted(pools.items(),key=lambda x:ren[x[0]])};pof={t:pp for pp,ts in pools.items() for t in ts}
                hamX={'gword':'Division','scen':{'pools':list(pools),'gp':4,'n':n_},'rules':[['Format',str(len(pools))+' divisions. Each team plays four division games.'],['Who advances',adv_],['Division games','No overtime. A tie stands.'],['Standings','2 points for a win, 1 for a tie.'],['Ties in the standings','Head-to-head (two teams only), then most wins, then goal share, then fewest goals against.']]}
            else: print('HAMILTON DIVISIONS NOT APPLIED',y,ren)
        games=[]
        for di,dd,tm,a,b,lab in rows:
            c,srt=ct(tm);games.append({'p':pof[a],'day':dd[:3],'date':DATES[dd],'ct':c,'sort':di*10000+srt,'rink':lab,'a':a,'b':b})
        name,place=(k['name'].split(' · ')+[''])[:2];days=[d['d'] for d in k['days']]
        f={'name':name,'place':place,'dates':days[0][:3]+'–'+days[-1][:3]+', '+days[0][4:]+'–'+days[-1].split(' ')[-1],'gword':'Group','gp':9,'wc':99,'nosim':1,'minor':1,'playoffs':play,
           'chips':[str(len(pof))+' teams',str(len(games))+' games listed']+([str(len(comps))+' groups'] if len(comps)>1 else []),
           'rules':[['Format','Groups here are the teams that play each other in the first round. The event\'s own pool names and tie-break rules are not on this page yet.'],['Standings','2 points for a win, 1 for a tie, until the event\'s rules are added']],
           'slug':re.sub(r'[^a-z0-9]+','-',(name+' '+place.split(',')[0]).lower()).strip('-')}
        # Dec 4 2026 (owner 5:39 PM: a scenario checker for every tournament). Advancement rules the helpers bring back go here, keyed by the event's slug.
        # St. Clair Shores regional 2017 (RULES-D-1800, MPD2, read from the event's own pages): one pool of nine, four games each, no overtime in pool games (ties stand),
        # top four go to Sunday's semifinals (4th at 1st, 3rd at 2nd). Point values are not printed by the event: 2 for a win, 1 for a tie is used and said on the page.
        SCEN_AUTO={'silver-stick-regional-st-clair-shores':{'scen':{'pools':['All teams'],'gp':4,'n':4},'rules':[['Format','One pool of nine teams. Each team plays four pool games.'],['Who advances','The top four go to the semifinals Sunday morning: 4th at 1st, 3rd at 2nd. The winners play for the championship Sunday afternoon.'],['Pool games','No overtime in pool games. A tie stands.'],['Standings','2 points for a win, 1 for a tie. The event does not print its point values; this is the usual Silver Stick count.'],['Ties in the standings','Head-to-head first (only when every tied team has played each other), then goal differential (5 a game at most), then goal share.']]}}
        if f['slug'] in SCEN_AUTO and y=='2017': f.update(SCEN_AUTO[f['slug']])
        if hamX: f.update(hamX)
        W['evs'].setdefault(y,[]).append({'pools':pools,'games':games,'ptw':{},'circle':[],'watch':{},'fmt':f})
        print(y,'AUTO',name,'|',place,len(pof),'teams',len(games),'games',[len(c) for c in comps],f['slug'])
json.dump(W,open('data/weekend_public.json','w'),indent=1,ensure_ascii=False)
