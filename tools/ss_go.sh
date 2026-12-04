#!/bin/bash
# tools/ss_go.sh : one live check from the tab's answer. Put the WHOLE answer of `await window.__ssgo(DAY)` ('rows %% deltas') in /tmp/in.txt
# (quoted heredoc), then run this. Prints the last lines of tools/ss_check.py. Optional arg = seconds to sleep afterwards (the wait to the next check).
cd /home/claude/livehockeyratings
A="$(cat /tmp/in.txt | tr -d '\n' | sed 's/<MORE>//g; s/^[0-9]* rows | //')"; ROWS="${A%% %%*}"; PK="${A#*%% }"; [ "$PK" = "$A" ] && PK=""  # Dec 3 2026: the in-tab reader prefixes "N rows | ", without stripping it the FIRST game was dropped from the list every check
timeout 280 python3 tools/ss_check.py "x | $ROWS" "$PK" | grep -v "^upd \|imported\|finals added\|^$" | tail -6
python3 tools/live_gaps.py | grep -A1 "NO LIVE SCORE\|live gaps"   # owner Nov 29 2026: the gap alarm is part of EVERY check, never filtered
python3 /home/claude/player/build/ss_stakes.py 2>/dev/null | grep "^NEW" | sed "s/^NEW/CLINCH-OR-OUT (story now, headline uses these words):/"
[ -n "$1" ] && sleep "$1"; TZ=America/Chicago date +%H:%M
