import {open} from './shot.mjs';
// ใช้: node test/beauty.mjs <prefix> [q] [root] : ภาพมุมคงที่สำหรับเทียบก่อน/หลัง
const [pre='a',q='high',only='']=process.argv.slice(2); const o=await open(1280,720),p=o.p; await p.addInitScript(q=>{localStorage.aw_q=JSON.stringify(q);window.__noscale=1;let s=7;Math.random=()=>{s=(s*16807)%2147483647;return s/2147483647}},q);
await p.goto(o.url);await p.waitForFunction(()=>window.__g&&!document.querySelector('#menu').hidden,null,{timeout:120000});
await p.evaluate(()=>{const st=document.createElement('style');st.textContent='#hud,#menu,#vig.x{display:none!important}';document.head.append(st);__g.start({facs:['ayut','hongsa'],diff:'easy',map:'water'});const S=__g.S;for(const T of S.teams){T.exp.fill(1);T.rice=0}S.vision=function(){for(const T of this.teams)T.vis.fill(1)};S.vision();
const B=(t,x,z,r=0)=>S.addB(t,0,x,z,r,1);B('wat',-96,60);B('barracks',-54,82);B('foundry',-58,98);B('stable',-80,104);const d=S.snap('dock',0,-38,62);S.addB('dock',0,d[0],d[1],S.dockRot(...d),1);
const A=(t,m,x,z,k,w,g=2.2)=>{for(let i=0;i<k;i++){const u=S.addU(t,m,x+(i%w)*g,z+(i/w|0)*g);u.yaw=m?3.9:.9;u.o={t:'idle'}}};
A('elephant',0,-60,62,2,2,5.5);A('sword',0,-62,67,8,4);A('spear',0,-53,67,6,3);A('elite',0,-50,62,4,2);A('gun',0,-52,57,4,2);A('horse',0,-64,57,2,2,3.5);A('cannon',0,-46,70,1,1);
A('warboat',0,-14,24,2,2,7);A('gunboat',0,-24,14,1,1);A('gunboat',1,20,20,1,1);A('warboat',1,26,10,1,1);});
const V={army:[-56,62,24,.5],base:[-70,72,62,.15],river:[-4,20,58,0],ele:[-58,62,15,.9],bld:[-76,80,40,-.3]};
for(const [n,[x,z,d,yaw]] of Object.entries(V)){if(only&&!only.split(',').includes(n))continue;await p.evaluate(([x,z,d,y])=>{Object.assign(__g.view,{x,z,d,yaw:y,tx:null});for(const e of __g.S.ents.values())if(e.k==='u'&&e.type!=='cart'){e.tg=0;e.cd=99}},[x,z,d,yaw]);await p.waitForTimeout(1800);await p.screenshot({path:`/tmp/${pre}_${n}.png`});}
console.log(pre,q,await p.evaluate(()=>JSON.stringify({...__g.R.info.render,tex:__g.R.info.memory.textures})));await o.close();process.exit(0);
