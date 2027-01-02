import { open } from '../../test/shot.mjs'; import fs from 'fs';
const img='data:image/png;base64,'+fs.readFileSync('/tmp/icut.png').toString('base64');
const petal=(n,r,w,l,f,st,off=0)=>Array.from({length:n},(_,i)=>`<path transform="rotate(${(i+off)*360/n})" d="M0 ${-r} C ${-w} ${-r-l*.35} ${-w*.75} ${-r-l*.7} 0 ${-r-l} C ${w*.75} ${-r-l*.7} ${w} ${-r-l*.35} 0 ${-r}Z" fill="${f}" ${st}/>`).join('');
const dots=(n,r,s,f)=>Array.from({length:n},(_,i)=>`<circle transform="rotate(${i*360/n})" cy="${-r}" r="${s}" fill="${f}"/>`).join('');
const html=(k,R,mode)=>`<body style="margin:0"><svg width="1024" height="1024" viewBox="-512 -512 1024 1024"><defs>
<radialGradient id="b" r=".75"><stop offset="0" stop-color="#c2331b"/><stop offset=".55" stop-color="#8d1710"/><stop offset="1" stop-color="#4a0907"/></radialGradient>
<radialGradient id="g" gradientUnits="userSpaceOnUse" cx="0" cy="-60" r="430"><stop offset="0" stop-color="#fff3c0"/><stop offset=".55" stop-color="#ffcf5e"/><stop offset=".85" stop-color="#e79a24"/><stop offset="1" stop-color="#b9690f"/></radialGradient>
<linearGradient id="p" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffe49a"/><stop offset="1" stop-color="#d98a1c"/></linearGradient>
<linearGradient id="f" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#5a0b08" stop-opacity="0"/><stop offset="1" stop-color="#3a0605"/></linearGradient>
<filter id="s" x="-20%" y="-20%" width="140%" height="140%"><feDropShadow dx="0" dy="10" stdDeviation="16" flood-color="#3a0800" flood-opacity=".75"/></filter></defs>
<rect x="-512" y="-512" width="1024" height="1024" fill="url(#b)"/>
<g transform="translate(0,-14) scale(${R})" filter="url(#s)">${petal(16,300,62,128,'url(#p)','stroke="#7a2a08" stroke-width="5"')}${petal(16,300,44,92,'#a81f14','stroke="#ffdf8a" stroke-width="5"',.5)}
<circle r="330" fill="url(#g)" stroke="#8a3c0a" stroke-width="6"/><circle r="306" fill="none" stroke="#a5500f" stroke-width="5"/><circle r="268" fill="none" stroke="#a5500f" stroke-width="4" opacity=".8"/>${dots(40,287,8,'#a81f14')}</g>
<g filter="url(#s)"><image href="${img}" x="${-512*k}" y="${-512*k+(mode?26:34)}" width="${1024*k}" height="${1024*k}"/></g>
<rect x="-512" y="250" width="1024" height="262" fill="url(#f)"/></svg>`;
const o=await open(1024,1024),p=o.p; for(const [n,k,R,m] of [['any',1.24,1.07,0],['mask',1.04,.9,1]]){ await p.setContent(html(k,R,m)); await p.waitForTimeout(300); await p.screenshot({path:`/tmp/icon_${n}.png`}); } await o.close(); process.exit(0);
