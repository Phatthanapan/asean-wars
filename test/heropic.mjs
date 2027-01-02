// ภาพวีรบุรุษในสนามรบจริง: node test/heropic.mjs <วีรบุรุษ> <โฟลเดอร์> [อาณาจักร] ได้ near.png กับ play.png
import { open } from './shot.mjs';
const [h, dir, fac = 'ayut'] = process.argv.slice(2), dpr = +process.env.DPR || 1, o = await open(1280, 720, { deviceScaleFactor: dpr }), p = o.p;
await p.addInitScript(() => { localStorage.aw_q = '"high"'; localStorage.aw_helped = '1'; window.__noscale = 1; let s = 7; Math.random = () => { s = (s * 16807) % 2147483647; return s / 2147483647; }; });
await p.goto(o.url); await p.waitForFunction(() => window.__g && !document.querySelector('#menu').hidden, null, { timeout: 120000 });
await p.evaluate(async ([h, f]) => { const st = document.createElement('style'); st.textContent = '#hud,#menu,#toast{display:none!important}'; document.head.append(st); await __g.launch({ facs: [f, 'hongsa'], diff: 'easy', map: 'water', heroes: [h, null] }); const S = __g.S; for (const T of S.teams) { T.exp.fill(1); T.rice = 0; } S.vision = function () { for (const T of this.teams) T.vis.fill(1); }; S.vision();
  const A = (m, x, z, k, g, y = .6) => { for (let i = 0; i < k; i++) { const u = S.addU(m, 0, x + i * g, z); u.yaw = y; u.o = { t: 'idle' }; } };
  const g = S.gen(0); g.x = g.px = -61; g.z = g.pz = 63; g.yaw = .6; A('sword', -69, 68, 8, 2); A('spear', -69, 70.5, 8, 2); A('elephant', -72, 62, 1, 6); A('bow', -69, 73, 8, 2); }, [h, fac]);
await p.waitForFunction(() => [...__g.S.ents.values()].filter(e => e.sam).length === 4, null, { timeout: 90e3 });
for (const [n, [x, z, d, yaw]] of Object.entries({ play: [-61, 66, 36, .25], near: [-60.6, 61.2, 24, -.35], face: [-61, 62.5, 15, .5] })) { await p.evaluate(([x, z, d, y]) => { Object.assign(__g.view, { x, z, d, yaw: y, tx: null }); for (const e of __g.S.ents.values()) if (e.k === 'u' && e.type !== 'cart') { e.tg = 0; e.cd = 99; } }, [x, z, d, yaw]); await p.waitForTimeout(2500); await p.screenshot({ path: `${dir}/${h}_${n}.png`, timeout: 120e3 }); }
await o.close(); process.exit(0);
