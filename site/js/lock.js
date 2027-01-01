// เดินศึกหลายเครื่องพร้อมกัน: ส่งเฉพาะคำสั่ง ทุกเครื่องคำนวณศึกเอง รอบละ 3 จังหวะ (0.2 วินาที) ต้องมีคำสั่งของผู้เล่นทุกคนก่อนจึงเดินต่อ
// คนสร้างห้อง (seat 0) ส่งต่อคำสั่งของเพื่อนแต่ละคนให้คนอื่น บอทคิดเหมือนกันทุกเครื่องจึงไม่ต้องส่งอะไร
import { apply } from './cmds.js'; import { simSum, AI, DT } from './sim.js';
export const TICKS = 3, HASH = 15;
export class Lock {
  constructor({ S, me, humans = [0, 1], ep, send, lag, report, bad, late, left }) { Object.assign(this, { S, me, ep, send, lag, report, bad, late, left }); this.humans = [...humans].sort((a, b) => a - b); this.turn = 0; this.i = 0; this.sent = 0; this.q = []; this.mine = new Map(); this.peer = new Map(this.humans.filter(k => k !== me).map(k => [k, { q: new Map(), top: -1, lead: 1, drop: Infinity }])); this.sums = new Map(); this.psum = []; this.more = 0; this.waited = 0; this.flush(); }
  cmd(c) { if (this.q.length < 60) this.q.push(c); }
  get delay() { return Math.max(1, Math.min(8, Math.ceil((this.lag() * .65 + 70) / 200) + Math.ceil(this.more))); } // ส่งคำสั่งล่วงหน้ากี่รอบ ตามความหน่วงจริง
  flush() { const d = this.delay; while (this.sent <= this.turn + d) { const c = JSON.stringify(this.q); this.q = []; const m = { c: 't', ep: this.ep, n: this.sent, d }; if (c !== '[]') m.q = c; if (this.sum) { m.h = this.sum; this.sum = null; } this.mine.set(this.sent++, c); this.send(m); } }
  recv(m, k = this.me ? 0 : 1) { // คำสั่งหนึ่งรอบของผู้เล่น k คืน true ถ้าใช้ได้และควรส่งต่อ
    const p = this.peer.get(k); if (!p || m.ep !== this.ep || !Number.isInteger(m.n) || m.n < this.turn || m.n > this.turn + 200 || m.n >= p.drop) return false; p.q.set(m.n, typeof m.q === 'string' ? m.q : '[]'); p.top = Math.max(p.top, m.n); p.lead = Math.max(1, Math.min(8, m.d | 0)); if (Array.isArray(m.h)) { this.psum.push(m.h); this.cmp(); } return true; }
  cmp() { this.psum = this.psum.filter(([n, h]) => { if (!this.sums.has(n)) return n > this.turn - 200; if (this.sums.get(n) !== h) this.bad(n); return false; }); for (const n of this.sums.keys()) if (n < this.turn - 200) this.sums.delete(n); }
  get behind() { let b = Infinity; for (const p of this.peer.values()) if (p.drop > p.top + 1) b = Math.min(b, p.top - p.lead); return b === Infinity ? 0 : b - this.turn; } // ตามหลังเพื่อนกี่รอบ
  get missing() { return [...this.peer].filter(([, p]) => this.turn < p.drop && !p.q.has(this.turn)).map(([k]) => k); } // กำลังรอใคร
  leave(k, n) { // ผู้เล่น k ไม่อยู่แล้ว ตั้งแต่รอบ n บอทคุมแทน คนสร้างห้องเป็นคนกำหนดรอบ คืนเลขรอบ
    const p = this.peer.get(k); if (!p || p.drop < Infinity) return null; p.drop = Math.max(this.turn, Number.isInteger(n) ? n : p.top + 1); return p.drop; }
  step() { // เดินหนึ่งจังหวะ คืน false เมื่อต้องรอเพื่อน
    if (this.i === 0) { const t = this.turn, w = this.missing; if (w.length) { this.slow = w; return false; } if (this.waited > .12 && this.waited < 4) for (const k of this.slow || []) this.late(k); this.waited = 0; this.more = Math.max(0, this.more - .004);
      for (const k of this.humans) { const p = this.peer.get(k); if (p && t >= p.drop) { if (!p.bot) { p.bot = 1; p.q.clear(); new AI(this.S, k, 'normal'); this.left?.(k); } continue; } const a = p ? this.parse(p.q.get(t)) : JSON.parse(this.mine.get(t)); (p ? p.q : this.mine).delete(t); for (const c of a) { let r = null; try { r = apply(this.S, k, c); } catch (e) { console.error(e); } if (k === this.me) this.report(c, r); } }
      if (t % HASH === 0) { const h = simSum(this.S); this.sums.set(t, h); this.sum = [t, h]; this.cmp(); } this.turn++; this.flush(); }
    this.S.step(); this.S.think(DT); this.i = (this.i + 1) % TICKS; return true;
  }
  parse(s) { try { const a = JSON.parse(s); return Array.isArray(a) ? a.slice(0, 60) : []; } catch { return []; } }
}
