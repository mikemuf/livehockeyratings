# 2017 season games from our own video-held games (Dec 2 2026)
Why: owner 5:25 PM "finish the 2017s, whatever it takes"; the outside ranking site showed its human check on the first page, so no team pages were read.
What: data/games_video_2017.json = every game in player/data/db.json GAMES for a 17- team where BOTH teams are in the 2017 ratings, one game once
(a game seen from both teams' sides is one game; two different scores on one day between the same teams are two games). 259 games, 94 teams, Sep 5 to Nov 29.
Rebuild after each video sweep: the python block in this commit (search "games_video_2017" in the git log), then build/build.py.
These games are before the Wednesday anchor, so they change no rating; they fill the Game Day team pages' season log.
STILL MISSING: games against teams outside the 2017 ratings, games we do not hold on video, and the ~110 rated teams with no video game.
The full season (every game of all 204 teams) needs the outside site's team pages: owner ticks the human check, then tools/mhr_fill.js on v=121 and v=131.
