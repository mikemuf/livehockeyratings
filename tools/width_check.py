"""Phone-width check (brand standards, owner Dec 3 2026 7:30 AM: "test at 320, 375, 390 and 430... no clipped labels or unintended page overflow"). ENFORCED in tools/live_pub.sh.
Opens the built pages at the four widths and stops the publish if a page is wider than the screen (sideways scroll). Dense tables that scroll inside their own box are allowed."""
import asyncio,sys,subprocess,time,socket
from playwright.async_api import async_playwright
PAGES=['index.html#wk=2014','index.html#ev=2016','index.html#wkteam=2016|Team%20Illinois','index.html#rank']
def port_open(p):
    s=socket.socket();r=s.connect_ex(('127.0.0.1',p));s.close();return r==0
async def main():
    srv=None
    if not port_open(8767): srv=subprocess.Popen([sys.executable,'-m','http.server','8767'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1.2)
    bad=[]
    try:
        async with async_playwright() as p:
            b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
            for w in (320,375,390,430):
                pg=await b.new_page(viewport={'width':w,'height':800})
                await pg.route('**/*',lambda r:r.continue_() if '127.0.0.1' in r.request.url or 'localhost' in r.request.url else r.abort())
                for u in PAGES:
                    await pg.goto('http://127.0.0.1:8767/'+u);await pg.reload();await pg.wait_for_timeout(1500)
                    sw=await pg.evaluate("Math.max(document.documentElement.scrollWidth,document.body.scrollWidth)")
                    if sw>w+2: bad.append((w,u,sw))
                await pg.close()
            await b.close()
    finally:
        if srv: srv.terminate()
    if bad: sys.exit('STOP: page wider than the phone screen (width, page, page width): %s'%bad)
    print('width ok at 320/375/390/430 on',len(PAGES),'pages')
asyncio.run(main())
