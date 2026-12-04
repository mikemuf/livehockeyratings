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
AGE = {'U16': '2011', 'U15': '2012', 'U14': '2013', 'U13': '2014', 'U12': '2015', 'U11': '2016', 'U10': '2017'}
MI = {'15 Only': '2011', '14U Major': '2012', '13 Only': '2013', '12U Major': '2014', '12U Minor': '2015', '10U Major': '2016'}
DAY = {'3': 'Thu Dec 3', '4': 'Fri Dec 4', '5': 'Sat Dec 5', '6': 'Sun Dec 6', '7': 'Mon Dec 7'}
def ct(t):
    x = datetime.datetime.strptime(t.replace(' ET', ''), '%I:%M %p') - datetime.timedelta(hours=1); return x.strftime('%-I:%M %p')
def key(t): return datetime.datetime.strptime(t.replace(' ET', ''), '%I:%M %p')
def nm(x): return re.sub(r'\s+', ' ', x.replace('Greater Kingston Jr. Gaels', 'Kingston Jr Gaels').replace('Barrie AAA ZONE', 'Barrie Colts').replace('York-Simcoe', 'York Simcoe').replace('Jr.', 'Jr').replace('WhiteCaps', 'Whitecaps').replace('Kitchener Junior Rangers U11 AAA', 'Kitchener Jr Rangers').replace('2016 Biggby AAA', 'Biggby').replace('Peterborough Petes', 'Peterborough Jr Petes')).strip()
# NAME MATCHING (owner Nov 29 2026 8:25 PM: "do the process the right way" - every team on the list carries OUR rating name, so it gets its rank,
# rating and link and its games reach its own page). Order: exact; exact after dropping punctuation and case; alias file; one clear word-overlap match.
# Anything left is written to data/nextwk_unmatched.json for a person (or research) to settle; settled names go in data/name_alias.json and are never asked again.
RATN = json.load(open('/home/claude/player/data/ratings.json')); ALIAS = json.load(open('data/name_alias.json')) if os.path.exists('data/name_alias.json') else {}
def _n(x): return re.sub(r'[^a-z0-9]+', ' ', x.lower().replace("'", '')).strip()
def _w(x): return set(w for w in _n(re.sub(r'\([^)]*\)', ' ', x)).split() if len(w) > 2 and w not in ('aaa', 'hockey', 'club', 'elite', 'the', 'academy', 'premier', 'national', 'school'))
NORM = {y: {_n(t): t for t in RATN[y]} for y in RATN}; UNM = collections.defaultdict(dict); CUR = [None]
_nm0 = nm
def nm(x):
    x = _nm0(x); y = CUR[0]
    if not y or y not in RATN or x in RATN[y]: return x
    if ALIAS.get(y + '|' + x): return ALIAS[y + '|' + x]
    if _n(x) in NORM[y]: return NORM[y][_n(x)]
    xw = _w(x); sc = sorted(((len(xw & _w(t)) / max(1, len(xw | _w(t))), t) for t in RATN[y]), reverse=True)[:2]
    if xw and sc and sc[0][0] >= 0.75 and (len(sc) < 2 or sc[0][0] - sc[1][0] >= 0.2): return sc[0][1]
    UNM[y][x] = [t for s_, t in sc if s_ >= 0.34]; return x
K = collections.defaultdict(lambda: collections.defaultdict(lambda: collections.defaultdict(list)))   # year -> (kind,name,tz) -> day -> rows
def rd(n): 
    p = os.path.join(F, n); return [l.strip().split('|') for l in open(p) if l.strip()] if os.path.exists(p) else []
for a, d, t, v, h, r in rd('omha.txt'):
    k = ('Showcase', 'OMHA 16U Showcase · Oakville, Ontario', 'Central') if a == 'U16' and 'Joshua Creek' in r else ('League games', 'Ontario: OMHA', 'Central')
    CUR[0] = AGE[a]
    K[AGE[a]][k][DAY[d]].append((key(t), ct(t), nm(v), nm(h), r))
