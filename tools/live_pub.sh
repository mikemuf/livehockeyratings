#!/bin/bash
# tools/live_pub.sh "commit message"  : after gs_import + edits; stamps the update time, builds, checks, publishes. Stops at the first failure.
set -e
cd /home/claude/livehockeyratings
python3 tools/design_check.py
python3 /home/claude/player/build/version.py check
python3 tools/week_check.py || exit 1   # Dec 3 2026: a stale week switched Live now off for a whole evening
python3 tools/box_final_pending.py   # Dec 4 2026: a club game followed live counts in ratings and game logs once it is final
python3 tools/game_plan.py | grep -E '^GAME PLAN|^NO SOURCE|^    ' | head -30   # Dec 4 2026: the score-source plan for today; every game needs a source BEFORE it is played
python3 tools/game_plan.py $(TZ=America/Chicago date -d tomorrow +%-d) | grep -E '^GAME PLAN' || true
python3 tools/results_gap_check.py || exit 1   # Dec 4 2026: a game played on an earlier day with no result stops the publish until it is swept or acknowledged
python3 tools/top_audit.py 10 | head -30   # Dec 4 2026: start from the teams; the Thursday change-over runs it --strict
python3 tools/what_to_watch.py >/dev/null   # Dec 5 2026: What to watch had gone missing for every birth year (the list is rebuilt whenever the week list is rewritten); now rebuilt at every publish
python3 - <<'P' || exit 1
import json
W=json.load(open('data/weekend_public.json'))
bad=[d for d,v in W['divs'].items() if (v.get('nextwk') or {}).get('kinds') and not (v['nextwk'].get('watch'))]
assert not bad, '*** NOT PUBLISHED: What to watch is missing for '+','.join(bad)
P
python3 tools/gs_fix.py
python3 tools/box_corrections_apply.py   # Dec 4 2026: corrections survive every re-read of a box
python3 tools/dh_mark.py
python3 - <<'P'
import json,datetime,zoneinfo
W=json.load(open('data/weekend_public.json'))
W['updated']=datetime.datetime.now(zoneinfo.ZoneInfo('America/Chicago')).strftime('%a %b %-d, %-I:%M %p')+' CT'
json.dump(W,open('data/weekend_public.json','w'),ensure_ascii=False,indent=1)
P
node --check build/scen.js && node tools/scenario/test_scen.js >/dev/null && node --check build/weekend.js && node tools/test_stand_ot.js >/dev/null && node tools/test_scen_tb.js >/dev/null   # a broken page script stops the publish (enforced Dec 2 2026: a quote slip left the whole Game Day page blank on the test build)
python3 build/build.py >/dev/null
python3 tools/video_box.py >/dev/null   # scorers for every game on the pages that we hold on video (Nov 30 2026)
python3 tools/ev_page_check.py   # a tournament page shows only its own event (enforced Dec 3 2026)
python3 tools/width_check.py   # stops the publish if a page is wider than a phone screen at 320/375/390/430 (brand standards, enforced Dec 3 2026)
python3 tools/check_no_source_words.py   # stops the publish if any view a visitor can open names a source (enforced Dec 2 2026)
python3 /home/claude/player/build/check_event_kinds.py   # stops the publish if the site sends an event name the database rule would refuse (enforced Dec 2 2026)
python3 -c "import json,sys;d=json.load(open('data/nextwk_double.json'));sys.exit('STOP: one team has two games at the same time in the weekend preview: %s'%d[:3]) if d else None"   # enforced Dec 2 2026 (owner recording: Mission v Reapers listed twice)
git checkout build/__pycache__ 2>/dev/null || true
# current ratings -> player/data/ratings.json, refresh rank/rating mentions in the Weekend text, then check (Nov 20, 2026: the check had been reading a stale ratings.json)
(cd /home/claude/player/data && node ../build/ratings_from_site.js /home/claude/livehockeyratings/index.html ratings.json >/dev/null)
cp /home/claude/player/data/ratings.json /tmp/r_new.json   # Dec 4 2026 10 PM: /tmp/r_new.json was a stale copy with no 2017, so league_import crashed on U10 rows and the results-gap check could not see 2017 games
(cd /home/claude/player && python3 build/weekend_refresh.py && python3 build/weekend_check.py | tail -1 | grep -q '^OK')
python3 build/build.py >/dev/null
git checkout build/__pycache__ 2>/dev/null || true
git add -A
git commit -qm "$1

Co-Authored-By: Claude Fable 5.2 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01VFEdd2WZ5V98gBRHcarm83"
git push -q
/home/claude/player/build/ratings_to_site.sh | tail -1
python3 tools/live_gaps.py || true
python3 tools/drift_check.py || true
python3 tools/box_gap.py || true
python3 tools/fill_dedupe.py --check || echo "ALARM: a game is on the pages twice (tools/fill_dedupe.py)"
(nohup bash tools/howto_check.sh > data/howto_check.log 2>&1 &)   # how-to videos follow the site (Nov 30 2026); runs only when the page code changed; result in data/howto_check.log, alarm in data/howto_alarm.json
