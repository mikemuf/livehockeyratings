#!/usr/bin/env python3
"""tools/next_weekend.py FOLDER  (e.g. data/nextwk/2026-12-03)  -> writes divs[year].nextwk in data/weekend_public.json
THE "NEXT WEEKEND" BUTTON (owner Nov 29 2026 6:07 PM): one button per birth year, on top of Game Day, a PREVIEW of the coming weekend:
that weekend's games sorted by KIND (Tournament, Showcase, League games), then by day. Built from source files so it is rebuilt, never typed:
  omha.txt / alliance.txt : AGE|day|time ET|away|home|rink        (U16=2011 ... U11=2016)
  michigan.txt            : DIVISION|day|time ET|away|home|SHOW or blank|rink
  clubs.txt               : YEAR|day|time CENTRAL|away|home|rink|region   (club home games and exhibitions, from each club's own scoreboard season)
  research.txt            : YEAR|day|time|away|home|rink|kind|group name|tz   (research department's slate, written by script from its report)
  sarnia.txt              : date|time ET|away|home|pool|game|rink|id   (an event file; any event file with this shape works)
League times are shown in Central (Eastern minus one hour); a tournament's games stay in the rink's own time (owner's rule)."""
import sys, json, os, re, datetime, collections
F = sys.argv[1]; P = 'data/weekend_public.json'; D = json.load(open(P))
AGE = {'U16': '2011', 'U15': '2012', 'U14': '2013', 'U13': '2014', 'U12': '2015', 'U11': '2016'}
MI = {'15 Only': '2011', '14U Major': '2012', '13 Only': '2013', '12U Major': '2014', '12U Minor': '2015', '10U Major': '2016'}
DAY = {'3': 'Thu Dec 3', '4': 'Fri Dec 4', '5': 'Sat Dec 5', '6': 'Sun Dec 6'}
def ct(t):
    x = datetime.datetime.strptime(t.replace(' ET', ''), '%I:%M %p') - datetime.timedelta(hours=1); return x.strftime('%-I:%M %p')
def key(t): return datetime.datetime.strptime(t.replace(' ET', ''), '%I:%M %p')
def nm(x): return re.sub(r'\s+', ' ', x.replace('Greater Kingston Jr. Gaels', 'Kingston Jr Gaels').replace('Barrie AAA ZONE', 'Barrie Colts').replace('York-Simcoe', 'York Simcoe').replace('Jr.', 'Jr').replace('WhiteCaps', 'Whitecaps').replace('Kitchener Junior Rangers U11 AAA', 'Kitchener Jr Rangers').replace('2016 Biggby AAA', 'Biggby').replace('Peterborough Petes', 'Peterborough Jr Petes')).strip()
K = collections.defaultdict(lambda: collections.defaultdict(lambda: collections.defaultdict(list)))   # year -> (kind,name,tz) -> day -> rows
def rd(n): 
    p = os.path.join(F, n); return [l.strip().split('|') for l in open(p) if l.strip()] if os.path.exists(p) else []
for a, d, t, v, h, r in rd('omha.txt'):
    k = ('Showcase', 'OMHA 16U Showcase · Oakville, Ontario', 'Central') if a == 'U16' and 'Joshua Creek' in r else ('League games', 'Ontario: OMHA', 'Central')
    K[AGE[a]][k][DAY[d]].append((key(t), ct(t), nm(v), nm(h), r))
for a, d, t, v, h, r in rd('heo.txt'):   # Ottawa-area league; partial until research hands over the full month
    K[AGE[a]][('League games', 'Ontario: Ottawa area', 'Central')][DAY[d]].append((key(t), ct(t), nm(v), nm(h), r))
for a, d, t, v, h, r in rd('alliance.txt'):
    K[AGE[a]][('League games', 'Ontario: Alliance', 'Central')][DAY[d]].append((key(t), ct(t), nm(v), nm(h), r))
for a, d, t, v, h, s, r in rd('michigan.txt'):
    k = ('Showcase', 'Michigan December Showcase', 'Central') if s else ('League games', 'Michigan', 'Central')
    K[MI[a]][k][DAY[d]].append((key(t), ct(t), nm(v), nm(h), r))
for y, d, t, v, h, r, region in rd('clubs.txt'):   # club home games and exhibitions read from each club's own scoreboard season; times already Central
    K[y][('Exhibition and home games', region, 'Central')][DAY[d]].append((key(t), t, nm(v), nm(h), r))
for y, d, t, v, h, r, kind, name, tz in rd('research.txt'):   # research department's slate (parsed from its REPORT-SLATE by script); times as written for tz
    K[y][(kind, name, tz)][DAY[d]].append((key(t), t, nm(v), nm(h), r))
pools = collections.defaultdict(set)
for row in rd('sarnia.txt')[1:]:
    dt, t, v, h, pool, g, rink, gid = row; d = str(int(dt[-2:]))
    named = not re.search(r'Place Pool|Seed', v + h)
    if named: pools[pool].update([nm(v), nm(h)])
    K['2016'][('Tournament', 'International Silver Stick · Sarnia, Ontario', 'Eastern')][DAY[d]].append((key(t), t.replace(' ET', ''), nm(v), nm(h), (pool if named else 'Playoff') + ' · ' + rink))
ORDER = {'Tournament': 0, 'Showcase': 1, 'League games': 2, 'Exhibition and home games': 3}
for y in D['divs']:
    kinds = []
    for (kind, name, tz), days in sorted(K.get(y, {}).items(), key=lambda kv: (ORDER[kv[0][0]], kv[0][1])):
        o = {'kind': kind, 'name': name, 'tz': tz, 'n': sum(len(v) for v in days.values()), 'days': [{'d': d, 'g': [list(x[1:]) for x in sorted(days[d])]} for d in DAY.values() if d in days]}
        if name.startswith('International Silver Stick') and pools: o['pools'] = {p.replace('Pool ', ''): sorted(t) for p, t in sorted(pools.items()) if p != 'Pool ?'}
        kinds.append(o)
    D['divs'][y]['nextwk'] = {'title': 'Next weekend · Dec 3 to 6 · preview', 'note': 'Games confirmed so far. More are added as schedules are posted. Live scores start Thursday.', 'kinds': kinds, 'built': datetime.datetime.now().strftime('%Y-%m-%d %H:%M')}
    print(y, [(k['kind'], k['name'], k['n']) for k in kinds])
json.dump(D, open(P, 'w'), ensure_ascii=False, separators=(',', ':'))
