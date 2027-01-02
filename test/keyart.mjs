// ภาพหน้าโหลด: node test/keyart.mjs <ไฟล์.png> <กว้าง> <สูง> [DPR] [JSON ปรับค่า]   ทัพอยุธยายามเย็น พระนเรศวรนำหน้า ถ่ายจากฉาก 'fin' ของเกมจริง
import { open } from './shot.mjs';
const [out, w = 1280, h = 720, dpr = 1, js = '{}'] = process.argv.slice(2), o = await open(+w, +h, { deviceScaleFactor: +dpr }), p = o.p;
await p.addInitScript(() => { localStorage.aw_q = '"high"'; localStorage.aw_helped = '1'; localStorage.aw_pick = JSON.stringify({ facs: ['ayut', 'hongsa'], diff: 'normal' }); window.__noscale = 1; let s = 7; Math.random = () => { s = (s * 16807) % 2147483647; return s / 2147483647; }; });
await p.goto(o.url); await p.waitForFunction(() => window.__g && !document.querySelector('#menu').hidden, null, { timeout: 120e3 });
await p.evaluate(() => { const st = document.createElement('style'); st.textContent = 'body>*:not(canvas):not(:has(canvas)){display:none!important} #fin,#hud,#menu,#load,#vig{display:none!important}'; document.head.append(st); window.__hold = 1; __g.watch(1); });
await p.waitForFunction(() => __g.S?.end, null, { timeout: 120e3 });
await p.evaluate(async a => {
  const { HeroBatch, loadHero } = await import('/js/hero3d.js'), { ground } = await import('/js/world.js'); await loadHero('nare', 2); const C = __g.S.end.cine, X = -4, H = new HeroBatch('nare', 4, C.scene); C.batches['0hero'] = H;
  const P = { p: [X - 3.4, 1.5, 13], l: [X + .4, 4.4, -6], f: 38, hx: 0, hz: 0, hy: -.12, hf: 9, sun: [-.5, .42, .62], sk: [.10, .13, -1], i: 5.4, ex: 1, env: .24, hz_: [.66, .31, .13], eg: 5, bz: -7, ...a };
  const scl = C.scl; C.scl = (t, u) => u === 'hero' ? 1.34 : scl(t, u);
  const L = { sun: P.sun, c: [1, .66, .36], i: P.i, ex: P.ex, env: P.env, n: .35, top: [.10, .13, .34], hor: [1.15, .47, .17], glow: [4.2, 1.7, .5], hz: P.hz_, st: 0 };
  C.shots = [{ d: 1e3, t0: 0, petal: 0, crowd: 0, shadow: P.sh || 30, sky: () => L, cam: () => ({ p: P.p, l: P.l, f: P.f }), act() {
    C.put(0, 'hero', X + P.hx, P.hz, P.hy, { clip: 1, fr: P.hf });
    for (const s of [-1, 1]) { for (let i = 0; i < 9; i++) for (let j = 0; j < 4; j++) C.put(0, j < 1 ? 'elite' : 'spear', X + s * (3.5 + j * 1.35), -1.6 - i * 1.9 - j * .5, 0, { clip: 1, fr: (i * 7 + j * 5 + (s > 0 ? 9 : 0)) % 24 }); }
    for (let i = 0; i < P.eg; i++) C.put(0, 'elephant', X + [-5.6, 5.6, -1.9, 2.2, 0, -5, 5][i], P.bz - [2, 3, 5, 9, 13, 13, 14][i], 0, { clip: 1, fr: i * 7 % 24 }); } }];
  C.dur = 1e3; C.si = -1; C.t = 0; const cam = C.camera.bind(C); C.camera = () => { const r = cam(); C.cam.fov = P.f; C.cam.updateProjectionMatrix(); const k = P.sk, n = Math.hypot(...k), u = C.sk.material.uniforms; u.sun.value = u.sun.value.clone().set(k[0] / n, k[1] / n, k[2] / n); return r; };
  for (let i = 0; i < (P.n || 4); i++) __g.tick(.1);
}, JSON.parse(js)); await p.waitForTimeout(500); await p.screenshot({ path: out, timeout: 120e3 }); await o.close(); process.exit(0);
