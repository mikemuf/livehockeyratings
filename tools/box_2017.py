#!/usr/bin/env python3
"""tools/box_2017.py FILE.jsonl  (Dec 2 2026)  Attach past box scores to 2017 games ALREADY on the pages.
FILE = one JSON game per line from the box reader (tools/gs_games.js shape), any Ontario U10 season.
A sheet is used only when its two teams (mapped to our names) and its score match a game in data/games_video_2017.json within one day.
No game is ever added here. Prints what did not match."""
import json,re,sys,subprocess,datetime,collections,os
M=json.loads(re.search(r'const MHR\s*=\s*(\{.*?\});\n',open('index.html').read(),re.S).group(1))['2017']
norm=lambda s:re.sub(r'[^a-z0-9]+',' ',s.lower().replace('jr.','jr').replace("'",'')).strip()
ours={norm(n):n for n in M}
AL={'barrie aaa zone':'Barrie Colts','greater kingston jr gaels':'Kingston Jr Gaels','york simcoe express':'York Simcoe Express','peterborough petes':'Peterborough Jr Petes',
    'ajax pickering raiders':'Ajax Pickering Raiders','elgin middlesex canucks':'Elgin Middlesex Canucks','north shore whitecaps':'North Shore Whitecaps','huron perth lakers':'Huron Perth Lakers'}
def our(n):
    k=norm(re.sub(r'^U10\s*-\s*','',re.sub(r'\s+U10.*$','',n.strip(),flags=re.I),flags=re.I))
    if k in ours: return ours[k]
    if k in AL and AL[k] in M: return AL[k]
    w=set(k.split());c=[t for kk,t in ours.items() if w and w<=set(kk.split()) or set(kk.split())<=w]
    return c[0] if len(c)==1 else None
G=json.load(open('data/games_video_2017.json'));D=datetime.date.fromisoformat
MON={m:i for i,m in enumerate(['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'],1)}
ok=[];rep=collections.Counter();unn=collections.Counter();nog=[]
for line in open(sys.argv[1]):
    line=line.strip()
    if not line.startswith('{'):continue
    g=json.loads(line)
    if 'err' in g or g.get('vs') is None or not g.get('when') or (g['vs']!=g['vs']): rep['unreadable']+=1;continue
    v,h=our(g['v']),our(g['h'])
    if not v or not h:
        for x,y in ((g['v'],v),(g['h'],h)):
            if not y:unn[x]+=1
        rep['name not ours']+=1;continue
    m=re.match(r'([A-Z][a-z]{2}) (\d+), (\d{4})',g['when']);d=datetime.date(int(m.group(3)),MON[m.group(1)],int(m.group(2)))
    hit=[x for x in G if abs((D(x[1])-d).days)<=1 and ((x[2],x[3],x[4],x[5])==(v,g['vs'],h,g['hs']) or (x[2],x[3],x[4],x[5])==(h,g['hs'],v,g['vs']))]
    if not hit: rep['no game on the pages with that score'] +=1;nog.append('%s %s %d %s %d'%(d,v,g['vs'],h,g['hs']));continue
    if any(isinstance(z[2],str) for z in g['goals']): rep['a goal without a side']+=1;continue
    if sum(1 for z in g['goals'] if z[2]==0)!=g['vs'] or sum(1 for z in g['goals'] if z[2]==1)!=g['hs']:
        if not any(z[0]=='SO' for z in g['goals']) and 'SO' not in (g.get('st') or ''): rep['goals do not add up']+=1;continue
    g['_v'],g['_h'],g['_d']=v,h,hit[0][1];g['st']='FINAL';ok.append(g)
os.makedirs('/tmp/gs',exist_ok=True);f='/tmp/gs/box2017.jsonl';open(f,'w').write('\n'.join(json.dumps(g) for g in ok)+'\n')
print(subprocess.run(['python3','build/gs_import.py','2017',f],capture_output=True,text=True).stdout.strip().split('\n')[-1])
B=json.load(open('data/gs_box.json'))
for g in ok:
    k='2017|%s|%s'%(g['s'],g['id'])
    if k in B: B[k]['v']=g['_v'];B[k]['h']=g['_h'];B[k]['date']=g['_d']
json.dump(B,open('data/gs_box.json','w'),indent=0,ensure_ascii=False)
print('attached',len(ok),dict(rep));print('names not ours:',unn.most_common(12));print('no matching game (first 8):',nog[:8])
