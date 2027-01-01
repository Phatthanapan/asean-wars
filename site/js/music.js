// ดนตรีของแต่ละอาณาจักร เล่นสดจากเสียงเครื่องดนตรีจริงทีละโน้ต ทำนองแต่งใหม่ทั้งหมด
// โครงแบบดนตรีอุษาคเนย์: ฆ้องหรือเสียงหลักเดินทำนองห่างๆ เครื่องตีแปรทำนองถี่ให้ไปลงที่เสียงหลัก เครื่องเป่าลากยาว กลองคุมหน้าทับ
// ใช้ Math.random ได้ เพราะไม่แตะกติกาเกม ห้ามเรียก S.rnd() จากไฟล์นี้
const T7 = [0, 171, 343, 686, 857], GONG = [0, 200, 400, 700, 900], MIN = [0, 300, 500, 700, 1000];
// sc บันไดเสียง (เซนต์) hz เสียงหลัก bpm จังหวะ fill [เครื่อง, ขั้นคู่แปด, โน้ตต่อจังหวะ] main เสียงหลัก long ลากยาว A B ทำนอง p หน้าทับยามสงบ w กลองที่เพิ่มยามรบ (1 ตัวอักษร = ครึ่งจังหวะ)
const SETS = {
  thai: { sc: T7, hz: 294, bpm: 76, fill: ['ranat', 1, 2], oct: 1, main: ['khong', 0], long: ['pi', 1], A: [0, 1, 2, 4, 5, 4, 2, 1, 2, 4, 5, 7, 5, 4, 2, 2], B: [7, 7, 5, 4, 5, 7, 8, 7, 5, 4, 2, 1, 2, 1, 0, 0], p: { ching: 'x...x...', chap: '..x...x.', tum: 'x.....x.', tak: '...x.x..' }, w: { klong: 'x.x.x.xx', big: 'x.......' } },
  mon: { sc: [0, 171, 514, 686, 857], hz: 277, bpm: 84, fill: ['ranat', 1, 2], main: ['khong', 1], long: ['pi', 1], A: [0, 2, 3, 2, 3, 5, 4, 3, 5, 6, 5, 3, 2, 3, 0, 0], B: [5, 5, 7, 8, 7, 5, 6, 5, 3, 5, 4, 3, 2, 1, 0, 0], p: { ching: 'x.......', wood: '..x...x.', tum: 'x..x..x.', klong: '....x...' }, w: { klong: 'xxx.xxx.', cym: 'x.......', big: 'x...x...' } },
  khmer: { sc: T7, hz: 262, bpm: 68, fill: ['ranat', 1, 2], oct: 1, main: ['khong', 0], long: ['khlui', 1], A: [4, 5, 4, 2, 1, 2, 4, 4, 5, 7, 5, 4, 2, 1, 0, 0], B: [2, 2, 4, 5, 7, 5, 4, 5, 7, 8, 7, 5, 4, 2, 1, 0], p: { ching: 'x...x...', chap: '......x.', klong: 'x....x..', tak: '..x....x' }, w: { klong: 'x.xxx.x.', big: 'x.......' } },
  lao: { sc: MIN, hz: 247, bpm: 88, fill: ['ranat', 1, 2], main: ['tranh', 0], long: ['khlui', 1], A: [0, 2, 3, 4, 5, 4, 3, 2, 3, 4, 5, 3, 2, 1, 0, 0], B: [5, 5, 4, 5, 7, 5, 4, 3, 4, 3, 2, 1, 2, 1, 0, 0], p: { ching: 'x.x.x.x.', tum: 'x..x.x..', tak: '..x...x.' }, w: { klong: 'x.xxx.xx', big: 'x.......' } },
  lanna: { sc: GONG, hz: 262, bpm: 70, fill: ['tranh', 1, 2], main: ['tranh', 0], long: ['khlui', 1], A: [2, 3, 4, 3, 5, 4, 3, 2, 0, 2, 3, 4, 3, 2, 0, 0], B: [5, 7, 5, 4, 3, 4, 5, 5, 4, 3, 2, 3, 2, 1, 0, 0], p: { ching: 'x.......', klong: 'x...x.x.', wood: '....x...' }, w: { klong: 'x.xxx.xx', gong: 'x.......', big: 'x...x...' } },
  viet: { sc: [0, 200, 500, 700, 900], hz: 247, bpm: 80, fill: ['tranh', 1, 2], main: ['tranh', 0], long: ['khlui', 1], A: [0, 1, 2, 3, 5, 3, 2, 1, 2, 3, 4, 3, 2, 1, 0, 0], B: [5, 6, 5, 3, 4, 3, 2, 3, 5, 3, 2, 1, 0, 1, 0, 0], p: { wood: 'x...x.x.', klong: 'x.......' }, w: { big: 'x..x..x.', klong: 'x.xxx.xx', cym: '....x...' } },
  ming: { sc: GONG, hz: 294, bpm: 74, fill: ['tranh', 0, 2], main: ['tranh', 0], long: ['khlui', 1], A: [4, 3, 2, 3, 4, 5, 4, 4, 5, 7, 5, 4, 3, 2, 1, 0], B: [5, 4, 5, 7, 8, 7, 5, 5, 4, 5, 4, 3, 2, 1, 0, 0], p: { wood: 'x.....x.' }, w: { big: 'x..xx...', klong: 'x.xxx.xx', cym: 'x...x...' } },
  japan: { sc: [0, 100, 500, 700, 800], hz: 294, bpm: 58, fill: ['tranh', 0, 1], main: ['tranh', 0], long: ['khlui', 1], A: [5, 4, 3, 3, 2, 3, 1, 0, 2, 3, 4, 3, 5, 4, 3, 3], B: [7, 6, 5, 5, 4, 3, 4, 3, 2, 1, 0, 0, 1, 2, 0, 0], p: { wood: 'x.......' }, w: { big: 'x...x.xx', klong: '..x.x.x.' } },
  joseon: { sc: [0, 200, 500, 700, 900], hz: 262, bpm: 62, tri: 1, fill: ['tranh', 0, 3], main: ['tranh', 0], long: ['khlui', 1], A: [0, 2, 3, 2, 3, 4, 5, 3, 5, 4, 3, 2, 1, 2, 0, 0], B: [5, 5, 7, 5, 4, 5, 3, 3, 2, 3, 4, 3, 2, 1, 0, 0], p: { tum: 'x.....x.....', tak: '...x.x...x.x' }, w: { big: 'x.....x.....', klong: 'x..x.xx..x.x' } },
  mughal: { sc: [0, 100, 400, 700, 800], hz: 277, bpm: 72, fill: ['tranh', 1, 2], main: ['tranh', 0], drone: 1, long: ['pi', 1], A: [0, 1, 2, 2, 3, 4, 3, 2, 3, 5, 4, 3, 2, 1, 0, 0], B: [5, 5, 6, 5, 4, 3, 4, 5, 3, 2, 3, 2, 1, 1, 0, 0], p: { tum: 'x..x....', tak: '..x.x.x.', ka: '.x...x.x' }, w: { big: 'x...x...', klong: 'x.xxx.xx' } },
  java: { sc: [0, 240, 480, 720, 960], hz: 262, bpm: 66, fill: ['khong', 1, 2], main: ['khong', 0], long: ['khlui', 1], gongs: 1, A: [2, 1, 2, 0, 2, 1, 3, 2, 4, 3, 5, 4, 3, 2, 1, 0], B: [5, 5, 4, 5, 3, 4, 3, 2, 4, 3, 2, 1, 2, 1, 0, 0], p: { tum: 'x.....x.', tak: '...x.x..', chap: '....x...' }, w: { klong: 'x.x.xxx.', big: 'x.......' } },
  aceh: { sc: MIN, hz: 294, bpm: 92, fill: ['khlui', 1, 1], main: ['khong', 0], long: ['pi', 1], A: [0, 1, 2, 3, 2, 3, 4, 3, 5, 4, 3, 2, 3, 2, 1, 0], B: [5, 6, 5, 4, 3, 4, 5, 3, 4, 3, 2, 1, 2, 1, 0, 0], p: { klong: 'x..x..x.', tak: '.xx.xx.x' }, w: { klong: 'xxx.xxx.', big: 'x...x...' } },
  portu: { sc: [0, 200, 300, 500, 700, 900, 1000], hz: 294, bpm: 88, fill: ['khlui', 1, 1], main: ['tranh', 0], long: ['khlui', 1], A: [0, 2, 4, 3, 2, 1, 2, 0, 4, 5, 6, 7, 6, 4, 4, 4], B: [7, 6, 7, 8, 7, 6, 5, 4, 5, 4, 3, 2, 1, 1, 0, 0], p: { snare: 'x..xx.x.', klong: 'x.......' }, w: { snare: '.xx..x.x', big: 'x...x...' } },
};
export const BAND = { ayut: 'thai', hongsa: 'mon', lovek: 'khmer', lanxang: 'lao', lanna: 'lanna', viet: 'viet', aceh: 'aceh', ming: 'ming', japan: 'japan', joseon: 'joseon', mughal: 'mughal', mataram: 'java', portu: 'portu' };
export const needs = f => { const s = SETS[BAND[f] || 'thai']; return [...new Set([s.fill[0], s.main[0], s.long[0], 'perc'])]; };
const LV = { ranat: .30, khong: .30, tranh: .42, khlui: .17, pi: .12 }, PL = { ching: .10, chap: .09, tum: .34, tak: .2, ka: .16, klong: .42, big: .62, cym: .13, wood: .13, snare: .2, gong: .28 }, R = Math.random;

