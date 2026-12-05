import os
# Rebuild the Live Ratings app: Nov 2 base + Nov 4 MHR anchors + joint 13U/14U pool + games logged since + pending weekend games.
import json,sys
sys.path.insert(0,'build');import pool2,re
h=open('build/base_nov2.html').read()
def getline(name):
    i=h.index('const '+name);j=h.index('\n',i);return i,j
def jconst(name):
    m=re.search(r'const '+name+r'\s*=\s*(\{.*?\}|\[.*?\]);\n',h,re.S);return json.loads(m.group(1))
i,j=getline('BASE ');BASE=json.loads(h[i:j].split('=',1)[1].strip().rstrip(';'))
# --- game edits
for g in BASE:
    for k in (2,4):
        if g[0]=='2012' and g[k]=='Connecticut Jr Rangers (Elite)': g[k]='Connecticut Jr Rangers (National)'
    if g[0]=='2013' and g[1]=='2026-10-05' and 'Woodbridge Wolfpack' in (g[2],g[4]): g[1]='2026-10-04'
teams={dv:{x for g in BASE if g[0]==dv for x in (g[2],g[4])} for dv in ('2012','2013')}
# new teams first seen this weekend (Mike: all games count, MHR records them)
for dv,ns in {'2012':['Edina','OMGHA','Rochester Mustangs','Hill Academy','Prairie Storm U15 AA','Calgary CNHA Northstars','St Albert Sabres','Yale Hockey Academy','Delta Hockey Academy','Burnaby Winter Club Academy','Pacific Coast Academy'],'2013':['HKMK Bled','Lafayette Locomotive (14U AA)','Team Alaska']}.items(): teams[dv].update(ns)
have={(g[0],g[1],frozenset((g[2],g[4]))) for g in BASE}
def add(g,report):
    if g[0] in ('2011','2014','2015','2016','2017'):
        if g not in BASE: BASE.append(g)
        return
    k=(g[0],g[1],frozenset((g[2],g[4])))
    bad=[t for t in (g[2],g[4]) if t not in teams[g[0]]]
    if bad: report.append(('unknown',g,bad));return
    if k in have and len(g)<7: return
    if g in BASE: return
    BASE.append(g);have.add(k)
rep=[]
add(["2012","2026-11-01","Shattuck St Mary's",9,"Top Gun (Elite)",1],rep)
for f,dv in (('build/games_added_nov3.txt','2012'),('build/games13_added_nov4.txt','2013')):
    for l in open(f):
        d,a,ga,b,gb=l.strip().split('|');add([dv,'2026-'+d,a,int(ga),b,int(gb)],rep)
for g in json.load(open('data/games_wk_nov6.json')): add(g,rep)
for g in json.load(open('data/games_mhr_fix_nov11.json')): add(g,rep)
for g in json.load(open('data/games_wk_nov13.json')): add(g,rep)
for g in json.load(open('data/games_wk_nov20.json')): add(g,rep)
for g in json.load(open('data/games_wk_nov27.json')): add(g,rep)
for g in json.load(open('data/pending_games.json')): add(g,rep)
# SEASON FILL (owner Nov 30 2026 2:00 PM: every team page shows the whole season). data/games_mhr_fill.json is written by tools/mhr_fill_build.py,
# which has ALREADY removed every game we hold (same teams, same score, within a day), so these are appended as they are: two equal lines = a real doubleheader.
# Lite years only for now (2011, 2014, 2015, 2016): their ratings do not depend on games before the Wednesday anchor. 2012/2013 need the name map checked first.
assert os.path.exists('data/games_mhr_fill.json')
if True:
    # Dec 2 2026: a member reported Team Alaska (2013) missing; it had no games on the pages, so its four held games are switched on ahead of the full 2013 fill
    _mf=[g for g in json.load(open('data/games_mhr_fill.json')) if g[0] in ('2011','2014','2015','2016') or (g[0]=='2013' and 'Team Alaska' in (g[2],g[4])) or g[:6]==['2013','2026-11-29','Windy City Storm',4,'Chicago Fury',2] or (g[0]=='2013' and 'Dallas Stars' in (g[2],g[4]) and g[1] in ('2026-11-13','2026-11-14','2026-11-15'))]  # Dallas Stars: three games Muse found missing against the outside list (MATCH-M-01, Dec 4 2026)
    _mf=_mf[:];BASE.extend(_mf);print('season fill games',len(_mf));print('SEASON FILL IS OFF FOR: 2012 (%d games), 2013 (%d games) - name check not done (open since Nov 30 2026)'%(sum(1 for g in json.load(open('data/games_mhr_fill.json')) if g[0]=='2012'),sum(1 for g in json.load(open('data/games_mhr_fill.json')) if g[0]=='2013')))
    assert len(_mf)>=5000,'season fill games fell to %d (was 5390 on Dec 2 2026): do not publish'%len(_mf)  # enforced check added Dec 2 2026 after a comment placed mid-line cut the fill out of two publishes
    # 2017 SEASON GAMES (owner Dec 2 2026 5:25 PM: "finish the 2017s, whatever it takes"). The outside ranking site put up its human check, so these come from
    # games we hold ourselves (player/data/db.json GAMES for the 2017 teams; written by the snippet in data/README_2017_games.md): both teams in the 2017 ratings, one game once.
    if os.path.exists('data/games_video_2017.json'):
        _v17=json.load(open('data/games_video_2017.json'));BASE.extend(_v17);print('2017 season games',len(_v17))
P2games,P2X,P2M,P2G,P2R,P2CA=pool2.build()
BASE.extend(P2games);print('pool2 games',len(P2games))
# cross-age opponents in 2014/2015 pending games: 'Name (12U)' in a 2015 game / 'Name (11U)' in a 2014 game
for g in json.load(open('data/games_wk_nov6.json'))+json.load(open('data/games_mhr_fix_nov11.json'))+json.load(open('data/games_wk_nov13.json'))+json.load(open('data/games_wk_nov20.json'))+json.load(open('data/games_wk_nov27.json'))+json.load(open('data/pending_games.json')):
    if g[0] not in ('2014','2015'): continue
    for n in (g[2],g[4]):
        for suf,dv in ((' (12U)','2014'),(' (11U)','2015')):
            if n.endswith(suf) and dv!=g[0]: P2X.setdefault(g[0],{})[n]=dv+'|'+n[:-len(suf)]
