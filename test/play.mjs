import {open} from './shot.mjs';
const o=await open(1280,720); const p=o.p; const t0=Date.now(); await p.goto(o.url); await p.waitForFunction(()=>!document.querySelector('#menu').hidden,null,{timeout:90000}); console.log('load',Date.now()-t0); await p.evaluate(()=>window.__noscale=1); await p.waitForTimeout(1500); await p.screenshot({path:'/tmp/p0.png'});
await p.click('#go'); await p.waitForTimeout(300); await p.click('#help [data-a=helpx]'); await p.waitForTimeout(1500); await p.screenshot({path:'/tmp/p1.png'});
await p.click('[data-k=barracks]'); await p.waitForTimeout(500); await p.screenshot({path:'/tmp/p2.png'}); await p.click('[data-a=ok]'); await p.waitForTimeout(400);
console.log(await p.evaluate(()=>JSON.stringify({b:[...__g.S.ents.values()].filter(e=>e.k=='b'&&!e.team).map(e=>e.type+e.prog.toFixed(2)),rice:__g.S.teams[0].rice,fps:__g.fps,info:__g.R.info.render})));
await o.close();
