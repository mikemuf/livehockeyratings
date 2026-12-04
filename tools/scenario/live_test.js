// tools/scenario/live_test.js /tmp/sarnia_now.json : run the page's own checker code on today's real pools and print every team's line.
// Checks: branch counts add up (in+tie+out = 3^open games), "Clinched" means in on every branch, "Eliminated" means out on every branch.
const fs=require('fs');eval(fs.readFileSync(__dirname+'/../../build/scen.js','utf8').split('function wkScen')[0]);
const D=JSON.parse(fs.readFileSync(process.argv[2],'utf8'));let bad=0;const out={};
for(const P of Object.keys(D.pools)){const T=D.pools[P],inP=t=>T.includes(t);
  const F=D.finals.filter(f=>inP(f[0])&&inP(f[1]));const done={};F.forEach(f=>done[[f[0],f[1]].sort().join('|')]=1);const seen={};
  const G=D.games.filter(g=>g[0]===P).filter(g=>{const k=[g[1],g[2]].sort().join('|');if(done[k]||seen[k])return false;seen[k]=1;return true}).map(g=>[g[1],g[2]]);
  const pts=scnPoints(T,F,2);console.log(`\nPOOL ${P}: ${F.length} finals, ${G.length} open (${F.length+G.length} of 10)`);
  if(F.length+G.length!==10){console.log('  SCHEDULE INCOMPLETE');bad++;continue}
  T.slice().sort((a,b)=>pts[b]-pts[a]).forEach(t=>{const s=scnStatus(t,T,F,G,2,2,{});const tot=Math.pow(3,G.length);
    if(s.total!==tot||s.in+s.tie+s.out!==tot){bad++;console.log('  COUNT FAIL',t)}
    if(s.label==='Clinched'&&s.in!==tot){bad++;console.log('  CLINCH FAIL',t)} if(s.label==='Eliminated'&&s.out!==tot){bad++;console.log('  ELIM FAIL',t)}
    out[t]=[s.in,s.tie,s.out,s.label,s.wo];
    console.log(`  ${String(pts[t]).padStart(2)} pts  ${t.padEnd(26)} ${s.label.padEnd(24)} in ${s.in} / tied ${s.tie} / out ${s.out}   win out: ${s.wo}   must win: ${s.must.map(g=>g.join(' v ')).join('; ')||'-'}`)})}
fs.writeFileSync('/tmp/scen_js.json',JSON.stringify(out));console.log(bad?`\n${bad} FAILURES`:'\nALL COUNT CHECKS PASS');process.exit(bad?1:0)