for r in rep: print(*r)
h=h[:i]+'const BASE = '+json.dumps([g[:6]+(['wk'] if len(g)>6 else []) for g in BASE])+';'+h[j:]
# --- anchors from Nov 4 rank files
AL=json.load(open('build/aliases.json'))
EXTRA={'2012':{'Tri-Valley Bulls (#1) 14U AA':'Tri-Valley Bulls (14U AA)','West Seneca Wings 14U AA':'West Seneca Wings (14U AA)','Canton Steel 14U AA':'St Lawrence Steel (14U AA)','California Jr Reign (#1) 14U AA':'California Jr Reign (14U AA)','California Bears 14U AA':'California Bears','Great Lakes HC 14U AA':'Great Lakes HC','St Louis Knights 14U AA':'St Louis Knights (14U AA)','Plymouth Flyers (Black) 14U AA':'Plymouth Flyers Black (14U AA)','Hartland Huskies (Black) 14U AA':'Hartland Huskies (Black) (14U AA)','Fairmont Prep (Green) 14U':'Fairmont Prep (Green)','CDA Hockey Academy U15 Prep':'CDA Hockey Academy','Connecticut Jr Rangers (Elite)':'Connecticut Jr Rangers (National)'},
 '2013':{'Saginaw Jr Spirit 13U A':'Saginaw Jr Spirit','Toledo Cherokee 13U AA':'Toledo Cherokee','St Clair Shores Saints (Red) 13U A':'St Clair Shores Saints (Red)','Cheektowaga Warriors (Red) 13U AA':'Cheektowaga Warriors (Red)','Detroit Bulldogs (Gold) 13U A':'Detroit Bulldogs (Gold)','Music City Marauders 13U AA':'Music City Marauders','Cleveland Barons (Eldred)':'Cleveland Barons AA'}}
X={'2012':[("Mauricie Estacades",92.09),("RHA Winnipeg",99.01),("Team Minnesota Red",98.31),("Team Minnesota Blue",97.64),("Minnesota Lakers",94.69),("Kuper Academy",94.07),("Cascades Elite",95.82),("North Shore Winter Club",95.29),("St George's School",94.95),("Long Island Gulls",82.28),("Prairie Storm U15 AA",94.12),("Calgary CNHA Northstars",94.78),("St Albert Sabres",93.87),("Calgary Edge School",95.62),("OHA Edmonton",97.42)],
   '2013':[("Biggby Coffee",82.94),("Red Bank Generals",82.85),("Hartford Jr Wolfpack",82.69),("Palmyra Black Knights",83.99),("Saginaw Jr Spirit (14U AA)",84.93),("Sioux Falls Power",85.48),("Lafayette Locomotive (14U AA)",87.31)]}
files={'2012':['dec02_usa14.txt','dec02_on15.txt'],'2013':['dec02_usa13.txt','dec02_on14.txt']}
M={};G={};R={};WCAN=[]
for dv,fs in files.items():
    al={**AL[dv],**EXTRA[dv]};M[dv]={};G[dv]={};R[dv]={};um=[]
    for f in fs:
        for l in open('data/'+f):
            p=l.strip().split('|')
            if len(p)<3: continue
            n=al.get(p[0],p[0])
            if n not in teams[dv]: um.append(p[0]);continue
            if n in M[dv]: continue
            w,lo,t=map(int,p[1].split('-'));M[dv][n]=float(p[2]);G[dv][n]=w+lo+t;R[dv][n]=p[1]
    # Western Canada (owner, Nov 20 2026): BC academy teams MHR ranks (rank.php v=173, Western Canada U15 AAA) are rated teams, with MHR's record and games.
    if dv=='2012':
        for l in open('data/dec02_wc15.txt'):
            p=l.strip().split('|')
            if len(p)<5: continue
            teams[dv].add(p[0]);w,lo,t=map(int,p[1].split('-'));M[dv][p[0]]=float(p[2]);G[dv][p[0]]=w+lo+t;R[dv][p[0]]=p[1];WCAN.append(p[0])
    for n,r in X[dv]:
        if n in teams[dv] and n not in M[dv]: M[dv][n]=r;G[dv][n]=0;R[dv][n]='0-0-0'
        elif n not in teams[dv]: print('extra not in app',dv,n)
    print(dv,'anchored',len(M[dv]),'unmatched',len(um),um[:15])
def setline(name,val):
    global h
    i=h.index('const '+name+'=');j=h.index('\n',i);h=h[:i]+'const '+name+'='+json.dumps(val)+';'+h[j:]
M.update(P2M);G.update(P2G);R.update(P2R)
setline('MHR_REC',R);setline('MHR_GP',G);setline('MHR',M)
h=re.sub(r"const MHR_THROUGH='[^']*', MHR_PUBLISHED='[^']*';","const MHR_THROUGH='2026-12-01', MHR_PUBLISHED='Dec 2';",h)
# --- joint-pool solver (13U+14U one MHR pool; ignore games vs 15U/16U/18U; dedupe cross-listed 13U-14U games)
a=h.index('function solve(dv,extra){');b=h.index('const f2=x=>x.toFixed(2)',a)
h=h[:a]+open('build/solver.js').read()+h[b:]

# --- UI: movement arrows vs last published MHR rank
def rep(old,new):
    global h
    assert h.count(old)==1,old[:60]; h=h.replace(old,new)
rep("function table(rows,numbered){","function prevRanks(list){const m=MHR[div]||{};const o=list.filter(x=>m[x.t]!==undefined).slice().sort((a,b)=>m[b.t]-m[a.t]);const p={};o.forEach((x,i)=>p[x.t]=i+1);return p}\nfunction mv(prev,now){if(!prev)return '';const d=prev-now;if(!d)return '';return d>0?`<span class=\"mv up\" title=\"Up ${d} from #${prev} in MHR ${MHR_PUBLISHED}\">▲${d}</span>`:`<span class=\"mv dn\" title=\"Down ${-d} from #${prev} in MHR ${MHR_PUBLISHED}\">▼${-d}</span>`}\nfunction table(rows,numbered){const pv=numbered?prevRanks(rows):{};")
rep('<td class="t">${esc(x.t)}</td>','<td class="t">${esc(x.t)}${numbered?mv(pv[x.t],k+1):\'\'}</td>')
rep("<p class=\"legend\">Tap any team for its math page. Canadian teams","<p class=\"legend\"><span class=\"mv up\">▲</span> <span class=\"mv dn\">▼</span> = spots moved since MHR’s last published ratings ('+MHR_PUBLISHED+'), from games applied live. Tap any team for its math page. Canadian teams")
rep("<style>","<style>.mv{font-size:11px;font-weight:700;margin-left:6px;white-space:nowrap}.mv.up{color:#16a34a}.mv.dn{color:#dc2626}")

