import {createRequire} from 'module'; import http from 'http'; import fs from 'fs'; import path from 'path';
const {chromium}=createRequire('/opt/node22/lib/node_modules/')('playwright');
const root=path.resolve('site'),T={html:'text/html',css:'text/css',js:'text/javascript',json:'application/json',jpg:'image/jpeg',webp:'image/webp',bin:'application/octet-stream'};
export async function open(w=1280,h=720,opt={}){
 const srv=http.createServer((q,r)=>{const f=path.join(root,decodeURIComponent(q.url.split('?')[0]).replace(/\/$/,'/index.html'));if(!fs.existsSync(f)){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':T[f.split('.').pop()]||'text/plain'});fs.createReadStream(f).pipe(r)}).listen(0);
 const b=await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']}); const c=await b.newContext({viewport:{width:w,height:h},...opt}); const p=await c.newPage();
 p.on('console',m=>{if(['error','warning'].includes(m.type())&&!/GPU stall|GL Driver/.test(m.text()))console.log('['+m.type()+']',m.text().slice(0,900))}); p.on('pageerror',e=>console.log('PAGEERR',e.stack));
 await p.route('**/cdn.jsdelivr.net/npm/three@0.187.0/**',r=>r.fulfill({path:'node_modules/three/'+r.request().url().split('three@0.187.0/')[1],contentType:'text/javascript'})); if(!process.env.FONT)await p.route('**/fonts.g*/**',r=>r.abort());
 return {p,b,url:'http://localhost:'+srv.address().port+'/',close:async()=>{await b.close();srv.close()}}}
