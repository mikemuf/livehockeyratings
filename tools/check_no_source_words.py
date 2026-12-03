"""tools/check_no_source_words.py [file ...]   (rewritten Dec 2 2026)
Opens each page (default: this repo's index.html) at phone width, visits EVERY birth year and EVERY tab that is visible to a visitor, and prints any text a
visitor can read that names a source. Exit code 1 if anything is found. Before Dec 2 it ignored its file argument and read only the first tab of each year,
so 'N teams ranked by MHR' sat on the Ratings tabs unnoticed and checks run on other files proved nothing."""
import asyncio,re,sys,os
from playwright.async_api import async_playwright
PAT=r'(?i)game ?sheet|score ?sheet|scorekeeper|instat|myhockey|\bMHR\b|spordle'
async def main():
    files=[os.path.abspath(f) for f in sys.argv[1:]] or ['/home/claude/livehockeyratings/index.html']
    bad=0
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--allow-file-access-from-files'])
        for f in files:
            pg=await b.new_page(viewport={'width':390,'height':844})
            await pg.goto('file://'+f); await pg.wait_for_timeout(1500)
            years=await pg.evaluate("[...document.querySelectorAll('button[data-div]')].map(b=>b.dataset.div).filter((v,i,a)=>a.indexOf(v)===i)")
            seen=set();tapped=[]
            for y in (years or [None]):
                if y: await pg.evaluate("y=>{const b=document.querySelector('button[data-div=\"'+y+'\"]');if(b)b.click()}",y); await pg.wait_for_timeout(500)
                views=await pg.evaluate("[...document.querySelectorAll('[data-view]')].filter(e=>e.offsetParent).map(e=>e.dataset.view).filter((v,i,a)=>a.indexOf(v)===i)")
                for v in (views or [None]):
                    if v: await pg.evaluate("v=>{const e=[...document.querySelectorAll('[data-view=\"'+v+'\"]')].find(e=>e.offsetParent);if(e)e.click()}",v); await pg.wait_for_timeout(400)
                    t=await pg.evaluate("document.body.innerText")
                    for m in re.finditer(PAT,t):
                        s=t[max(0,m.start()-50):m.end()+40].replace('\n',' ')
                        k=re.sub(r'\d+','#',s)
                        if k in seen: continue
                        seen.add(k);bad+=1;print(os.path.basename(f),y,v,repr(s))
            # Dec 2 2026 (evening): pages reached by TAPPING are checked too: the top team's Ratings page and Game Day page in every birth year (all folds opened), and the how-to page.
            for y in years:
                t0=await pg.evaluate("y=>{try{const S=cache[y]||solve(y);return S.rows[0].t}catch(e){return ''}}",y)
                for hs in ((['#team=%s|%s'%(y,t0),'#wkteam=%s|%s'%(y,t0)] if t0 else [])+['#help']):
                    await pg.evaluate("h=>{location.hash=h}",hs); await pg.wait_for_timeout(450); tapped.append(hs)
                    await pg.evaluate("document.querySelectorAll('details').forEach(d=>d.open=true)"); await pg.wait_for_timeout(250)
                    t=await pg.evaluate("document.body.innerText")
                    for m in re.finditer(PAT,t):
                        s=t[max(0,m.start()-50):m.end()+40].replace('\n',' ')
                        k=re.sub(r'\d+','#',s)
                        if k in seen: continue
                        seen.add(k);bad+=1;print(os.path.basename(f),y,hs.split('=')[0],repr(s))
            print('tapped pages read:',len(tapped),'team pages:',sum(1 for x in tapped if x.startswith('#team=')))
            assert not years or sum(1 for x in tapped if x.startswith('#team='))==len(years),'a birth year had no team page to check'
            await pg.close()
        await b.close()
    print('source words found:',bad)
    sys.exit(1 if bad else 0)
asyncio.run(main())