# --- UI: teams MHR doesn't rate (display only; their games never touch the ratings)
UNR=json.load(open('data/unrated_games.json'))
rep("function renderRank(S){","const UNRATED="+json.dumps(UNR)+";\nfunction unratedTable(){const S=cache[div];const G=UNRATED.filter(g=>g[0]===div);const known=new Set(S?S.rows.map(x=>x.t):[]);const T={};G.forEach(g=>{[[2,3,4,5],[4,5,2,3]].forEach(([a,af,b,bf])=>{const t=g[a];if(known.has(t))return;const o=T[t]=T[t]||{w:0,l:0,t:0,gf:0,ga:0,games:[],d:[],op:[]};const f=g[af],x=g[bf];o.gf+=f;o.ga+=x;f>x?o.w++:f<x?o.l++:o.t++;const opp=S&&S.byName[g[b]];if(opp){o.d.push(Math.max(-7,Math.min(7,f-x)));o.op.push(opp.r)}o.games.push(`${g[1].slice(5)} ${f>x?'W':f<x?'L':'T'} ${f}-${x} vs ${g[b]}${opp?' ('+f2(opp.r)+')':''}`)})});const ks=Object.keys(T);ks.forEach(k=>{const o=T[k],n=o.d.length;o.agd=n?o.d.reduce((a,b)=>a+b,0)/n:null;o.sch=n?o.op.reduce((a,b)=>a+b,0)/n:null;o.r=n?o.agd+o.sch:null});ks.sort((a,b)=>(T[b].r??-1e9)-(T[a].r??-1e9));if(!ks.length)return '';let h=`<h2>Under 5 games — rating not published by MHR<span class=\"n\">${ks.length}</span></h2><p class=\"small\">MHR keeps a rating for these teams but doesn’t publish it until 5 games. Estimated here with MHR’s formula (average goal differential, capped at ±7, plus average opponent rating) from the games below. Display only: these games don’t change any other team’s rating.</p><div class=\"wrap\"><table><thead><tr><th class=\"t\">Team</th><th>Rating</th><th>Rec</th><th>AGD</th><th>Sched</th><th>GP</th><th class=\"t\">Games</th></tr></thead><tbody>`;ks.forEach(k=>{const o=T[k];h+=`<tr><td class=\"t\">${esc(k)}</td><td class=\"rating\"><span class=\"num\">${o.r==null?'—':f2(o.r)}</span></td><td>${o.w}-${o.l}-${o.t}</td><td class=\"${(o.agd??0)>=0?'pos':'neg'}\">${o.agd==null?'':fs(o.agd)}</td><td>${o.sch==null?'':f2(o.sch)}</td><td>${o.games.length}</td><td class=\"t small\">${o.games.map(esc).join('<br>')}</td></tr>`});return h+'</tbody></table></div>'}\nfunction renderRank(S){")
rep("  h+='<p class=\"legend\"><span class=\"mv up\">","  h+=unratedTable();\n  h+='<p class=\"legend\"><span class=\"mv up\">")

# --- 2014 (USA 12U) and 2015 (USA 11U) "lite" divisions: anchored to MHR rank pages, live games folded in
def liteload(fn,skip):
    out={}
    for line in open(fn):
        p=line.strip().split('|')
        if len(p)<5 or skip in p[0]: continue
        w,l,t=map(int,p[1].split('-'));out[p[0]]=[float(p[2]),w,l,t,float(p[3]),float(p[4])]
    return out
LITE={}
# 2011 (USA 15U): anchored to MHR's 15U Tier 1 rank page (rank.php?y=2026&v=119). MHR rates 15U inside the 16U pool, so the top 15U team is below 99.99.
F15='dec02_usa15.txt'
LITE['2011']=liteload('data/'+F15,'\x00')
# Ontario U16 AAA (2011 birth year), MHR rank.php?y=2026&v=137: same 16U pool, listed on the Canada side of the 2011 division.
ON16='dec02_on16.txt'
LITE_ON16=liteload('data/'+ON16,'\x00');LITE['2011'].update(LITE_ON16)
# 2016 (Squirt), added Nov 17, 2026: USA 10U - All (MHR rank.php?y=2026&v=122, top 150) and Ontario U11 AAA (v=132), its own MHR pool (top 10U = 99.9).
# Anchored like 2011: published rating, record, AGD and schedule from the rank pages; newer games fold in. Refresh both files with the weekly MHR update.
F10='dec02_usa10.txt';ON11='dec02_on11.txt'
LITE['2016']=liteload('data/'+F10,'\x00');LITE_ON11=liteload('data/'+ON11,'\x00');LITE['2016'].update(LITE_ON11)
# 2017 (Squirt Minor), added Dec 2 2026 (owner 10:13 AM: 'roll out a 2017 birth year'): USA 9U - All (rank.php?y=2026&v=121, top 150) and Ontario U10 AAA (v=131), its own pool (top 9U = 94.4). Same anchoring as 2016.
F09='dec02_usa09.txt';ON17='dec02_on17.txt'
LITE['2017']=liteload('data/'+F09,'\x00');LITE_ON17=liteload('data/'+ON17,'\x00');LITE['2017'].update(LITE_ON17)
h=h.replace("(MHR_REC[div]||{})[x.t]||x.rec.join('-')","(((MHR_REC[div]||{})[x.t]||'0-0-0')!=='0-0-0'?MHR_REC[div][x.t]:x.rec.join('-'))")
# Live record/GP: MHR's published record + games played since MHR_THROUGH (weekend games), so Rec/GP move live with the rating.
h=h.replace("(((MHR_REC[div]||{})[x.t]||'0-0-0')!=='0-0-0'?MHR_REC[div][x.t]:x.rec.join('-'))","recL(x.t,x)")
h=h.replace("<td>${x.gp}</td></tr>","<td>${gpL(x.t,x)}</td></tr>").replace("<b>${x.gp}</b><span>Games","<b>${gpL(x.t,x)}</b><span>Games")
h=h.replace("function allGames(){","""function newG(t){const k=div+'|'+t,c=(newG.c=newG.c||{});const key=allGames().length+'|'+k;if(c[k]&&c[k].key===key)return c[k].v;const seen=new Set(),v=[0,0,0];
  for(const g of allGames()){if(g[0]!==div||g[1]<=MHR_THROUGH||(g[2]!==t&&g[4]!==t))continue;const f=fp(g);if(seen.has(f))continue;seen.add(f);const [me,op]=g[2]===t?[g[3],g[5]]:[g[5],g[3]];v[me>op?0:me<op?1:2]++}
  c[k]={key,v};return v}
function recL(t,x){const m=(MHR_REC[div]||{})[t];if(!m||m==='0-0-0')return x.rec.join('-');const a=m.split('-').map(Number),n=newG(t);return (a[0]+n[0])+'-'+(a[1]+n[1])+'-'+((a[2]||0)+n[2])}
function gpL(t,x){const m=(MHR_GP[div]||{})[t];if(!m)return x.gp;const n=newG(t);return Math.max(x.gp,m+n[0]+n[1]+n[2])}
function allGames(){""",1)
h=h.replace('const XPOOL=','Object.assign(XMAP,'+json.dumps(P2X)+');\nconst XPOOL=',1)
# --- Nov 19, 2026 (owner): every Ontario team MHR ranks is listed, and there is one North American rank. ---
# Ontario U13/U12 teams that have no game in our log still appear, carrying MHR's published rating, record, AGD and schedule unchanged.
ANCH={}
for _dv,_fn in (('2014','data/dec02_on13.txt'),('2015','data/dec02_on12.txt')):
    ANCH[_dv]={}
    try:
        for _l in open(_fn):
            _p=_l.strip().split('|')
            if len(_p)>=5: ANCH[_dv][_p[0]]=[float(_p[3]),float(_p[4])]
    except FileNotFoundError: pass
