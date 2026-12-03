// tools/gs_click.js : one game's box score read by CLICKING its link in the season's Games list (never by address: owner Dec 3 2026 4:18 PM, the address raises the verify page).
// On the Games tab: await window.__ssclk(gameId) -> same compact line as gs_box1.js. await window.__ssclkAll([ids]) -> lines joined by ' @@ '. Returns to the Games list each time.
window.__ssfin=window.__ssfin||{};
window.__ssclk=async(id)=>{const W=ms=>new Promise(r=>setTimeout(r,ms));const a=[...document.querySelectorAll('a[href*="/games/'+id+'"]')][0];if(!a)return '';a.click();let L=[];
 for(let k=0;k<4;k++){await W(700);const t=[...document.querySelectorAll('a,button,[role=tab]')].find(x=>/^box score$/i.test((x.textContent||'').trim()));if(t){t.click();break}}
 for(let k=0;k<20;k++){await W(600);L=document.body.innerText.split('\n').map(s=>s.trim()).filter(Boolean);if(L.includes('PENALTIES BY PERIOD')&&!L.some(x=>/NOT AVAILABLE/.test(x)))break}
 let line='';try{const vi=L.findIndex(x=>/VISITOR$/.test(x)),hi=L.findIndex(x=>/^HOME\b/.test(x));const v=L[vi+1],h=L[hi+1];const dash=L.indexOf('-',vi);const vs=+L[dash-2],hs=+L[dash+1];
  const st=L.slice(vi+2,dash-2).find(x=>/^(FINAL.*|UNOFFICIAL FINAL|IN PROGRESS|INTERMISSION.*|.*PERIOD|OVERTIME|SHOOTOUT)$/.test(x))||'';
  const sec=(a,b)=>{const i=L.indexOf(a),j=b?L.indexOf(b):L.length;return i<0?[]:L.slice(i+1,j<0?L.length:j)};
  const PER=/^(1ST|2ND|3RD|OT\d*|\dTH|SO|OVERTIME|SHOOTOUT)$/,NONE=/^NO (GOALS|PENALTIES)$/i,TAG=/^(PP|SH|EN|PS|GW|GWG|SO|ENG|PPG|SHG)$/;
  const gl=[];let side=-1;for(const x of sec('GOALTENDING','GOALS BY PERIOD')){if(/^GOALIE/.test(x)){side++;continue}if(/^#\d+ /.test(x))gl.push([side,x])}
  const goals=[];let per='',cur=null;for(const x of sec('GOALS BY PERIOD','PENALTIES BY PERIOD')){if(PER.test(x)){per=x;continue}if(NONE.test(x))continue;if(/^\d{1,2}:\d\d$/.test(x)){cur={p:per,t:x,tags:[],pl:[],team:''};goals.push(cur);continue}if(!cur)continue;if(TAG.test(x)){cur.tags.push(x);continue}if(/^#/.test(x)){cur.pl.push(x);continue}if(/^NOT AVAILABLE$/i.test(x)){cur.pl.push('#- NOT AVAILABLE');continue}if(!cur.team)cur.team=x}
  const sd=t=>{const a=(t||'').toUpperCase(),V=(v||'').toUpperCase().replace(/\s*\(.*$/,''),H=(h||'').toUpperCase().replace(/\s*\(.*$/,'');return a&&(a===H||a.indexOf(H)===0||H.indexOf(a)===0)?'h':a&&(a===V||a.indexOf(V)===0||V.indexOf(a)===0)?'v':'?'};
  const pk=goals.map(g=>(g.p==='OVERTIME'?'O':g.p==='SHOOTOUT'?'S':g.p[0])+g.t+sd(g.team)+':'+g.pl.map(x=>x.replace(/ \(\d+\)/,'').replace('#','')).join('/')+(g.tags.length?'['+g.tags.join(',')+']':'')).join(';');
  if(!isNaN(vs)&&!isNaN(hs)){line=id+' '+st+' '+vs+'-'+hs+' G '+JSON.stringify(gl)+' :: '+pk;if(/FINAL/.test(st))window.__ssfin[id]=1}else line='';window.__ssboxraw=window.__ssboxraw||{};window.__ssboxraw[id]=L.slice(0,80).join(' | ')}catch(e){line=''}
 const b=[...document.querySelectorAll('a,button')].find(x=>/back to games/i.test(x.textContent||''));if(b)b.click();else history.back();
 for(let k=0;k<20;k++){await W(400);if(/\/games\/?$/.test(location.pathname)&&document.querySelector('a[href*="/games/"]'))break}
 return line};
window.__ssclkAll=async(ids)=>{const o=[];for(const id of ids){const l=await window.__ssclk(id);if(l)o.push(l);await new Promise(r=>setTimeout(r,2500))}return o.join(' @@ ')};
