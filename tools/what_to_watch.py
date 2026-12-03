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
    G.sort();seen=set();per=collections.Counter();out=[]
    for s,d,t,a,b,wh in G:
        pair=tuple(sorted([a,b]))
        if pair in seen or (wh and per[wh]>=3): continue
        seen.add(pair);per[wh]+=1;out.append([d,t,a,b,wh])
        if len(out)>=6: break
    ev.sort(key=lambda e:(-len(e[2]),-e[1]))
    N['watch']={'events':ev[:4],'games':out}
    print(y,len(ev),'events',len(out),'games',out[:2])
json.dump(W,open('data/weekend_public.json','w'),indent=1,ensure_ascii=False)