ANCH['2012']={}
for _l in open('data/dec02_wc15.txt'):
    _p=_l.strip().split('|')
    if len(_p)>=5: ANCH['2012'][_p[0]]=[float(_p[3]),float(_p[4])]
_a="  rows.sort((a,b)=>b.r-a.r);\n  const byName=Object.fromEntries(rows.map(x=>[x.t,x]));\n  for(const [k,nd] of Object.entries(XMAP[dv]||{}))"
assert h.count(_a)==1
h=h.replace(_a,"  {const have=new Set(rows.map(x=>x.t));for(const [t,a] of Object.entries(ANCH[dv]||{})){if(have.has(t)||MHR[dv][t]===undefined)continue;const rc=((MHR_REC[dv]||{})[t]||'0-0-0').split('-').map(Number);rows.push({t,r:MHR[dv][t],rec:rc,agd:a[0],sched:a[1],gp:rc[0]+rc[1]+rc[2],mhr:true,adj:MHR[dv][t]-(a[0]+a[1]),anch:true})}}\n"+_a,1)
h=h.replace('const XPOOL=','const ANCH='+json.dumps(ANCH)+';\nconst XPOOL=',1)
# North America tab: USA and Canada ranked teams in one list by rating, country rank in parentheses beside the name.
_b='  <button data-view="can">Canada</button>'
assert h.count(_b)==1
h=h.replace(_b,'  <button data-view="na">North America</button>\n'+_b,1)
_c=' <section class="view" id="v-can"></section>'
assert h.count(_c)==1
h=h.replace(_c,' <section class="view" id="v-na"></section>\n'+_c,1)
_d="  if(view==='can')document.getElementById('v-can').innerHTML=renderCan(S);"
assert h.count(_d)==1
h=h.replace(_d,"  if(view==='na')document.getElementById('v-na').innerHTML=renderNA(S);\n"+_d,1)
_e="function renderCan(S){"
assert h.count(_e)==1
h=h.replace(_e,"""function naRanks(S){const na={},us={},ca={};let u=0,c=0;S.rows.filter(x=>x.mhr).forEach((x,i)=>{na[x.t]=i+1;if(canada.has(x.t))ca[x.t]=++c;else us[x.t]=++u});return {na,us,ca}}
function renderNA(S){
  const K=naRanks(S),rows=S.rows.filter(x=>x.mhr),pv=prevRanks(rows);   // movement arrows on the North America tab too (owner, Nov 20 2026)
  let h=`<p class="meta">North America: ${rows.length} ranked teams, USA and Canada together, ordered by rating. Each team's rank in its own country is in parentheses.</p>`;
  h+='<div class="wrap"><table><thead><tr><th></th><th class="t">Team</th><th>Rating</th><th>Rec</th><th>AGD</th><th>Sched</th><th>GP</th></tr></thead><tbody>';
  rows.forEach((x,k)=>{h+=`<tr class="click" data-t="${esc(x.t)}"><td class="rk num">${k+1}</td><td class="t">${esc(x.t)} <span class="small">(${K.ca[x.t]?'CAN #'+K.ca[x.t]:'USA #'+K.us[x.t]})</span>${mv(pv[x.t],k+1)}</td><td class="rating"><span class="num">${f2(x.r)}</span></td><td>${recL(x.t,x)}</td><td class="${x.agd>=0?'pos':'neg'}">${fs(x.agd)}</td><td>${f2(x.sched)}</td><td>${gpL(x.t,x)}</td></tr>`});
  return h+'</tbody></table></div><p class="legend"><span class="mv up">▲</span> <span class="mv dn">▼</span> = spots moved in the North American order since the last published ratings ('+MHR_PUBLISHED+'), from games applied live.</p>';
}
"""+_e,1)

