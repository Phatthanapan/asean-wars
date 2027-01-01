import fs from 'fs';import * as G from '../site/js/geo.js'; // สุ่มคู่เมืองทั่วโลก ดูว่าสร้างสนามได้ทุกคู่
const k=+process.argv[2]||0,A='site/assets/';
const W=await import('../site/js/world.js');
G.setGeo(JSON.parse(fs.readFileSync(A+'world.json')),new Uint8Array(fs.readFileSync('/tmp/geo/elev.bin')),new Uint8Array(fs.readFileSync('/tmp/geo/bio.bin')));
let n=0,bad=[],t0=Date.now(),mx=0,nav=0,cs=0;const C=G.CITIES;let r=k*7919+1;const R=()=>(r=(r*48271)%2147483647)/2147483647;
while(Date.now()-t0<40000){const a=C[(n*4+k)%C.length];const near=C.filter(c=>c!==a&&!G.frame(a,c).err).sort((p,q)=>G.frame(a,p).deg-G.frame(a,q).deg);const b=near[Math.floor(R()*R()*near.length)];if(!b){bad.push(a.n+' ไม่มีคู่');n++;continue}const t=Date.now();if(process.env.V)console.log(a.n,b.n);try{const m=G.region(a.n,b.n,W.vn);if(m.fields.length<12)bad.push(`${a.n}-${b.n} นา ${m.fields.length}`);nav+=!!m.navy;cs+=m.cities.length;for(const q of m.bases)if(!isFinite(q.x+q.z)||Math.abs(q.x)>225||Math.abs(q.z)>225)bad.push(a.n+b.n+' ฐาน')}catch(e){bad.push(`${a.n}-${b.n} ${e.message}`)}const q=Date.now()-t;if(q>2500)console.log("slow",a.n,b.n,q,G.frame(a,b).deg.toFixed(1));mx=Math.max(mx,q);n++}
console.log(k,'n',n,'max ms',mx,'navy',nav,'cities/คู่',(cs/n).toFixed(1),'bad',bad.length,bad.slice(0,8).join(' ; '));
