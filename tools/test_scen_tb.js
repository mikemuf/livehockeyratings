// Tiebreak step of the scenario checker (build/scen.js scnOrder). Run in every publish. Owner Dec 5 2026.
const fs=require('fs');const src=fs.readFileSync(__dirname+'/../build/scen.js','utf8').split('function wkScen(){')[0];
const {scnOrder}=new Function(src+';return {scnOrder}')();const TB=['h2h','gpct'];let bad=0;const eq=(n,a,b)=>{if(JSON.stringify(a)!==JSON.stringify(b)){bad++;console.log('FAIL',n,JSON.stringify(a),'expected',JSON.stringify(b))}};
const T=['A','B','C','D'];
// 1. two teams tied on points: head to head decides, even though the loser has the better goals
let g=[['A','B',2,1,'A'],['A','C',0,5,'B'],['B','C',6,0,'A'],['A','D',3,0,'A'],['B','D',3,0,'A'],['C','D',0,1,'B']];let pts={A:4,B:4,C:2,D:2};
let o=scnOrder(T,pts,g,TB);eq('h2h two teams',o.slice(0,2).map(x=>x.t),['A','B']);eq('h2h bottom',o.slice(2).map(x=>x.t),['D','C']);
// 2. two teams tied, they tied each other: goal percentage decides
g=[['A','B',2,2,'T'],['A','C',4,1,'A'],['B','C',2,1,'A']];pts={A:3,B:3,C:0,D:0};o=scnOrder(['A','B','C'],pts,g,TB);eq('gpct after h2h tie',o.map(x=>x.t),['A','B','C']);
// 3. three teams tied, each beat one of the others: head to head is level, goal share orders all three
g=[['A','B',3,1,'A'],['B','C',3,1,'A'],['C','A',5,1,'A']];pts={A:2,B:2,C:2};o=scnOrder(['A','B','C'],pts,g,TB);eq('three way',o.map(x=>x.t),['C','B','A']);
// 4. a picked game without a score: the tie stays open and asks for scores
g=[['A','B',2,2,'T'],['A','C',null,null,'A'],['B','C',2,1,'A']];pts={A:3,B:3,C:0};o=scnOrder(['A','B','C'],pts,g,TB);eq('needs score',[o[0].need,o[1].need,!!o[2].open],[1,1,false]);
// 5. goal difference events
g=[['A','B',2,2,'T'],['A','C',4,1,'A'],['B','C',7,1,'A']];pts={A:3,B:3,C:0};o=scnOrder(['A','B','C'],pts,g,['h2h','gd']);eq('gd',o.map(x=>x.t),['B','A','C']);
// 6. three teams tied (owner Dec 5 2026): head to head is skipped even though A beat both; goal share orders them
g=[['A','B',1,0,'A'],['A','C',1,0,'A'],['B','C',1,0,'A'],['A','D',0,9,'B'],['B','D',9,0,'A'],['C','D',9,0,'A']];o=scnOrder(['A','B','C','D'],{A:4,B:4,C:4,D:2},g,TB);eq('three way skips h2h',o.slice(0,3).map(x=>x.t),['B','C','A']);
// 7. three teams tied but two of them never played: head to head cannot be used, goal share decides
g=[['A','B',3,1,'A'],['B','C',3,1,'A'],['A','D',0,2,'B'],['C','D',5,0,'A'],['C','E',5,0,'A'],['A','E',1,0,'A'],['B','E',1,0,'A']];o=scnOrder(['A','B','C','D','E'],{A:4,B:4,C:4,D:2,E:0},g,TB);eq('three way, uneven',[o[0].t,!!o[0].h2hMulti],['C',true]);
console.log(bad?'TIEBREAK TEST FAILED: '+bad:'tiebreak test ok (7 cases)');process.exit(bad?1:0);
