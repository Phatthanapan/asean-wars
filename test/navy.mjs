import {open} from './shot.mjs';
const o=await open(1280,720); const p=o.p; await p.goto(o.url); await p.waitForFunction(()=>!document.querySelector('#menu').hidden,null,{timeout:90000}); await p.evaluate(()=>window.__noscale=1); await p.waitForTimeout(800); await p.screenshot({path:'/tmp/n0.png'});
await p.click('#go'); await p.waitForFunction(()=>__g.S&&!__g.S.menu,null,{timeout:30000}); const t=Date.now(); await p.waitForTimeout(500); await p.click('#help [data-a=helpx]'); await p.waitForTimeout(1200); await p.screenshot({path:'/tmp/n1.png'});
console.log(await p.evaluate(()=>{const S=__g.S;S.teams[0].rice=9000;S.teams[0].exp.fill(1);const q=[];for(const t of ['barracks','foundry','foreign','stable']){let r='x';for(let k=0;k<900&&r;k++){const a=Math.random()*6.28,d=14+Math.random()*16;r=S.build(0,t,-76+Math.cos(a)*d,76+Math.sin(a)*d);if(!r)for(const e of S.ents.values())if(e.type===t&&!e.team)e.prog=1,e.hp=e.mhp;}q.push(t+':'+r);}return q.join(' ')+' map '+S.map}));
await p.waitForTimeout(500); await p.evaluate(()=>{__g.view.x=-50;__g.view.z=60;__g.startPlace('dock')}); await p.waitForTimeout(900); await p.screenshot({path:'/tmp/n2.png'}); console.log('ghost',await p.evaluate(()=>JSON.stringify([__g.ghost?.x,__g.ghost?.z,__g.ghost?.bad])));
await p.click('[data-a=ok]'); await p.waitForTimeout(400);
console.log(await p.evaluate(()=>{const S=__g.S,d=[...S.ents.values()].find(e=>e.type==='dock');if(!d)return 'nodock';d.prog=1;d.hp=d.mhp;return JSON.stringify([d.x,d.z,d.rot])}).catch(e=>e.message));
await o.close();
