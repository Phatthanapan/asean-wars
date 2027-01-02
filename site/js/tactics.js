// อัปเกรดกองทัพ ขบวนทัพ กลางคืนและฝน (กติกาล้วน ไม่ยุ่งกับการวาดภาพ) ทุกเครื่องต้องคำนวณได้ตรงกัน จึงใช้ Math จาก dmath
import { Math } from './dmath.js';
import { MAP, BASES } from './world.js';
import { BL } from './data.js';

/* ---------- ข้อมูล ---------- */
export const UPG = {
  blade: { name: 'คมอาวุธ', from: 'barracks', cost: [250, 400, 600], time: [30, 45, 60], k: .10, desc: 'ดาบ หอก ธนู ม้า และช้างตีแรงขึ้นขั้นละ 10%' },
  armor: { name: 'เกราะ', from: 'barracks', cost: [250, 400, 600], time: [30, 45, 60], k: .07, desc: 'ทหารบกทุกหน่วยเจ็บน้อยลงขั้นละ 7%' },
  powder: { name: 'ดินปืน', from: 'foundry', cost: [250, 400, 600], time: [30, 45, 60], k: .10, desc: 'ปืนทุกชนิดยิงแรงขึ้นขั้นละ 10% และยิงกลางฝนได้คล่องขึ้น' },
  cart: { name: 'เกวียนใหญ่', from: 'granary', cost: [200, 350, 500], time: [25, 40, 55], k: .12, desc: 'เกวียนส่งเสบียงได้มากขึ้นขั้นละ 12%' },
};
export const UPREQ = [null, 'foreign', 'wat'], UPMAX = 3; // อาคารที่ต้องมีก่อนเริ่มขั้นที่ 1 2 3
export const FMIN = 5; // ต้องอยู่รวมกันกี่นายขบวนจึงมีผล
export const FORM = [
  { name: 'อิสระ', spd: 1, atk: 1, desc: 'ไม่จัดขบวน ต่างคนต่างรบ' },
  { name: 'หน้ากระดาน', spd: 1, atk: 1, desc: 'ธนูและปืนยิงถี่ขึ้น 15% ชนะวงล้อม แต่แพ้ทางลิ่ม' },
  { name: 'ลิ่ม', spd: 1.1, atk: 1.15, desc: 'เดินเร็วขึ้นและตีประชิดแรงขึ้น ชนะหน้ากระดาน แต่โดนยิงเจ็บกว่าเดิม' },
  { name: 'วงล้อม', spd: .8, atk: 1.15, desc: 'โดนตีประชิดเจ็บน้อยลง 40% ไม่ไล่ตามข้าศึก ชนะลิ่ม แต่เดินช้าและแพ้แถวยิง' },
];
// หนึ่งวันในเกม 360 วินาที: สว่าง 230 พลบค่ำ 20 มืด 90 รุ่งสาง 20
const CYC = 360, DUSK = 230, EDGE = 20, NIGHT = 90, RAIN = { first: 110, per: 170, odds: 55 };
const hash = (a, b) => { let h = Math.imul(a ^ 0x9e3779b9, 0x85ebca6b) ^ Math.imul(b + 1, 0xc2b2ae35); h ^= h >>> 15; h = Math.imul(h, 0x2c1b3c6d); h ^= h >>> 13; return h >>> 0; };
const gunp = s => s.proj === 'ball' || s.proj === 'shell', turn = (a, b) => { let d = (b - a) % (Math.PI * 2); if (d > Math.PI) d -= Math.PI * 2; if (d < -Math.PI) d += Math.PI * 2; return d; };

