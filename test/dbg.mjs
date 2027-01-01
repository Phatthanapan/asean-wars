import {open} from './shot.mjs'; const o=await open(640,360);
let h=(await import('fs')).readFileSync('site/wv.html','utf8').replace("document.title='ok'",`window.D={r,s,c,w,THREE};document.title='ok'`); (await import('fs')).writeFileSync('site/wd.html',h);
await o.p.goto(o.url+'wd.html?x=-4&z=16&d=40&u=1'); await o.p.waitForFunction(()=>document.title=='ok');
console.log(await o.p.evaluate(()=>{const {r,s,c,w,THREE}=D; const L=w.L; const f=()=>{r.render(s,c); return r.info.render.calls}; const a=[r.shadowMap.enabled,r.shadowMap.type,L.castShadow,!!L.shadow.map,L.shadow.map?.width,L.shadow.camera.right,L.position.toArray(),L.target.position.toArray(),f()]; L.castShadow=false; a.push(f()); return JSON.stringify(a)}));
for(const [n,f] of [['a',()=>{D.w.L.castShadow=true;D.w.L.shadow.radius=1;D.w.L.shadow.bias=0;D.w.L.shadow.normalBias=0}],['b',()=>{D.w.terr.material=new D.THREE.MeshStandardMaterial({color:0x888888})}]]){await o.p.evaluate(`(${f})();D.r.render(D.s,D.c)`);await o.p.screenshot({path:`/tmp/d_${n}.png`})}
await o.close();
