// หน้าเลือกอาณาจักรบนจอหลายขนาด: node test/menu20.mjs (ได้ /tmp/menu_<ชื่อ>.png)
import {open} from './shot.mjs'; const V={phone:[844,390],port:[390,844],ipad:[1180,820]};
const run=async k=>{const o=await open(...V[k],{deviceScaleFactor:1,hasTouch:k!=='pc'}),p=o.p;await p.addInitScript(()=>{localStorage.aw_q='"low"';localStorage.aw_helped='1'});await p.goto(o.url);await p.waitForFunction(()=>window.__g&&!document.querySelector('#menu').hidden,null,{timeout:200000});
await p.evaluate(()=>{const b=[...document.querySelectorAll('#mefac .fac')].find(b=>b.textContent.includes('มัมลูก'));b.click()});await p.waitForTimeout(500);
console.log(k,await p.evaluate(()=>{const F=[...document.querySelectorAll('#mefac .fac')],r=document.querySelector('#mefac').getBoundingClientRect();return JSON.stringify({n:F.length,w:r.width|0,h:r.height|0,cell:F[0].getBoundingClientRect().width|0,clip:F.filter(f=>f.scrollWidth>f.clientWidth+1).map(f=>f.textContent),over:document.documentElement.scrollWidth>innerWidth,noicon:F.filter(f=>!f.querySelector('img').src.startsWith('data')).length})}));
await p.evaluate(()=>document.querySelector('#mefac').scrollIntoView());await p.screenshot({path:`/tmp/menu_${k}.png`,timeout:90000});await o.close()};
await Promise.all(Object.keys(V).filter(k=>!process.argv[2]||process.argv[2].split(',').includes(k)).map(run));process.exit(0);
