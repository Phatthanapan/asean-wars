// ศึกสองเครื่องต้องตรงกันทุกบิต: เดินสองชุดแยก process ด้วยคำสั่งเดียวกัน แล้วเทียบลายนิ้วมือ  node test/mpsim.mjs [map]  (FACS=mughal,portu เปลี่ยนฝ่ายได้)
globalThis.document = { createElement: () => ({ getContext: () => ({}) }) };
import { fork } from 'child_process'; import { fileURLToPath } from 'url';
const me = process.env.ME, map = process.argv[2] || 'land';
if (me == null) { // ตัวกลาง: ส่งต่อข้อความโดยหน่วงเวลาสุ่ม และหักสลับลำดับไม่ได้เพราะ net.js เรียงให้แล้ว
  const P = [0, 1].map(i => fork(fileURLToPath(import.meta.url), [map], { env: { ...process.env, ME: i, FMATH: i ? '1' : '' } })), R = []; let t = 0;
  P.forEach((p, i) => p.on('message', m => { if (m.done) { R[i] = m.done; if (R[0] && R[1]) { const ok = R[0].h === R[1].h && !R[0].bad && !R[1].bad; console.log(ok ? 'PASS' : 'FAIL', map, JSON.stringify(R)); for (const q of P) q.kill(); process.exit(ok ? 0 : 1); } } else P[1 - i].send(m); }));
} else {
  if (process.env.FMATH) for (const k of ['sin', 'cos', 'atan2', 'hypot', 'exp', 'pow']) { const f = Math[k]; Math[k] = (...a) => f(...a) * (1 + 2e-15); } // จำลองเบราว์เซอร์ที่ปัดเศษต่างกัน
  const { Sim, AI, DT, simSum, mapSum } = await import('../site/js/sim.js'), { Lock } = await import('../site/js/lock.js'), W = await import('../site/js/world.js'); let bad = 0, n = 0, cmds = 0;
  const S = new Sim({ facs: (process.env.FACS || 'ayut,japan').split(','), seed: 77, map, mp: 1 }), L = new Lock({ S, me: +me, ep: 1, send: m => process.send(JSON.parse(JSON.stringify(m))), lag: () => 200, report() { }, bad() { bad++; }, late() { } }); process.on('message', m => L.recv(m));
  const r = W.rng(9 + +me * 5), B = W.BASES, T = 15 * 60 * +(process.env.MIN || 8), mine = k => [...S.ents.values()].filter(e => e.team === +me && e.k === k), c = o => { cmds++; L.cmd(o); }, pl = ['barracks', 'granary', 'house', 'foreign', 'stable', 'foundry', 'tower', 'wat', 'house', 'dock'];
  const play = () => { const b = B[+me], f = B[1 - me]; for (let k = 0; k < 30; k++) { const t = pl[r() * pl.length | 0], a = r() * 6.28, d = 14 + r() * 20, x = Math.round(b.x + Math.cos(a) * d), z = Math.round(b.z + Math.sin(a) * d); if (!S.canPlace(t, +me, x, z)) { c({ k: 'build', t, x, z }); break; } }
    for (const e of mine('b')) if (e.prog >= 1 && r() < .5) c({ k: 'train', id: e.id, t: ['cart', 'sword', 'bow', 'spear', 'gun', 'elite', 'horse', 'elephant', 'cannon', 'elegun', 'warboat', 'general'][r() * 12 | 0] });
    const u = mine('u').filter(e => e.type !== 'cart').map(e => e.id); if (r() < .35) c({ k: 'go', ids: u, x: f.x + r() * 20 - 10, z: f.z + r() * 20 - 10 }); else if (r() < .4) c({ k: 'go', ids: u, x: r() * 40 - 20, z: r() * 40 - 20 }); if (r() < .1) c({ k: 'patrol', ids: u.slice(0, 5), pts: [[b.x, b.z], [0, 0]] }); if (r() < .1) c({ k: 'wall', ring: 1 }); c({ k: 'cast', s: ['drum', 'volley', 'heal', 'ram'][r() * 4 | 0], x: 0, z: 0 }); c({ k: 'chal' }); c({ k: 'ans', y: 1 }); c({ k: 'pick', m: r() * 3 | 0 }); c({ k: 'build', t: '__proto__', x: 1 }); c({ k: 'hit', ids: 'x', id: {} }); };
  const go = () => { for (let i = 0; i < 40 && n < T && !S.over; i++) { if (!L.step()) break; n++; S.ev.length = 0; if (n % 60 === 0) play(); } if (n >= T || S.over) process.send({ done: { h: simSum(S), map: mapSum(), n, bad, cmds, ents: S.ents.size, over: S.over, kills: S.teams.map(t => t.kills) } }); else setImmediate(go); }; go();
}
