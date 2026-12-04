#!/usr/bin/env python3
"""tools/week_roll.py FROM TO "LABEL" [LIVE_START_ISO] : roll Game Day to a new week (Thursday change-over step; Dec 3 2026).
WHY: on Dec 3 the week was never rolled, the file still said Nov 26-29, and Live now stayed switched off while games were on.
Run it AFTER tools/next_weekend.py has written the new week's planner (divs[year].nextwk).
  python3 tools/week_roll.py 2026-12-10 2026-12-13 "Dec 10–14"
FROM = first game day, TO = the Sunday (Monday games ride on live_end), LABEL = what the page prints.
What it does: keeps the old file as data/weekend_public_<old from>_final.json; sets label/from/to/live_start/live_end;
per birth year: watch <- nextwk.watch.games, summary/events/sections emptied, report/bracket dropped; top-level recaps/report emptied.
Refuses to run when the planner (nextwk) does not belong to the new week. tools/week_check.py (run by live_pub.sh) stops a publish on a stale week."""
import json, sys, shutil, datetime, re
p = 'data/weekend_public.json'; W = json.load(open(p)); frm, to, label = sys.argv[1:4]
if W.get('from') == frm: sys.exit('already rolled to ' + frm)
d0 = datetime.date.fromisoformat(frm); mon = d0.strftime('%b'); day = str(d0.day)
bad = [y for y, v in W['divs'].items() if v.get('nextwk') and not re.search(r'\b' + mon + r' ' + day + r'\b', v['nextwk'].get('title', ''))]
if bad: sys.exit('STOP: the planner for ' + ', '.join(bad) + ' is not for the week of ' + frm + ' (run tools/next_weekend.py first)')
shutil.copy(p, 'data/weekend_public_%s_final.json' % W.get('from', 'old'))
W.update(label=label, to=to); W['from'] = frm
W['live_start'] = sys.argv[4] if len(sys.argv) > 4 else frm + 'T16:15:00-06:00'
W['live_end'] = (datetime.date.fromisoformat(to) + datetime.timedelta(days=1)).isoformat() + 'T22:30:00-06:00'
for k in ('recaps', 'report'):
    if k in W: W[k] = [] if isinstance(W[k], list) else {}
for y, v in W['divs'].items():
    v['watch'] = ((v.get('nextwk') or {}).get('watch') or {}).get('games', []); v['summary'] = []; v['events'] = []; v['sections'] = []
    for k in ('report', 'bracket'): v.pop(k, None)
json.dump(W, open(p, 'w'), ensure_ascii=False); print('rolled to', label, frm, to, '| live', W['live_start'], 'to', W['live_end'])
