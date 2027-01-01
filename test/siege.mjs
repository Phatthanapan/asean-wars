// กองเรือปืนตีวังหลวงและอู่จากคลองได้จริงไหม
globalThis.document={createElement:()=>({getContext:()=>({})})}; const {Sim}=await import('../site/js/sim.js');
const S=new Sim({facs:['ayut','hongsa'],seed:5,map:'water'});const ids=[];for(let i=0;i<5;i++)ids.push(S.addU('gunboat',0,-35,40+i*3).id);ids.push(S.addU('sword',0,-60,60).id);const hq=[...S.ents.values()].find(e=>e.team&&e.type==='hq');
S.order(0,ids,{t:'amove',x:hq.x,z:hq.z});let first=0;for(let i=0;i<15*240&&!S.over;i++){S.step();if(i===15*50)S.order(0,ids,{t:'attack',id:hq.id});if(!first&&hq.hp<hq.mhp)first=S.t;S.ev.length=0;}
console.log('first hit',first,'hq',hq.hp|0,'over',S.over,ids.map(i=>S.ents.get(i)).filter(Boolean).map(e=>[e.type,e.x|0,e.z|0,e.o.t].join()).join(' '));
