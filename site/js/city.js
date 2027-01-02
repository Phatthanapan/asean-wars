// ผังเมืองใหญ่ของโหมดพิชิตโลก (แผนที่ลงท้าย @2c): กำแพง คูเมือง ถนน อาคารตั้งต้น และบ้านเรือนที่เป็นฉาก
// พิกัดในผัง (u, v) วัดจากวัง ด้านบวกหันเข้ากลางสนาม ทั้งสองฝ่ายได้ผังเดียวกันแบบกลับด้าน ใช้ในกติกา จึงห้ามใช้ Math ของเบราว์เซอร์
import { Math } from './dmath.js';
export const HALF = 60, MOAT = 68, LAND = 82; // ครึ่งด้านของกำแพง แนวกลางคูเมือง และขอบพื้นที่ที่ปรับให้ราบ
export const cheb = (b, x, z) => Math.max(Math.abs(x - b.x), Math.abs(z - b.z));
const ss = (a, b, x) => { x = Math.min(1, Math.max(0, (x - a) / (b - a))); return x * x * (3 - 2 * x); };
const lane = (b, x, z) => Math.min(Math.abs(x - b.x), Math.abs(z - b.z)); // ระยะจากถนนหลวงที่ตัดผ่านประตู
export const moatD = (bs, x, z) => { let m = 1e9; for (const b of bs) { const q = cheb(b, x, z); if (q < 84 && q > 50) m = Math.min(m, 3 + Math.abs(q - MOAT) * 2.3 + 22 * (1 - ss(4.6, 7.6, lane(b, x, z)))); } return m; }; // คูตื้นลุยข้ามได้ หน้าประตูเป็นทางดิน
export const inMoat = (bs, x, z) => bs.some(b => Math.abs(cheb(b, x, z) - MOAT) < 8);
export const streetD = (bs, x, z) => { let m = 1e9; for (const b of bs) { const q = cheb(b, x, z), u = Math.abs(x - b.x), v = Math.abs(z - b.z); if (q > 100) continue; m = Math.min(m, Math.max(0, Math.min(u, v) - 2.6)); if (q > 57) continue; for (const c of [24, 44]) m = Math.min(m, Math.max(0, Math.abs(u - c) - .6), Math.max(0, Math.abs(v - c) - .6)); m = Math.min(m, Math.max(0, Math.abs(q - 56) - .4)); } return m; };
// อาคารตั้งต้น [ชนิด, u, v] ไม่รวมยุ้งฉาง ซึ่งอยู่หลังประตูที่ใกล้นาที่สุด
export const CORE = [['house', -39, 19], ['house', -19, 39], ['house', -39, 39], ['house', -39, -19], ['barracks', 34, 14], ['foundry', 14, 34], ['stable', 34, -14], ['foreign', 14, -34], ['wat', -14, -34]];
export const GATES = [[1, 0], [0, 1], [-1, 0], [0, -1]], GRAN = [[49, 14.5], [14.5, 49], [-49, -14.5], [-14.5, -49]], TOW = [[54, -9], [-9, 54], [-54, 9], [9, -54]];
const SZ = { house: [9, 9], barracks: [13, 11], foundry: [12, 10], stable: [15, 13], foreign: [13, 11], wat: [12, 12], granary: [11, 9], tower: [5, 5] };
const h1 = (i, j) => { let n = Math.imul(i * 7 | 0, 374761393) + Math.imul(j * 7 | 0, 668265263) | 0; n = Math.imul(n ^ n >>> 13, 1274126177); return ((n ^ n >>> 16) >>> 0) / 4294967296; };
// แปลงบ้านเรือน {x, z, w, k, r, s} k: home บ้าน stall ตลาด fane วัดเล็ก และต้นไม้ในเมือง ok(x, z) ตรวจพื้นดินนอกกำแพง
export function layout(b, sx, sz, gr, ok) {
  const lots = [], trees = [], sim = [...CORE, ...gr.map(k => ['granary', ...GRAN[k]]), ...TOW.map(t => ['tower', ...t])].map(([t, u, v]) => [u, v, SZ[t][0] / 2 + .4, SZ[t][1] / 2 + .4]), P = (u, v) => [b.x + u * sx, b.z + v * sz], hit = (u, v, w) => sim.some(q => Math.abs(q[0] - u) < q[2] + w / 2 && Math.abs(q[1] - v) < q[3] + w / 2);
  const put = (k, u, v, w, s, r) => { const [x, z] = P(u, v); lots.push({ x, z, w, k, s, r }); }, tree = (u, v) => { const [x, z] = P(u, v), n = h1(u + 3, v + 9); trees.push({ x, z, n }); };
  for (const u of [-50, -38, -30, -18, -10, 10, 18, 30, 38, 50]) for (const v of [-50, -38, -30, -18, -10, 10, 18, 30, 38, 50]) {
    const a = Math.abs(u), c = Math.abs(v), n = h1(u, v); if (a < 20 && c < 20) continue; // ลานหน้าวัง
    if (u < -26 && u > -42 && v < -26 && v > -42) { if (u === -30 && v === -30) put('fane', -34, -34, 14, 1.12, 0); continue; } // ย่านวัด
    if (u > 26 && u < 42 && v > 26 && v < 42) continue; // สนามหลวง เว้นไว้รวมพลและสร้างเพิ่ม
    if (hit(u, v, 8)) { continue; } const face = a < c ? (a === 10 ? 1 : 0) : (c === 10 ? 1 : 0); put(face && n > .35 ? 'stall' : 'home', u, v, 8, .84 + n * .08, Math.floor(n * 97) % 4);
  }
  for (const [u, v] of [[-19, 19], [-20, -19], [19, -19], [20, 21], [-27, -27], [-41, -27], [-27, -41], [-41, -41], [27, 41], [41, 27], [41, 41], [-41, 8], [-41, 20], [-8, 41], [-20, 41], [-41, 41], [-27, 41], [-41, 27], [-41, -20], [-27, -8], [41, 20], [20, 41], [42, -6.5], [-22, -41], [-7, -27], [56.5, 56.5], [-56.5, 56.5], [56.5, -56.5], [-56.5, -56.5], [22, -41], [6.5, -41]]) tree(u, v);
  for (const [gu, gv] of GATES) for (const d of [82, 91, 100]) for (const s of [-1, 1]) { const u = gu * d + gv * s * 10.5, v = gv * d + gu * s * 10.5, [x, z] = P(u, v), n = h1(u, v); if (ok(x, z)) put('home', u, v, 8, .8 + n * .1, Math.floor(n * 97) % 4); } // บ้านนอกกำแพงตามถนนหลวง
  return { lots, trees };
}