P2CA=list(P2CA)+[n for n in LITE_ON16 if n not in P2CA];P2CA+=[n for n in LITE_ON11 if n not in P2CA];P2CA+=[n for n in LITE_ON17 if n not in P2CA];P2CA+=[n for n in WCAN if n not in P2CA]
h=h.replace('CANADA_BASE = [','CANADA_BASE = ['+','.join(json.dumps(x) for x in P2CA)+(',' if P2CA else ''),1)
h=h.replace('const BASE = ','const LITE='+json.dumps(LITE)+';\nconst BASE = ',1)
i=h.index('const MHR=');j=h.index('\n',i);mh=json.loads(h[i+len('const MHR='):j].rstrip(';'))
for dv in LITE: mh[dv]={t:a[0] for t,a in LITE[dv].items()}
h=h[:i]+'const MHR='+json.dumps(mh)+';'+h[j:]
rep('<div class="seg"><button data-div="2012"','<div class="seg"><button data-div="2011">2011 Midget Minor</button><button data-div="2012"')
rep('<button data-div="2013">2013 Minor</button>','<button data-div="2013">2013 Minor</button><button data-div="2014">2014 Major</button><button data-div="2015">2015 Minor</button>')
rep('<option value="2012">','<option value="2011">2011 Midget Minor (15U)</option><option value="2012">')
rep('<option value="2013">2013 Bantam Minor</option>','<option value="2013">2013 Bantam Minor</option><option value="2014">2014 Peewee Major (12U)</option><option value="2015">2015 Peewee Minor (11U)</option>')
rep('<button data-div="2015">2015 Minor</button>','<button data-div="2015">2015 Minor</button><button data-div="2016">2016 Squirt</button>')
rep('<option value="2015">2015 Peewee Minor (11U)</option>','<option value="2015">2015 Peewee Minor (11U)</option><option value="2016">2016 Squirt Major (10U)</option>')
rep('<button data-div="2016">2016 Squirt</button>','<button data-div="2016">2016 Squirt</button><button data-div="2017">2017 Squirt</button>')
rep('<option value="2016">2016 Squirt Major (10U)</option>','<option value="2016">2016 Squirt Major (10U)</option><option value="2017">2017 Squirt Minor (9U)</option>')
rep('<small>2026-27 Bantam</small>','<small>2026-27 15U, Bantam, Peewee &amp; Squirt</small>')
rep('<style>','<style>header{border-bottom-color:#0e1c26!important}table{font-variant-numeric:tabular-nums}td.num,th.num{text-align:right}.tabs button.on{color:#236c96!important;border-bottom-color:#236c96!important}.tabs a.plink,a.plink{color:#236c96!important}@media (prefers-color-scheme:dark){:root:not([data-theme=light]) .tabs button.on{color:#78c4ea!important;border-bottom-color:#78c4ea!important}:root:not([data-theme=light]) .tabs a.plink,:root:not([data-theme=light]) a.plink{color:#78c4ea!important}}.bar{flex-wrap:wrap;row-gap:6px}@media (max-width:560px){.seg{margin-left:0;width:100%}.seg button{flex:1;padding:6px 4px}}')
h=h.replace("div==='2012'?'2012 Bantam Major':'2013 Bantam Minor'","({'2011':'2011 Midget Minor (15U)','2012':'2012 Bantam Major','2013':'2013 Bantam Minor','2014':'2014 Peewee Major (12U)','2015':'2015 Peewee Minor (11U)','2016':'2016 Squirt Major (10U)','2017':'2017 Squirt Minor (9U)'})[div]")
# --- public site: Weekend tab; hide internal tabs (Schedule, Add scores, Handoff)
WK=json.load(open('data/weekend_public.json'))
# bracket games carry a game id: live score and status are filled in at build time (Nov 28 2026), so the bracket updates with every live check
try:
    _BX=json.load(open('data/gs_box.json'))
    for _y,_d in WK.get('divs',{}).items():
        for _g in (_d.get('bracket') or {}).get('games',[]):
            _b=next((v for k,v in _BX.items() if _g.get('id') and k.endswith('|'+str(_g['id']))),None)
            if _b and str(_b.get('vs','')).isdigit():
                _vs,_hs=int(_b['vs']),int(_b['hs']);_a_is_v=(_b.get('v')==_g['a'])
                _g['as'],_g['bs']=(_vs,_hs) if _a_is_v else (_hs,_vs);_st=str(_b.get('st','')).upper()
                _g['st']='Final' if 'FINAL' in _st else ('Live' if 'PROGRESS' in _st or 'LIVE' in _st else '')
except Exception as _e: print('bracket fill skipped',_e)
# each box score carries the address of its official scoresheet (owner, Nov 20 2026: "a link directly to that game ... for every game")
def _sheet(k):
    dv,sid,gid=k.split('|')
    return ('https://page.spordle.com/pat-quinn-classic/schedule/'+gid) if sid=='900001' else ('https://gamesheetstats.com/seasons/%s/games/%s'%(sid,gid))
WBOX=sorted([dict(v,url=_sheet(k)) for k,v in (json.load(open('data/gs_box.json')) if os.path.exists('data/gs_box.json') else {}).items() if WK['from']<=v['date']<=WK['to']],key=lambda v:(v['date'],v['time']))
WG=[g[:6] for g in json.load(open('data/games_wk_nov6.json'))+json.load(open('data/games_wk_nov20.json'))+json.load(open('data/games_wk_nov27.json'))+json.load(open('data/pending_games.json')) if WK['from']<=g[1]<=WK['to']]
# Games against teams outside the ratings (data/unrated_games.json) also show under Final scores; they never touch the ratings (owner, Nov 19, 2026).
WG+=[g[:6] for g in json.load(open('data/unrated_games.json')) if WK['from']<=g[1]<=WK['to']]
rep('  <button data-view="sched">Schedule</button>\n','')
rep('  <button data-view="add">Add scores</button>\n','')
rep('  <button data-view="export">Handoff</button>\n','')
rep('<button data-view="rank" class="on">USA</button>','<button data-view="rank" class="on">USA</button>\n  <button data-view="wk">Weekend</button>')
rep(' <section class="view" id="v-can"></section>',' <section class="view" id="v-wk"></section>\n <section class="view" id="v-can"></section>')
def _nosrc(o):  # Nov 26 2026 (owner 6:33 PM): the published page never names a data source, not even in its hidden data: a sheet address becomes 1
    import re as _re
    if isinstance(o,dict):
        for k in list(o):
            if k in ('sheet','url') and isinstance(o[k],str) and _re.search(r'gamesheet|spordle',o[k],_re.I): o[k]=1 if k=='sheet' else ''
            else: _nosrc(o[k])
    elif isinstance(o,list):
        for v in o: _nosrc(v)
# SEASON BOX SCORES (owner Nov 30 2026 5:47 PM: "there's no way of clicking on the game result and seeing the box score... create that for as many games as you possibly can").
# Every finished box score we hold that is OUTSIDE this week's window goes into SEASON_BOX; a team's Season game log row opens it (key 's<index>').
SBOX=sorted([dict(v) for k,v in (json.load(open('data/gs_box.json')) if os.path.exists('data/gs_box.json') else {}).items() if not (WK['from']<=v['date']<=WK['to']) and str(v.get('st','')).upper().startswith('FINAL')],key=lambda v:(v['date'],v['time']))
_nosrc(WK); _nosrc(WBOX); _nosrc(SBOX)
try:
    import subprocess as _sp
    _sp.run(['python3','/home/claude/player/build/ss_fate.py','2011','2013','2015','--json'],capture_output=True,timeout=150)
    SSF=json.load(open('data/ss_fate.json'))
    for _y in SSF: SSF[_y].pop('_key',None)
