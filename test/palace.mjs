// ภาพวังของแต่ละอาณาจักรในเกมจริง และจำนวนสามเหลี่ยมของวัง: node test/palace.mjs ชื่อไฟล์ ฝ่าย คุณภาพ มุม(x,z,ระยะ,หัน;...) กว้าง สูง แผนที่
import { open } from './shot.mjs';
const [tag = 'a', f = 'ayut', q = 'mid', V = '0,4,40,.5;0,0,78,.3', w = '1280', h = '720', map = 'land'] = process.argv.slice(2), tch = +w < 1000, o = await open(+w, +h, { deviceScaleFactor: +(process.env.DPR || 1), ...(tch && { hasTouch: true, isMobile: true }) }), p = o.p;
await p.addInitScript(q => { localStorage.aw_q = JSON.stringify(q); localStorage.aw_helped = '1'; window.__noscale = 1; }, q); if (process.env.TIN) await p.addInitScript(() => { window.__tin = 1; }); await p.goto(o.url); await p.waitForFunction(() => window.__g && !document.querySelector('#menu').hidden, null, { timeout: 150000 });
console.log(f, 'สามเหลี่ยมของวัง', await p.evaluate(async ([f, map]) => {
  await __g.launch({ facs: [f, f === 'ayut' ? 'hongsa' : 'ayut'], diff: 'easy', map }); const S = __g.S, b = S.base[0]; for (const T of S.teams) T.exp.fill(1); S.vision = function () { for (const T of this.teams) T.vis.fill(1); }; S.vision(); document.querySelector('#hud').style.visibility = 'hidden';
  await new Promise(r => setTimeout(r, 1500)); let n = {}; __g.world.L.parent.traverse(g => { if (g.isGroup && Math.abs(g.position.x - b.x) < .1 && Math.abs(g.position.z - b.z) < .1) for (const m of g.children) if (m.isMesh) n[m.material.name] = (m.geometry.index ? m.geometry.index.count : m.geometry.attributes.position.count) / 3; }); n.รวม = Object.values(n).reduce((a, b) => a + b, 0); return JSON.stringify(n);
}, [f, map]));
let i = 0; for (const v of V.split(';')) { const [x, z, d, y] = v.split(',').map(Number); await p.evaluate(([x, z, d, y]) => { const b = __g.S.base[0]; Object.assign(__g.view, { x: b.x + x, z: b.z + z, d, yaw: y, tx: null }); }, [x, z, d, y]); await p.waitForTimeout(3000); await p.screenshot({ path: `/tmp/s/${tag}${i++}.png`, timeout: 120000 }); }
await o.close(); process.exit(0);
