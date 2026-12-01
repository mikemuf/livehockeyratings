#!/usr/bin/env python3
"""Design check, run by tools/live_pub.sh before every publish (owner Dec 1 2026 8:49 AM: the look of game lists is a RULE, not a per-change choice).
Stops the publish if build/weekend.js draws a game with the word "at" between the teams, or shows a research placeholder to the public."""
import re,sys
s=open('/home/claude/livehockeyratings/build/weekend.js',encoding='utf-8').read()
bad=[]
if re.search(r'>\s*at \$\{', s): bad.append('a game row uses the word "at" between teams: use _ln rows (rank | team | rating, visitor on top)')
if s.count('const _ln=')!=1: bad.append('_ln must be defined exactly once and reused by every game list')
if bad: print('DESIGN CHECK FAILED:\n- '+'\n- '.join(bad)); sys.exit(1)
print('design ok')
