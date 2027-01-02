// ผังของแต่ละเมืองในโหมดพิชิตโลก: กลับไปเมืองไหนก็เจอของที่เคยสร้างไว้ที่นั่น กติกาล้วน ไม่ยุ่งกับหน้าจอ
// st.town  = แบบกลาง คือผังล่าสุดที่ตามทัพไป ใช้ทั้งชุดเมื่อไปเมืองที่ยังไม่เคยตั้งทัพ จึงไม่ต้องเริ่มจากศูนย์
// st.towns = { เมือง: { m: สนามที่เก็บมา, b: อาคาร, c: อาคารตั้งต้นที่รื้อ, w: 1 เมื่อเคยตั้งทัพที่เมืองนี้ } }  b กับ c เป็นข้อความย่อ 5 ตัวอักษรต่อหลัง เพราะโลกมี 257 เมือง
import { city } from './geo.js'; import { cleanTown, REACH } from './realm.js';
const ABC = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_', TYPES = 'house granary barracks foreign stable foundry dock tower wall gate wat'.split(' '); // ลำดับนี้อยู่ในเซฟ ห้ามสลับ เพิ่มต่อท้ายได้ถึง 16 ชนิด
const isW = t => t === 'wall' || t === 'gate', near = (a, b) => a[0] === b[0] && Math.abs(a[1] - b[1]) < 1.5 && Math.abs(a[2] - b[2]) < 1.5, far = q => Math.max(Math.abs(q[1]), Math.abs(q[2])) > REACH;
const two = v => { const n = Math.max(0, Math.min(4095, Math.round((v + 400) * 5))); return ABC[n >> 6] + ABC[n & 63]; };
export const pack = L => (L || []).filter(q => TYPES.includes(q[0])).map(q => ABC[TYPES.indexOf(q[0]) * 4 + ((q[3] || 0) & 3)] + two(q[1]) + two(q[2])).join('');
export function unpack(s) { const L = []; if (typeof s !== 'string' || /[^\w-]/.test(s)) return L; for (let i = 0; i + 5 <= s.length; i += 5) { const [k, a, b, c, d] = [...s.slice(i, i + 5)].map(x => ABC.indexOf(x)), t = TYPES[k >> 2]; if (t) L.push([t, (a * 64 + b) / 5 - 400, (c * 64 + d) / 5 - 400, ...(k & 3 ? [k & 3] : [])]); } return L; }
const open = r => r ? { ...cleanTown({ m: r.m, b: unpack(r.b), cut: unpack(r.c) }), w: r.w ? 1 : 0 } : null, shut = (t, w) => ({ m: t.m, b: pack(t.b), ...(t.cut?.length ? { c: pack(t.cut) } : {}), ...(w ? { w: 1 } : {}) });
export const MAXS = 5 * 330;
export function cleanTowns(T) { if (!T || typeof T !== 'object') return null; const o = {}; for (const n in T) if (city(n) && T[n] && typeof T[n] === 'object') { const t = open(T[n]); if (t) o[n] = shut(t, t.w); } return Object.keys(o).length ? o : null; }
export const been = (st, n) => !!st.towns?.[n]?.w, built = (st, n) => unpack(st.towns?.[n]?.b).filter(q => !isW(q[0])).length;
const net = (t, k) => t.b.filter(q => q[0] === k && !(q[3] & 2)).length - t.cut.filter(q => q[0] === k).length;
export function compose(st, n) { // ผังที่ใช้เมื่อตั้งทัพที่เมือง n: ของเดิมในเมืองนั้นอยู่ที่เดิม แล้วช่างเติมชนิดที่ยังน้อยกว่าแบบกลางให้ครบ
  const R = open(st.towns?.[n]), M = cleanTown(st.town); if (!R) return M; if (!M) return { m: R.m, b: R.b, cut: R.cut, up: R.up };
  const add = [], own = R.b.filter(q => !(q[3] & 2)), loot = R.b.filter(q => q[3] & 2), mv = q => { if (R.m === M.m || !far(q)) return q; const k = REACH / Math.max(Math.abs(q[1]), Math.abs(q[2])); return [q[0], q[1] * k, q[2] * k, ...q.slice(3)]; };
  for (const k of TYPES) { if (isW(k)) continue; let d = net(M, k) - net(R, k); for (const q of M.b) if (d > 0 && q[0] === k && !own.some(p => near(p, q))) { add.push(mv(q)); d--; } }
  if (!R.w) add.push(...M.b.filter(q => isW(q[0]) && (R.m === M.m || !far(q)) && !own.some(p => near(p, q)))); // กำแพงที่ต่อเติมตามไปเฉพาะครั้งแรก หลังจากนั้นแต่ละเมืองมีแนวกำแพงของตัวเอง
  return cleanTown({ m: R.m, b: [...own, ...add, ...loot], cut: R.w ? R.cut : M.cut, up: M.up });
}
export function remember(st, sv) { // จำผังหลังออกจากสนาม sv.pk มาจาก rlPack()
  const t = cleanTown(sv?.pk), c = sv?.camp; if (!t) return; const M = cleanTown(st.town), W = L => L.filter(q => isW(q[0]));
  if (c?.ret && M && W(t.b).length < W(M.b).length) t.b = [...t.b.filter(q => !isW(q[0])), ...W(M.b).filter(q => t.m === M.m || !far(q))]; st.town = t; // กลับไปเมืองที่มีกำแพงน้อยกว่า แบบกลางยังเก็บกำแพงไว้ให้เมืองใหม่
  const P = sv.pk.tw, A = P && cleanTown({ m: t.m, b: P.a, cut: P.c }), F = P && cleanTown({ m: t.m, b: P.f }); if (!P || !c) return; st.towns ??= {};
  if (st.own[c.from]) st.towns[c.from] = shut(A, 1);
  if (!c.visit && st.own[c.target] && F.b.length) { const o = open(st.towns[c.target]); st.towns[c.target] = o ? shut({ ...o, b: [...o.b, ...F.b.filter(q => !(o.w && q[3] & 2) && !o.b.some(p => near(p, q)))] }, o.w) : shut(F, 0); }
}
