import asyncio,os,sys,json
from playwright.async_api import async_playwright
JS="""()=>{const lum=c=>{const m=c.match(/[\\d.]+/g).map(Number);const f=v=>{v/=255;return v<=.03928?v/12.92:Math.pow((v+.055)/1.055,2.4)};return [.2126*f(m[0])+.7152*f(m[1])+.0722*f(m[2]),m[3]===undefined?1:m[3]]};
const bg=e=>{while(e){const c=getComputedStyle(e).backgroundColor;const l=lum(c);if(l[1]>0.5)return l[0];e=e.parentElement}return lum(getComputedStyle(document.body).backgroundColor)[0]};
const out={};document.querySelectorAll('#v-wk details').forEach(d=>d.open=true);
document.querySelectorAll('#v-wk *').forEach(e=>{if(!e.offsetParent)return;const t=[...e.childNodes].filter(n=>n.nodeType===3&&n.textContent.trim().length>1).map(n=>n.textContent.trim()).join(' ');if(!t)return;const cs=getComputedStyle(e);if(cs.webkitTextFillColor&&0){} const a=lum(cs.color)[0],b=bg(e);const r=(Math.max(a,b)+.05)/(Math.min(a,b)+.05);if(r<3){const k=e.tagName+'|'+cs.color+'|'+(e.getAttribute('style')||'').slice(0,60)+'|'+(e.className||'');out[k]=out[k]||[0,t.slice(0,40)];out[k][0]++}});return out}"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); ctx=await b.new_context(color_scheme='dark',viewport={'width':390,'height':844}); pg=await ctx.new_page()
        for u in sys.argv[1:]:
            await pg.goto('file://'+os.path.abspath('index.html')+u); await pg.wait_for_timeout(2500)
            if 'find' in u or True:
                try: await pg.focus('#wkteamq',timeout=1500); await pg.wait_for_timeout(300)
                except Exception: pass
            r=await pg.evaluate(JS); print(u,len(r)); [print('  ',v[0],k[:150],'|',v[1]) for k,v in sorted(r.items(),key=lambda x:-x[1][0])[:14]]
        await pg.goto('file://'+os.path.abspath('index.html')+'?y=2013'); await pg.wait_for_timeout(2000); await pg.focus('#wkteamq'); await pg.wait_for_timeout(400)
        el=await pg.query_selector('#wkteamres'); await el.screenshot(path='/tmp/dark_find.png')
        await b.close()
asyncio.run(main())
