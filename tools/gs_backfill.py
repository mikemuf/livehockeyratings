#!/usr/bin/env python3
"""tools/gs_backfill.py DIV SEASON "Mon D, YYYY, H:MM AM" "RINK" "OUR VISITOR NAME" "OUR HOME NAME" 'LINE'
Add the "Who scored" box of ONE PAST game to data/gs_box.json (it then shows on that game in the season log; build.py SBOX).
LINE is what tools/gs_box1.js returns in the scores tab: "id STATUS vs-hs G [goalies] :: goals".
Refuses when the two names and the score do not match a game already on the team pages for that date (no game is ever ADDED here:
the owner's rule is that a game not on the ranking list is not on a team page). Dec 1 2026."""
import json,sys,re,subprocess,os,datetime
div,season,when,rink,V,H,line=sys.argv[1:8]
head,_,gs=line.partition(' ::'); m=re.match(r'(\d+) (.*?) (\d+)-(\d+) G (.*)$',head); gid,st,vs,hs,gl=m.groups(); vs,hs=int(vs),int(hs)
d=datetime.datetime.strptime(when.split(', ')[0]+', '+when.split(', ')[1],'%b %d, %Y').strftime('%Y-%m-%d')
s=open('index.html').read(); i=s.find('const BASE = '); j=s.find('];\n',i); B=json.loads(s[i+13:j+1])
ok=[x for x in B if x[0]==div and x[1]==d and ((x[2],x[3],x[4],x[5])==(V,vs,H,hs) or (x[2],x[3],x[4],x[5])==(H,hs,V,vs))]
if not ok: sys.exit('STOP: no game on the team pages matches %s %s %s %d %s %d' % (div,d,V,vs,H,hs))
P={'1':'1ST','2':'2ND','3':'3RD','O':'OT','S':'SO'}; goals=[]
for g in [y for y in gs.strip().split(';') if y]:
    mm=re.match(r'(.)(\d+:\d+)([vh?]):(.*?)(\[(.*)\])?$',g); p,t,side,names,_,fl=mm.groups()
    if side=='?': sys.exit('STOP: a goal could not be given to a side: '+g)
    goals.append([P.get(p,p),t,1 if side=='h' else 0,['#'+n for n in names.split('/')],fl.split(',') if fl else []])
if sum(1 for g in goals if g[2]==0)!=vs or sum(1 for g in goals if g[2]==1)!=hs: 
    if not any(g[0]=='SO' for g in goals) and 'SO' not in st: sys.exit('STOP: goals listed do not add up to the score')
o=dict(id=int(gid),s=int(season),v='__V__',h='__H__',when=when,rink=rink,vs=vs,hs=hs,st='FINAL',goalies=json.loads(gl),goals=goals,pens=[])
os.makedirs('/tmp/gs',exist_ok=True); f='/tmp/gs/backfill.jsonl'; open(f,'w').write(json.dumps(o)+'\n')
print(subprocess.run(['python3','build/gs_import.py',div,f],capture_output=True,text=True).stdout.strip().split('\n')[-1])
Bx=json.load(open('data/gs_box.json')); k=[k for k in Bx if k.split('|')[2]==gid]
if not k: sys.exit('STOP: import did not store the game')
Bx[k[0]]['v']=V; Bx[k[0]]['h']=H; json.dump(Bx,open('data/gs_box.json','w'),ensure_ascii=False)
print('stored',k[0],Bx[k[0]]['date'],V,vs,H,hs,len(Bx[k[0]].get('goals',[])),'goals')
