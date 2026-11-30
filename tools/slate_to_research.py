#!/usr/bin/env python3
"""tools/slate_to_research.py REPORT.txt [REPORT.txt ...] FOLDER : append the research department's '* date | time Central | visiting | home | rink | type...' lines
to FOLDER/research.txt (YEAR|day|time|away|home|rink|kind|group|tz), skipping games already in research.txt / omha.txt / alliance.txt. Prints what it added and skipped."""
import sys,re,os
F=sys.argv[-1];AGE={'16':'2011','15':'2012','14':'2013','13':'2014','12':'2015','11':'2016'}
n=lambda x:re.sub(r'[^a-z0-9]+',' ',re.sub(r'\bu1[0-8]\b|\b1[0-8]u\b','',x.lower()).replace("'",'').replace('jr.','jr')).strip()  # age tags dropped (Nov 30: 'Sudbury U16 Wolves' was added beside 'Sudbury Wolves')
have=set()
for fn in ('research.txt','omha.txt','alliance.txt'):
    p=os.path.join(F,fn)
    if not os.path.exists(p):continue
    for l in open(p):
        f=l.rstrip('\n').split('|')
        if len(f)<5:continue
        y=AGE.get(f[0][1:],f[0]) if f[0].startswith('U') else f[0]
        have.add((y,f[1],frozenset((n(f[3]),n(f[4])))))
add=[];skip=0;bad=[]
for rp in sys.argv[1:-1]:
    for l in open(rp):
        if not re.match(r'^\* (20\d\d \| )?2026-12-0[3-6] \|',l):continue
        f=[x.strip() for x in l[2:].split('|')];yr=None
        if re.match(r'^20\d\d$',f[0]): yr=f[0];f=f[1:]   # Nov 30 2:00 PM report onward: the line starts with the birth year
        day=str(int(f[0][-2:]));tm=re.match(r'(\d{1,2}:\d\d [AP]M)',f[1]);rest=' | '.join(f[5:])
        a=re.sub(r'\s*\[.*?\]','',f[2]).replace('NAME UNCONFIRMED','').strip();b=re.sub(r'\s*\[.*?\]','',f[3]).replace('NAME UNCONFIRMED','').strip()
        m=re.search(r'\bU(1[1-6])\b|Under (1[1-6])|U(1[1-6])[A-Z-]',rest)
        if not tm or not (m or yr):bad.append(l[:120]);continue
        y=yr or AGE[m.group(1) or m.group(2) or m.group(3)]
        sc='-SC' in rest
        grp='OMHA AAA Showcase · Oakville' if sc else ('Ontario: Alliance' if 'ALLIANCE' in rest.upper() else 'Ontario: Ottawa area' if 'HEO' in rest.upper() else 'Ontario: OMHA')
        k=(y,day,frozenset((n(a),n(b))))
        if k in have:skip+=1;continue
        have.add(k);rink=re.sub(r',? *city NOT FOUND on page','',f[4])
        add.append('|'.join([y,day,tm.group(1),a,b,rink,'Showcase' if sc else 'League games',grp,'Central']))
open(os.path.join(F,'research.txt'),'a').write(''.join(x+'\n' for x in add))
print('added',len(add),'already held',skip,'unparsed',len(bad));[print('  BAD',x) for x in bad[:8]]
import collections;print(collections.Counter(x.split('|')[0]+' '+x.split('|')[6] for x in add))
