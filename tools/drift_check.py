#!/usr/bin/env python3
"""tools/drift_check.py  : RULE (Nov 22 2026): before publishing, idle teams moving more than 0.10 since the Wednesday base = STOP and report.
Nov 29 2026: the rule was a note; 2011 ran all weekend with every idle team +0.24 because the pinned #1 (Pens Elite) lost twice. Now run by
tools/live_pub.sh at every publish. Prints one line per birth year; a failing year prints DRIFT ALARM (seen by ops_check.py through data/drift_alarm.json).
Idle = no game in pending_games.json since the Wednesday base. Base = newest commit whose message starts 'Wednesday update'."""
import json, subprocess, statistics as st, os, sys
R = '/home/claude/livehockeyratings'; os.makedirs('/tmp/nar', exist_ok=True)
wed = subprocess.run(['git', '-C', R, 'log', '--grep=^Wednesday update', '--format=%h %ad', '--date=short', '-1'], capture_output=True, text=True).stdout.split()
open('/tmp/nar/dc_wed.html', 'w').write(subprocess.run(['git', '-C', R, 'show', wed[0] + ':index.html'], capture_output=True, text=True).stdout)
J = '/home/claude/player/build/ratings_from_site.js'
subprocess.run(['node', J, '/tmp/nar/dc_wed.html', '/tmp/nar/dc_wed.json'], stdout=subprocess.DEVNULL); subprocess.run(['node', J, R + '/index.html', '/tmp/nar/dc_now.json'], stdout=subprocess.DEVNULL)
a = json.load(open('/tmp/nar/dc_now.json')); b = json.load(open('/tmp/nar/dc_wed.json')); P = json.load(open(R + '/data/pending_games.json')); alarm = {}
for y in sorted(a):
    if y not in b: print('drift skip ', y, 'new birth year, not in the Wednesday baseline yet'); continue   # Dec 2 2026: 2017 added mid-week
    played = set()
    for g in P:
        if g[0] == y and g[1] >= wed[1]: played.update([g[2], g[4]])
    idle = [a[y][n]['rating'] - b[y][n]['rating'] for n in a[y] if n in b[y] and n not in played]
    if not idle: continue
    med = st.median(idle); over = sum(abs(x) > 0.10 for x in idle)
    bad = abs(med) > 0.03 or over > len(idle) * 0.2   # median limit tightened from 0.10 to 0.03 (owner Nov 30 2026): a block move of 0.05 passed on Nov 26-29
    print(('DRIFT ALARM ' if bad else 'drift ok    ') + y, 'idle teams', len(idle), 'median %+.3f' % med, 'moved over 0.10:', over)
    if bad: alarm[y] = {'median': round(med, 3), 'over': over, 'idle': len(idle)}
json.dump(alarm, open(R + '/data/drift_alarm.json', 'w'))