except Exception: SSF={}
rep("let cache={};","const SS_FATE="+json.dumps(SSF,ensure_ascii=False)+";\nconst WEEKEND="+json.dumps(WK)+";\nconst WEEKEND_GAMES="+json.dumps(WG)+";\nconst WEEKEND_BOX="+json.dumps(WBOX,ensure_ascii=False)+";\nconst SEASON_BOX="+json.dumps(SBOX,ensure_ascii=False,separators=(",",":"))+";\n"+(open('build/weekend.js').read()+'\n'+open('build/scen.js').read())+"let cache={};")
rep("  if(view==='can')","  if(view==='wk')document.getElementById('v-wk').innerHTML=renderWeekend(S);\n  if(view==='can')")
rep('--ice:#F3F7FA','--ice:#E6EDF3')
rep('<style>','<style>.wkres{display:block;margin-top:2px}table.wksec td:first-child{white-space:normal;overflow-wrap:break-word}table.wksec td.num{padding-left:8px!important}@media(min-width:700px){.wkres{display:inline;margin-left:22px}table.wksec{width:auto!important}table.wksec td:first-child{padding-right:28px!important}table.wksec td.num{text-align:left!important}div.wkr{grid-template-columns:minmax(0,600px) 44px!important;justify-content:start}}.wkclick{cursor:pointer}.wkr.wkclick:hover,.wkclick:hover{background:rgba(200,16,46,.06)}ul.wk{margin:8px 0 0;padding-left:18px}ul.wk li{margin:6px 0;line-height:1.4}table.wkg{width:100%;border-collapse:collapse;table-layout:fixed}table.wkg td:first-child{width:84px}table.wkg td{overflow-wrap:anywhere;white-space:normal;text-align:left;background:none}table.wkg{border:0}table.wkg td{padding:6px 4px;border-top:1px solid rgba(128,128,128,.2);vertical-align:top;text-align:left}.wkd{font-size:12px;font-weight:700;text-transform:uppercase;letter-spacing:.04em;opacity:.65;margin:12px 0 2px}.rep{table-layout:auto!important}.rep td:first-child{width:auto!important}.rep td:not(:first-child),.rep th:not(:first-child){white-space:nowrap;text-align:right}.rep th{font-size:11px;text-align:left;padding:4px;background:none;white-space:normal}.rep td{font-size:13px}.wkloc{font-size:12.5px;margin-top:4px;opacity:.85}.wkloc a{color:inherit}.wkr{display:grid;grid-template-columns:1fr auto;gap:2px 10px;padding:7px 0;border-top:1px solid rgba(128,128,128,.2);text-align:left}.wkr .sc{text-align:right;font-weight:600}')
# --- links between the ratings site and the player database (players/): each team page links to its roster,
#     and a link like #team=2012|Chicago Mission (used by the player database) opens that team's page.
PT=json.load(open('players/data/teams.json'));PDB={}
for k,t in PT.items(): PDB.setdefault(str(t['yr']),{})[t['name']]=k
# (the "Listed in the USA division / Move to Canada" line was removed from team pages on Nov 17, 2026; the roster link now follows the notes)
rep("not in this log.</p>`:''}\n  </div>`;",
    "not in this log.</p>`:''}\n  ${(PDB[div]||{})[x.t]?`<p style=\"margin:12px 0 0\"><a class=\"plink\" style=\"padding:0\" href=\"players/#team=${PDB[div][x.t]}\">Roster and player stats &rsaquo;</a></p>`:''}</div>`;")
# --- positions for event scorers (owner Nov 27 2026 8:52 PM: "you don't know what positions the players are... forward or defenseman").
#     F or D only, for players who appear as scorers in a covered event, looked up in the player database by team + name
#     (else team + sweater number + same last initial). Kept in data/ss_pos.json so a build without the database still has them.
def _ss_pos():
    import ast as _ast, re as _re, unicodedata as _ud, os as _os
    out={}
    try: out=json.load(open('data/ss_pos.json'))
    except Exception: out={}
    dbp='/home/claude/player/data/db.json'
    if not _os.path.exists(dbp): return out
    try:
        S=json.load(open(dbp))['S']; S=_ast.literal_eval(S) if isinstance(S,str) else S
        nrm=lambda x:_re.sub(r'[^a-z]','',_ud.normalize('NFKD',str(x)).encode('ascii','ignore').decode().lower())
        bt={}
        for r in S: bt.setdefault(r[0],[]).append(r)
        BXS=json.load(open('data/gs_box.json')); SSD=json.load(open('data/silverstick_2026.json'))
        for k,g in BXS.items():
            yr=k[:4]
            if yr not in SSD or '|16542|' not in k: continue
            gl=_ast.literal_eval(g['goals']) if isinstance(g.get('goals'),str) else (g.get('goals') or [])
            for x in gl:
                tm=g['v'] if x[2]==0 else g['h']; rows=bt.get(PDB.get(yr,{}).get(tm),[])
                for pl in x[3]:
                    if not pl or not pl[1]: continue
                    m=[r for r in rows if nrm(r[2])==nrm(pl[1])] or [r for r in rows if str(r[1])==str(pl[0]) and nrm(r[2].split()[-1])[:1]==nrm(pl[1].split()[-1])[:1]]
                    if m and m[0][3] in ('F','D'): out.setdefault(yr,{})[tm+'|'+pl[1]]=m[0][3]
        json.dump(out,open('data/ss_pos.json','w'),sort_keys=True)
    except Exception as e: print('ss_pos skipped:',e)
    return out
