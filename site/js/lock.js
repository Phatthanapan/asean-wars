// เดินศึกสองเครื่องพร้อมกัน: ส่งเฉพาะคำสั่ง ทุกเครื่องคำนวณศึกเอง รอบละ 3 จังหวะ (0.2 วินาที) ต้องมีคำสั่งของทั้งสองฝ่ายก่อนจึงเดินต่อ
import { apply } from './cmds.js'; import { simSum } from './sim.js';
export const TICKS = 3, HASH = 15;
export class Lock {
  constructor({ S, me, ep, send, lag, report, bad, late }) { Object.assign(this, { S, me, ep, send, lag, report, bad, late }); this.turn = 0; this.i = 0; this.sent = 0; this.q = []; this.mine = new Map(); this.peer = new Map(); this.top = -1; this.lead = 1; this.sums = new Map(); this.psum = new Map(); this.more = 0; this.wait = 0; this.waited = 0; this.flush(); }
  cmd(c) { if (this.q.length < 60) this.q.push(c); }
  get delay() { return Math.max(1, Math.min(8, Math.ceil((this.lag() * .65 + 70) / 200) + Math.ceil(this.more))); } // ส่งคำสั่งล่วงหน้ากี่รอบ ตามความหน่วงจริง
  flush() { const d = this.delay; while (this.sent <= this.turn + d) { const c = JSON.stringify(this.q); this.q = []; const m = { c: 't', ep: this.ep, n: this.sent, d }; if (c !== '[]') m.q = c; if (this.sum) { m.h = this.sum; this.sum = null; } this.mine.set(this.sent++, c); this.send(m); } }
  recv(m) { // คำสั่งหนึ่งรอบจากเพื่อน
    if (m.ep !== this.ep || !Number.isInteger(m.n) || m.n < this.turn || m.n > this.turn + 200) return; this.peer.set(m.n, typeof m.q === 'string' ? m.q : '[]'); this.top = Math.max(this.top, m.n); this.lead = Math.max(1, Math.min(8, m.d | 0)); if (Array.isArray(m.h)) { this.psum.set(m.h[0], m.h[1]); this.cmp(m.h[0]); } }
  cmp(n) { if (this.sums.has(n) && this.psum.has(n)) { const ok = this.sums.get(n) === this.psum.get(n); this.sums.delete(n); this.psum.delete(n); if (!ok) this.bad(n); } }
  get behind() { return this.top - this.turn - this.lead; } // ตามหลังเพื่อนกี่รอบ
  step() { // เดินหนึ่งจังหวะ คืน false เมื่อต้องรอเพื่อน
    if (this.i === 0) { const t = this.turn; if (!this.peer.has(t)) return false; if (this.waited > .12 && this.waited < 4) this.late(); this.waited = 0; this.more = Math.max(0, this.more - .004);
      const a = JSON.parse(this.mine.get(t)), b = this.parse(this.peer.get(t)); this.mine.delete(t); this.peer.delete(t); for (const k of [0, 1]) for (const c of k === this.me ? a : b) { let r = null; try { r = apply(this.S, k, c); } catch (e) { console.error(e); } if (k === this.me) this.report(c, r); }
      if (t % HASH === 0) { const h = simSum(this.S); this.sums.set(t, h); this.sum = [t, h]; this.cmp(t); } this.turn++; this.flush(); }
    this.S.step(); this.i = (this.i + 1) % TICKS; return true;
  }
  parse(s) { try { const a = JSON.parse(s); return Array.isArray(a) ? a.slice(0, 60) : []; } catch { return []; } }
}
