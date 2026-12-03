# 2017 season games from our own video-held games (Dec 2 2026)
Why: owner 5:25 PM "finish the 2017s, whatever it takes"; the outside ranking site showed its human check on the first page, so no team pages were read.
What: data/games_video_2017.json = every game in player/data/db.json GAMES for a 17- team where BOTH teams are in the 2017 ratings, one game once
(a game seen from both teams' sides is one game; two different scores on one day between the same teams are two games). 259 games, 94 teams, Sep 5 to Nov 29.
Rebuild after each video sweep: the python block in this commit (search "games_video_2017" in the git log), then build/build.py.
These games are before the Wednesday anchor, so they change no rating; they fill the Game Day team pages' season log.
STILL MISSING: games against teams outside the 2017 ratings, games we do not hold on video, and the ~110 rated teams with no video game.
The full season (every game of all 204 teams) needs the outside site's team pages: owner ticks the human check, then tools/mhr_fill.js on v=121 and v=131.

## FULL SEASON DONE (Dec 2 2026, 5:33 to 6:04 PM)
- Read from the owner's Chrome with the pacing version of tools/mhr_fill.js (6 s pause, one page at a time, per-team save in the tab's localStorage, stops on a block):
  USA 9U list v=121 teams 1-150 (all), Ontario U10 AAA v=131 teams 1-43. The site's check came up at Ontario team 44 (Halton) after 193 team pages in about 30 minutes; the run stopped itself.
  NOT READ: Ontario 44-54 and Sarnia-Lambton (page came back empty). Their games against teams that were read are on file from the other side.
- Raw lines: data/mhr_fill_2017.json. Builder: tools/fill_2017.py -> data/games_video_2017.json (3,065 games; 2,149 with both teams rated; all 204 rated teams have games).
- NAME RULE that mattered: 9U (USA) and U10 (Ontario) are the 2017 teams; "10U" is the 2016 age group. An opponent is our 2017 team only on its full listed name or with the 9U/U10 tag removed; a 10U opponent keeps its full name and shows unranked.
- Check: records from the games equal the list's records for teams that were read (Chicago Reapers 30-9-0, Whitby 26-3-1).
- LESSON ON PACE: about 190 team pages in 30 minutes is where the site's check returns. Next time split a run this size over two sittings.

## PAST BOX SCORES, ONTARIO (Dec 2 2026, 6:31 to 6:48 PM)
- Source: GameSheet OMHA 15488 and Alliance 15447, list filtered with query U10, scrolled UP collecting game ids from the row links; each finished game's box page read in a hidden frame (about 4.5 s a game, 2 s pause, no errors). Player names ARE shown at U10.
- 153 sheets read (140 OMHA, 13 Alliance). tools/box_2017.py FILE attaches a sheet only to a game already on the pages (same teams, same score, within a day): 150 attached, 3 had no matching game (Nov 12 Halton 7 Southern Tier 1; Dec 2 Whitby 2 North Shore 1, played tonight; Nov 21 Cambridge 4 Huron-Perth 5).
- 2017 games with a box score: 343 of 3,065 (197 from video, 146 new). Alliance's U10 list is short (20 rows); check whether its U10 division has another name.
- Toronto league games have no online sheets. US 9U sources: none found with sheets yet (research JOB C).
- TRANSFER TIP: on the GitHub new-file page the first click after a navigation is refused; paste only after a click that went through, or the paste lands in the file NAME box.
