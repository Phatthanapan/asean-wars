import {open} from './shot.mjs'; const A=process.argv.slice(2);
await Promise.all(A.map(async(a,i)=>{const o=await open(1280,720);await o.p.goto(o.url+'wv.html?'+a);await o.p.waitForFunction(()=>document.title=='ok',null,{timeout:100000}).catch(e=>console.log(i,'timeout'));await o.p.screenshot({path:`/tmp/w${i}.png`});await o.close()}));
