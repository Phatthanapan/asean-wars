// อาณาจักรอื่นแย่งเมืองกันเองในโหมดพิชิตแผนที่โลก เดินหนึ่งก้าวหลังจบทุกศึกของเรา (กติกาล้วน ไม่ยุ่งกับหน้าจอ) หน้าข่าวอยู่ใน eventui.js
// เก็บใน st.rw = { o: {เมือง: ผู้ครองตอนนี้} เฉพาะที่ต่างจากต้นเกม, w: สงคราม [{ a ฝ่ายรุก, b ฝ่ายรับ, till ถึงศึกที่ }], out: {อาณาจักรที่เสียเมืองหลวงให้อาณาจักรอื่น: ใครยึด}, log: ข่าว }
// เมืองที่เราครองอยู่ใน st.own เหมือนเดิม ไฟล์นี้ไม่เคยแตะ และกำลังของข้าศึกในสนามรบไม่ขึ้นกับว่าเขาครองกี่เมือง ความยากจึงไม่เปลี่ยน
import { CITIES, city } from './geo.js'; import { FAC, CAP, LAND, FAR, lordOf } from './data.js'; import { tie, isAlly } from './dip.js'; import { regionOf } from './camp.js';
export const WARS = 3, NEWS = 24, FIRST = 6, MINREALM = 12; // สงครามพร้อมกัน ข่าวที่จำ เมืองหลวงแตกได้ตั้งแต่ศึกที่ และอาณาจักรที่ต้องเหลืออย่างน้อย
const LONG = 1500, HEIR = 900, R = Math.PI / 180; // ยกทัพไปตีได้ไกลสุดกี่กิโลเมตร
const dist = (a, b) => 6371 * Math.acos(Math.min(1, Math.sin(a.lat * R) * Math.sin(b.lat * R) + Math.cos(a.lat * R) * Math.cos(b.lat * R) * Math.cos((a.lon - b.lon) * R)));
const memo = new Map();
export function near(me, n, out = {}) { // อาณาจักรที่เขตเดิมอยู่ใกล้เมืองนี้ที่สุด ไม่นับเราและอาณาจักรที่ล่มไปแล้ว
  const k = me + '|' + n + '|' + Object.keys(out).sort().join(); let b = memo.get(k); if (b) return b; const c = city(n); let bd = 1e9; b = null; for (const f in LAND) if (f !== me && !out[f]) for (const m of LAND[f].split(' ')) { const q = !FAR.has(m) && city(m); if (!q) continue; const d = dist(c, q); if (d < bd) { bd = d; b = f; } } b ||= 'hongsa'; if (memo.size > 9000) memo.clear(); memo.set(k, b); return b;
}
export function ruler(st, n) { // ใครครองเมืองนี้ตอนนี้ (เมืองที่ไม่ใช่ของเรา) เมืองที่ไม่มีเจ้าของใช้อาณาจักรที่ใกล้ที่สุด
  const me = st.facs[0], W = st.rw, o = W?.o[n]; if (o) return o; const l = lordOf(n), out = W?.out || {}; return l && l !== me && !out[l] ? l : near(me, n, out);
}
export const flag = (st, n) => { const o = st.rw?.o[n]; if (o) return o; const l = lordOf(n); return l && !st.rw?.out[l] ? l : null; }; // ธงบนแผนที่โลก null = เมืองที่ยังไม่มีเจ้าของ
export const holds = (st, f) => CITIES.filter(c => !st.own[c.n] && flag(st, c.n) === f).map(c => c.n); // เมืองที่อาณาจักรนี้ถือธงอยู่
export const gone = (st, f) => !!st.own[CAP[f]] || !!st.rw?.out[f];
const realm = st => st.rw ??= { o: {}, w: [], out: {}, log: [] }, start = f => LAND[f].split(' ').length;
const NM = f => FAC[f].name; export const tell = (st, e) => { realm(st); st.rw.log.push({ n: st.n, ...e }); st.rw.log = st.rw.log.slice(-NEWS); };
export const line = e => e.k === 'fall' ? `${NM(e.a)}ตี${e.c}แตก ${NM(e.b)}สิ้นอำนาจ` : e.k === 'war' ? `${NM(e.a)}ยกทัพรบกับ${NM(e.b)}` : e.k === 'free' ? `${NM(e.a)}ผนวก${e.c}เข้าแดน` : e.k === 'held' ? `${NM(e.b)}รักษา${e.c}ไว้ได้ ทัพ${NM(e.a)}ถอยไป` : `${NM(e.a)}ยึด${e.c}จาก${NM(e.b)}`;
const draw = (L, w, rnd) => { let s = 0; const W = L.map(x => { const v = Math.max(0, w(x)); s += v; return v; }); if (!s) return null; let k = rnd() * s, i = 0; while (i < L.length - 1 && (k -= W[i]) > 0) i++; return L[i]; };
function ruin(st, b, a) { // b สิ้นอำนาจเพราะเสียเมืองหลวงให้ a ธงของเมืองที่เหลือเปลี่ยนเป็นของเพื่อนบ้านที่ใกล้ที่สุด
  const W = realm(st), rest = holds(st, b); W.out[b] = a; W.w = W.w.filter(w => w.a !== b && w.b !== b); for (const n of rest) { const to = near(st.facs[0], n, W.out); delete W.o[n]; if (lordOf(n) !== to && holds(st, to).some(m => dist(city(m), city(n)) < HEIR)) W.o[n] = to; } /* ไกลเกินไปก็กลายเป็นเมืองอิสระ */ if (st.dip) { if (st.dip.al) delete st.dip.al[b]; if (st.dip.in?.f === b) st.dip.in = null; }
}
export function take(st, a, c, b) { // a ยึดเมือง c จาก b ถ้าเป็นเมืองหลวง b สิ้นอำนาจ เมืองที่เหลือไปอยู่กับเพื่อนบ้าน
  const W = realm(st); W.o[c] = a; if (!b) return tell(st, { k: 'free', c, a }); if (CAP[b] !== c) return tell(st, { k: 'take', c, a, b });
  ruin(st, b, a); tell(st, { k: 'fall', c, a, b });
}
export function lose(st, n, to) { // เมืองที่หลุดจากเราไปเป็นของ to
  if (to === st.facs[0]) to = ruler(st, n); const f = lordOf(n), W = realm(st); if (f === to) delete W.o[n]; else W.o[n] = to; if (f && f !== st.facs[0] && CAP[f] === n) { if (to === f) delete W.out[f]; else if (!W.out[f]) ruin(st, f, to); }
}
export function step(st, rnd = Math.random, busy = {}) { // busy = { c: เมืองที่มีเหตุการณ์ค้างอยู่ } คืน { news: ข่าวใหม่, ally: { c, a, b } เมืองพันธมิตรที่กำลังจะถูกยึด รอผู้เล่นเลือก }
  const W = realm(st); for (const c in W.o) if (st.own[c]) delete W.o[c]; const me = st.facs[0], n0 = W.log.length ? W.log.at(-1) : null, L = Object.keys(FAC).filter(f => f !== me && !gone(st, f)), H = {}; for (const f of L) H[f] = holds(st, f).map(city); let ally = null; if (L.length < 3) { W.w = []; return { news: [], ally }; }
  const hm = city(st.home), home = regionOf(st.home), ours = new Set([st.atk?.from, st.siege?.from, busy.c].filter(Boolean)), close = c => .08 + 1 / (1 + (dist(hm, c) / 1800) ** 2); // ศึกใกล้เราเกิดบ่อยกว่า ผู้เล่นจึงเห็นแผนที่รอบตัวเปลี่ยน
  const open = (f, c) => !st.own[c.n] && !ours.has(c.n) && !(isAlly(st, f) && !st.end?.[1] && regionOf(c.n) === home); // พันธมิตรไม่กินเมืองในภูมิภาคที่เราต้องครอง ไม่อย่างนั้นเป้าหมายขั้น 1 จะตัน
  const reach = (f, c) => Math.min(...H[f].map(q => dist(q, c))), full = f => H[f].length >= Math.min(34, Math.max(7, start(f) * 1.6)), falls = f => st.n >= FIRST && L.length > MINREALM && !(isAlly(st, f) && st.diff === 'easy'); // ไม่มีใครโตจนกินทั้งโลก
  const prey = (a, b) => H[b].filter(c => open(a, c) && (CAP[b] !== c.n || (falls(b) && H[b].length <= Math.max(2, start(b) * .5)))).map(c => [c, reach(a, c)]).filter(q => q[1] < LONG);
  W.w = W.w.filter(w => w.till > st.n && L.includes(w.a) && L.includes(w.b));
  for (const w of W.w) { if (full(w.a) || rnd() > .6) continue; const q = draw(prey(w.a, w.b), q => (CAP[w.b] === q[0].n ? .5 : 1) / (150 + q[1]), rnd); if (!q) { w.till = 0; continue; } const c = q[0].n; if (isAlly(st, w.b)) { if (!ally && !busy.on) ally = { c, a: w.a, b: w.b }; continue; } take(st, w.a, c, w.b); H[w.a].push(q[0]); H[w.b] = H[w.b].filter(x => x !== q[0]); if (W.out[w.b]) return end(); }
  if (W.w.length < WARS && rnd() < .6) { const P = []; for (const a of L) for (const b of L) { if (a === b || !H[a].length || !H[b].length || full(a) || W.w.some(w => [w.a, w.b].includes(a) || [w.a, w.b].includes(b)) || (isAlly(st, a) && isAlly(st, b))) continue; const Q = prey(a, b); if (Q.length) P.push([a, b, Math.max(...Q.map(q => close(q[0]))) * (tie(a, b) < 0 ? 3 : tie(a, b) > 0 ? .15 : 1) * (start(a) + 2) / (H[a].length + 2)]); } const p = draw(P, p => p[2], rnd); if (p) { W.w.push({ a: p[0], b: p[1], till: st.n + 3 + Math.floor(rnd() * 4) }); tell(st, { k: 'war', a: p[0], b: p[1] }); } }
  if (rnd() < .4) { const P = []; for (const c of CITIES) { const g = flag(st, c.n); if (st.own[c.n] || (g && !gone(st, g)) || (isAlly(st, ruler(st, c.n)))) continue; for (const f of L) if (H[f].length && !full(f) && open(f, c)) { const d = reach(f, c); if (d < 900) P.push([c, f, close(c) / (150 + d)]); } } const p = draw(P, p => p[2], rnd); if (p) take(st, p[1], p[0].n, null); }
  return end();
  function end() { const i = n0 ? W.log.indexOf(n0) : -1; return { news: W.log.slice(i + 1), ally }; }
}
export const headline = (st, news) => { const P = { fall: 4, take: 2, war: 1, free: 0, held: 1 }, hm = city(st.home), L = [...news].sort((a, b) => P[b.k] - P[a.k] || (a.c && b.c ? dist(hm, city(a.c)) - dist(hm, city(b.c)) : 0)); return L.length ? line(L[0]) : ''; }; // ข่าวเดียวที่สำคัญสุด
export function clean(v, n, me) { // ตรวจช่องนี้ในเซฟที่รับมาจากเครื่องอื่น
  const O = x => x && typeof x === 'object' && !Array.isArray(x), I = x => Number.isInteger(x) && x >= 0 && x <= 1e6, F = f => typeof f === 'string' && f !== me && Object.hasOwn(FAC, f), C = c => typeof c === 'string' && !!city(c); if (!O(v)) return undefined; const o = { o: {}, w: [], out: {}, log: [] };
  if (O(v.out)) for (const f in v.out) if (F(f) && F(v.out[f]) && f !== v.out[f]) o.out[f] = v.out[f]; if (Object.keys(o.out).length > Object.keys(FAC).length - 4) o.out = {}; if (O(v.o)) for (const c in v.o) if (C(c) && F(v.o[c]) && !o.out[v.o[c]]) o.o[c] = v.o[c];
  if (Array.isArray(v.w)) o.w = v.w.filter(w => O(w) && F(w.a) && F(w.b) && w.a !== w.b && I(w.till)).slice(0, WARS).map(w => ({ a: w.a, b: w.b, till: Math.min(w.till, n + 9) })); if (Array.isArray(v.log)) o.log = v.log.filter(e => O(e) && I(e.n) && ['take', 'free', 'fall', 'war', 'held'].includes(e.k) && F(e.a) && (e.k === 'free' || F(e.b)) && (e.k === 'war' || C(e.c))).slice(-NEWS).map(e => ({ n: e.n, k: e.k, a: e.a, ...(e.k !== 'free' ? { b: e.b } : {}), ...(e.k !== 'war' ? { c: e.c } : {}) })); return o;
}
