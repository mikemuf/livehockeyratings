#!/bin/bash
# tools/howto_check.sh : are the how-to videos and the commercial still true to the site?
# Owner, Nov 30 2026 8:51 PM: "when we change the layout of the site or the functionality of the site, we have to figure out a way to
# also change the tutorials... Everything's got to be connected."
# Runs from tools/live_pub.sh. Does nothing unless the page code changed (build/weekend.js, build/build.py or the member page).
# When it changed: every video script is replayed against the new page WITHOUT drawing frames (about 2 minutes). A script that can no
# longer find its button or section is reported as BROKEN and written to data/howto_alarm.json; then the video is re-shot
# (python3 /home/claude/player/build/tutorial/howto.py NAME ; voice_mix.py NAME ; copy to site/howto/ ; publish).
cd /home/claude/livehockeyratings || exit 0
T=/home/claude/player/build/tutorial/howto.py; [ -f "$T" ] || { echo "how-to check: engine not here, skipped"; exit 0; }
H=$(cat build/weekend.js build/build.py /home/claude/player/page.html 2>/dev/null | md5sum | cut -c1-12)
[ "$(cat data/.howto_hash 2>/dev/null)" = "$H" ] && exit 0
mkdir -p /tmp/srv/members/ratings /tmp/srv2/members/ratings /home/claude/tut/v
cp index.html vbox.json /tmp/srv/members/ratings/ 2>/dev/null; git show bcc3eca:index.html > /tmp/srv2/members/ratings/index.html
(cd /tmp/srv && exec python3 -m http.server 8765 >/dev/null 2>&1) & P1=$!
(cd /tmp/srv2 && exec python3 -m http.server 8766 >/dev/null 2>&1) & P2=$!
sleep 1
OUT=$(HOWTO_CHECK=1 timeout 420 python3 "$T" 2>&1 | grep -E "^(OK|FAIL)"); RC=$?
kill $P1 $P2 2>/dev/null
BAD=$(echo "$OUT" | grep -c "^FAIL"); GOOD=$(echo "$OUT" | grep -c "^OK")
if [ "$BAD" = "0" ] && [ "$GOOD" -gt 0 ]; then echo "$H" > data/.howto_hash; rm -f data/howto_alarm.json; echo "how-to videos: page code changed, all $GOOD scripts still run. If the LOOK of a screen changed, re-shoot that video."
else echo "$OUT" | grep "^FAIL" > data/howto_alarm.json; echo "HOW-TO VIDEOS BROKEN BY THIS CHANGE ($BAD of $((BAD+GOOD))): $(echo "$OUT" | grep '^FAIL' | cut -c1-200 | tr '\n' ';')  -> re-shoot them (see data/howto_alarm.json)"; fi
