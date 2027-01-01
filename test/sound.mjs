// ทดสอบเสียง: node test/sound.mjs  ไม่เปิดตัวเกม จึงเร็ว ตรวจว่าไฟล์เสียงถอดได้ครบ ศึกมีเสียงจริงที่ไม่แตก และดนตรีทุกอาณาจักรมีเสียง
import { open } from './shot.mjs';
const o = await open(640, 360, { deviceScaleFactor: 1 }), p = o.p; let bad = 0; const ok = (n, v, x = '') => { console.log(v ? 'ผ่าน' : 'ไม่ผ่าน', n, x); if (!v) bad++; };
await p.goto(o.url + 'viewer-none').catch(() => { });
// วาดเสียงล่วงหน้าแบบออฟไลน์ ไม่ต้องรอเวลาจริง
const r = await p.evaluate(async () => {
  const M = await import('/js/music.js'), { FAC } = await import('/js/data.js'), out = {}, lev = b => { const d = b.getChannelData(0); let s = 0, k = 0; for (const x of d) { s += x * x; k = Math.max(k, Math.abs(x)); } return [+Math.sqrt(s / d.length).toFixed(4), +k.toFixed(3)]; };
  const fight = async (n, sec) => { const C = new OfflineAudioContext(2, 44100 * sec, 44100), E = await import('/js/audio.js?f' + n); E.initAudio(C); await E.load('core'); await E.load('amb'); const w = { fac: 'ayut', menu: false, live: true, night: 0, rain: 0, water: () => 0, march: () => .5, hoof: () => .5 }; let peak = 0; for (let t = .05; t < sec; t += .05) C.suspend(t).then(() => { for (let i = 0; i < n; i++) E.sfx(['hit', 'block', 'stab', 'arrow', 'gun', 'cannon', 'die', 'thud', 'boom', 'trumpet'][Math.random() * 10 | 0], Math.random(), Math.random() * 2 - 1); E.ambient(.05, w); peak = Math.max(peak, E.state().live); C.resume(); }); const b = await C.startRendering(); return [...lev(b), peak]; };
  out.few = await fight(1, 5); out.many = await fight(60, 5);
  const E = await import('/js/audio.js?x'); { const C = new OfflineAudioContext(2, 44100, 44100); E.initAudio(C); } for (const n of ['core', 'amb', 'i_perc', 'i_ranat', 'i_khong', 'i_tranh', 'i_khlui', 'i_pi']) await E.load(n); const P = E.state().packs; out.clips = Object.values(P).flatMap(x => [...Object.values(x.clips).flat(), ...Object.values(x.loops)]).map(b => [b.duration, b.off, lev(b)[1]]);
  out.mus = {}; for (const f in FAC) for (const heat of [0, .8]) { const C = new OfflineAudioContext(2, 44100 * 20, 44100), m = new M.Music(C, C.destination, n => P[n]); m.set(f); m.nx = .1; m.heat = heat; m.run(20); out.mus[f + (heat ? ' รบ' : '')] = [...lev(await C.startRendering()), M.needs(f).every(n => P['i_' + n.replace('i_', '')])]; } return out;
});
ok('ถอดไฟล์เสียงได้ครบ', r.clips.length > 120 && r.clips.every(c => c[0] > .05 && c[2] > .05), r.clips.length); ok('ศึกเล็กมีเสียง', r.few[0] > .01, r.few); ok('ศึกใหญ่ไม่แตก', r.many[1] < 1 && r.many[2] <= 32, r.many);
for (const k in r.mus) ok('ดนตรี ' + k, r.mus[k][0] > .008 && r.mus[k][1] < 1 && r.mus[k][2], r.mus[k]);
console.log(bad ? `ไม่ผ่าน ${bad}` : 'ผ่านทั้งหมด'); await o.close(); process.exit(bad ? 1 : 0);