SS_POS=_ss_pos()
import hashlib as _hl
_VBV=_hl.md5(open('vbox.json','rb').read()).hexdigest()[:8] if os.path.exists('vbox.json') else ''
_OWN=[d_['game'] for d_ in (json.load(open('data/own_games.json')) if os.path.exists('data/own_games.json') else [])]
_OWNK=[g_[0]+'|'+g_[1]+'|'+'|'.join(sorted([g_[2]+':'+str(g_[3]),g_[4]+':'+str(g_[5])])) for g_ in _OWN]
_OT={k:v for k,v in (json.load(open("data/ot_games.json")) if os.path.exists("data/ot_games.json") else {}).items() if not k.startswith("_")}  # owner Dec 1 2026 7:50 PM: "Mark it overtime"
rep("let cache={};","const OT_GAMES="+json.dumps(_OT,ensure_ascii=False)+";\nconst OWN_GAMES="+json.dumps(_OWNK,ensure_ascii=False)+";\n"+("const VBV='"+_VBV+"';\n" if _VBV else "")+"const PDB="+json.dumps(PDB)+";\nconst SS_POS="+json.dumps(SS_POS,separators=(',',':'))+";\nlet cache={};")
# Dec 1 2026: opening a team from the rankings puts it in the Back history (so Back from a box score returns to the Ratings team page).
rep("const tr=e.target.closest('[data-t]');if(tr){selTeam=tr.dataset.t;view='team';render();window.scrollTo(0,0);return}","const tr=e.target.closest('[data-t]');if(tr){WK_FROMRANK=LITE_OK(div)?{t:tr.dataset.t,v:view,y:window.scrollY}:null;const _nh=(LITE_OK(div)?'#wkteam=':'#team=')+div+'|'+encodeURIComponent(tr.dataset.t);if(location.hash===_nh){fromHash();render();window.scrollTo(0,0)}else location.hash=_nh;return}")  # owner Dec 2 2026 1:05 AM: rankings tap opens the team's Game Day page directly
# owner Dec 2 2026 1:04 AM: on the Ratings team page the team name is a link to that team's Game Day page (this weekend, last weekend, season log).
rep('<div class="team-hd"><h2>${esc(x.t)}</h2>','<div class="team-hd"><h2>${LITE_OK(div)?`<a href="#wkteam=${div}|${encodeURIComponent(x.t)}" style="color:inherit;text-decoration:underline;text-underline-offset:3px">${esc(x.t)} &rsaquo;</a>`:esc(x.t)}</h2>')
rep("${(PDB[div]||{})[x.t]?`<p style=\"margin:12px 0 0\"><a class=\"plink\" style=\"padding:0\" href=\"players/#team=","${LITE_OK(div)?`<p style=\"margin:12px 0 0\"><a class=\"plink\" style=\"padding:0\" href=\"#wkteam=${div}|${encodeURIComponent(x.t)}\">Schedule, scores and season log &rsaquo;</a></p>`:''}\n  ${(PDB[div]||{})[x.t]?`<p style=\"margin:12px 0 0\"><a class=\"plink\" style=\"padding:0\" href=\"players/#team=")
# owner Dec 1 2026 7:07 PM: the Ratings team page and the Game Day season log are the same table (wkLogTable in weekend.js).
_a=h.index("  h+='<div class=\"wrap\"><table><thead><tr><th class=\"t\">Date</th><th class=\"t\">Opponent</th><th>Score</th><th>Opp rating</th>");_b=h.index("  return h;\n}\nfunction renderLog(S){",_a)
h=h[:_a]+"  h+=wkLogTable(S,x.t,[...games].reverse(),'team');\n"+h[_b:]
rep("\nrender();\n</script>","\nfunction fromHash(){let hh=location.hash;try{hh=decodeURIComponent(hh)}catch(e){}const tmw=hh.match(/^#wkteam=(\\d{4})\\|(.+)$/);if(tmw&&LITE_OK(tmw[1])){div=tmw[1];view='wk';WK_SEL='t:'+tmw[2];return}if(hh==='#help'){view='wk';WK_SEL='help';return}const evm=hh.match(/^#ev=(\\d{4})(?:\\|(.+))?$/);if(evm&&LITE_OK(evm[1])){div=evm[1];view='wk';WK_SEL='ev';WK_EV=evm[2]||'';return}const gm=hh.match(/^#game=(\\d{4})[|-]([rwbsv]\\d+)$/);if(gm&&LITE_OK(gm[1])){div=gm[1];view='wk';WK_SEL=gm[2];return}WK_SEL=null;const wk=location.hash.match(/^#wk=(\\d{4})$/);if(wk&&LITE_OK(wk[1])){div=wk[1];view='wk';return}const d=location.hash.match(/^#div=(\\d{4})$/);if(d&&LITE_OK(d[1])){div=d[1];view='rank';selTeam=null;return}let m=null;try{m=decodeURIComponent(location.hash).match(/^#team=(\\d{4})\\|(.+)$/)}catch(e){}if(!m)return;div=m[1];selTeam=m[2];view='team'}\nfunction LITE_OK(y){return !!document.querySelector('button[data-div=\"'+y+'\"]')}\n// The Player Database link opens the birth year being viewed here.\ndocument.addEventListener('pointerdown',e=>{const a=e.target.closest&&e.target.closest('.tabs a.plink');if(a)a.href='players/#year='+div},true);\nwindow.addEventListener('hashchange',e=>{try{wkKeep(e)}catch(_){}fromHash();render();window.scrollTo(0,0);try{wkBackTo()}catch(_){}});\nfromHash();render();\n</script>")
h=h.replace('GameSheet score, provisional','Weekend score, provisional').replace('GS = GameSheet score','GS = weekend score')
# Nov 19, 2026 (owner): members should not see the fine print about how ratings are calculated or where numbers come from.
# The lines stay in the page (hidden) so the code that fills them keeps working; remove the style line to show them again.
# Nov 25, 2026 (owner: in iPhone dark mode the 'Roster and player stats' link on a team page was unreadable, dark blue/purple on navy). WHY: .plink was only styled inside .tabs, so this link and any other unstyled link fell back to the browser's default link colors. FIX: a zero-weight default for every link (theme blue, readable in both modes) and the red label style for .plink anywhere.
h=h.replace('<style>','<style>:where(a){color:var(--blue)}:where(a:visited){color:var(--blue)}a.plink{color:var(--red);font:600 15px Barlow,sans-serif;text-decoration:none}',1)
h=h.replace('<style>','<style>p.meta,p.legend,.fineprint{display:none!important}nav.tabs button[data-view="team"]{display:none!important}',1)  # Team math tab hidden too (owner, Nov 19): the same games are in the Game log; tapping a team still opens its page
for _a in ('<p class="small" style="margin:10px 0 0">This list has','<p class="small" style="margin:10px 0 0">MHR adjustment','<p class="small" style="margin:4px 0 0">${esc(W.note)}','<p class="small" style="margin:0 0 6px">Each team\'s goal differential','<p class="small" style="margin:0 0 6px">${esc(D.scorers_note)}','<p class="small" style="margin:0 0 6px">${esc(D.goalies_blurb)}'):
    if _a not in h: print('fine print line not found:',_a[:60])
    h=h.replace(_a,_a.replace('class="small"','class="small fineprint"'))
