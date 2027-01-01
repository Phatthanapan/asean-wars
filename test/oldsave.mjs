import {open} from './shot.mjs'; import fs from 'fs';
// เซฟจากรุ่นก่อนมีกำแพง (/tmp/old_save.json) ต้องเปิดต่อได้ และเซฟใหม่ไปกลับได้
const o=await open(1024,600),p=o.p; await p.addInitScript(()=>{localStorage.aw_q='"low"';localStorage.aw_helped='1'}); await p.goto(o.url);await p.waitForFunction(()=>window.__g&&!document.querySelector('#menu').hidden,null,{timeout:100000});
const old=JSON.parse(fs.readFileSync('/tmp/old_save.json')); console.log(await p.evaluate(s=>{__g.start({facs:s.facs,diff:s.diff||'easy',resume:s});const S=__g.S,n=[...S.ents.values()].filter(e=>e.type==='general').length;__g.ff(1500);const a=JSON.stringify(S.save());return ['old ok general',n,'t',S.t|0,'ents',S.ents.size,'size',a.length].join(' ')},old));
console.log(await p.evaluate(()=>{__g.start({facs:['ayut','lovek'],diff:'hard',map:'siege'});__g.S.gainXp(0,300);__g.ff(900);const s=JSON.parse(JSON.stringify(__g.S.save())),c=S=>[S.ents.size,S.nw,S.teams[0].gen.lv,[...S.ents.values()].filter(e=>e.type==='gate').length,S.wl.reduce((a,b)=>a+(b>0),0)].join();const a=c(__g.S);__g.start({facs:s.facs,diff:'hard',resume:s});return 'roundtrip '+a+' = '+c(__g.S)}));
await o.close();process.exit(0);