export const Tactics = {
  initTac(sv) { const o = this.opt; this.sk = sv?.sk ?? (o.seed || 1) & 0xffffff; this.skm = sv?.skm ?? o.sky ?? null; for (const T of this.teams) T.up ??= { blade: 0, armor: 0, powder: 0, cart: 0 }; this.dry = false; if (MAP.world) { let n = 0; const P = [{ x: 0, z: 0 }, ...BASES]; for (const p of P) if (MAP.sand(p.x, p.z) > .5 || MAP.snow(p.x, p.z) > .5) n++; this.dry = n * 2 > P.length; } this.skyNow(); this.was = [this.nt > .5, this.rn > .5]; },

  /* ---------- ท้องฟ้า ---------- */
  skyAt(t = this.t) { // n ความมืด 0-1, r ความแรงฝน 0-1  โหมด: null หมุนเวียน, 'day' 'night' 'rain' คงที่
    const m = this.skm ?? (this.sc ? 'day' : null); if (m) return { n: m === 'night' ? 1 : 0, r: m === 'rain' ? 1 : 0 };
    const q = t % CYC - DUSK, n = q < 0 ? 0 : q < EDGE ? q / EDGE : q < EDGE + NIGHT ? 1 : Math.max(0, 1 - (q - EDGE - NIGHT) / EDGE); let r = 0;
    if (!this.dry && t >= RAIN.first) { const k = Math.floor((t - RAIN.first) / RAIN.per), h = hash(this.sk, k); if (h % 100 < RAIN.odds) { const a = t - RAIN.first - k * RAIN.per - (10 + (h >>> 8) % 70), len = 50 + (h >>> 16) % 30; r = Math.max(0, Math.min(1, a / 6, (len - a) / 6)); } } return { n, r };
  },
  skyNow() { const s = this.skyAt(); this.nt = s.n; this.rn = s.r; },
  skyStep() { const a = this.nt > .5, b = this.rn > .5, w = this.was; if (a !== w[0]) this.ev.push({ e: 'sky', s: a ? 'night' : 'dawn' }); if (b !== w[1]) this.ev.push({ e: 'sky', s: b ? 'rain' : 'dry' }); this.was = [a, b]; },
  eyes(e) { return this.nt ? 1 - this.nt * (e.k !== 'u' ? .2 : e.type === 'scout' ? .1 : e.type === 'horse' ? .25 : .36) : 1; }, // กลางคืนมองเห็นใกล้ลง อาคารมีคบไฟ ม้าลาดตระเวนเก่ง

  /* ---------- ผลต่อการรบ ---------- */
  rate(u, s) { let k = 1; if (this.rn > .5 && gunp(s)) k *= 1.5 - .1 * this.teams[u.team].up.powder; if (u.fa && u.fm === 1 && s.proj) k *= .87; return k; }, // ตัวคูณเวลาระหว่างการโจมตี
  power(e, s, t) { let k = 1; if (e.fa && !s.proj) k *= FORM[e.fm].atk; if (this.nt > .5 && e.k === 'u' && t.k === 'u' && !this.seen(t.team, e)) k *= 1.3; if (s.ter && e.k === 'u') { let n = 0; for (const o of this.near(e.x, e.z, 9)) if (o.k === 'u' && o.type === 'spear' && this.ally(o.team, e.team) && o.hp > 0) n++; if (n >= 3) k *= s.ter; } return k; }, // ซุ่มโจมตีกลางคืนจากที่ข้าศึกมองไม่เห็น แรงขึ้น 30%
  tac(e, s, t) { // ตัวคูณความเสียหายตอนโดน
    const g = gunp(s), A = this.teams[e.team].up, D = this.teams[t.team].up; let k = 1 + (g ? UPG.powder.k * A.powder : UPG.blade.k * A.blade); if (t.k !== 'u') return k; if (!t.nav) k *= 1 - UPG.armor.k * D.armor;
    if (t.fa) { if (t.fm === 1 && !s.proj && e.fa && e.fm === 2) k *= 1.15; if (t.fm === 2 && s.proj) k *= 1.15; if (t.fm === 3) k *= s.proj ? 1.12 : .6; } return k;
  },

  /* ---------- อัปเกรด ---------- */
  busy(team, k) { for (const e of this.ents.values()) if (e.k === 'b' && e.team === team && e.rs?.k === k) return true; return false; },
  upWhy(team, k) { const T = this.teams[team], lv = T.up[k], rq = UPREQ[lv]; if (lv >= UPMAX) return 'อัปเกรดครบทุกขั้นแล้ว'; if (this.busy(team, k)) return 'กำลังอัปเกรดอยู่'; if (rq && !this.has(team, rq)) return 'ต้องมี' + BL[rq].name + 'ก่อน'; return null; },
  upgrade(team, bid, k) { const b = this.ents.get(bid), T = this.teams[team], q = UPG[k]; if (!b || b.k !== 'b' || b.team !== team || b.prog < 1 || b.type !== q.from) return 'อัปเกรดที่อาคารนี้ไม่ได้'; if (b.rs) return 'อาคารนี้กำลังอัปเกรดอย่างอื่นอยู่'; const r = this.upWhy(team, k); if (r) return r; const c = q.cost[T.up[k]]; if (T.rice < c) return 'เสบียงไม่พอ'; T.rice -= c; b.rs = { k, p: 0, c, d: q.time[T.up[k]] }; return null; },
  study(b, dt) { const r = b.rs; r.p += dt; if (r.p < r.d) return; b.rs = null; const U = this.teams[b.team].up; U[r.k] = Math.min(UPMAX, U[r.k] + 1); this.ev.push({ e: 'up', team: b.team, k: r.k, lv: U[r.k] }); },
  drop(b) { if (b.rs) { this.teams[b.team].rice += b.rs.c; b.rs = null; } },

  /* ---------- ขบวนทัพ ---------- */
  form(team, ids, f) {
    const us = [...new Set(ids)].map(i => this.ents.get(i)).filter(e => e && e.k === 'u' && e.team === team && e.type !== 'cart' && e.type !== 'scout' && !e.nav && !e.sam); for (const u of us) { u.fm = f; u.fa = 0; } if (!f || us.length < FMIN || us.some(u => u.tg || u.o.t === 'attack')) return; const id = us.map(u => u.id), m = us.find(u => (u.o.t === 'move' || u.o.t === 'amove') && u.o.gx != null);
    if (m) return this.order(team, id, { t: m.o.t, x: m.o.gx, z: m.o.gz, lay: 1, mch: 1 }); let x = 0, z = 0, a = 0, b = 0; for (const u of us) { x += u.x; z += u.z; a += Math.sin(u.yaw); b += Math.cos(u.yaw); } const l = Math.hypot(a, b); this.order(team, id, { t: 'amove', x: x / us.length, z: z / us.length, lay: 1, d: l < .01 ? [0, 1] : [a / l, b / l] });
  },
  formUp(us, o, dx, dz, rk) { // จัดตำแหน่งตามขบวน คืน false เมื่อกลุ่มนี้ไม่ได้ตั้งขบวน
    if (us.length < FMIN || us.some(u => u.nav || u.type === 'cart')) return false; const c = [0, 0, 0, 0]; for (const u of us) c[u.fm || 0]++; let f = 1; for (const k of [2, 3]) if (c[k] > c[f]) f = k; if (c[f] * 2 < us.length) return false; if (o.d) [dx, dz] = o.d; if (o.lay) return this.rankUp(us, o, f, dx, dz);
    const L = us.map(u => [u, Math.max(1.9, u.r * 2.2)]).sort((a, b) => rk(a[0]) - rk(b[0]) || a[0].id - b[0].id), P = f === 3 ? ring(L, u => rk(u) < 2) : rows(L, f), fwd = Math.atan2(dx, dz); let sp = 99, fr = 0; for (const u of us) { const s = this.su[u.team][u.type]; if (u.type !== 'cannon') sp = Math.min(sp, s.spd); } for (const [, a, b] of P) fr = Math.max(fr, Math.hypot(a, b));
    for (const [u, a, b] of P) { const X = -dz * a + dx * b, Z = dx * a + dz * b, [x, z] = this.free(o.x + X, o.z + Z, 0, u.team); u.fm = f; u.tg = 0; u.hx = null; u.stk = 0; u.o = { t: o.t, x, z, gx: o.x, gz: o.z, sp, fr: fr + 5, fy: f === 3 ? Math.atan2(X, Z) : fwd }; } return true;
  },
  cohere() { for (const u of this.ents.values()) { if (!u.fm || u.k !== 'u') continue; let n = 0; const R = 9 + u.r * 2; for (const o of this.near(u.x, u.z, R)) if (o.team === u.team && o.fm === u.fm && o.hp > 0 && Math.hypot(o.x - u.x, o.z - u.z) < R) n++; u.fa = n >= FMIN ? 1 : 0; } }, // นับตัวเองด้วย
  face(u, y) { u.yaw += turn(u.yaw, y) * .12; },
};
function rows(L, f) { // หน้ากระดาน 2-4 แถว หรือลิ่มที่แถวถัดไปกว้างขึ้น คืน [หน่วย, ข้าง, หน้า]
  const n = L.length, tot = L.reduce((a, q) => a + q[1], 0), W = tot / (n > 36 ? 4 : n > 14 ? 3 : 2) + .1, out = []; let i = 0, y = 0, k = 0; while (i < n) { const lim = f === 2 ? (2 * k + 1) * 2.1 : W; let w = 0, h = 0; const R = []; while (i < n && (!R.length || w + L[i][1] <= lim)) { R.push([L[i][0], w + L[i][1] / 2]); w += L[i][1]; h = Math.max(h, L[i][1]); i++; } for (const [u, a] of R) out.push([u, a - w / 2, -y]); y += h; k++; }
  const m = y / 2; for (const q of out) q[2] += m; return out;
}
function ring(L, mel) { // ทหารประชิดอยู่วงนอกหันหน้าออก พลยิงอยู่วงใน
  const T = Math.PI * 2, M = L.filter(q => mel(q[0])), G = L.filter(q => !mel(q[0])), all = [...M, ...G], sum = A => A.reduce((a, q) => a + q[1], 0); let R = Math.max(2.5, sum(M) / T); const fit = r => { const o = []; let i = 0; for (; i < all.length && r > .9; r -= 2.6) { const c = T * r, S = []; let w = 0; while (i < all.length && w + all[i][1] <= c + .01) { S.push(all[i]); w += all[i++][1]; } let a = 0; for (const [u, k] of S) { const t = (a + k / 2) / w * T; o.push([u, Math.sin(t) * r, Math.cos(t) * r]); a += k; } } return i < all.length ? null : o; };
  for (let k = 0; k < 80; k++, R += .8) { const o = fit(R); if (o) return o; } return rows(L, 1);
}