for a, d, t, v, h, r in rd('heo.txt'):   # Ottawa-area league; partial until research hands over the full month
    CUR[0] = AGE[a]
    K[AGE[a]][('League games', 'Ontario: Ottawa area', 'Central')][DAY[d]].append((key(t), ct(t), nm(v), nm(h), r))
for a, d, t, v, h, r in rd('alliance.txt'):
    CUR[0] = AGE[a]
    K[AGE[a]][('League games', 'Ontario: Alliance', 'Central')][DAY[d]].append((key(t), ct(t), nm(v), nm(h), r))
for a, d, t, v, h, s, r in rd('michigan.txt'):
    k = ('Showcase', 'Michigan December Showcase', 'Central') if s else ('League games', 'Michigan', 'Central')
    CUR[0] = MI[a]
    K[MI[a]][k][DAY[d]].append((key(t), ct(t), nm(v), nm(h), r))
CLUBSEC = ('Exhibition and home games', 'USA club games', 'Central'); CLUBSLOT = set(); CLUBDROP = []
for y, d, t, v, h, r, region in rd('clubs.txt'):   # club home games and exhibitions read from each club's own scoreboard season; times already Central
    CUR[0] = y
    # owner Dec 1 2026 2:40 PM: the same kind of game showed in two sections ("Exhibition and home games · Chicago" from a club's own page, "League games · USA: club games"
    # from the research slate). ONE section for all of them: CLUBSEC. A club's own page is added first, so it wins when the slate lists another game in the same home slot.
    K[y][CLUBSEC][DAY[d]].append((key(t), t, nm(v), nm(h), r)); CLUBSLOT.add((y, DAY[d], key(t), nm(h))); CLUBSLOT.add((y, DAY[d], key(t), nm(v)))  # Dec 2 2026: BOTH teams hold the slot (owner's recording: Mission v Reapers showed twice, the slate's copy under 'Reapers Hockey 11U'); a team cannot play two games at one time
for y, d, t, v, h, r, kind, name, tz in rd('research.txt'):   # research department's slate (parsed from its REPORT-SLATE by script); times as written for tz
    CUR[0] = y
    if name == 'USA: club games' or kind == 'Exhibition and home games':
        if (y, DAY[d], key(t), nm(h)) in CLUBSLOT or (y, DAY[d], key(t), nm(v)) in CLUBSLOT:
            if not any(x[2] == nm(v) and x[3] == nm(h) and x[0] == key(t) for x in K[y][CLUBSEC][DAY[d]]): CLUBDROP.append((y, DAY[d], t, nm(v), nm(h)))
            continue
        K[y][CLUBSEC][DAY[d]].append((key(t), t, nm(v), nm(h), r)); continue
    K[y][(kind, name, tz)][DAY[d]].append((key(t), t, nm(v), nm(h), r))
pools = collections.defaultdict(set)
for row in rd('sarnia.txt')[1:]:
    dt, t, v, h, pool, g, rink, gid = row; d = str(int(dt[-2:]))
    named = not re.search(r'Place Pool|Seed', v + h)
    if named: pools[pool].update([nm(v), nm(h)])
    CUR[0] = '2016'
    K['2016'][('Tournament', 'International Silver Stick · Sarnia, Ontario', 'Eastern')][DAY[d]].append((key(t), t.replace(' ET', ''), nm(v), nm(h), (pool if named else 'Playoff') + ' · ' + rink))
