// ทัพพันธมิตรที่เรียกมาช่วยในศึกพิชิตโลก เป็นผู้เล่นอีกช่องหนึ่งใน teams ที่อยู่ทีมเดียวกับเรา แต่ไม่มีเมือง ไม่มีเสบียง และไม่นับว่าแพ้หรือชนะ
// T.aid = { of: ใครเรียก, m: 'hit' ยึดจุดแล้วบุกเอง (ค่าเริ่มต้น ช่วยผู้เล่นช้าได้มากกว่า วัดด้วย AID=300 ของ test/novice.mjs) หรือ 'with' ตามแม่ทัพเรา, at: เวลาที่มาถึง }   กติกาล้วน ใช้ Math จาก dmath
import { Math } from './dmath.js'; import { H, N, CELL } from './world.js';
export const AID = { from: 120, wait: 20, army: [['general', 1], ['elephant', 2], ['horse', 3], ['spear', 5], ['sword', 6], ['bow', 5]] }; // เรียกได้ตั้งแต่วินาทีที่ ใช้เวลาเดินทาง และกำลังพล
export const AIDN = AID.army.reduce((a, q) => a + q[1], 0);
const cell = (x, z) => Math.floor((z + H) / CELL) * N + Math.floor((x + H) / CELL);
export const Aid = {
  aidIx() { return this.teams.findIndex(T => T.aid); },
  aidWhy(team, f) { const L = this.opt.camp?.aid; if (!Array.isArray(L) || !L.includes(f) || this.sc || this.opt.mp) return 'ไม่มีพันธมิตรที่เรียกได้'; if (this.peace) return 'สงบศึกแล้ว เรียกได้อีกครั้งในศึกหน้า'; if (this.aidIx() >= 0) return 'เรียกพันธมิตรได้ศึกละหนึ่งอาณาจักร'; if (this.teams.some(T => T.fac === f)) return 'เรียกอาณาจักรนี้ไม่ได้'; if (this.t < AID.from) return `ม้าเร็วยังไม่พร้อม รออีก ${Math.ceil(AID.from - this.t)} วินาที`; return null; },
  aidCall(team, f) {
    const r = this.aidWhy(team, f); if (r) return r; const O = this.teams[team], b = this.base[team]; this.opt.facs = [...this.opt.facs, f]; this.side = [...this.side, this.side[team]]; this.base.push({ ...b });
    this.teams.push({ fac: f, rice: 0, pop: 0, cap: 0, inc: 0, vis: O.vis, exp: O.exp, kills: 0, lost: 0, made: 0, gath: 0, gen: { lv: Math.min(3, O.gen.lv), xp: 0, cd: {} }, gid: 0, up: { ...O.up }, aid: { of: team, m: 'hit', at: this.t + AID.wait } }); this._su = this._sb = null; this.ff.clear(); this.ev.push({ e: 'aid', s: 'call', team: this.teams.length - 1 }); return null;
  },
  aidMode(team, m) { const i = this.aidIx(), A = this.teams[i]?.aid; if (!A || A.of !== team || !['with', 'hit'].includes(m)) return 'ไม่มีทัพพันธมิตรในสนามรบ'; A.m = m; A.nx = 0; A.p = null; return null; },
  aidGate(team) { // ขอบแผนที่ที่เดินถึงเมืองเราได้และใกล้ที่สุด ถ้าเป็นเกาะให้ขึ้นฝั่งข้างเมือง
    const b = this.base[team], q = this.free(b.x + 14 * b.sx, b.z, 0, team), D = this.field(cell(...q), 0, 0, team); let best = null, bd = 1e9; for (let c = 0; c < N * N; c++) { const x = (c % N + .5) * CELL - H, z = (Math.floor(c / N) + .5) * CELL - H, e = Math.max(Math.abs(x), Math.abs(z)); if (e < H - 14 || e > H - 8 || this.bb[c] || D[c] >= bd) continue; bd = D[c]; best = [x, z]; } return bd < 1e9 ? best : q;
  },
  aidStep() { // ทุกวินาที
    const i = this.aidIx(); if (i < 0) return; const T = this.teams[i], A = T.aid; if (A.end) return;
    if (!A.in) { if (this.t < A.at) return; A.in = 1; const [x, z] = this.aidGate(A.of), d = Math.hypot(x, z) || 1, fx = -x / d, fz = -z / d; let k = 0; for (const [t, n] of AID.army) for (let j = 0; j < n; j++, k++) { const a = (k % 6 - 2.5) * 3.2, r = Math.floor(k / 6) * 3.4, e = this.addU(t, i, x - fz * a + fx * r, z + fx * a + fz * r); e.yaw = Math.atan2(fx, fz); } T.made = k; this.count(); this.ev.push({ e: 'aid', s: 'in', team: i, x, z }); }
    const L = []; for (const e of this.ents.values()) if (e.team === i && e.hp > 0 && !e.du) L.push(e); if (!L.length) { A.end = 1; this.ev.push({ e: 'aid', s: 'end', team: i }); return; } if (this.t < (A.nx || 0)) return; A.nx = this.t + 2;
    let mx = 0, mz = 0; for (const e of L) { mx += e.x; mz += e.z; } mx /= L.length; mz /= L.length; const O = this.teams[A.of], al = O.alarm, g = this.gen(A.of), home = this.base[A.of], near = p => Math.hypot(p.x - mx, p.z - mz), idle = L.filter(e => e.o.t === 'idle' && !e.tg); let p = null, gap = 12;
    if (al && al.b && this.t - al.t < 6 && (A.m === 'with' || near(al) < 50)) p = al; else if (A.m === 'with') { p = g || { x: home.x + home.sx * 18, z: home.z + home.sz * 4 }; gap = 16; }
    else { let bd = 1e9; for (const c of this.cities) if (c.key && !this.ally(c.own, i)) { const d = near(c) - 30; if (d < bd) { bd = d; p = c; } } for (const e of this.ents.values()) if (e.k === 'b' && this.foe(e.team, i) && e.type !== 'wall' && e.type !== 'gate') { const d = near(e) - (e.type === 'hq' ? 12 : 0); if (d < bd) { bd = d; p = e; } } gap = 9; }
    if (!p) return; const moved = !A.p || Math.hypot(A.p[0] - p.x, A.p[1] - p.z) > gap; if (!moved && !(idle.length * 2 > L.length && near(p) > gap + 4)) return; A.p = [p.x, p.z]; const q = this.free(p.x, p.z, 0, i); this.order(i, L.filter(e => !e.tg || A.m === 'with' && Math.hypot(e.x - p.x, e.z - p.z) > 45).map(e => e.id), { t: 'amove', x: q[0], z: q[1] });
  },
};
