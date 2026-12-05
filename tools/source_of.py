#!/usr/bin/env python3
"""tools/source_of.py "Team name" ["Other team"] : every saved place a team's scores can be read from.
ENFORCED Dec 4 2026 (owner 11:11 PM): Claude told the owner "no source saved" for Chicago Reapers v St. Louis Blues while the club's own
season (15356) had been in data/WEEKEND_SOURCES.md since Nov 22. tools/missing.py now runs this for every played game still without a result,
so the saved source is printed next to the gap. Say "no source" only when this prints NOTHING FOUND, and then search the scoring site by club name."""
import sys,re,json,glob,os
FILES=['/home/claude/livehockeyratings/data/WEEKEND_SOURCES.md','/home/claude/player/build/TEAM_SOURCES.md','/home/claude/livehockeyratings/data/team_sources.json']+sorted(glob.glob('/home/claude/player/build/helper/slate_*_grok.json'))[-2:]
STOP={'chicago','jr','jr.','st','st.','louis','hockey','club','team','elite','aaa','toronto','the'}
def keys(t):
    w=[x for x in re.sub(r'[()#.]',' ',t).split() if x.lower() not in STOP and len(x)>3]
    return w[-1:] or [t]
def find(team,maxn=4):
    out=[];k=keys(team)[0].lower()
    for f in FILES:
        if not os.path.exists(f): continue
        for i,l in enumerate(open(f,errors='ignore')):
            if k in l.lower() and re.search(r'seasons?/?\s*=?\s*\**\d{4,6}|= \**\d{5}\b|https?://|\.com|\.org|\.ca',l):
                m=re.search(r'.{0,90}'+re.escape(k)+r'.{0,170}',l,re.I); out.append(os.path.basename(f)+':'+str(i+1)+': '+(m.group(0) if m else l[:240]).strip())
                if len(out)>=maxn: return out
    return out
if __name__=='__main__':
    for t in sys.argv[1:]:
        r=find(t); print(t,'->',('NOTHING FOUND' if not r else '')); [print('   ',x) for x in r]
