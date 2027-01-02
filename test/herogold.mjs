// ยึดเมืองหลวงครบแล้วต้องได้ชุดทองหลังฉากจบ: node test/herogold.mjs
import { open } from './shot.mjs';
const o = await open(960, 540), p = o.p; let err = 0; p.on('pageerror', () => err++);
await p.addInitScript(() => { localStorage.aw_q = '"low"'; localStorage.aw_helped = '1'; window.__noscale = 1; }); await p.emulateMedia({ reducedMotion: 'reduce' });
await p.goto(o.url); await p.waitForFunction(() => window.__g && !document.querySelector('#menu').hidden, null, { timeout: 90e3 });
await p.evaluate(async () => { const { CAP } = await import('/js/data.js'), own = {}; for (const c of Object.values(CAP)) own[c] = 1; localStorage.aw_camp = JSON.stringify({ v: 1, home: 'อยุธยา', facs: ['ayut', 'hongsa'], diff: 'easy', own, king: { n: 'ทดสอบ', go: 1 }, gen: { lv: 5, xp: 900 }, n: 40, won: 38, atk: null }); __g.openCamp(); });
await p.waitForSelector('.ftale, .fsum', { timeout: 90e3 }); await p.evaluate(() => document.querySelector('#fin>.sec')?.click()); await p.waitForSelector('.fsum', { timeout: 60e3 }); await p.evaluate(() => document.querySelector('.fsum .big').click());
await p.waitForFunction(() => !document.querySelector('#hero').hidden, null, { timeout: 60e3 }).catch(() => { }); await p.waitForTimeout(800); const r = await p.evaluate(() => ({ top: !!document.elementFromPoint(innerWidth / 2, innerHeight / 2)?.closest('#hero'), name: document.querySelector('#hrd h3')?.textContent, hero: JSON.parse(localStorage.aw_hero || '{}'), dis: document.querySelector('#hrd .big')?.disabled }));
await p.screenshot({ path: '/tmp/hu/gold.png' }); const ok = !err && r.top && /ชุดทอง/.test(r.name) && ['gold', 'bayi', 'yama'].every(h => r.hero.got?.[h]) && !r.dis; console.log(ok ? 'ผ่าน' : 'ไม่ผ่าน', JSON.stringify(r)); await o.close(); process.exit(ok ? 0 : 1);
