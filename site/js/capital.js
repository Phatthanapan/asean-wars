// ศึกเมืองหลวงในโหมดพิชิตโลก: กำแพงวังชั้นใน ทหารรักษาวัง และกษัตริย์ข้าศึกคุมทัพเอง (กติกาล้วน ไม่ยุ่งกับการวาดภาพ)
// camp.cap = { n: เมืองหลวงที่ตี, d: ระดับ, lv: อำนาจกษัตริย์ } มาจาก setup() ใน camp.js  camp.pal = 1 เมื่อเมืองที่เราใช้ตั้งทัพคือเมืองหลวงที่ยึดมาได้ วังชั้นในจึงยังอยู่
// อาคารวังชั้นในติด e.pal ไม่นับเป็นของที่ผู้เล่นสร้าง  ทหารรักษาวังติด e.pg ไม่นับไพร่พลและไม่ออกบุกกับทัพบอท
// สถานะอยู่ใน teams[].king ซึ่งเซฟอยู่แล้ว: ph 1 กำแพงนอกแตก, pin 1 ถึงวังชั้นใน, sg 1 ถูกตัดเสบียง, rt 1 เคยถอยเข้าวังแล้ว, ld นำทัพออกบุกล่าสุดเมื่อ, out เคยออกศึก, dead ล้มแล้ว
import { Math } from './dmath.js'; import { MAP } from './world.js'; import { cheb } from './city.js'; import { rookie } from './lords.js';
export const PAL = 24, PTOW = [[17, 17], [-17, 17], [17, -17], [-17, -17]]; // ครึ่งด้านของกำแพงวัง และหอรบมุมวัง
// gd = ทหารรักษาวัง tw = หอรบมุมวัง hp = พลังชีวิตทหารรักษาวัง lead = กษัตริย์นำทัพออกบุกได้ตั้งแต่วินาทีที่ (0 ไม่ออก) ตั้งจาก CAPS=1 ของ test/novice.mjs
export const GUARD = {
  easy: { gd: [['sword', 6], ['bow', 3]], tw: 0, hp: 1, lead: 0 },
  normal: { gd: [['sword', 8], ['bow', 4]], tw: 2, hp: 1.15, lead: 780 },
  hard: { gd: [['sword', 12], ['bow', 6]], tw: 4, hp: 1.3, lead: 600 },
  brutal: { gd: [['sword', 16], ['bow', 8]], tw: 4, hp: 1.4, lead: 480 },
};
export const guards = d => (GUARD[d] || GUARD.normal).gd.reduce((a, q) => a + q[1], 0);
const far = (a, b) => Math.hypot(a.x - b.x, a.z - b.z), fighter = e => e.k === 'u' && e.type !== 'cart' && e.type !== 'scout';
export const Capital = {
  capTm() { return this.side.findIndex((_, i) => this.foe(i, 0)); }, // ช่องของเจ้าของเมืองหลวง
  capD() { return GUARD[this.cap.d] || GUARD.normal; },
  palace(i, tw) { // กำแพงวังและหอรบ ประตูตรงกับถนนหลวงสี่ทิศ
    const b = this.base[i], id0 = this.id, L = [], R = PAL; for (let k = -R; k <= R; k += 4) { if (Math.abs(k) <= 4) continue; L.push([b.x + k, b.z - R], [b.x + k, b.z + R]); if (Math.abs(k) < R) L.push([b.x - R, b.z + k], [b.x + R, b.z + k]); }
    this.wallUp(i, this.plan(i, L, [[b.x, b.z - R, 0], [b.x, b.z + R, 0], [b.x - R, b.z, Math.PI / 2], [b.x + R, b.z, Math.PI / 2]], 1), { free: 1 });
    for (const [u, v] of PTOW.slice(0, tw)) { const x = b.x + u * b.sx, z = b.z + v * b.sz; if (this.cells('tower', x, z).every(c => c >= 0 && (!this.bb[c] || this.bb[c] === -2))) this.addB('tower', i, x, z, 0, 1); }
    for (const e of this.ents.values()) if (e.id >= id0 && e.k === 'b') e.pal = 1;
  },
  capStart(c) {
    if (!MAP.big) return; if (c.pal) this.palace(0, 0); if (!this.cap) return; const t = this.capTm(), b = this.base[t], D = this.capD(); this.palace(t, D.tw);
    this.teams[t].king = { ...rookie(Math.max(1, Math.min(5, this.cap.lv || 1))), k: 1, home: 1, hp: 1, ph: 0 }; // เริ่มในวัง ออกมาเมื่อเมืองถูกบุกหรือเมื่อนำทัพเอง
    let k = 0; for (const [ty, n] of D.gd) for (let j = 0; j < n; j++, k++) { const g = k % 4, a = (k / 4 | 0) * 2.2, s = (k / 4 | 0) % 2 ? 1 : -1, q = ty === 'bow' ? 15 : 19, w = s * (3.2 + (a % 6.6)), [u, v] = [[q, w], [w, q], [-q, w], [w, -q]][g], e = this.addU(ty, t, b.x + u * b.sx, b.z + v * b.sz); e.pg = 1; e.hp = e.mhp = Math.round(e.mhp * D.hp); e.yaw = Math.atan2(u * b.sx, v * b.sz); }
  },
  capIn(r) { const b = this.base[this.capTm()]; let n = 0; for (const e of this.ents.values()) if (fighter(e) && !this.foe(e.team, 0) && cheb(b, e.x, e.z) < r) n++; return n; }, // ทหารฝ่ายเราที่อยู่ในเขตเมือง
  capStarve(w) { // คุมจุดครบแต้มไม่ได้ทำให้เมืองหลวงแตก แต่ตัดเสบียงได้ ทหารรักษาวังครึ่งหนึ่งวางอาวุธ
    if (!this.cap || w !== this.side[0]) return false; const t = this.capTm(), K = this.teams[t].king; if (!K || K.sg) return true; K.sg = 1; this.teams[t].rice = 0; let k = 0, n = 0;
    for (const e of [...this.ents.values()]) if (e.pg && e.team === t && k++ % 2) { this.ents.delete(e.id); this.ev.push({ e: 'rm', id: e.id }); n++; } this.ev.push({ e: 'cap', s: 'sg', n }); return true;
  },
  capLead(ai) { // กษัตริย์นำคลื่นบุกเอง
    if (!this.cap || ai.i !== this.capTm()) return; const D = this.capD(), K = this.teams[ai.i].king; if (!D.lead || this.t < D.lead || !K || K.dead || !K.home || (K.hp ?? 1) < .8 || K.ph || this.t - (K.ld ?? -999) < 300 || this.kingOut(ai.i)) return; K.ld = this.t; K.out = 1; ai.s.atk.push(K.id); this.ev.push({ e: 'cap', s: 'lead' });
  },
  capStep() { // ทุกวินาที
    if (!this.cap || this.over || this.peace) return; const t = this.capTm(), T = this.teams[t], K = T.king, h = this.hqOf(t), b = this.base[t]; if (!K || !h || T.out) return; const n = this.capIn(56), m = this.capIn(30), say = (s, o) => this.ev.push({ e: 'cap', s, ...o }); if (K.sg) T.rice = Math.max(0, T.rice - 7);
    if (!K.ph && (n >= 3 || h.hp < h.mhp * .97)) { K.ph = 1; say('in'); } if (K.ph && !K.pin && m >= 2) { K.pin = 1; say('pal'); } if (K.dead) return; const g = this.gen(t, 3), A = this.ais?.[t]?.s.atk;
    if (!g && !K.home) { K.dead = 1; for (const e of this.ents.values()) if (e.k === 'u' && e.team === t && e.type !== 'cart') e.mu = this.t + 40; say('kdie'); return; }
    if (K.home) { if (K.ph && (n || h.hp < h.mhp * .5) && ((K.hp ?? 1) > .6 || h.hp < h.mhp * .5) && !this.kingOut(t)) { K.out = 1; const e = this.gen(t, 3); say('out', { x: e.x, z: e.z }); } return; }
    if (g.du || K.way) return; if (g.hp < g.mhp * .3 && !K.rt && h.hp > h.mhp * .5) { K.rt = 1; if (A?.includes(g.id)) this.ais[t].s.atk = A.filter(i => i !== g.id); this.kingIn(t); say('back'); return; }
    let f = null, fd = 1e9, c = 0; for (const e of this.ents.values()) { if (!fighter(e) || this.foe(e.team, 0) || !this.seen(t, e)) continue; const d = far(e, g); if (d < 22) c++; if (cheb(b, e.x, e.z) < 56 && d < fd) { fd = d; f = e; } } if (c > 3 && (K.cd.drum || 0) <= this.t) this.cast(t, 'drum', 0, 0, 3);
    if (A?.includes(g.id) || g.tg || g.o.t !== 'idle') return; if (f) this.order(t, [g.id], { t: 'amove', x: f.x, z: f.z }); else if (this.dist(g, h) > 12) { const [x, z] = this.kingGate(h); this.order(t, [g.id], { t: 'amove', x, z }); }
  },
};