# EVENT FILES (owner Nov 30 2026 11:10 PM: every tournament follows the same process; its differences are data). Any data/event_*.json whose
# ages carry 'groups' and 'games' becomes ONE Tournament entry for that birth year, with its groups, a plain "how it works" list, and every game
# (playoff slots included). It replaces the partial lists of the same event that came from the slate (matched by the event's 'replaces' pattern).
import glob
EVX = collections.defaultdict(dict)   # year -> (kind,name,tz) -> extras
for ef in sorted(glob.glob('data/event_*.json')):
    E = json.load(open(ef))
    for y, a in E.get('ages', {}).items():
        if not isinstance(a.get('games'), list) or not isinstance(a.get('groups'), dict): continue
        kk = ('Tournament', E['name'] + ' · ' + E['place'], E.get('tz', 'Eastern')); CUR[0] = y
        for k0 in [k for k in K[y] if re.search(E.get('replaces', r'$^'), k[1])]: del K[y][k0]
        SLOT = {'Championship': ('Semifinal winner', 'Semifinal winner'), '3rd place': ('Semifinal loser', 'Semifinal loser'), 'Consolation': ('Consolation bracket', 'Consolation bracket')}
        for g in a['games']:
            d = str(int(g['date'][-2:])); ty = g.get('type')
            if 'label' in g: v, h, lab = g['away'], g['home'], g['label']
            elif ty == 'Group game': v, h, lab = nm(g['away']), nm(g['home']), g['group']
            elif 'home_slot' in g: v, h, lab = g['away_slot'], g['home_slot'], g['flight'] + ' ' + ty.lower()
            else: (v, h), lab = SLOT[ty], g['flight'] + ' ' + ty.lower()
            K[y][kk][DAY[d]].append((key(g['et']), g['et'], v, h, lab + ' · ' + g['rink']))
        f = a.get('format', {}); pts = f.get('points', {})
        how = [x for x in [f.get('shape') and (str(f.get('teams', '')) + ' teams: ' + f['shape']).strip(), f.get('group_games') and 'Group games: ' + f['group_games'],
               f.get('crossover_sunday_evening') and 'Sunday evening: ' + '; '.join(f['crossover_sunday_evening']), f.get('monday') and 'Monday: ' + f['monday'],
               pts and 'Points: ' + ', '.join('%s %s' % (v, k) for k, v in pts.items() if v)] if x]
        how = a.get('how') or how
        EVX[y][kk] = {'groups': {g: [nm(t) for t in ts] for g, ts in a['groups'].items()}, 'gword': E.get('group_word', 'Group'), 'how': how, 'url': E.get('url', '')}
ORDER = {'Tournament': 0, 'Showcase': 1, 'League games': 2, 'Exhibition and home games': 3}
for y in D['divs']:
    kinds = []
    for (kind, name, tz), days in sorted(K.get(y, {}).items(), key=lambda kv: (ORDER[kv[0][0]], kv[0][1])):
        o = {'kind': kind, 'name': name, 'tz': tz, 'n': sum(len(v) for v in days.values()), 'days': [{'d': d, 'g': [list(x[1:]) for x in sorted(days[d])]} for d in DAY.values() if d in days]}
        if name.startswith('International Silver Stick') and pools: o['pools'] = {p.replace('Pool ', ''): sorted(t) for p, t in sorted(pools.items()) if p != 'Pool ?'}
        if (kind, name, tz) in EVX.get(y, {}): o.update(EVX[y][(kind, name, tz)])
        kinds.append(o)
    D['divs'][y]['nextwk'] = {'title': 'Dec 3–7 · preview', 'note': 'Games confirmed so far. More are added as schedules are posted. Live scores start Thursday.', 'kinds': kinds, 'built': datetime.datetime.now().strftime('%Y-%m-%d %H:%M')}
    print(y, [(k['kind'], k['name'], k['n']) for k in kinds])
