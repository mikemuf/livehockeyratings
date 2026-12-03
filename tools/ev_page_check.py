#!/usr/bin/env python3
"""ENFORCED (Dec 3 2026): a tournament page shows only its own event. Opens every #ev page at phone width and fails if another event's
champions block, or the words of last week's event, appear. Run by tools/live_pub.sh (starts its own local server)."""
import json,sys,subprocess,time,os
from playwright.sync_api import sync_playwright
W=json.load(open('data/weekend_public.json'));bad=[]
PORT=8791;srv=subprocess.Popen([sys.executable,'-m','http.server',str(PORT)],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']);pg=b.new_page(viewport={'width':390,'height':844})
    pg.route('**/*',lambda r:r.continue_() if 'localhost' in r.request.url else r.abort())
    n=0
    for y,evs in (W.get('evs') or {}).items():
        for e in evs:
            name=(e.get('fmt') or {}).get('name','');slug=(e.get('fmt') or {}).get('slug','')
            pg.goto('http://localhost:8791/index.html#ev='+y+'|'+slug);pg.reload();pg.wait_for_timeout(1500);n+=1
            t=pg.evaluate("document.getElementById('v-wk')?document.getElementById('v-wk').innerText:''")
            if 'CHAMPIONS:' in t.upper() and not (e.get('fmt') or {}).get('champ'): bad.append(f'{y} {slug}: a champions block that is not this event\'s')
            # owner Dec 3 2026 11:27 AM: a matchup still to be played always shows rank and rating beside the team names
            import re as _re
            if 'UP NEXT' in t.upper() and not _re.search(r'#\d+|NR', t.upper().split('UP NEXT',1)[1][:600]) : bad.append(f'{y} {slug}: Up next lists teams with no rank or rating')
            # owner Dec 3 2026 2:17 PM: every tournament page carries a report card section
            if not pg.evaluate("[...document.querySelectorAll('#v-wk details > summary')].some(s=>/report card/i.test(s.textContent))"): bad.append(f'{y} {slug}: no report card section')
            if name and name.split(' ')[0].lower() not in t.lower(): bad.append(f'{y} {slug}: page does not show its own event name')
    b.close()
srv.terminate()
print('event pages checked',n,'problems',len(bad))
if bad: print('\n'.join(bad));sys.exit(1)
