#!/usr/bin/env python3
"""tools/gs_batch.py SEASON FILE [AGEMAP]  : add every box in FILE (lines 'G id;MonD;birthyear;visitor;vs;hs;home' then the reader's lines)
to page games that have none. Names are matched to the page game of that birth year and date with the same score: exact, alias file,
then word overlap; a row that matches no page game is listed, never added. Uses tools/gs_backfill.py for each game. Dec 1 2026."""
import json,subprocess,re,sys
season,fn=sys.argv[1],sys.argv[2]
s=open('index.html').read(); i=s.find('const BASE = '); j=s.find('];\n',i); B=json.loads(s[i+13:j+1])
vb=json.load(open('vbox.json')); gb=json.load(open('data/gs_box.json'))
have=set()
for v in vb: have.add((v[0],v[1],frozenset((v[2],v[4]))))
for v in gb.values(): have.add((v['div'],v['date'],frozenset((v['v'],v['h']))))
MON={'Aug':'08','Sep':'09','Oct':'10','Nov':'11','Dec':'12','Jan':'01'}
STOP={'aaa','hockey','club','elite','the','jr','junior','team','academy','selects','tier','tier1','boys','live','bantam','minor','major','15o','15u','14u','13o','13u','12u','11u','10u','ojg','i','1'}
REP=[('st.','st'),('nj avalanche','north jersey avalanche'),('carolina jr hurricanes','carolina canes'),('carolina junior canes','carolina canes'),('se blades','southeast blades'),('little caps','little capitols'),('ohio aaa blue jackets','ohio blue jackets'),('bluejackets','blue jackets'),('indy elite','indiana elite'),('aaa carshield','carshield'),('aaa soo','soo'),('new jersey','nj'),('north jersey','northjersey'),('detroit compuware','compuware'),('ojg','oakland grizzlies ojg'),('elgin-middlesex','elgin middlesex'),('mad caps','madison capitols'),('capitals','capitols'),('pens elite','pittsburgh penguins elite'),('st louis aaa blues','st louis blues'),('carshield','carshield'),('hc of st louis','st louis')]
def w(x):
    x=x.lower()
    for a,b in REP: x=x.replace(a,b)
    return set(t for t in re.sub(r'[^a-z0-9 ]',' ',x).split() if t not in STOP and len(t)>1 or t in ('hb','nj','ti'))
def same(a,b):
    A,Bw=w(a),w(b); return bool(A and Bw and (A<=Bw or Bw<=A or len(A&Bw)/len(A|Bw)>=0.5))
G=[];L={}
for l in open(fn).read().split('\n'):
    l=l.strip()
    if l.startswith('G '): G.append(l[2:].split(';'))
    elif l: L[l.split(' ')[0]]=l
st={'added':0,'had':0,'not on pages':0,'refused':0}; notes=[]
for gid,d,div,v,vs,hs,h in G:
    date=('2027-' if d[:3]=='Jan' else '2026-')+MON[d[:3]]+'-%02d'%int(d[3:]); vs,hs=int(vs),int(hs)
    c=[x for x in B if x[0]==div and x[1]==date and (((x[3],x[5])==(vs,hs) and same(v,x[2]) and same(h,x[4])) or ((x[3],x[5])==(hs,vs) and same(v,x[4]) and same(h,x[2])))]
    if len(c)!=1: st['not on pages']+=1; notes.append(('no page game' if not c else 'two page games',div,date,v,vs,h,hs)); continue
    x=c[0]; V,H=(x[2],x[4]) if (x[3],x[5])==(vs,hs) and same(v,x[2]) else (x[4],x[2])
    if (div,date,frozenset((x[2],x[4]))) in have: st['had']+=1; continue
    r=subprocess.run(['python3','tools/gs_backfill.py',div,season,'%s %d, %s, 12:00 PM'%(d[:3],int(d[3:]),date[:4]),'',V,H,L.get(gid,'')],capture_output=True,text=True)
    out=(r.stdout+r.stderr).strip().split('\n')[-1]
    if out.startswith('stored'): st['added']+=1
    else: st['refused']+=1; notes.append((gid,div,V,H,out[:110]))
b=json.load(open('data/gs_box.json'))
for k in b:
    if k.split('|')[1]==season and b[k].get('time')=='12:00 PM': b[k]['time']=''
json.dump(b,open('data/gs_box.json','w'),ensure_ascii=False)
print(season,st); [print(' ',n) for n in notes]