export class Music { // A บริบทเสียง, out ปลายทาง, get(ชื่อชุด) คืน { clips, hz } หรือ null ถ้ายังโหลดไม่เสร็จ
  constructor(A, out, get) { Object.assign(this, { A, out, get, heat: 0, nx: 0, i: 0, live: new Set() }); this.fac = null; }
  set(f) { if (f === this.fac) return; this.fac = f; this.s = SETS[BAND[f] || 'thai']; this.stop(); this.i = 0; this.nx = this.A.currentTime + 1.2; }
  stop() { const t = this.A.currentTime; for (const [s, g] of this.live) { g.gain.cancelScheduledValues(t); g.gain.setTargetAtTime(0, t, .25); try { s.stop(t + 1.2); } catch { } } this.live.clear(); }
  play(b, t, v, rate = 1, len = 0) {
    const A = this.A, s = A.createBufferSource(), g = A.createGain(), e = [s, g]; s.buffer = b; s.playbackRate.value = rate; g.gain.setValueAtTime(v, t); let end = b.duration / rate;
    if (len && len < end) { g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(v, t + .07); g.gain.setValueAtTime(v, t + len - .22); g.gain.linearRampToValueAtTime(0, t + len); end = len; }
    s.connect(g).connect(this.out); s.start(t, b.off || 0); s.stop(t + end + .02); this.live.add(e); s.onended = () => { this.live.delete(e); g.disconnect(); };
  }
  note(ins, d, oct, t, v, len) { // d ขั้นในบันไดเสียง เลือกตัวอย่างเสียงที่ใกล้ที่สุดแล้วปรับความถี่
    const k = this.get('i_' + ins); if (!k) return; const S = this.s, n = S.sc.length, o = Math.floor(d / n), hz = S.hz * 2 ** ((S.sc[d - o * n] / 1200) + o + oct); let j = 0; k.hz.forEach((h, i) => { if (Math.abs(Math.log2(h / hz)) < Math.abs(Math.log2(k.hz[j] / hz))) j = i; }); const r = hz / k.hz[j]; if (r > 2.3 || r < .42) return; this.play(k.clips.n[j], t, v * LV[ins] * (.85 + R() * .3), r, len);
  }
  beat(t, q) { // หนึ่งจังหวะ: q ยาวกี่วินาที
    const S = this.s, pos = this.i % 64, sec = pos >> 4, line = sec === 2 ? S.B : S.A, j = pos & 15, a = line[j], b = pos === 63 ? 0 : j < 15 ? line[j + 1] : (sec === 1 ? S.B : S.A)[0], hot = this.heat > .35, n = S.fill[2] * (hot && S.fill[2] * (60 / q) < 200 ? 2 : 1);
    if (j % 2 === 0 || hot) this.note(S.main[0], a, S.main[1], t, .8); if (S.drone && j % 2 === 0) this.note('tranh', 0, 0, t + q / 2, .45);
    if (sec !== 0 || hot || S.fill[0] === S.main[0]) { let x = a; for (let k = 1; k <= n; k++) { const left = n - k, d = b - x; let st; if (!left) st = d; else if (Math.abs(d) >= left + 1) st = Math.sign(d) * Math.ceil(Math.abs(d) / (left + 1)); else st = R() < .5 ? 1 : -1; x += st; if (k === n) break; const u = t + k * q / n + (R() - .5) * .012; this.note(S.fill[0], x, S.fill[1], u, .55 + .2 * (k % 2 === 0), S.fill[0] === 'khlui' ? q * .9 : 0); if (S.oct) this.note(S.fill[0], x, S.fill[1] - 1, u, .4); } this.note(S.fill[0], a, S.fill[1], t, .8, S.fill[0] === 'khlui' ? q * .95 : 0); if (S.oct) this.note(S.fill[0], a, S.fill[1] - 1, t, .55); }
    if (S.long[0] !== S.fill[0] && sec !== 1 && j % 4 === 0) { this.note(S.long[0], a, S.long[1], t + .03, .8, Math.min(3, q * 3.1)); if (q * 3.1 < 3) this.note(S.long[0], line[j + 3], S.long[1], t + q * 3, .65, q); }
    const P = this.get('i_perc'); if (P) { const L = S.tri ? 12 : 8, h = S.tri ? 3 : 2, at = (this.i % (L / h)) * h, hit = (M, g) => { for (const k in M) for (let u = 0; u < h; u++) if (M[k][at + u] === 'x') { const c = P.clips[k]; this.play(c[R() * c.length | 0], t + u * q / h + R() * .006, PL[k] * g * (u ? .8 : 1) * (.85 + R() * .3)); } }; hit(S.p, .55 + .45 * Math.min(1, this.heat * 2)); if (hot) hit(S.w, .5 + this.heat * .6); if (j === 0 && (S.gongs || sec === 0)) this.play(P.clips.gong[0], t, PL.gong * .6); }
  }
  setCue(lv) { // ระดับดนตรีตามภาพ 0 เศร้า 1 ถึง 4 ยิ่งมากยิ่งยิ่งใหญ่
    if (lv === this.cue) return; if (lv == null) { this.cue = null; this.stop(); this.nx = this.A.currentTime + 3; this.i = 0; return; } const t = this.A.currentTime; if (this.cue == null) { this.stop(); this.nx = t + .25; this.i = 0; } this.cue = lv; this.hitAt = lv > 1;
  }
  cueBeat(t, q) {
    const S = this.s, lv = this.cue, i = this.i, j = i & 15, line = lv > 2 || (lv && (i >> 4) & 1) ? S.B : S.A, a = line[j], b = line[(j + 1) & 15], P = this.get('i_perc'), hit = (k, g, u = 0) => { const c = P?.clips[k]; if (c) this.play(c[R() * c.length | 0], t + u * q, PL[k] * g * (.9 + R() * .2)); };
    if (!lv) { if (j % 2 === 0) this.note('khlui', a, 0, t, 1.9, q * 2.1); if (j % 4 === 2) this.note('tranh', a, 0, t + q / 2, .5); if (j % 8 === 0) { this.note('khong', S.A[j], 0, t, .7); hit('gong', .8); } if (j % 4 === 0) { hit('big', .5); hit('big', .3, .34); } return; }
    if (this.hitAt) { this.hitAt = 0; hit('gong', 1.2); hit('big', 1); hit('cym', 1); }
    this.note('khong', a, 0, t, .9); if (lv > 1) this.note('khong', a, 1, t, .5); if (lv > 2) { this.note('tranh', a, 0, t, .6); this.note('tranh', a + 2, 0, t, .4); }
    const n = lv > 2 ? 4 : 2; let x = a; for (let k = 0; k < n; k++) { const u = k / n; x = k ? Math.round(a + (b - a) * u) + (k & 1 ? (b > a ? 1 : -1) : 0) : a; this.note('ranat', x, 1, t + u * q, .5 + .25 * !k); if (lv > 1) this.note('ranat', x, 0, t + u * q, .35); }
    if (j % 2 === 0 || lv > 2) { const L = lv > 2 ? q * 1.05 : q * 2.05; this.note('pi', a, 1, t + .02, .7 + lv * .12, L); if (lv > 1) this.note('khlui', a, 1, t + .03, .8, L); if (lv > 3) this.note('pi', a, 0, t, .8, L); }
    hit(j & 1 ? 'chap' : 'ching', .9); hit('tum', .7); hit('tak', .6, .5); if (j % 4 === 0) { hit('big', .45 + lv * .15); if (j % 8 === 0) hit('gong', .4 + lv * .12); } if (lv > 1) { hit('klong', .55); hit('klong', .4, .5); if (j % 4 === 3) { hit('klong', .5, .25); hit('klong', .6, .75); } } if (lv > 2) { if (j % 4 === 2) hit('big', .8); hit('klong', .5, .75); if (j % 8 === 0) hit('cym', .9); } if (lv > 3) { hit('big', .55, .5); if (j % 4 === 0) hit('cym', .6); if (j > 13) for (const u of [.25, .5, .75]) hit('big', .7, u); }
  }
  run(ahead = 1.2) { // เรียกซ้ำเรื่อยๆ วางโน้ตล่วงหน้า
    if (!this.s || !this.get('i_' + this.s.main[0])) { this.nx = this.A.currentTime + .3; return; } const T = this.A.currentTime; if (this.nx < T - .5) this.nx = T + .2; if (this.cue != null) { while (this.nx < T + .45) { const q = 60 / (this.cue ? Math.max(70, Math.min(92, this.s.bpm)) * (1 + .05 * this.cue) : 50); this.cueBeat(this.nx, q); this.nx += q; this.i++; } return; }
    if (this.rest && this.heat > .35) { this.rest = 0; this.nx = Math.min(this.nx, T + .3); } // ศึกเริ่มแล้ว ไม่ต้องพักต่อ
    while (this.nx < T + ahead) { this.rest = 0; const q = 60 / (this.s.bpm * (this.heat > .35 ? 1.14 : 1)); this.beat(this.nx, q); this.nx += q; this.i++; if (this.i % 64 === 0 && this.heat < .35) { this.rest = 1; this.nx += 2 + 14 + R() * 14; } } // จบเพลงแล้วเว้นให้ได้ยินเสียงธรรมชาติ
  }
}
