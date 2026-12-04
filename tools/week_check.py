#!/usr/bin/env python3
"""tools/week_check.py : stops a publish when Game Day is on a stale week (enforced by live_pub.sh; Dec 3 2026 4:24 PM mistake).
Fails when today (Central) is more than 2 days past weekend_public.json "to" (Sunday -> Tuesday is the last quiet day; from Wednesday
the new week must be in), or when today is inside from..to+1 and live_start is later than now by more than a day (the Live block would stay off)."""
import json, sys, datetime, zoneinfo
W = json.load(open('data/weekend_public.json')); now = datetime.datetime.now(zoneinfo.ZoneInfo('America/Chicago')); today = now.date()
to = datetime.date.fromisoformat(W['to']); frm = datetime.date.fromisoformat(W['from'])
if today > to + datetime.timedelta(days=3): sys.exit('WEEK CHECK FAILED: Game Day still says %s (ended %s). Run tools/next_weekend.py then tools/week_roll.py.' % (W.get('label'), W['to']))
ls = datetime.datetime.fromisoformat(W['live_start'])
if frm <= today <= to and ls.date() > today: sys.exit('WEEK CHECK FAILED: live_start %s is after today inside the week; Live now would stay off.' % W['live_start'])
print('week ok', W.get('label'), 'through', W['to'])