/* ---------- บอทกับระบบใหม่ ---------- */
export const TacAI = {
  // อัปเกรดเมื่อมีเสบียงเหลือจากการสร้างทัพ บอทง่ายอัปช้าและได้แค่ขั้นแรก
  upAI(bs, hold) {
    const S = this.S, s = this.s, i = this.i, T = S.teams[i], d = this.d, easy = d.act > 2, max = easy ? 1 : UPMAX; if (S.t < (easy ? 900 : d.h ? 150 : 240) || S.t < (s.ut || 0) || bs.filter(b => b.rs).length >= (d.h ? 2 : 1)) return; let g = 0, n = 0; for (const e of S.ents.values()) if (e.k === 'u' && e.team === i && e.type !== 'cart') { n++; if (gunp(S.su[i][e.type])) g++; }
    const U = T.up, want = ['cart', 'armor', 'blade', 'powder'].filter(k => U[k] < max && !S.upWhy(i, k)).sort((a, b) => w(a) - w(b)); function w(k) { return U[k] * 2 + (k === 'cart' ? (S.t < 700 ? -1 : 1.5) : k === 'powder' ? (g * 2 > n ? -.5 : 1) : k === 'blade' ? (g * 2 > n ? 1 : 0) : 0); }
    for (const k of want) { const b = bs.find(b => b.type === UPG[k].from && b.prog >= 1 && !b.rs); if (!b) continue; if (T.rice < UPG[k].cost[U[k]] + hold + (d.h ? 120 : 200)) return; S.upgrade(i, b.id, k); s.ut = S.t + (d.h ? 25 : 55); return; }
  },
  // เลือกขบวนตามทัพที่มี และแก้ทางขบวนที่มองเห็นข้าศึกใช้
  formAI(ids, def) {
    const S = this.S, d = this.d; if (d.act > 2) return; const us = ids.map(k => S.ents.get(k)).filter(u => u && !u.nav); if (us.length < FMIN) return; let g = 0, x = 0, z = 0; for (const u of us) { if (S.su[u.team][u.type].proj) g++; x += u.x; z += u.z; } x /= us.length; z /= us.length; let f = g * 2 > us.length ? 1 : 2;
    const c = [0, 0, 0, 0]; if (d.h) for (const e of S.ents.values()) if (e.k === 'u' && e.fa && S.foe(this.i, e.team) && Math.hypot(e.x - x, e.z - z) < 60 && S.seen(this.i, e)) c[e.fm]++; const m = c.indexOf(Math.max(...c)); if (c[m] >= FMIN) f = m === 1 ? 2 : m === 3 ? 1 : def ? 3 : 1; for (const u of us) { if (u.fm !== f) u.fa = 0; u.fm = f; }
  },
  // ทัพที่พร้อมแค่ไหนจึงบุก: บอทเก่งชอบบุกกลางคืน ทัพปืนรอฝนหยุด
  skyNeed(us) { const S = this.S; let k = 1; if (S.nt > .5 && this.d.h) k *= .8; if (S.rn > .5 && this.d.act < 2) { let g = 0; for (const u of us) if (gunp(S.su[u.team][u.type])) g++; if (g > us.length * .4) k *= 1.35; } return k; },
};
