// SEASON GAME-LOG FILL (owner Nov 30 2026 1:57 PM: "Every team's info in the top 150 USA needs to be transferred"). Run in Chrome on a rank page after it renders:
//   2011 v=119, 2012 v=114, 2013 v=125, 2014 v=124, 2015 v=123, 2016 v=122  (https://myhockeyrankings.com/rank.php?y=2026&v=NNN)
// window.__N = teams (default 150). Reads each team's games page in hidden frames, THREE at a time with a pause, every game that has a result.
// Result: window.__fill = lines "rank|team|Mon D|opponent|flag|W/L/T|for|against|OT"; progress window.__fp of window.__ft; done window.__fdone. Errors in window.__ferr.
// PACE (Nov 30 2026, after the site answered 403 Forbidden to ~480 pages in 7 minutes at three-at-a-time with a 0.5 s pause): ONE page at a time, 4 s pause,
// at most 120 teams per page load (window.__N capped), and the run STOPS by itself the moment a page comes back as 403/Forbidden (window.__fstop).
// NEVER read the rank page with get_page_text. Move the result out gzip+base64 through the clipboard (same route as the stats sweep).
window.__fdone=false;window.__fp=0;window.__ferr=[];(async()=>{const N=Math.min(window.__N||100,120),D=/^(Aug|Sep|Oct|Nov|Dec|Jan|Feb|Mar|Apr) \d{1,2}$/;const strip=s=>s.replace(/ \([A-Z]{2}\)$/,'');
const rows=[...document.querySelectorAll('table tr')].filter(r=>r.querySelector('a[href*="team_info"]')).slice(0,N);
const T=rows.map((r,i)=>{const a=r.querySelector('a[href*="team_info"]');return {i,id:(a.getAttribute('href').match(/t.(\d+)/)||[])[1],n:(i+1)+'|'+strip(a.innerText.trim().replace(/\s+/g,' '))}});window.__ft=T.length;
const res={};const q=T.slice();const one=async()=>{while(q.length&&!window.__fstop){const t=q.shift();const o=[];const f=document.createElement('iframe');f.style.cssText='position:absolute;left:-6000px;top:0;width:1200px;height:900px';document.body.appendChild(f);f.src='/team-info/'+t.id+'/2026/games';
 await new Promise(r=>{f.onload=r;setTimeout(r,15000)});await new Promise(r=>setTimeout(r,1300));
 try{if(/403|Forbidden/i.test(f.contentDocument.title+' '+f.contentDocument.body.innerText.slice(0,80))){window.__fstop=true;window.__ferr.push(t.n+'|403 STOP');f.remove();break}const L=f.contentDocument.body.innerText.split('\n').map(s=>s.trim()).filter(Boolean);let nd=0;
  for(let j=0;j<L.length;j++){if(!D.test(L[j]))continue;nd++;let k=j+1,end=Math.min(L.length,j+9);for(let m=j+1;m<end;m++){if(D.test(L[m])){end=m;break}}
   let opp=L[j+2]||'';const fl=(opp.match(/\*+$/)||[''])[0];opp=strip(opp.replace(/\*+$/,'').trim());
   for(let m=j+2;m<end-1;m++){if(/^[WLT]$/.test(L[m])&&/^\d+ - \d+$/.test(L[m+1])){const s=L[m+1].split(' - ');o.push([t.n,L[j],opp,fl,L[m],s[0],s[1],(L[m+2]==='OT'||L[m+2]==='SO')?L[m+2]:''].join('|'));break}}}
  if(!nd)window.__ferr.push(t.n+'|no dates')}catch(e){window.__ferr.push(t.n+'|ERR')}
 res[t.i]=o;f.remove();window.__fp++;await new Promise(r=>setTimeout(r,4000))}};
await one();window.__fill=T.map(t=>(res[t.i]||[]).join('\n')).filter(Boolean).join('\n');window.__fdone=true})();
