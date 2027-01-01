// ภาพทัพช้างอยุธยามุมเดียวกันไว้เทียบ: [OLD=1] node test/elephants.mjs <ชื่อ> [low|mid|high]   OLD=1 ใช้โมเดลเดิม
import { open } from './shot.mjs';
const [pre = 'e', q = 'high'] = process.argv.slice(2), o = await open(1280, 720), p = o.p; if (process.env.OLD) await p.route('**/s_ay*.json', r => r.abort());
await p.addInitScript(q => { localStorage.aw_q = JSON.stringify(q); localStorage.aw_helped = '1'; window.__noscale = 1; let s = 7; Math.random = () => { s = (s * 16807) % 2147483647; return s / 2147483647; }; }, q);
await p.goto(o.url); await p.waitForFunction(() => window.__g && !document.querySelector('#menu').hidden, null, { timeout: 120000 });
await p.evaluate(() => { const st = document.createElement('style'); st.textContent = '#hud,#menu,#vig.x{display:none!important}'; document.head.append(st); __g.start({ facs: ['ayut', 'hongsa'], diff: 'easy', map: 'water' }); const S = __g.S; for (const T of S.teams) { T.exp.fill(1); T.rice = 0; } S.vision = function () { for (const T of this.teams) T.vis.fill(1); }; S.vision();
  const A = (m, x, z, k, g, y = .6) => { for (let i = 0; i < k; i++) { const u = S.addU(m, 0, x + i * g, z); u.yaw = y; u.o = { t: 'idle' }; } };
  const g = [...S.ents.values()].find(e => e.type === 'general' && !e.team); g.x = g.px = -61; g.z = g.pz = 63; g.yaw = .6; A('elephant', -68, 68, 2, 6); A('elegun', -56, 68, 1, 6); A('elephant', -66, 58, 2, 6); A('sword', -68, 74, 8, 2); A('spear', -68, 76.5, 8, 2); });
const V = { play: [-61, 66, 44, .25], near: [-60, 65, 19, .45] };
for (const [n, [x, z, d, yaw]] of Object.entries(V)) { await p.evaluate(([x, z, d, y]) => { Object.assign(__g.view, { x, z, d, yaw: y, tx: null }); for (const e of __g.S.ents.values()) if (e.k === 'u' && e.type !== 'cart') { e.tg = 0; e.cd = 99; } }, [x, z, d, yaw]); await p.waitForTimeout(1500); await p.screenshot({ path: `/tmp/${pre}_${n}.png`, timeout: 90e3 }); }
await o.close(); process.exit(0);