json.dump(D, open(P, 'w'), ensure_ascii=False, separators=(',', ':'))
json.dump(UNM, open('data/nextwk_unmatched.json', 'w'), indent=1, ensure_ascii=False); print('UNMATCHED team names:', {y: len(v) for y, v in UNM.items()}, '-> data/nextwk_unmatched.json')
# ONE GAME ONCE IN THE PREVIEW (Dec 2 2026, owner's recording: 2015 Mission v Reapers listed twice; the check below then found 35 such pairs, mostly one Ontario game
# sitting under two or three group names with a different spelling of one team). Same year, day and start minute, one team in common: keep ONE.
# Kept: the copy with more names that are on our ratings list, then the copy without a research marker in a name, then the first loaded.
# A copy is only dropped when its OTHER team is not a rated name or is the same team as the kept copy's; two rated opponents at one time are left for the check below.
_drop = []
for _y in K:
    _R = RATN.get(_y, {}); _all = []
    for _sec in K[_y]:
        for _day in K[_y][_sec]:
            for _i, _g in enumerate(K[_y][_sec][_day]): _all.append((_sec, _day, _g))
    _by = collections.defaultdict(list)
    for _e in _all:
        for _t in (_e[2][2], _e[2][3]):
            if not re.search(r'(?i)place|seed|winner|loser|tbd', _t): _by[(_e[1], _e[2][1], _t)].append(_e)
    _gone = set()
    for (_day, _tm, _team), _L in _by.items():
        _L = [e for e in _L if id(e[2]) not in _gone]
        if len(_L) < 2: continue
        _sc = lambda e: (sum(1 for t in (e[2][2], e[2][3]) if t in _R), 0 if re.search(r'\(', e[2][2] + e[2][3]) and not all(t in _R for t in (e[2][2], e[2][3])) else 1)
        _keep = max(_L, key=_sc); _ko = _keep[2][3] if _keep[2][2] == _team else _keep[2][2]
        for e in _L:
            if e is _keep: continue
            _o = e[2][3] if e[2][2] == _team else e[2][2]
            if _o == _ko or _o not in _R or _ko not in _R:
                _gone.add(id(e[2])); _drop.append((_y, _day, _tm, e[0][1], e[2][2], e[2][3]))
    for _sec in K[_y]:
        for _day in K[_y][_sec]: K[_y][_sec][_day] = [g for g in K[_y][_sec][_day] if id(g) not in _gone]
print('same game listed twice, extra copy dropped:', len(_drop))
# ENFORCED CHECK (Dec 2 2026): one team cannot start two games at the same minute. Any such pair is printed; tools/live_pub.sh reads data/nextwk_double.json and stops if it is not empty.
_dbl = []
for _y in K:
    _seen = collections.defaultdict(list)
    for _sec in K[_y]:
        for _day in K[_y][_sec]:
            for _g in K[_y][_sec][_day]:
                for _t in (_g[2], _g[3]):
                    if not re.search(r'(?i)place|seed|winner|loser|tbd|^[A-D]\d$', _t): _seen[(_day, _g[1], _t)].append((_sec[1], _g[2], _g[3]))
    for _k, _v in _seen.items():
        if len(_v) > 1 and len(set(_v)) > 1: _dbl.append([_y, _k[0], _k[1], _k[2], [list(x) for x in _v]])
json.dump(_dbl, open('data/nextwk_double.json', 'w'), ensure_ascii=False, indent=1)
print('one team, two games at the same time:', len(_dbl)); [print('  ', x) for x in _dbl[:12]]
if CLUBDROP: print('club slot conflicts (slate game dropped, club page kept):', CLUBDROP)

# FEATURED SERIES (Dec 4 2026): a hand-made heading such as "#1 v #2 series" was lost the next time this script ran
# (the four games fell back under "USA club games"). Headings now live in <dir>/featured.txt: YEAR|team A|team B|Heading
import os as _os
_fp=_os.path.join(F,'featured.txt')
if _os.path.exists(_fp):
    _D=json.load(open(P))
    for _ln in open(_fp):
        _p=[x.strip() for x in _ln.strip().split('|')]
        if len(_p)<4 or _ln.startswith('#'): continue
        _y,_a,_b,_h=_p[:4]; _ks=_D['divs'][_y]['nextwk']['kinds']; _new={'name':_h,'days':[]}
        for _k in _ks:
            if _k['name']==_h: continue
            for _d in _k['days']:
                _mv=[g for g in _d['g'] if {g[1],g[2]}=={_a,_b}]
                if _mv:
                    _d['g']=[g for g in _d['g'] if g not in _mv]
                    _nd=dict(_d); _nd['g']=_mv; _new['days'].append(_nd)
            _k['days']=[d for d in _k['days'] if d['g']]
        if _new['days']:
            _new.update(kind='Series',tz='Central',n=sum(len(d['g']) for d in _new['days']))
            _D['divs'][_y]['nextwk']['kinds']=[_new]+[k for k in _ks if k['days'] and k['name']!=_h]
            print('featured heading kept:',_y,_h,sum(len(d['g']) for d in _new['days']),'games')
    json.dump(_D,open(P,'w'),ensure_ascii=False,separators=(',',':'))
