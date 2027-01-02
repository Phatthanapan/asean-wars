// แม่ทัพหลายคนในทัพเดียว: แม่ทัพหลัก แม่ทัพรองสองคน และกษัตริย์ (เฉพาะโหมดพิชิตโลก) กติกาล้วน ใช้ Math จาก dmath
// ช่อง gs: 0 แม่ทัพหลัก (teams[].gen กับ gid) 1 และ 2 แม่ทัพรอง (teams[].subs) 3 กษัตริย์ (teams[].king) หน่วยในสนามเก็บช่องไว้ใน e.gs ไม่มีแปลว่า 0
// { lv ยศ, xp แต้มรบ, cd สกิลที่พักอยู่, id หน่วยในสนาม } กษัตริย์มี k: 1 ไม่เก็บแต้ม อำนาจมาจากจำนวนเมืองที่ครอง ดู king.js
import { Math } from './dmath.js'; import { stat } from './data.js';
export const rookie = (lv = 1, xp = 0) => ({ lv, xp, cd: {}, id: 0 });
const far = (a, b) => Math.hypot(a.x - b.x, a.z - b.z);
export const Lords = {
  G(team, s = 0) { const T = this.teams[team]; return s ? s === 3 ? T.king : T.subs?.[s - 1] : T.gen; },
  gen(team, s = 0) { const e = this.ents.get(s ? this.G(team, s)?.id : this.teams[team].gid); return e && e.hp > 0 ? e : null; },
  lords(team, all = 1) { const o = []; for (let s = 0; s < (all ? 4 : 3); s++) { const e = this.gen(team, s); if (e) o.push(e); } return o; }, // ที่ยังอยู่ในสนาม all = 0 ไม่รวมกษัตริย์
  lordSt(t, m) { m.lord = stat(t.fac, 'general'); m.king = { ...m.lord, hp: Math.round(m.lord.hp * 1.25) }; return m; },
  lordSlot(team) { const n = this.teams[team].subs?.length || 0; for (let s = 0; s <= n; s++) if (!this.gen(team, s)) return s; return 0; }, // ช่องว่างแรก แม่ทัพหลักมาก่อน
  lordFull(team, b) { return this.lords(team, 0).length + b.q.filter(t => t === 'general').length > (this.teams[team].subs?.length || 0); },
  // แต้มรบเมื่อข้าศึกล้ม: คนที่ลงดาบได้ครึ่งเท่าเพิ่ม ไม่อย่างนั้นคนที่ใกล้ที่สุดได้เต็ม แม่ทัพคนอื่นที่อยู่ใกล้ได้ครึ่งหนึ่ง
  credit(by, t, n) { const L = this.lords(by.team, 0); let a = L.find(g => g.id === by.id), k = 1; if (a) k = 1.5; else { let bd = 32; for (const g of L) { const d = far(g, t); if (d < bd) { bd = d; a = g; } } } if (!a) return; this.gainXp(by.team, n * k, a.gs); for (const g of L) if (g !== a && far(g, t) < 32) this.gainXp(by.team, n * .5, g.gs); },
  subsNear(team, c, n) { for (const g of this.lords(team, 0)) if (g.gs && far(g, c) < 30) this.gainXp(team, n, g.gs); },
  lordSec(i) { // ทุกวินาที: กำลังใจของทหารรอบแม่ทัพใช้คนที่ยศสูงสุด ไม่บวกกัน
    const L = this.lords(i), P = L.map(g => 1 + .04 * this.G(i, g.gs).lv); for (const e of this.ents.values()) if (e.k === 'u' && e.team === i) { let m = 1; for (let j = 0; j < L.length; j++) if (P[j] > m && far(e, L[j]) < 20) m = P[j]; e.am = m; if (e.mu > this.t || e.rt > this.t) for (const g of L) if (g.gs === 3 && far(e, g) < 24) e.mu = e.rt = 0; } // ทหารรอบกษัตริย์ไม่เสียขวัญ
    for (const g of L) { if (g.hp < g.mhp && this.t - g.hit > 6) g.hp = Math.min(g.mhp, g.hp + g.mhp * .006); this.retinue(i, g); }
  },
  lordBonus(c) { // แม่ทัพรองและกษัตริย์จากโหมดพิชิตโลก คนที่เคยเกณฑ์แล้วมาพร้อมทัพทุกศึก
    (c.sub || []).forEach((L, i) => L.forEach((q, k) => { const T = this.teams[i], b = this.base[i]; if (!T?.subs?.[k]) return; T.subs[k] = rookie(Math.max(1, Math.min(5, q.lv)), Math.max(q.xp || 0, 0)); if (q.on) this.addU('general', i, b.x + (19 + k * 4) * b.sx, b.z - (12 - k * 7) * b.sz, k + 1); }));
    if (c.king) { const b = this.base[0]; this.teams[0].king = { ...rookie(Math.max(1, Math.min(5, c.king.lv))), k: 1 }; this.addU('general', 0, b.x + 21 * b.sx, b.z - 2 * b.sz, 3); }
  },
};
