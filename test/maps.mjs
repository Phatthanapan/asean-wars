// ตรวจแผนที่: สมมาตร ไปถึงกันได้ นาไม่ทับน้ำหรือเขา และกำแพงวงปิดสนิท
globalThis.document={createElement:()=>({getContext:()=>({})})};
const {Sim}=await import('../site/js/sim.js');const W=await import('../site/js/world.js');
for(const map in W.MAPS){const S=new Sim({facs:['ayut','hongsa'],seed:1,map});const C=(x,z)=>Math.floor((z+120)/2)*120+Math.floor((x+120)/2);const hq=S.free(-66,68,0,0),e=S.free(40,-44,0,1);
let sym=0,bad=0;for(let x=-119;x<120;x+=2)for(let z=-119;z<120;z+=2)if(!!W.waterBlocked(x,z)!==!!W.waterBlocked(-x,-z))sym++;for(const f of W.FIELDS)for(let x=f.x-f.w/2+1;x<f.x+f.w/2;x+=2)for(let z=f.z-f.d/2+1;z<f.z+f.d/2;z+=2)if(W.ground(x,z)<.5||W.rocky(x,z)>.2||Math.abs(x)>117||Math.abs(z)>117)bad++;
const D=S.field(C(...e),0,0,0);const far=W.FIELDS.slice(0,6).map(f=>S.field(C(...hq),0,0,0)[C(f.x,f.z)]);const P=S.ring(0);S.teams[0].rice=9999;const r=MAPw(S,P);
function MAPw(S,P){const q=S.wallUp(0,P);const A=S.field(C(...e),0,0,1);return {bad:P.bad.map(b=>b.join()).slice(0,6),walls:P.ok.length,gates:P.gates.length,cost:P.cost,res:q,enemyReachesHq:A[C(...hq)]<1e9,ownOut:S.field(C(...e),0,0,0)[C(...hq)]};}
console.log(map,{sym,bad,path:D[C(...hq)],far,...r});
if(process.argv[2]===map){for(let j=0;j<120;j+=2){let l='';for(let i=0;i<120;i++){const c=j*120+i;const x=i*2-119,z=j*2-119;l+=S.gt[c]?'D':S.wl[c]?'W':S.bb[c]?'B':W.FIELDS.some(f=>Math.abs(x-f.x)<f.w/2&&Math.abs(z-f.z)<f.d/2)?'r':W.rocky(x,z)>.42?'^':W.ground(x,z)<-.75?'~':W.ground(x,z)<-.45?'-':'.'}console.log(l)}}}
