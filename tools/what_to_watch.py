"""WHAT TO WATCH (owner Thu Dec 3 2026 6:47 AM: "every week there should be a segment, on Thursdays, what to watch or what to look out for... and a segment like that on the website").
For each birth year, from the weekend planner (divs[year].nextwk): the tournaments, and the games between two top-30 teams. Written to divs[year].nextwk.watch
= {events:[[name, games, [top-30 teams 'rank name']]], games:[[day, time, visitor, home, where]]}. The page draws it open at the top of the preview; build/ig_watch.py draws the Instagram slides from the same data.
  python3 tools/next_weekend.py data/nextwk/<thu> ; python3 tools/event_ss.py ; python3 tools/what_to_watch.py ; tools/live_pub.sh "..."   (Thursday change-over, every week)"""
import json,collections
W=json.load(open('data/weekend_public.json'));R=json.load(open('/home/claude/player/data/ratings.json'))
for y,D in W['divs'].items():
    N=D.get('nextwk')
    if not N or y not in R: continue
    r=R[y];na=lambda t:(r.get(t,{}).get('na') or 999);ev=[];G=[]
    for k in N['kinds']:
        et=str(k.get('tz','')).startswith('Eastern');short=k['name'].split(' · ')[0]
        if k['kind'] in('Tournament','Showcase'):
            ts=sorted({t for d in k['days'] for g in d['g'] for t in g[1:3] if na(t)<=30},key=na)
            if k['n']>=12 or ts: ev.append([k['name'],k['n'],[t for t in ts][:6]])
        for d in k['days']:
            for g in d['g']:
                if na(g[1])<=30 and na(g[2])<=30: G.append((na(g[1])+na(g[2]),d['d'],g[0]+(' ET' if et else ''),g[1],g[2],short if k['kind'] in('Tournament','Showcase') else ''))
    # owner Dec 3 2026 1:02 PM: Shattuck plays Nashville twice and only one game showed. The six best PAIRS are picked as before, but EVERY meeting of a picked pair is listed, and the list runs in time order.
    import re as _re
    def _key(d,t):
        m=_re.search(r'(\d+)\s*$',d);dd=int(m.group(1)) if m else 0
        mon=12 if 'Dec' in d else 11 if 'Nov' in d else 1 if 'Jan' in d else 0
        m2=_re.match(r'(\d+):(\d+)\s*([AP])M',t);mins=((int(m2.group(1))%12)+(12 if m2.group(3)=='P' else 0))*60+int(m2.group(2)) if m2 else 0
        return ((mon+11)%12,dd,mins)
    G.sort();pairs=[];per=collections.Counter()
    for s_,d,t,a,b,wh in G:
        pair=tuple(sorted([a,b]))
        if pair in pairs or (wh and per[wh]>=3): continue
        pairs.append(pair);per[wh]+=1
        if len(pairs)>=6: break
    out=sorted([[d,t,a,b,wh] for s_,d,t,a,b,wh in G if tuple(sorted([a,b])) in pairs],key=lambda g:_key(g[0],g[1]))
    ev.sort(key=lambda e:(-len(e[2]),-e[1]))
    N['watch']={'events':ev[:4],'games':out}
    print(y,len(ev),'events',len(out),'games',out[:2])
json.dump(W,open('data/weekend_public.json','w'),indent=1,ensure_ascii=False)
