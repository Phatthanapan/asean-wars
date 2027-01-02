// ภาพทัพของอาณาจักรใดก็ได้มุมเดียวกันไว้เทียบ: [OLD=1] node test/armies.mjs <ชื่อไฟล์> <อาณาจักร,...> [low|mid|high]   OLD=1 ใช้โมเดลเดิม
import { open } from './shot.mjs';
const [pre = 'a', fs = 'hongsa', q = 'high'] = process.argv.slice(2);
for (const f of fs.split(',')) {
  const o = await open(1280, 720), p = o.p; p.on('response', r => r.status() > 399 && console.log(r.status(), r.url())); p.on('pageerror', e => console.log('ERR', f, e.message)); if (process.env.OLD) await p.route('**/s_*.json', r => r.abort());
  await p.addInitScript(q => { localStorage.aw_q = JSON.stringify(q); localStorage.aw_helped = '1'; window.__noscale = 1; let s = 7; Math.random = () => { s = (s * 16807) % 2147483647; return s / 2147483647; }; }, q);
  await p.goto(o.url); await p.waitForFunction(() => window.__g && !document.querySelector('#menu').hidden, null, { timeout: 120000 });
  await p.evaluate(async f => { const st = document.createElement('style'); st.textContent = '#hud,#menu,#load,#vig.x{display:none!important}'; document.head.append(st); await __g.launch({ facs: [f, f === 'ayut' ? 'hongsa' : 'ayut'], diff: 'easy', map: 'water' }); }, f);
  await p.waitForFunction(f => __g.S?.teams?.[0].fac === f, f, { timeout: 90e3 });
  await p.evaluate(() => { const S = __g.S; for (const T of S.teams) { T.exp.fill(1); T.rice = 0; } S.vision = function () { for (const T of this.teams) T.vis.fill(1); }; S.vision();
    const A = (t, x, z, k, w, g = 2.2) => { for (let i = 0; i < k; i++) { const u = S.addU(t, 0, x + (i % w) * g, z + (i / w | 0) * g); u.yaw = .5; u.o = { t: 'idle' }; } };
    const g = [...S.ents.values()].find(e => e.type === 'general' && !e.team); g.x = g.px = -61; g.z = g.pz = 56; g.yaw = .5; A('sword', -68, 68, 8, 4); A('spear', -58, 68, 8, 4); A('bow', -68, 63, 4, 4); A('gun', -58, 63, 4, 4); A('elite', -48, 66, 4, 2, 3); A('elephant', -69, 55, 1, 1); A('elegun', -52, 56, 1, 1); A('horse', -47, 59, 2, 2, 3); });
  for (const [n, [x, z, d, yaw]] of Object.entries({ play: [-58, 63, 46, .25], near: [-60, 66, 17, .5] })) { await p.evaluate(([x, z, d, y]) => { Object.assign(__g.view, { x, z, d, yaw: y, tx: null }); for (const e of __g.S.ents.values()) if (e.k === 'u' && e.type !== 'cart') { e.tg = 0; e.cd = 99; } }, [x, z, d, yaw]); await p.waitForTimeout(1500); await p.screenshot({ path: `/tmp/${pre}_${f}_${n}.png`, timeout: 90e3 }); }
  await o.close(); console.log('ok', f);
}
process.exit(0);
