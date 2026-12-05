#!/usr/bin/env python3
# tools/live_score.py DIV "id~season~visitor~home~when~rink~vs~hs~status ## ..."  : put live (or final) scores on the page, score only.
# The lines come from the page: __gsout lines mapped to [o.id,o.s,o.v,o.h,o.when,o.rink,o.vs,o.hs,o.st].join('~'), joined with ' ## '.
# Rows with an empty score are skipped. Keeps goals already stored for the game (gs_patch does the same for full lines).
import json,sys,subprocess,os
div=sys.argv[1]; rows=[r.strip() for r in sys.argv[2].split('##') if r.strip()]
B=json.load(open('data/gs_box.json')); M=json.load(open('data/gs_meta.json')); out=[]
for r in rows:
    p=r.split('~')
    if len(p)<9 or p[6]=='' or p[7]=='': continue
    i,se,v,h,w,rk,vs,hs,st=p[:9]
    M[i]={"s":int(se),"v":v,"h":h,"when":w,"rink":rk}
    old=B.get(f"{div}|{se}|{i}",{})
    out.append({"id":int(i),"s":int(se),"v":v,"h":h,"when":w,"rink":rk,"vs":int(vs),"hs":int(hs),"st":st or "IN PROGRESS","goalies":old.get('goalies_raw',[]),"goals":[],"pens":[]})
f=f'/tmp/gs/ls_{div}_{os.getpid()}.jsonl'; os.makedirs('/tmp/gs',exist_ok=True)
open(f,'w').write(''.join(json.dumps(o)+'\n' for o in out))
_r=subprocess.run(['python3','build/gs_import.py',div,f],capture_output=True,text=True)
# ENFORCED Dec 4 2026 6:10 PM: eight showcase games were reported "on the site" after this import had crashed without a word (a 'when' with no ", time" part).
# The importer must say it imported every row, or this stops with the error shown.
if ('imported %d '%len(out)) not in _r.stdout: sys.exit('*** NOT IMPORTED: '+str(len(out))+' rows sent, importer said: '+(_r.stdout.strip() or '(nothing)')+' | '+_r.stderr.strip()[-300:]+' | every row needs when = "Mon D, YYYY, TIME" (the ", " after the year is required; TIME may be empty)')
# KEEP THE GOALS (Dec 5 2026 9:50 AM): a score-only re-import of a game that already had its goal list wiped the list (3199925, 3199926: re-sent as FINAL
# by the 9:30 scan after their goals were filed at 8:05). The header said "keeps goals already stored"; it did not. Now enforced: stored goals go back
# whenever they do not exceed the new score.
_B2=json.load(open('data/gs_box.json')); _ch=0
for o in out:
    k=f"{div}|{o['s']}|{o['id']}"; old=B.get(k,{}); new=_B2.get(k)
    if new is not None and old.get('goals') and not new.get('goals') and len(old['goals'])<=o['vs']+o['hs']:
        new['goals']=old['goals']; new['pens']=old.get('pens',[]) or new.get('pens',[]); _ch+=1
if _ch: json.dump(_B2,open('data/gs_box.json','w')); print('kept goal lists:',_ch)
json.dump(M,open('data/gs_meta.json','w'))   # Dec 4 2026: written only after the import succeeded (it used to be written first, so a stopped run left meta rows behind)
print(_r.stdout.strip(), [ (o['v'],o['vs'],o['h'],o['hs'],o['st']) for o in out])

# EXACT names: gs_import title-cases names it does not know ("Hb Detroit", "St Mary'S"); put back the names exactly as passed when they are app names.
B=json.load(open('data/gs_box.json')); R=json.load(open('/tmp/r_new.json')).get(div,{})
for o in out:
    k=f"{div}|{o['s']}|{o['id']}"
    if k in B:
        for f in ('v','h'):
            if o[f] in R: B[k][f]=o[f]
json.dump(B,open('data/gs_box.json','w'),ensure_ascii=False)
