import {open} from './shot.mjs';
// แผนที่โลก: node test/world.mjs [w h q tag a b]
const [w='844',h='390',q='mid',tag='w1',a,b]=process.argv.slice(2),tch=q!=='high'; const o=await open(+w,+h,tch?{hasTouch:true,isMobile:true}:{}),p=o.p; await p.addInitScript(q=>{localStorage.aw_q=JSON.stringify(q);localStorage.aw_helped='1';window.__noscale=1},q);
p.on('pageerror',e=>console.log('ERR',e.stack.slice(0,400)));
await p.goto(o.url);await p.waitForFunction(()=>window.__g&&!document.querySelector('#menu').hidden,null,{timeout:150000}); const sh=n=>p.screenshot({path:`/tmp/${tag}_${n}.png`}),W=t=>p.waitForTimeout(t);
const tap=async s=>p.evaluate(s=>document.querySelector(s).click(),s);if(!process.env.FAST){await W(1000); await p.evaluate(()=>document.querySelector('.map.wd').scrollIntoView({block:'center'}));await W(400);await sh('menu');
await tap('.map.wd');await p.waitForFunction(()=>!document.querySelector('#wm').hidden&&window.__wm,null,{timeout:60000});await W(900);await sh('pick');
const at=(x,y)=>tch?p.touchscreen.tap(x,y):p.mouse.click(x,y);
if(a){for(const [n,s] of [[a,'#wa'],[b,'#wb']]){await tap(s);await p.fill('#wq',n);await W(200);await p.evaluate(n=>[...document.querySelectorAll('#wl button')].find(b=>b.textContent===n).click(),n);await W(300)}}
else{const cdp=await p.context().newCDPSession(p),T=(type,pts)=>cdp.send('Input.dispatchTouchEvent',{type,touchPoints:pts.map(([x,y],i)=>({x,y,id:i}))});
 if(tch){const z0=await p.evaluate(()=>__wm.V.z);await T('touchStart',[[300,200],[500,200]]);for(let i=1;i<9;i++)await T('touchMove',[[300+i*9,200],[500-i*9,200]]);await T('touchEnd',[]);await W(300);console.log('pinch',z0,await p.evaluate(()=>__wm.V.z));await T('touchStart',[[300,200]]);for(let i=1;i<9;i++)await T('touchMove',[[300+i*12,200]]);await T('touchEnd',[]);await W(300);await sh('zoomout')}
 await p.evaluate(()=>{__wm.V.z=14;__wm.V.x=100;__wm.V.y=16;__wm.draw()});await W(300);await tap('#wb');const t=await p.evaluate(()=>[__wm.X(105.84),__wm.Y(21.03)]);await at(...t);await W(300)}
await sh('sel');console.log(await p.evaluate(()=>['#wa','#wb','#wi'].map(s=>document.querySelector(s).textContent).join(' | ')));
await p.evaluate(()=>{__wm.V.z=1;__wm.V.x=0;__wm.V.y=0;document.querySelector('#wz0').click()});await W(300);await sh('globe');
await tap('#wgo');await W(400);await sh('menu2')}
const t0=Date.now();if(process.env.FAST)await p.evaluate(([a,b])=>{__g.launch({facs:['ayut','hongsa'],diff:'easy',map:'w:'+a+'|'+b})},[a,b]);else await tap('#go');await p.waitForFunction(()=>__g.S&&!__g.S.menu&&document.querySelector('#load').classList.contains('gone'),null,{timeout:120000});console.log('start ms',Date.now()-t0);await W(3000);await sh('start');
await p.evaluate(()=>{const S=__g.S;for(const T of S.teams)T.exp.fill(1)});const C=await p.evaluate(()=>__g.S.cities.map(c=>[c.n,c.x,c.z]));console.log(JSON.stringify(C));
const look=async(n,x,z,d,y=.3)=>{await p.evaluate(v=>Object.assign(__g.view,v,{tx:null}),{x,z,d,yaw:y});await W(2500);await sh(n)};
if(C[0]&&!process.env.NC){await p.evaluate(([n,x,z])=>{const S=__g.S;for(let i=0;i<6;i++)S.addU('spear',0,x-5+i*2,z+8)},C[0]);await look('city',C[0][1],C[0][2],45);await p.evaluate(()=>__g.ff(700));await W(1500);await sh('cap');console.log(await p.evaluate(()=>__g.S.cities.map(c=>c.n+c.own+':'+c.p).join(' ')))}
await p.evaluate(()=>{for(const T of __g.S.teams)T.exp.fill(1)});await tap('#bigb');await W(700);await sh('big');await p.evaluate(()=>document.querySelector('#bm').hidden=true);await look('far',0,0,140);console.log(await p.evaluate(()=>JSON.stringify(__g.R.info.render)+' '+document.querySelector('#goal')?.textContent));
const sv=await p.evaluate(()=>{const s=__g.S.save();localStorage.aw_save=JSON.stringify(s);return JSON.stringify(s).length});await p.reload();await p.waitForFunction(()=>window.__g&&!document.querySelector('#menu').hidden,null,{timeout:150000});await W(600);await sh('menu3');await tap('#cont');await p.waitForFunction(()=>__g.S&&!__g.S.menu&&document.querySelector('#load').classList.contains('gone'),null,{timeout:120000});await W(1500);await sh('resume');console.log('save',sv,await p.evaluate(()=>__g.S.cities.map(c=>c.n+c.own).join(' ')));
await o.close();process.exit(0);
