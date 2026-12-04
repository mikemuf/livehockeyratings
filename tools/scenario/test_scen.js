const fs=require('fs');eval(fs.readFileSync('/home/claude/livehockeyratings/build/scen.js','utf8').split('function wkScen')[0]);
const T=['Vaughan','Sarnia','Toronto','Buffalo','Detroit'],F=[['Buffalo','Vaughan',1,1],['Toronto','Detroit',5,4],['Vaughan','Detroit',5,4],['Sarnia','Toronto',2,1]],G=[['Detroit','Buffalo'],['Toronto','Vaughan'],['Sarnia','Buffalo'],['Detroit','Sarnia'],['Toronto','Buffalo'],['Vaughan','Sarnia']];
T.forEach(t=>{const s=scnStatus(t,T,F,G,2,2,{});console.log(t,s.label,s.in,s.tie,s.out,'wo',s.wo,'must',s.must.map(g=>g.join('-')).join(','))});
const d=scnStatus('Detroit',T,F,G,2,2,{});if(!(d.total===729&&d.in===1&&d.tie===43&&d.out===685&&d.must.length===2))throw new Error('FIXTURE FAIL');
const d2=scnStatus('Detroit',T,F,G,2,2,{'Detroit|Buffalo':'T'});console.log('Detroit after tie v Buffalo:',d2.label,d2.total);if(d2.label!=='Eliminated')throw new Error('tie should eliminate');console.log('JS FIXTURE PASS');
// QA fixtures (ChatGPT, Dec 4 2026 1:07 PM): Toronto winning both = 81 of 81 in; Sarnia winning all three = 27 of 27 in; Detroit winning both = 1 / 43 / 37
{const t=scnStatus('Toronto',T,F,G,2,2,{'Toronto|Vaughan':'A','Toronto|Buffalo':'A'});if(!(t.total===81&&t.in===81))throw new Error('Toronto QA');
 const s=scnStatus('Sarnia',T,F,G,2,2,{'Sarnia|Buffalo':'A','Detroit|Sarnia':'B','Vaughan|Sarnia':'B'});if(!(s.total===27&&s.in===27))throw new Error('Sarnia QA');
 const d=scnStatus('Detroit',T,F,G,2,2,{'Detroit|Buffalo':'A','Detroit|Sarnia':'A'});if(!(d.total===81&&d.in===1&&d.tie===43&&d.out===37))throw new Error('Detroit QA');
 const e=scnStatus('Detroit',T,F,G,2,2,{});if(e.exKind!=='in'||e.ex.join('')!=='ABTATA')throw new Error('one way in '+e.ex);console.log('QA FIXTURES PASS')}
