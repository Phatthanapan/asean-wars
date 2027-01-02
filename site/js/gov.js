// เจ้าเมืองและทหารเฝ้าเมืองของโหมดพิชิตโลก: ข้าศึกมาตีเมืองที่เราไม่ได้ไปป้องกัน เจ้าเมืองสู้แทน กติกาล้วน หน้าจออยู่ใน govui.js
// st.gov = { เมือง: { lv: ยศ 1-5, u: { ชนิดทหาร: จำนวน } } } มีช่องนี้ = มีทหารเฝ้าเสมอ  st.ref = ทหารที่ถอยจากเมืองที่เสีย รอรวมเข้าทัพก่อนศึกหน้า
import { UN } from './data.js'; import { city } from './geo.js'; import { foeLv } from './camp.js'; import { cleanArmy, armyPop } from './realm.js'; import { unpack } from './towns.js';
export const MAXG = 40, KINDS = Object.keys(UN).filter(t => !UN[t].boat && !['cart', 'general', 'scout'].includes(t)); // ไพร่พลที่เฝ้าได้ต่อเมือง และชนิดที่แบ่งได้
const ATK = { easy: [8, 2], normal: [12, 3], hard: [16, 4], brutal: [20, 5] }, LOCAL = 4; // กำลังข้าศึกที่มาตี [ตั้งต้น, ต่อขั้น] และชาวเมืองที่ช่วยสู้
const sum = (a, b) => { const o = { ...a }; for (const t in b) o[t] = (o[t] || 0) + b[t]; return o; }, tidy = u => { const o = {}; for (const t of KINDS) if (u?.[t] > 0) o[t] = u[t]; return o; };
export const heads = u => Object.values(u || {}).reduce((a, n) => a + n, 0);
export const guarded = (st, n) => !!st.gov?.[n], guards = (st, n) => st.gov?.[n]?.u || {};
export function odds(st, n, u = guards(st, n)) { // โอกาสรักษาเมืองได้เองเมื่อเราไม่ไป 0 ถึง .95
  const pop = armyPop({ u }); if (!pop) return 0; const tw = unpack(st.towns?.[n]?.b).filter(q => q[0] === 'tower').length, d = (pop + LOCAL + Math.min(8, tw)) * (1 + .1 * ((st.gov?.[n]?.lv || 1) - 1)), [a, b] = ATK[st.diff] || ATK.normal, q = a + b * foeLv(st); return Math.min(.95, d * d / (d * d + q * q));
}
export const pct = p => Math.round(p * 100) + '%';
export function drop(st, n, keep = 1) { // เมืองหลุดจากเรา ทหารเฝ้าที่รอด (keep) ถอยกลับมารวมทัพ
  const g = st.gov?.[n]; delete st.own[n]; if (!g) return 0; const u = {}; for (const t in g.u) { const k = Math.floor(g.u[t] * keep); if (k) u[t] = k; } delete st.gov[n]; if (heads(u)) st.ref = sum(st.ref, u); return heads(u);
}
export function hold(st, A, rnd) { // ข้าศึก A = { city, from } ตีเมืองที่เราไม่ได้ไปป้องกัน
  const n = A.city, g = st.gov?.[n]; if (!g) { drop(st, n); return { ok: 0, text: `ไม่ได้ไปป้องกันเมือง${n} ข้าศึกจึงยึดคืนไป` }; }
  const p = odds(st, n); if (rnd() >= p) { const k = drop(st, n, 1 / 3); return { ok: 0, text: `เจ้าเมือง${n}ต้านทัพจาก${A.from}ไม่อยู่ เสียเมือง` + (k ? ` ทหารถอยกลับมาได้ ${k} นาย` : '') }; }
  const f = .1 + .4 * (1 - p), b = heads(g.u); for (const t in g.u) g.u[t] -= Math.floor(g.u[t] * f + .5); g.u = tidy(g.u); if (!heads(g.u)) g.u = { spear: 1 }; const up = g.lv < 5; if (up) g.lv++; const k = b - heads(g.u); return { ok: 1, text: `เจ้าเมือง${n}ตีทัพจาก${A.from}ถอยไปแล้ว ` + (k > 0 ? `เสียทหาร ${k} นาย` : 'ไม่เสียทหาร') + (up ? ' ได้เลื่อนยศ' : '') };
}
/* ---------- ย้ายทหารระหว่างทัพกับเมือง  sv = สนามที่ค้างอยู่ (csave) ถ้าสงบศึกแล้ว ทหารของทัพยืนอยู่ในสนามนั้น ---------- */
export const pool = (st, sv) => sv ? sv.peace ? sv.pk?.army?.u || {} : null : st.army?.u || {}; // null = ทัพติดศึกอยู่ แบ่งไม่ได้
function take(st, sv, t, n) { // คืนจำนวนที่ดึงออกมาได้จริง
  const u = sv ? sv.pk.army.u : st.army?.u; n = Math.min(n, u?.[t] || 0); if (n <= 0) return 0;
  if (sv?.ents) { let k = n; const W = sv.T[0].wait; if (W?.[t]) { const a = Math.min(k, W[t]); W[t] -= a; k -= a; if (!W[t]) delete W[t]; } const out = new Set(); for (let i = sv.ents.length - 1; i >= 0 && k > 0; i--) { const e = sv.ents[i]; if (e.k === 'u' && e.team === 0 && e.type === t && e.hp > 0 && !e.sam && !e.npc) { out.add(e.id); k--; } } if (out.size) { sv.ents = sv.ents.filter(e => !out.has(e.id)); delete sv.mar; for (const e of sv.ents) if (e.k === 'u' && e.o?.m != null) e.o = { t: 'idle' }; } n -= k; }
  u[t] -= n; if (!u[t]) delete u[t]; return n;
}
function give(st, sv, t, n) { if (sv) { const W = sv.T[0].wait ??= {}; W[t] = (W[t] || 0) + n; sv.pk.army.u[t] = (sv.pk.army.u[t] || 0) + n; } else { st.army ??= { u: {}, rice: 0 }; st.army.u[t] = (st.army.u[t] || 0) + n; } }
export function assign(st, sv, n, want) { // ตั้งจำนวนทหารเฝ้าเมือง คืนเหตุผลถ้าทำไม่ได้
  if (!st.own[n] || n === st.home) return 'ตั้งเจ้าเมืองที่นี่ไม่ได้'; if (!pool(st, sv)) return 'ทัพติดศึกอยู่ จบศึกก่อนจึงแบ่งทหารได้'; want = tidy(want); if (armyPop({ u: want }) > MAXG) return `เฝ้าได้ไม่เกิน ${MAXG} ไพร่พลต่อเมือง`;
  const o = guards(st, n), u = {}; for (const t of KINDS) { const a = o[t] || 0, d = (want[t] || 0) - a; if (d < 0) give(st, sv, t, -d); const k = d > 0 ? a + take(st, sv, t, d) : want[t] || 0; if (k) u[t] = k; } st.gov ??= {}; if (heads(u)) st.gov[n] = { lv: st.gov[n]?.lv || 1, u }; else delete st.gov[n]; return null;
}
export function suggest(st, sv, n, goal = .7) { // จัดทหารให้พอดี เริ่มจากทหารราบที่มีมากที่สุด
  const P = sum(pool(st, sv) || {}, guards(st, n)), u = {}; for (const t of ['spear', 'sword', 'bow', 'gun', 'horse', 'elite', ...KINDS].filter((t, i, L) => L.indexOf(t) === i).sort((a, b) => UN[a].pop - UN[b].pop || (P[b] || 0) - (P[a] || 0))) while ((u[t] || 0) < (P[t] || 0) && odds(st, n, u) < goal) { const q = { ...u, [t]: (u[t] || 0) + 1 }; if (armyPop({ u: q }) > MAXG) break; Object.assign(u, q); } return u;
}
/* ---------- ป้องกันเมืองที่มีเจ้าเมืองด้วยตัวเอง: ทหารเฝ้าลงสนามกับเรา จบแล้วกลับไปเฝ้าตามส่วนที่รอด ---------- */
export function join(st, n, army) { const u = guards(st, n); return heads(u) ? { army: { u: sum(army?.u, u), rice: army?.rice || 0 }, gar: { ...u }, g0: sum(army?.u, u) } : null; }
export function settle(st, sv) { const c = sv?.camp; if (!c?.gar || !sv.pk?.army?.u) return; const n = c.from; if (st.own[n] && st.gov?.[n]) { const u = {}; for (const t in c.gar) { const k = take(st, sv, t, Math.min(c.gar[t], Math.round((sv.pk.army.u[t] || 0) * c.gar[t] / (c.g0?.[t] || c.gar[t])))); if (k) u[t] = k; } if (heads(u)) st.gov[n].u = u; else delete st.gov[n]; } delete c.gar; delete c.g0; }
export function muster(st) { if (!st.ref) return; const a = cleanArmy(st.army) || { u: {}, rice: 0 }; st.army = { u: sum(a.u, st.ref), rice: a.rice }; delete st.ref; }
export function cleanGov(G, st) { if (!G || typeof G !== 'object') return null; const o = {}; for (const n in G) if (city(n) && st.own[n] && n !== st.home) { const u = tidy(cleanArmy({ u: G[n]?.u })?.u); if (heads(u) && armyPop({ u }) <= MAXG) o[n] = { lv: [1, 2, 3, 4, 5].includes(G[n].lv) ? G[n].lv : 1, u }; } return Object.keys(o).length ? o : null; }
