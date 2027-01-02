// การทูตของโหมดพิชิตแผนที่โลก: ส่งทูต รับทูต พันธมิตร และตัดความสัมพันธ์ (กติกาล้วน ไม่ยุ่งกับหน้าจอ) ทัพพันธมิตรในสนามรบอยู่ใน aid.js
// เก็บใน st.dip = { al: พันธมิตร {n เริ่มศึกที่, rest พักถึงศึกที่}, cd: ยังไม่รับทูตถึงศึกที่, in: ทูตที่รอคำตอบ, sent: ส่งทูตล่าสุดศึกที่, debt: ค่าของกำนัล, brk: ศึกที่เราตัดไมตรี }
import { city, frame } from './geo.js'; import { FAC, CAP, lordOf } from './data.js'; import { lord } from './camp.js';
export const MAXAL = 3, GIFT = 150, TRADE = 120, REST = 2; // พันธมิตรพร้อมกันได้กี่อาณาจักร ค่าของกำนัล เสบียงต่อพันธมิตร ทัพพักกี่ศึกหลังมาช่วย
const KEEP = 4, WAIT = 3, COLD = 5, MEM = 10, STAY = 2; // บอทไม่ตัดไมตรีก่อนกี่ศึก รอส่งทูตใหม่ เย็นชาหลังโดนตัด จำการตัดไมตรีนานเท่าไร ทูตรอคำตอบกี่ศึก
// ความสัมพันธ์ในประวัติศาสตร์ มีผลแค่โอกาสตอบรับ แหล่งอ้างอิงอยู่ใน HIST ของ data.js
const PAIR = { 'ayut lanxang': 1, 'ayut portu': 1, 'aceh otto': 1, 'joseon ming': 1, 'portu spain': 1, 'ayut hongsa': -1, 'ayut lovek': -1, 'hongsa lanxang': -1, 'arakan hongsa': -1, 'aceh portu': -1, 'otto portu': -1, 'otto spain': -1, 'mamluk otto': -1, 'japan ming': -1, 'japan joseon': -1 };
export const tie = (a, b) => PAIR[[a, b].sort().join(' ')] || 0;
export const dip = st => { const d = st.dip ??= {}; d.al ??= {}; d.cd ??= {}; d.brk ??= []; return d; };
export const allies = st => Object.keys(st.dip?.al || {});
export const isAlly = (st, f) => !!st.dip?.al?.[f];
export const allyOf = (st, n) => { if (!allies(st).length || st.own[n]) return null; const f = lord(st.facs[0], n); return isAlly(st, f) ? f : null; }; // เมืองนี้เป็นของพันธมิตรคนไหน
export const fallen = (st, f) => !!st.own[CAP[f]]; // เสียเมืองหลวงให้เราแล้ว
export const realms = st => { const h = city(st.home), D = f => { const r = h && city(CAP[f]) ? frame(h, city(CAP[f])) : null; return r?.km || 0; }; return Object.keys(FAC).filter(f => f !== st.facs[0] && !fallen(st, f)).map(f => [f, D(f)]).sort((a, b) => a[1] - b[1]).map(x => x[0]); }; // ใกล้ก่อน
const recent = st => (st.dip?.brk || []).filter(n => st.n - n < MEM).length, threat = (st, f) => [st.atk?.from, st.siege?.from].some(n => n && lord(st.facs[0], n) === f);
export function why(st, f) { // เหตุผลที่มีผลต่อคำตอบ [ข้อความ, คะแนน]
  const me = st.facs[0], R = [], t = tie(me, f), own = Object.keys(st.own).filter(n => n !== st.home), took = own.filter(n => lordOf(n) === f).length, b = recent(st); if (t) R.push([t > 0 ? 'เคยเป็นมิตรกันในประวัติศาสตร์' : 'เป็นคู่ศึกกันในประวัติศาสตร์', t * 20]);
  if (own.length) R.push([`เราครอง ${own.length + 1} เมือง เขาเกรงใจ`, Math.min(20, own.length)]); if (took) R.push([`เรายึดเมืองของเขาไป ${took} เมือง`, -Math.min(48, took * 12)]);
  const foe = Object.keys(FAC).find(g => g !== me && g !== f && tie(f, g) < 0 && own.some(n => lordOf(n) === g)); if (foe) R.push([`เราเคยตี${FAC[foe].name} คู่ศึกของเขา`, 10]); if (threat(st, f)) R.push(['ทัพของเขากำลังยกมาตีเรา', -20]); if (b) R.push(['เราเพิ่งตัดไมตรีกับอาณาจักรอื่น', -Math.min(36, b * 12)]); return R;
}
export const chance = (st, f, gift) => Math.max(5, Math.min(95, why(st, f).reduce((a, r) => a + r[1], 45) + (gift ? 20 : 0) + (st.diff === 'easy' ? 15 : 0)));
export function bar(st, f) { // เหตุที่ยังส่งทูตไม่ได้ หรือ null
  const d = dip(st); if (fallen(st, f)) return 'อาณาจักรนี้เสียเมืองหลวงให้เราแล้ว'; if (isAlly(st, f)) return 'เป็นพันธมิตรกันอยู่แล้ว'; if (allies(st).length >= MAXAL) return `มีพันธมิตรครบ ${MAXAL} อาณาจักรแล้ว`; if ((d.cd[f] || 0) > st.n) return `ยังไม่รับทูต รออีก ${d.cd[f] - st.n} ศึก`; if (d.sent === st.n) return 'ส่งทูตได้ศึกละครั้ง รบอีกหนึ่งศึกแล้วส่งใหม่ได้'; return null;
}
function join(st, f) { // เป็นพันธมิตรกัน ทัพของเขาที่กำลังยกมาจึงถอย
  const d = dip(st), R = []; d.al[f] = { n: st.n, rest: 0 }; delete d.cd[f]; if (d.in?.f === f) d.in = null; const me = st.facs[0]; if (st.atk && lord(me, st.atk.from) === f) { R.push(`ทัพจาก${st.atk.from}ที่จะมาตี${st.atk.city}ถอยกลับไปแล้ว`); if (st.atk.city === st.home) st.sn = st.n; st.atk = null; } if (st.siege && lord(me, st.siege.from) === f) { R.push(`ทัพหลวงที่${st.siege.from}สลายไปแล้ว`); st.siege = null; st.sn = st.n; } return R;
}
export function send(st, f, gift, rnd = Math.random) { // ส่งทูต คืน { err } หรือ { ok, text }
  const e = bar(st, f); if (e) return { err: e }; const d = dip(st), p = chance(st, f, gift), N = FAC[f].name; d.sent = st.n; if (gift) d.debt = GIFT; if (rnd() * 100 < p) return { ok: 1, text: [`${N}ตอบรับเป็นพันธมิตร`, ...join(st, f)] }; d.cd[f] = st.n + WAIT; return { ok: 0, text: [`${N}ปฏิเสธไมตรี ส่งทูตไปใหม่ได้หลังรบอีก ${WAIT} ศึก`] };
}
export function answer(st, yes) { // ตอบทูตที่มาหาเรา
  const d = dip(st), f = d.in?.f; if (!f) return null; d.in = null; if (!yes) { d.cd[f] = st.n + WAIT; return { ok: 0, text: [`ทูต${FAC[f].name}เดินทางกลับไปแล้ว`] }; } if (fallen(st, f) || allies(st).length >= MAXAL) return { ok: 0, text: [`รับไมตรีไม่ได้ มีพันธมิตรครบ ${MAXAL} อาณาจักรแล้ว`] }; return { ok: 1, text: [`${FAC[f].name}เป็นพันธมิตรกับเราแล้ว`, ...join(st, f)] };
}
export function cut(st, f) { // เราตัดความสัมพันธ์ มีผลทันที
  const d = dip(st); if (!d.al[f]) return false; delete d.al[f]; d.cd[f] = st.n + COLD; d.brk = [...d.brk, st.n].slice(-9); return true;
}
export const ready = st => allies(st).filter(f => (st.dip.al[f].rest || 0) <= st.n); // พันธมิตรที่เรียกทัพมาช่วยได้ในศึกหน้า
export const trade = st => allies(st).length * TRADE;
export function after(st, R, sim, rnd = Math.random) { // เรียกหลังจบทุกศึก เพิ่มข้อความลงใน R
  const d = dip(st), me = st.facs[0], A = sim?.teams?.find(T => T.aid); d.debt = 0; if (A && d.al[A.fac]) { d.al[A.fac].rest = st.n + REST; R.push(`ทัพ${FAC[A.fac].name}ที่มาช่วยกลับไปพัก เรียกได้อีกหลังรบ ${REST} ศึก`); }
  for (const f of allies(st)) if (fallen(st, f)) delete d.al[f]; if (d.in && (fallen(st, d.in.f) || st.n >= d.in.n + STAY)) { if (!fallen(st, d.in.f)) R.push(`ทูต${FAC[d.in.f].name}รอคำตอบไม่ไหว กลับไปแล้ว`); d.in = null; }
  if (st.diff !== 'easy') for (const f of allies(st)) if (st.n - d.al[f].n >= KEEP && rnd() < .05 + .05 * recent(st) + (tie(me, f) < 0 ? .03 : 0)) { delete d.al[f]; d.cd[f] = st.n + WAIT; R.push(`${FAC[f].name}ส่งสารมาตัดไมตรี ไม่เป็นพันธมิตรกับเราแล้ว`); break; } // ระดับง่ายบอทไม่ตัดไมตรี
  if (d.in || st.n < 2 || allies(st).length >= MAXAL || rnd() >= (d.met ? .25 : .7)) return R; const L = realms(st).slice(0, 9).filter(f => !isAlly(st, f) && (d.cd[f] || 0) <= st.n && !threat(st, f) && chance(st, f) >= 40); if (!L.length) return R;
  const W = L.map(f => chance(st, f) + tie(me, f) * 40), s = W.reduce((a, b) => a + b, 0); let k = rnd() * s, i = 0; while (i < L.length - 1 && (k -= W[i]) > 0) i++; d.in = { f: L[i], n: st.n }; d.met = 1; R.push(`ทูตจาก${FAC[L[i]].name}มาขอเป็นพันธมิตร เปิดแผนที่โลกเพื่อตอบ`); return R;
}
export function clean(v, n) { // ตรวจช่องนี้ในเซฟที่รับมาจากเครื่องอื่น สร้างใหม่จากเฉพาะที่รู้จัก
  const O = x => x && typeof x === 'object' && !Array.isArray(x), I = x => Number.isInteger(x) && x >= 0 && x <= 1e6, F = f => typeof f === 'string' && Object.hasOwn(FAC, f); if (!O(v)) return undefined; const d = { al: {}, cd: {}, brk: [] }; if (O(v.al)) for (const f in v.al) if (F(f) && O(v.al[f]) && I(v.al[f].n) && Object.keys(d.al).length < MAXAL) d.al[f] = { n: v.al[f].n, rest: I(v.al[f].rest) ? Math.min(v.al[f].rest, n + REST) : 0 };
  if (O(v.cd)) for (const f in v.cd) if (F(f) && I(v.cd[f])) d.cd[f] = Math.min(v.cd[f], n + COLD); if (Array.isArray(v.brk)) d.brk = v.brk.filter(I).slice(-9); if (O(v.in) && F(v.in.f) && I(v.in.n) && !d.al[v.in.f]) d.in = { f: v.in.f, n: v.in.n }; if (I(v.sent)) d.sent = v.sent; if (v.debt) d.debt = GIFT; if (v.met) d.met = 1; return d;
}
