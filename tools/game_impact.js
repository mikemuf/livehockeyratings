// node tools/game_impact.js DIV DATE "Team A" "Team B"   -> JSON: each team's rating WITHOUT this one game and WITH it (everything else the same).
// Owner Dec 5 2026 8:13 AM: every game story shows what that one game did to each team's rating (old rating, new rating, arrow), even a tenth of a point.
// Read-only: works on the built page in memory, writes nothing.
const fs=require('fs');const [dv,dt,A,B]=process.argv.slice(2);
const h=fs.readFileSync(__dirname+'/../index.html','utf8');const s=[...h.matchAll(/<script>([\s\S]*?)<\/script>/g)].map(m=>m[1]).sort((a,b)=>b.length-a.length)[0];
const stub=`var document={getElementById:()=>({innerHTML:'',addEventListener(){},classList:{add(){},remove(){},toggle(){}},style:{},value:''}),querySelectorAll:()=>[],querySelector:()=>null,addEventListener(){},createElement:()=>({})};var window={addEventListener(){}};var localStorage={getItem:()=>null,setItem(){}};var location={hash:''};`;
const code=s.replace(/\n(render|init)\(\);?\s*$/,'\n');
const out=new Function('dv','dt','A','B',stub+code+`;
 const pick=()=>{const S=solve(dv);const o={};for(const x of S.rows)if(x.t===A||x.t===B)o[x.t]=x.r;return o};
 const idx=[];BASE.forEach((g,i)=>{if(String(g[0])===dv&&g[1]===dt&&((g[2]===A&&g[4]===B)||(g[2]===B&&g[4]===A)))idx.push(i)});
 if(!idx.length)return {error:'game not in the built page',n:0};
 const after=pick();const gi=idx[idx.length-1];const g=BASE.splice(gi,1)[0];const before=pick();
 return {game:g,n:idx.length,before,after}`)(dv,dt,A,B);
console.log(JSON.stringify(out));
