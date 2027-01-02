// แมวเซาและหน่วยสอดแนมของทุกอาณาจักร: พรางตัวเข้าไปเปิดแผนที่ในเขตข้าศึก ปีนกำแพงได้ ไม่ใช่หน่วยรบหลัก
// u.sp[ทีม] = เวลาที่ทีมนั้นยังเห็นอยู่ (แยกตามทีม ศึกหลายฝ่ายฝ่ายหนึ่งเห็นไม่ได้แปลว่าอีกฝ่ายเห็น)  u.hid = ไม่มีข้าศึกฝ่ายไหนเห็น  u.cl = กำลังปีนกำแพง   กติกาล้วน ใช้ Math จาก dmath
import { Math } from './dmath.js'; import { H, N, CELL } from './world.js';
export const SCOUT = { max: 3, show: 4, climb: 2.6, dim: .65, tick: 6 }; // มีได้ฝ่ายละกี่คน เห็นแล้วเห็นต่ออีกกี่วินาที ใช้เวลาปีนกำแพง และระยะที่ถูกเห็นเมื่ออยู่ในป่า กลางคืน หรือหยุดนิ่ง
const isS = e => e.type === 'scout', FAR = 15;
export const spotR = e => e.k === 'b' ? e.prog < 1 ? 0 : e.type === 'tower' ? FAR : e.type === 'hq' || e.type === 'gate' ? 10 : 0 : e.hp <= 0 || e.type === 'cart' ? 0 : isS(e) ? 14 : e.type === 'horse' || e.type === 'general' ? 10 : 6; // ใครเห็นแมวเซาได้จากระยะเท่าไร
export const Scout = {
  hush(u) { return this.woods(u.x, u.z) || this.nt > .5 || (u.mvd || 0) < .01 && !u.cl ? SCOUT.dim : 1; }, // ตัวคูณระยะที่ถูกเห็น
  reveal(u, side) { const o = u.sp ??= {}, was = (o[side] || 0) > this.t; o[side] = this.t + SCOUT.show; u.hid = false; if (!was) this.ev.push({ e: 'spot', team: u.team, by: side, id: u.id, x: u.x, z: u.z }); },
  spot(u) { // ทุก 6 จังหวะ: ใครอยู่ใกล้พอจะเห็น
    const k = this.hush(u), me = this.side[u.team], got = new Set(), look = e => { const s = this.side[e.team]; if (s === me || got.has(s) || e.hp <= 0) return; const r = spotR(e) * k; if (r && this.dist(u, e) < r) got.add(s); };
    for (const e of this.near(u.x, u.z, FAR)) look(e); for (const e of this.ents.values()) if (e.k === 'b') look(e); for (const s of got) this.reveal(u, s); u.hid = !this.caughtBy(u);
  },
  caughtBy(u) { for (const s in u.sp || {}) if (u.sp[s] > this.t) return true; return false; },
  loud(u) { for (const s of new Set(this.side)) if (s !== this.side[u.team]) this.reveal(u, s); }, // ลงมือแทงแล้วทุกฝ่ายเห็น
  scouts(team) { let n = 0; for (const e of this.ents.values()) if (e.team === team) n += e.k === 'b' ? e.q ? e.q.filter(t => t === 'scout').length : 0 : isS(e) ? 1 : 0; return n; },
  // กำแพงปิดทางหมด: ปีนข้ามช่องกำแพงที่อยู่ตรงหน้าแทนการพัง D คือแผนที่ทิศทางที่ถือว่ากำแพงเดินผ่านได้
  climb(u, D, i, j) {
    let w = 0, a0 = 0, b0 = 0; const far = c => Math.hypot((c % N + .5) * CELL - H - u.x, (Math.floor(c / N) + .5) * CELL - H - u.z); for (let k = 0; k < 9; k++) { let b = D[j * N + i], a = 0, e = 0; for (let x = -1; x <= 1; x++) for (let y = -1; y <= 1; y++) { const X = i + x, Y = j + y; if ((!x && !y) || X < 0 || Y < 0 || X >= N || Y >= N || (x && y && (D[j * N + X] >= 1e9 || D[Y * N + i] >= 1e9))) continue; if (D[Y * N + X] < b) { b = D[Y * N + X]; a = x; e = y; } } if (!a && !e) return; i += a; j += e;
      const X = (i + .5) * CELL - H, Z = (j + .5) * CELL - H; if (this.wl[j * N + i] && !this.pass(this.wl[j * N + i], u.team)) { b0 = far(j * N + i); if (!w) a0 = b0; w = 1; } else if (!w && k > 0) return; else if (w && !this.blocked(X, Z, 0, u.team)) { const L = Math.hypot(X - u.x, Z - u.z) || 1; u.cl = { x: u.x, z: u.z, X, Z, t: this.t, a: Math.max(0, (a0 - 1.5) / L), b: Math.min(1, (b0 + 1.5) / L) }; return; } }
  },
  // เดินถึงกำแพง ปีนขึ้น ข้าม แล้วไต่ลง
  climbing(u) { const c = u.cl, k = (this.t - c.t) / SCOUT.climb; u.px = u.x; u.pz = u.z; u.mvd = 0; u.stk = 0; u.yaw = Math.atan2(c.X - c.x, c.Z - c.z); if (k < 1) { const q = k < .12 ? c.a * k / .12 : k < .42 ? c.a : k < .62 ? c.a + (c.b - c.a) * (k - .42) / .2 : k < .9 ? c.b : c.b + (1 - c.b) * (k - .9) / .1; u.x = c.x + (c.X - c.x) * q; u.z = c.z + (c.Z - c.z) * q; return; } u.cl = null; [u.x, u.z] = this.blocked(c.X, c.Z, 0, u.team) ? this.free(c.X, c.Z, 0, u.team) : [c.X, c.Z]; },
  climbY(u) { if (!u.cl) return 0; const k = Math.max(0, Math.min(1, (this.t - u.cl.t) / SCOUT.climb)); return 4 * (k < .12 ? 0 : k < .42 ? (k - .12) / .3 : k < .62 ? 1 : k < .9 ? 1 - (k - .62) / .28 : 0); }, // ความสูงตอนปีน ใช้วาดภาพ
};
// บอท: ระดับง่ายไม่ใช้ ระดับอื่นมีทีละคน เดินดูจุดยุทธศาสตร์กับรอบเมืองข้าศึก ถูกเห็นแล้วถอย
const SPY = { normal: 330, hard: 240, brutal: 180 };
export const ScoutAI = {
  spy(bs, us, army, hq) {
    const S = this.S, s = this.s, i = this.i, t0 = SPY[this.dn]; if (!t0 || S.sc || S.t < t0) return; const L = us.filter(isS);
    if (!L.length) { if (army.length < 6 || S.t < (s.spt || 0) || S.scouts(i) || S.teams[i].rice < S.su[i].scout.cost + 150) return; const b = bs.find(b => b.type === 'barracks' && b.prog >= 1 && b.q.length < 2); if (b && !S.train(i, b.id, 'scout')) s.spt = S.t + 150; return; }
    for (const u of L) { if (u.cl) continue; if (!u.hid && S.caughtBy(u)) { if (S.t < (s.spr || 0)) continue; s.spr = S.t + 9; S.order(i, [u.id], { t: 'move', x: hq.x - Math.sign(hq.x) * 16, z: hq.z - Math.sign(hq.z) * 16 }); continue; } if (u.o.t !== 'idle' || S.t < (s.spr || 0)) continue;
      const f = S.base[this.rival()], P = S.cities.filter(c => c.key).map(c => [c.x, c.z]); if (f) for (let k = 0; k < 2; k++) { const a = S.rnd() * 6.283, r = 20 + S.rnd() * 20; P.push([f.x + Math.cos(a) * r, f.z + Math.sin(a) * r]); } if (!P.length) continue; const p = P[S.rnd() * P.length | 0], m = H - 6, q = S.free(Math.max(-m, Math.min(m, p[0])), Math.max(-m, Math.min(m, p[1])), 0, i); S.order(i, [u.id], { t: 'move', x: q[0], z: q[1] }); }
  },
};
