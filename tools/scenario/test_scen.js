const fs=require('fs');eval(fs.readFileSync('/home/claude/livehockeyratings/build/scen.js','utf8').split('function wkScen')[0]);
const T=['Vaughan','Sarnia','Toronto','Buffalo','Detroit'],F=[['Buffalo','Vaughan',1,1],['Toronto','Detroit',5,4],['Vaughan','Detroit',5,4],['Sarnia','Toronto',2,1]],G=[['Detroit','Buffalo'],['Toronto','Vaughan'],['Sarnia','Buffalo'],['Detroit','Sarnia'],['Toronto','Buffalo'],['Vaughan','Sarnia']];
T.forEach(t=>{const s=scnStatus(t,T,F,G,2,2,{});console.log(t,s.label,s.in,s.tie,s.out,'wo',s.wo,'must',s.must.map(g=>g.join('-')).join(','))});
const d=scnStatus('Detroit',T,F,G,2,2,{});if(!(d.total===729&&d.in===1&&d.tie===43&&d.out===685&&d.must.length===2))throw new Error('FIXTURE FAIL');
const d2=scnStatus('Detroit',T,F,G,2,2,{'Detroit|Buffalo':'T'});console.log('Detroit after tie v Buffalo:',d2.label,d2.total);if(d2.label!=='Eliminated')throw new Error('tie should eliminate');console.log('JS FIXTURE PASS');
