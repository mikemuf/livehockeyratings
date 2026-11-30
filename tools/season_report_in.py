#!/usr/bin/env python3
"""tools/season_report_in.py FILE [FILE ...] : read the research department's REPORT-SEASON files (JOB 7) into data/mhr_fill_1130.json.
Line shape: GAME | YEAR | place | team as printed | YYYY-MM-DD | opponent as printed | W/L/T | for | against | OT/SO/blank
Stored shape (same as tools/mhr_fill.js): key '<YEAR>_usa' -> lines 'place|team|Mon D|opponent|flag|R|for|against|OT'. Lines already there are not added twice.
Then: python3 tools/mhr_fill_names.py ; python3 tools/mhr_fill_build.py YEAR ; build ; drift check ; publish (lite years; 2012/2013 only after the name map is checked)."""
import sys,json,re,collections
P='data/mhr_fill_1130.json';o=json.load(open(P));MON=['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec']
rep=collections.Counter();bad=[]
for fn in sys.argv[1:]:
    for l in open(fn):
        l=l.strip().lstrip('*').strip()
        if l.startswith('NOGAMES'): rep['nogames']+=1;continue
        if not l.startswith('GAME'): continue
        f=[x.strip() for x in l.split('|')]
        try:
            y,place,team,date,opp,r,gf,ga=f[1],int(f[2]),f[3],f[4],f[5],f[6].upper()[:1],int(f[7]),int(f[8]);ot=f[9] if len(f)>9 else ''
            m=re.match(r'^(\d{4})-(\d\d)-(\d\d)$',date);assert m and r in 'WLT' and re.match(r'^201[1-6]$',y)
        except Exception: bad.append(l[:140]);continue
        fl=(re.search(r'\*+$',opp) or [''])[0] if re.search(r'\*+$',opp) else '';opp=re.sub(r'\*+$','',opp).strip()
        line='|'.join([str(place),team,MON[int(m.group(2))-1]+' '+str(int(m.group(3))),opp,fl,r,str(gf),str(ga),ot if ot in('OT','SO') else ''])
        k=y+'_usa';cur=o.get(k,'');have=set(cur.split('\n')) if cur else set()
        if line in have: rep[k+' already']+=1;continue
        o[k]=(cur+'\n'+line) if cur else line;rep[k+' added']+=1
json.dump(o,open(P,'w'))
for k in sorted(rep):print(k,rep[k])
print('unreadable lines',len(bad));[print('  ',b) for b in bad[:10]]
