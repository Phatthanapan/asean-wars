// ภาระการวาดเมื่อทัพเต็มเพดานทุกฝ่ายมารบกันตรงหน้ากล้อง: node test/popdraw.mjs [quad|world|land] [กี่ฝ่าย] [ไพร่พลต่อฝ่าย] [low|mid|high] [กว้าง] [สูง] [ระยะกล้อง]   ภาพอยู่ที่ /tmp/s/pop-*.png
import { open } from './shot.mjs';
const [map = 'quad', n = '4', pop = '60', q = 'mid', w = '1180', h = '820', dist = '78'] = process.argv.slice(2), o = await open(+w, +h), p = o.p; let err = 0; p.on('pageerror', () => err++);
await p.addInitScript(q => { localStorage.aw_q = JSON.stringify(q); localStorage.aw_helped = '1'; window.__noscale = 1; }, q); await p.goto(o.url); await p.waitForFunction(() => window.__g && !document.querySelector('#menu').hidden, null, { timeout: 120000 });
const r = await p.evaluate(async ([map, n, pop, dist]) => {
  const W = await import('/js/world.js'), { UN } = await import('/js/data.js'), facs = ['ayut', 'hongsa', 'japan', 'viet'].slice(0, n), id = map === 'world' ? W.campId('อยุธยา', 'หงสาวดี') : map;
  await __g.launch({ facs, diff: 'easy', map: id, seed: 5, ...(map === 'world' ? { camp: { from: 'อยุธยา', target: 'หงสาวดี', def: 0, lv: [1, 1], xp: [0, 0], rice: [0, 0], units: [[], []] } } : {}) }); const S = __g.S, b = S.base[0], X = b.x * .62, Z = b.z * .62;
  const mix = ['sword', 'spear', 'bow', 'gun', 'sword', 'bow', 'horse', 'elite', 'spear', 'elephant', 'bow', 'cannon']; let t = 0; facs.forEach((_, i) => { S.count(); for (let k = 0, p = S.teams[i].pop; p < pop; k++) { const u = mix[k % 12]; S.addU(u, i, X + (i % 2 ? 9 : -9) + k % 8 * 2.2 - 8, Z + (i > 1 ? 9 : -9) + (k / 8 | 0) * 2.2 - 8); p += UN[u].pop; } });
  S.step = () => { }; S.think = () => { }; for (const T of S.teams) { T.exp.fill(1); T.vis.fill(1); } Object.assign(__g.view, { x: X, z: Z, d: dist, tx: null }); await new Promise(r => setTimeout(r, 6000));
  const i = __g.R.info, raf = () => new Promise(r => requestAnimationFrame(r)); await raf(); i.autoReset = false; i.reset(); await raf(); const a = [i.render.calls, i.render.triangles]; i.autoReset = true; const all = [...S.ents.values()].filter(e => e.k === 'u').length; return [all, ...a];
}, [map, +n, +pop, +dist]);
console.log(map, n + ' ฝ่าย ฝ่ายละ ' + pop, q, 'ทหาร', r[0], 'คำสั่งวาด', r[1], 'สามเหลี่ยม', (r[2] / 1e6).toFixed(2), 'ล้าน', err ? 'มี error' : ''); await p.screenshot({ path: `/tmp/s/pop-${map}-${n}-${pop}-${q}.png` }); await o.close(); process.exit(err ? 1 : 0);
