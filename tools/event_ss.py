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
EVENTS=[{'year':'2016','match':'International Silver Stick · Sarnia','fmt':{
  'name':'International Silver Stick','place':'Sarnia, Ontario','dates':'Thu–Sun, Dec 3–6','url':'https://silverstick.org/','gp':4,'wc':4,'tb':'share',
  'qf':[['A1','C2'],['C1','A2'],['B1','D2'],['D1','B2']],'qfnote':'First in Pool A plays second in Pool C, first in C plays second in A. Same for Pools B and D.',
  'rules':[['Pool play','4 games each, Thu to Sat'],['Points','Win 2 · Tie 1 · no overtime in pool play'],['Who advances','The top two teams in each pool: 8 of the 20'],
           ['Teams level on points','1 Head-to-head, when only two teams are level · 2 Goal share: goals for ÷ all goals in your games · 3 Fewest penalty minutes'],
           ['Quarterfinals','Sat evening · A1 v C2 · C1 v A2 · B1 v D2 · D1 v B2'],['Semifinals','Sun morning · the A/C winners meet, the B/D winners meet'],['Final','Sun 1:00 PM']]}}]
def ct(t):   # Eastern clock text -> Central clock text + sort minutes (the page adds the event's hour back)
    m=re.match(r'(\d+):(\d+) (AM|PM)',t); h=(int(m.group(1))%12)+(12 if m.group(3)=='PM' else 0)-1
    return '%d:%s %s'%((h+11)%12+1,m.group(2),'PM' if h>=12 else 'AM'),h*60+int(m.group(2))
W.setdefault('ss',{})
for E in EVENTS:
    y=E['year']; k=[k for k in W['divs'][y]['nextwk']['kinds'] if E['match'] in k['name']]
    assert len(k)==1,('event not in the planner',E['match']); k=k[0]
    pools=k['pools']; pof={t:p for p,ts in pools.items() for t in ts}; games=[]; play=[]
    for di,d in enumerate(k['days']):
        for tm,a,b,lab in d['g']:
            c,srt=ct(tm); rink=lab.split(' · ',1)[1] if ' · ' in lab else lab
            if a in pof and b in pof and pof[a]==pof[b]: games.append({'p':pof[a],'day':d['d'][:3],'date':DATES[d['d']],'ct':c,'sort':di*10000+srt,'rink':rink,'a':a,'b':b})
            else:
                sl=lambda x:re.sub(r'^(1st|2nd) Place Pool ([A-Z])$',lambda m:('First' if m.group(1)=='1st' else 'Second')+' in Pool '+m.group(2),x)
                m2=re.search(r'([A-Z]/[A-Z]) QF winners',a)
                if m2: a,b='Semifinal','the two '+m2.group(1)+' quarterfinal winners'
                elif a=='Semifinal winner': a,b='Championship','the two semifinal winners'
                else: a,b=sl(b),sl(a)   # first-place team named first
                play.append([d['d'][:3],tm,a,b,rink])
    n=len(pools[list(pools)[0]]); assert len(games)==len(pools)*n*(n-1)//2,('pool games',len(games))
    assert all(t in R[y] for t in pof),[t for t in pof if t not in R[y]]
    ptw={}
    for t in pof:
        sk=sorted([s for s in byteam.get(key.get((y,t)),[]) if s[5]>=5 and s[3]!='G'],key=lambda s:-s[8]/s[5])[:3]
        if sk: ptw[t]=[[s[2],s[6],s[7],s[5]] for s in sk]
    watch={p:[[v[0],t,v[1],v[2],v[3]] for _,v,t in sorted([((v[1]+v[2])/v[3],v,t) for t in ts for v in [x for x in ptw.get(t,[]) if x[3]>=8][:2]],key=lambda x:-x[0])[:3]] for p,ts in pools.items()}
    rk=lambda t:R[y][t].get('rank') or 999
    circ=sorted([g for g in games if rk(g['a'])<=30 and rk(g['b'])<=30],key=lambda g:rk(g['a'])+rk(g['b']))[:5]
    f=dict(E['fmt']); f['playoffs']=play
    W['ss'][y]={'pools':pools,'games':games,'ptw':ptw,'circle':[[g['a'],g['b']] for g in circ],'watch':watch,'fmt':f}
    print(y,E['fmt']['name'],E['fmt']['place'],len(games),'pool games',len(play),'playoff games',len(ptw),'teams with players','circle',[(g['a'],g['b']) for g in circ])
json.dump(W,open('data/weekend_public.json','w'),indent=1,ensure_ascii=False)
