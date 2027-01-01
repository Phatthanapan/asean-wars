// ถ่ายภาพหน้าจอของศึกประวัติศาสตร์และด่านฝึก: node test/scenui.mjs <pc|mob|port> <menu|ศึก...> ไฟล์ไปที่ $OUT (ค่าเริ่มต้น /tmp/sc)
import { open } from './shot.mjs'; import fs from 'fs';
const [dev = 'pc', ...what] = process.argv.slice(2), OUT = process.env.OUT || '/tmp/sc', FF = +process.env.FF || 120; fs.mkdirSync(OUT, { recursive: true }); const sz = { pc: [1280, 720], mob: [900, 408], port: [390, 800] }[dev];
const { p, url, close } = await open(...sz, { deviceScaleFactor: +process.env.DSF || 1, ...(dev === 'pc' ? {} : { hasTouch: true, isMobile: true }) }), T0 = Date.now(), log = m => console.log(((Date.now() - T0) / 1000).toFixed(0) + 's', m);
await p.addInitScript(() => { window.__noscale = 1; if (!localStorage.aw_q) { localStorage.aw_q = '"low"'; localStorage.aw_helped = '1'; } }); await p.goto(url); await p.waitForFunction(() => !document.querySelector('#menu').hidden, null, { timeout: 90e3 }); log('เมนู');
const shot = n => p.screenshot({ path: `${OUT}/${dev}_${n}.png`, timeout: 90e3 });
for (const w of what.length ? what : ['menu']) {
  if (w === 'menu') { await shot('menu'); await p.evaluate(() => document.querySelector('.scc').click()); await shot('list'); await p.evaluate(() => document.querySelectorAll('.sci')[1].click()); await p.evaluate(() => document.querySelector('#sc details').open = true); await shot('brief'); await p.evaluate(() => document.querySelector('#sc').hidden = true); continue; }
  const [id, ff = FF] = w.split(':'); await p.evaluate(async id => { const { play } = await import(location.origin + '/js/scenui.js'); await play(id, 'normal'); }, id); await p.waitForTimeout(600); await shot(id + '_0');
  if (+ff) { await p.evaluate(n => { __g.ff(n); }, +ff * 15); await p.waitForTimeout(500); await shot(id + '_1'); } if (process.env.END) { await p.evaluate(() => { const S = __g.S, v = S.sc.v, e = S.ents.get(v.k ?? v.p ?? v.j ?? 0) || [...S.ents.values()].find(e => e.type === 'hq' && e.team === 1) || [...S.ents.values()].find(e => e.type === 'hq'); e.hp = 0; }); await p.waitForFunction(() => !document.querySelector('#end').hidden, null, { timeout: 30e3 }); await shot(id + '_end'); } log(id + ' ' + await p.evaluate(() => `t=${__g.S.t.toFixed(0)} over=${JSON.stringify(__g.S.over)} goal=${document.querySelector('#goal').textContent}`));
}
await close();
