// tools/test_stand_ot.js : ENFORCED Dec 4 2026. In a three-point event (pts3) an overtime or shootout win is 2 points and the loss 1.
// The standings gave 3 and 0 all of day one at the Tier 1 Elite event because the code read a variable that did not exist there (BXW) and failed silently.
// Run by tools/live_pub.sh; a wrong result stops the publish.
const fs=require('fs');const s=fs.readFileSync(__dirname+'/../build/weekend.js','utf8');
const a=s.indexOf('function ssStand('),b=s.indexOf('\nfunction ',a+10);
global.WEEKEND_BOX=[{div:'2013',v:'A',h:'B',st:'FINAL SO'},{div:'2013',v:'C',h:'D',st:'FINAL (OT/SO)'},{div:'2013',v:'A',h:'C',st:'FINAL'}];
const ssStand=eval('('+s.slice(a,b)+')');
const r=ssStand(['A','B','C','D'],[['2013','2026-12-04','A',2,'B',1],['2013','2026-12-04','C',3,'D',4],['2013','2026-12-04','A',5,'C',0]],{pts3:1});
const p={};r.forEach(x=>p[x.t]=x.pts);
const want={A:5,B:1,C:1,D:2};
for(const k in want)if(p[k]!==want[k]){console.error('STANDINGS OT TEST FAILED',JSON.stringify(p),'want',JSON.stringify(want));process.exit(1)}
const r2=ssStand(['A','B'],[['2016','2026-12-04','A',2,'B',1]],{});if(r2.find(x=>x.t==='A').pts!==2){console.error('two-point event changed');process.exit(1)}
console.log('standings overtime test ok');
