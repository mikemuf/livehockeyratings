#!/bin/bash
# tools/pub.sh "message" : runs live_pub.sh and SAYS whether the site was really published. WHY (Dec 5 2026 1:50 PM): every publish from 12:06 to 1:50 PM
# was stopped by a check and the run still ended with the word "done"; scores sat unpublished for 100 minutes. This prints the new commit time or the reason.
cd /home/claude/livehockeyratings; b=$(git rev-parse HEAD)
timeout 520 tools/live_pub.sh "$1" > /tmp/pub.log 2>&1; rc=$?
a=$(git rev-parse HEAD)
if [ "$a" != "$b" ] && [ -z "$(git status --short data/gs_box.json index.html)" ]; then echo "PUBLISHED $(git log -1 --pretty=%ad --date=format:%H:%M) $(git log -1 --pretty=%s | cut -c1-60)"; python3 -c "import json;d=json.load(open('data/same_day_gaps.json'))['late'];o=[x for x in d if x.startswith('OVERDUE')];print('TODAY NO RESULT YET:',len(d),'| OVERDUE 5h+:',len(o));[print('  ',x[:110]) for x in o[:8]]"; else echo "*** NOT PUBLISHED (rc=$rc):"; grep -n "STOPPED\|NOT PUBLISHED\|FAILED\|Traceback\|Error" /tmp/pub.log | tail -4 | cut -c1-240; tail -2 /tmp/pub.log | cut -c1-240; exit 1; fi
