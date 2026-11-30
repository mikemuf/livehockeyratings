#!/usr/bin/env python3
"""tools/mhr_fill_names.py -> data/mhr_fill_names.json : outside-site team name -> OUR team name, per birth year.
Method: the outside list's rank order equals our published (Wednesday) rating order within a country, so the i-th team maps to the i-th;
each pair is checked by word overlap and anything that does not look alike is printed for a person to settle (kept out of the map)."""
import json,re,collections,sys
o=json.load(open('data/mhr_fill_1130.json'));h=open('index.html').read()
M=json.loads(re.search(r'const MHR\s*=\s*(\{.*?\});\n',h,re.S).group(1))
R=json.load(open('/home/claude/player/data/ratings.json'))
strip=lambda n:re.sub(r' \([A-Z]{2}\)$','',n).strip()
STOP={'aaa','aa','u16','u15','u14','u13','u12','u11','15u','14u','13u','12u','11u','10u','hockey','club','elite','jr','the','tier','1','academy','national','premier','major','minor'}
w=lambda x:set(t for t in re.sub(r'[^a-z0-9]+',' ',x.lower().replace("'",'').replace('.','')).split() if t not in STOP)
out={};bad=[]
for key,t in o.items():
    y,c=key.split('_');pool={'usa':'USA','can':'CAN','wc':'CAN'}[c]
    names=[];seen=set()
    for l in t.split('\n'):
        f=l.split('|')
        if f[1] not in seen: seen.add(f[1]);names.append((int(f[0]),f[1]))
    ours=sorted([n for n in M.get(y,{}) if (R.get(y,{}).get(n,{}).get('pool','USA')=='USA')==(pool=='USA')],key=lambda n:-M[y][n])
    mp=out.setdefault(y,{})
    used=set(mp.values())
    for rk,n in names:
        best=None
        # same rank first, then neighbours (ties in rating can swap places), then anyone by word overlap
        for cand in ([ours[rk-1]] if rk-1<len(ours) else [])+ours[max(0,rk-4):rk+3]+ours:
            if cand in used: continue
            a,b=w(n),w(cand)
            if a and b and len(a&b)>=max(1,min(len(a),len(b))-0) or (a and b and len(a&b)/len(a|b)>=0.6): best=cand;break
        if best: mp[n]=best;used.add(best)
        else: bad.append((key,rk,n,ours[rk-1] if rk-1<len(ours) else None))
    print(key,'mapped',sum(1 for _,n in names if n in mp),'of',len(names))
json.dump(out,open('data/mhr_fill_names.json','w'),indent=0)
print('NOT MAPPED',len(bad));[print('  ',b) for b in bad[:40]]
