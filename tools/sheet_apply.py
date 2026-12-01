#!/usr/bin/env python3
"""tools/sheet_apply.py RESULTS_FILE : apply the long reader's results (lines 'id<TAB>season line') to page games listed in
data/sheet_todo.json ([season,id,year,date,teamA,scoreA,teamB,scoreB]). The sheet's visitor/home order is not in the line, so the
score decides it: (scoreA,scoreB)==(vs,hs) -> A is the visitor, the reverse -> B is. A tie cannot be decided and is skipped (counted).
Each game goes through tools/gs_backfill.py, which refuses anything that does not match a page game. Dec 1 2026."""
import json,sys,re,subprocess,datetime,collections
T={str(t[1]):t for t in json.load(open('data/sheet_todo.json'))}
c=collections.Counter(); notes=[]
for l in open(sys.argv[1]).read().split('\n'):
    if '\t' not in l: continue
    gid,rest=l.split('\t',1); season,_,line=rest.partition(' ')
    if re.search('NOT AVAILABLE|EMPTY',line): c['no sheet']+=1; continue
    t=T.get(gid)
    if not t: c['not in todo']+=1; continue
    m=re.match(r'\d+ .*? (\d+)-(\d+) G ',line)
    if not m: c['unreadable']+=1; notes.append((gid,line[:60])); continue
    vs,hs=int(m.group(1)),int(m.group(2)); _,_,year,date,A,sa,B,sb=t
    if vs==hs: c['tie, side unknown']+=1; continue
    if (sa,sb)==(vs,hs): V,H=A,B
    elif (sb,sa)==(vs,hs): V,H=B,A
    else: c['score differs']+=1; notes.append((gid,year,date,A,sa,B,sb,'sheet %d-%d'%(vs,hs))); continue
    when=datetime.datetime.strptime(date,'%Y-%m-%d').strftime('%b %-d, %Y')+', 12:00 PM'
    r=subprocess.run(['python3','tools/gs_backfill.py',str(year),str(season),when,'',V,H,line],capture_output=True,text=True)
    out=(r.stdout+r.stderr).strip().split('\n')[-1]
    if out.startswith('stored'): c['added']+=1
    else: c['refused']+=1; notes.append((gid,year,date,A,B,out[:90]))
print(dict(c))
for n in notes[:25]: print('  ',n)
json.dump({'counts':dict(c),'notes':notes},open('/tmp/sheet_apply_last.json','w'))
b=json.load(open('data/gs_box.json'))
for v in b.values():
    if v.get('time')=='12:00 PM': v['time']=''   # the placeholder time is never shown
json.dump(b,open('data/gs_box.json','w'),ensure_ascii=False)
