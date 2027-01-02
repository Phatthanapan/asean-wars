// ภาพเรือและเกวียนระยะใกล้: node test/boats.mjs <ชื่อไฟล์> <อาณาจักร,...> [low|mid|high]   ROW=1 จับภาพตอนพาย  FIRE=1 ตอนยิง
import { open } from './shot.mjs';
const [pre = 'b', fs = 'ayut', q = 'high'] = process.argv.slice(2);
for (const f of fs.split(',')) {
  const o = await open(1280, 720), p = o.p; p.on('response', r => r.status() > 399 && console.log(r.status(), r.url())); p.on('pageerror', e => console.log('ERR', f, e.message));
  await p.addInitScript(q => { localStorage.aw_q = JSON.stringify(q); localStorage.aw_helped = '1'; window.__noscale = 1; let s = 7; Math.random = () => { s = (s * 16807) % 2147483647; return s / 2147483647; }; }, q);
  await p.goto(o.url); await p.waitForFunction(() => window.__g && !document.querySelector('#menu').hidden, null, { timeout: 120000 });
  await p.evaluate(async f => { const st = document.createElement('style'); st.textContent = '#hud,#menu,#load,#vig.x{display:none!important}'; document.head.append(st); await __g.launch({ facs: [f, f === 'ayut' ? 'hongsa' : 'ayut'], diff: 'easy', map: 'water' }); }, f);
  await p.waitForFunction(f => __g.S?.teams?.[0].fac === f, f, { timeout: 90e3 });
  const c = await p.evaluate(async ([row, fire]) => { const S = __g.S, { navAt } = await import('./js/sim.js'); for (const T of S.teams) { T.exp.fill(1); T.rice = 0; } S.vision = function () { for (const T of this.teams) T.vis.fill(1); }; S.vision();
    let best = [-1]; for (let X = -80; X <= 80; X += 4) for (let Z = -80; Z <= 80; Z += 4) { let r = 0; while (r < 18 && [0, 1, 2, 3, 4, 5, 6, 7].every(i => navAt(X + Math.cos(i * .785) * r, Z + Math.sin(i * .785) * r))) r += 2; if (r > best[0]) best = [r, X, Z]; } const [, x, z] = best, b = [...S.ents.values()].find(e => e.k === 'b' && !e.team), cx = b.x + 14, cz = b.z + 10, A = (t, x, z, y, n = 0) => { const u = S.addU(t, n, x, z); u.yaw = y; u.o = { t: 'idle' }; return u; }; A('warboat', x - 4, z, .6); A('gunboat', x + 5, z + 1, .6); const k = A('cart', cx, cz, .6); k.load = 60;
    if (row) for (const e of S.ents.values()) if (e.type === 'warboat' || e.type === 'gunboat') e.o = { t: 'move', x: x + 12, z: z + 14 }; if (fire) { const e = A('gunboat', x + 4, z + 16, 2, 1); e.hp = e.mhp = 1e6; } return [x, z, k.x, k.z]; }, [process.env.ROW, process.env.FIRE]);
  for (const [n, [x, z, d, yaw]] of Object.entries({ w: [c[0], c[1], 19, .25], c: [c[2], c[3], 11, 1.2] })) { await p.evaluate(([x, z, d, y]) => Object.assign(__g.view, { x, z, d, yaw: y, tx: null }), [x, z, d, yaw]); await p.waitForTimeout(1500); await p.screenshot({ path: `/tmp/${pre}_${f}_${n}.png`, timeout: 90e3 }); }
  await o.close(); console.log('ok', f);
}
process.exit(0);
