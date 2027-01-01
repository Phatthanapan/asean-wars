globalThis.document={createElement:()=>({getContext:()=>({})})};
const W=await import('../site/js/world.js'); import fs from 'fs';
for(const id of ['land','water']){ W.setMap(id); const n=480,b=Buffer.alloc(n*n*3);
for(let j=0;j<n;j++)for(let i=0;i<n;i++){const x=(i+.5)/2-120,z=(j+.5)/2-120,h=W.ground(x,z);let c=h<-.75?[20,40,120]:h<-.45?[90,200,200]:h<0?[150,190,120]:[90+h*20,130,60];
 if(W.FIELDS.some(f=>Math.abs(x-f.x)<f.w/2&&Math.abs(z-f.z)<f.d/2))c=[230,210,60]; if(h>0&&W.roadD(x,z)<1.5)c=[200,120,60]; for(const q of W.BASES)if(Math.hypot(x-q.x,z-q.z)<8)c=[255,0,0]; b.set(c.map(v=>Math.min(255,v)),(j*n+i)*3);}
fs.writeFileSync('/tmp/'+id+'.ppm',Buffer.concat([Buffer.from(`P6 ${n} ${n} 255\n`),b]));}
