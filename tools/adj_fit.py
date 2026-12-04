import asyncio,json,math
from playwright.async_api import async_playwright
JS="""()=>{const out={};const G=allGames();const R={};for(const y of ['2011','2012','2013','2014','2015','2016']){out[y]=[]}
G.forEach(g=>{if(out[g[0]])out[g[0]].push([g[2],g[3],g[4],g[5]])});return out}"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page()
        await pg.goto('file:///home/claude/livehockeyratings/index.html?stay=1'); await pg.wait_for_timeout(2500)
        G=await pg.evaluate(JS); await b.close()
    R=json.load(open('/tmp/r_new.json'))
    for y,gs in G.items():
        import numpy as np
        X=[];Y=[]
        for a,ga,bb,gb in gs:
            if a in R[y] and bb in R[y]:
                ra,rb=R[y][a]['rating'],R[y][bb]['rating']; X+= [[1,ra,rb],[1,rb,ra]]; Y+=[ga,gb]
        X=np.array(X,float);Y=np.array(Y,float);mu=X[:,1:].mean(0);X[:,1:]-=mu;be=np.array([np.log(Y.mean()),0,0])
        for _ in range(30):
            lam=np.exp(X@be);be=be+np.linalg.solve(X.T@(X*lam[:,None]),X.T@(Y-lam))
        top=sorted((v['rating'] for v in R[y].values()),reverse=True); base=sum(top[:30])/30
        print(y,'n',len(Y),'own %.3f opp k=%.3f'%(be[1],-be[2]),'top30 %.2f'%base,'| a typical top-30 team scores vs rating:',' '.join(f"{r}:{np.exp(be[0]+be[1]*(base-mu[0])+be[2]*(r-mu[1])):.2f}" for r in (round(base)+3,round(base),round(base)-3,round(base)-6)))
        continue
        T={}
        for a,ga,bb,gb in gs:
            if a in R[y] and bb in R[y]:
                for t,against in ((a,gb),(bb,ga)):
                    o=T.setdefault(t,[0,0]); o[0]+=1; o[1]+=against
        pts=[(R[y][t]['rating'],o[1]/o[0],o[0]) for t,o in T.items() if o[0]>=10 and o[1]>0]
        # weighted least squares of ln(GA/game) on rating
        sw=sum(n for _,_,n in pts); mx=sum(r*n for r,_,n in pts)/sw; my=sum(math.log(v)*n for _,v,n in pts)/sw
        k=-sum(n*(r-mx)*(math.log(v)-my) for r,v,n in pts)/sum(n*(r-mx)**2 for r,_,n in pts)
        top=sorted((v['rating'] for v in R[y].values()),reverse=True); base=sum(top[:30])/30
        ga=lambda r: math.exp(my-k*(r-mx))
        print(y,'games',len(gs),'teams',len(pts),'k=%.3f'%k,'top30 avg %.2f'%base,'goals allowed per game by rating:',' '.join(f"{r}:{ga(r):.2f}" for r in (round(base)+4,round(base)+2,round(base),round(base)-2,round(base)-4,round(base)-6)))
asyncio.run(main())
