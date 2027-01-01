// ภาพเมืองและกองทัพของอาณาจักรหนึ่งในเกมจริง: node test/newtown.mjs <ฝ่าย> [town|army|dock]
import {open} from './shot.mjs'; const [f,v='town',map='land']=process.argv.slice(2),o=await open(1500,850),p=o.p;
await p.addInitScript(()=>{localStorage.aw_q='"mid"';localStorage.aw_helped='1';window.__noscale=1});await p.goto(o.url);await p.waitForFunction(()=>window.__g&&!document.querySelector('#menu').hidden,null,{timeout:120000});
await p.evaluate(async([f,v,map])=>{await __g.launch({facs:[f,f==='ayut'?'hongsa':'ayut'],diff:'easy',map:v==='dock'?'delta':map});const S=__g.S;for(const T of S.teams)T.exp.fill(1);S.vision=function(){for(const T of this.teams)T.vis.fill(1)};S.vision();const b=S.base[0];document.querySelector('#hud').style.display='none';
const B=(t,x,z)=>S.addB(t,0,b.x+x,b.z+z,0,1),U=(t,n,x,z,c=4,g=2)=>{for(let i=0;i<n;i++){const e=S.addU(t,0,b.x+x+(i%c)*g,b.z+z+(i/c|0)*g);if(e)e.yaw=.3}};let V;
if(v==='town'){B('barracks',18,8);B('stable',-2,18);B('foreign',18,-8);B('foundry',-20,18);B('wat',34,2);B('tower',28,14);for(let k=0;k<5;k++)B('wall',-10+k*4,32);B('gate',18,32);V=[10,12,74]}
if(v==='army'){for(const e of [...S.ents.values()])if(e.k==='u')S.ents.delete(e.id);U('sword',6,20,0,3);U('spear',6,27,0,3);U('bow',6,34,0,3);U('gun',6,20,6,3);U('elite',6,27,6,3);U('horse',3,35,6,3,3.4);U('elephant',2,21,13,2,5);U('elegun',2,32,13,2,5);U('cannon',1,42,12);U('general',1,45,4);V=[33,7,36]}
if(v==='dock'){V=[0,0,60];S.addB('dock',0,-52,52,-.785+3.14,1);for(let i=0;i<2;i++){S.addU('warboat',0,-34+i*7,36+i*6);S.addU('gunboat',0,-24+i*7,24+i*7)}V=[-34-b.x,38-b.z,58]}
Object.assign(__g.view,{x:b.x+V[0],z:b.z+V[1],d:V[2],yaw:v==='dock'?.8:.25,tx:null})},[f,v,map]);
await p.waitForTimeout(6000);await p.screenshot({path:`/tmp/t_${f}_${v}.png`,timeout:90000});await o.close();process.exit(0);