# Tab order (owner, Nov 19, 2026, 10:24 PM): Weekend first and it is what opens on sign-in, then North America, USA, Canada; Team math and Game log are not shown.
import re as _re
_nav=_re.search(r'<button data-view="rank" class="on">USA</button>.*?<button data-view="log">Game log</button>',h,_re.S)
assert _nav
h=h.replace(_nav.group(0),'<button data-view="wk" class="on">Live Scores</button>\n  <button data-view="na">North America</button>\n  <button data-view="rank">USA</button>\n  <button data-view="can">Canada</button>\n  <button data-view="team">Team math</button>\n  <button data-view="log">Game log</button>',1)
h=h.replace('nav.tabs button[data-view="team"]{display:none!important}','nav.tabs button[data-view="team"],nav.tabs button[data-view="log"]{display:none!important}',1)
assert h.count("let div='2012', view='rank', selTeam=null;")==1 and h.count("view='rank';selTeam=null;return}")==1
# SILVER STICK WEEK (owner Nov 24 4:22 PM): the page opens on 2013, whose Weekend tab is the Silver Stick preview. Put '2012' back Mon Nov 30.
h=h.replace("let div='2012', view='rank', selTeam=null;","let div='2013', view='wk', selTeam=null;",1).replace("view='rank';selTeam=null;return}","view='na';selTeam=null;return}",1)
h=h.replace('<a class="back" data-view="rank">','<a class="back" data-view="na">')
h=h.replace('<section class="view on" id="v-rank">','<section class="view" id="v-rank">',1).replace('<section class="view" id="v-wk">','<section class="view on" id="v-wk">',1)
# Rating change since the last published ratings, next to every rating on the North America, USA and Canada tabs (owner, Nov 20, 2026, 9:22 PM):
# green +0.08 / red -0.11 = points gained or lost since MHR's Wednesday numbers, from games applied live. Hidden when under 0.01.
# OWNER'S RULE (Nov 20, 9:26 PM): shown for teams that have played since then, AND for an idle team when a team that played has dropped below it
# (so nobody looks penalised for playing while the idle team above shows nothing). Not for every idle team: when a pool's top team wins big, every other team drifts a few hundredths (the top is pinned),
# and a red -0.07 on 150 teams that did not play would read as an error. The number shown for a team that played is its full change, drift included.
_c='<td class="rating"><span class="num">${f2(x.r)}</span></td>'
assert h.count(_c)==2
h=h.replace(_c,'<td class="rating" style="white-space:nowrap">${rd(x.t,x.r)}<span class="num">${f2(x.r)}</span></td>')   # change sits to the LEFT in parentheses so every rating lines up in one column (owner, 9:26 PM)
_f="function naRanks(S){"
assert h.count(_f)==1
h=h.replace(_f,"function rdIdle(){const key=div+'|'+allGames().length;if(rdIdle.k===key)return rdIdle.v;const m=MHR[div]||{},rows=solve(div).rows.filter(x=>m[x.t]!==undefined),pl=rows.filter(x=>{const n=newG(x.t);return n[0]+n[1]+n[2]>0}),v=new Set();rows.forEach(x=>{const n=newG(x.t);if(n[0]+n[1]+n[2])return;if(pl.some(p=>m[p.t]>m[x.t]&&p.r<x.r))v.add(x.t)});rdIdle.k=key;rdIdle.v=v;return v}\nfunction rd(t,r){const m=(MHR[div]||{})[t];if(m===undefined||r==null)return '';const n=newG(t);if(!(n[0]+n[1]+n[2])&&!rdIdle().has(t))return '';const d=Math.round((r-m)*100)/100;if(Math.abs(d)<0.01)return '';return `<span class=\"rd ${d>0?'up':'dn'}\" title=\"${d>0?'Up':'Down'} ${Math.abs(d).toFixed(2)} from ${m.toFixed(2)} in the ${MHR_PUBLISHED} ratings\">(${d>0?'+':'−'}${Math.abs(d).toFixed(2)})</span>`}\n"+_f,1)
h=h.replace('</style>','.rd{display:inline-block;margin-right:6px;font-size:12px;font-weight:700;white-space:nowrap;vertical-align:middle}.rd.up{color:#1a7f37}.rd.dn{color:#c62828}</style>',1)
_l="= spots moved in the North American order since the last published ratings ('+MHR_PUBLISHED+'), from games applied live.</p>"
assert h.count(_l)==1
h=h.replace(_l,_l.replace("from games applied live.","from games applied live. The green or red number beside a rating is the points gained or lost since then."))
# NEVER NAME A SOURCE ON THE PAGE (owner rule Nov 26 2026; found Dec 2 2026 that the Ratings and math views still did): wording a visitor can read is rewritten here.
for _a,_b in [(" teams ranked by MHR"," ranked teams"),("Not in MHR's rankings (estimated","Not yet ranked (estimated"),("rating not published by MHR","rating not published yet"),
  ("MHR keeps a rating for these teams but doesn\u2019t publish it until 5 games.","These teams get a published rating once they reach 5 games."),("MHR\u2019s formula (average","The rating formula (average"),
  ("provisional until MHR posts it","provisional until confirmed"),("how many goals MHR's math says","how many goals the ratings say"),("Before = MHR\u2019s last published rating","Before = the last published rating"),
  ("Anchored to MHR ratings published ","Anchored to the ratings published "),("which MHR rates inside the","which is rated inside the"),(">MHR adjustment ${fs(x.adj)}: MHR's ",">Adjustment ${fs(x.adj)}: the "),
  ("from #${prev} in MHR ${MHR_PUBLISHED}","from #${prev} in the ${MHR_PUBLISHED} ratings"),("games MHR counts. The rating already matches MHR;","games counted. The rating is already complete;"),
  ("published MHR numbers","published numbers"),("with MHR's formula","with the rating formula"),("its own MHR pool","its own pool"),("one MHR pool","one pool"),(" MHR pools"," pools")]:
    h=h.replace(_a,_b)
open('index.html','w').write(h);print('ok',len(h))
