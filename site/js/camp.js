// โหมดพิชิตแผนที่โลก: เมืองที่ตีได้ส่งเสบียงและทัพหนุน แม่ทัพเก็บยศ ข้าศึกยกมาตีคืน (ไม่ยุ่งกับการวาดภาพ)
import { CITIES, city, frame } from './geo.js'; import { FAC, stat, lordOf, LAND, FAR, CAP } from './data.js'; import * as Dip from './dip.js'; import { kingLv, kingGoes, kingHome, kingAfter } from './king.js'; import { cleanTown, cleanArmy, armyPop } from './realm.js'; import { guards } from './capital.js';
// เจ้าของเมือง: เมืองในเขตของตัวเองหรือเมืองที่ไม่มีเจ้าของ ใช้อาณาจักรอื่นที่ใกล้ที่สุด
export const lord = (me, n) => { const l = lordOf(n); if (l && l !== me) return l; const c = city(n), R = Math.PI / 180; let b = 'hongsa', bd = -2; for (const f in LAND) if (f !== me) for (const m of LAND[f].split(' ')) { if (FAR.has(m)) continue; const q = city(m); if (!q) continue; const d = Math.sin(c.lat * R) * Math.sin(q.lat * R) + Math.cos(c.lat * R) * Math.cos(q.lat * R) * Math.cos((c.lon - q.lon) * R); if (d > bd) { bd = d; b = f; } } return b; };
// เอกลักษณ์ของเมือง: หน้าตาอาคารเป็นของอาณาจักรเดิมเสมอ ใครครองก็ไม่เปลี่ยน เปลี่ยนเฉพาะสีธง  me = อาณาจักรของผู้เล่น
export const style = (me, n, home) => n === home || lordOf(n) === me || !city(n) ? me : lord(me, n);
const OCE = c => (c.lon > 110 && c.lat < -9) || (c.lon < -150 && c.lat < 40);
const REG = [['oce', 'ออสเตรเลียและแปซิฟิก', 'bow', 4, OCE], ['ele', 'อุษาคเนย์', 'elephant', 1, c => c.lon > 90 && c.lon < 142 && c.lat < 23], ['gun', 'เอเชียตะวันออก', 'gun', 2, c => c.lon > 97 && c.lat >= 23], ['ind', 'อินเดีย', 'elephant', 1, c => c.lon > 66 && c.lat < 36], ['cav', 'เอเชียกลางและอาหรับ', 'horse', 2, c => c.lon > 30 && c.lat > 12], ['can', 'ยุโรป', 'cannon', 1, c => c.lon > -26 && c.lat > 36], ['spr', 'แอฟริกา', 'spear', 4, c => c.lon > -26], ['bow', 'อเมริกา', 'bow', 4, () => true]];
export const regionOf = n => { const c = city(n); return REG.find(r => r[4](c)); };
export const fresh = (home, facs, diff) => ({ v: 1, home, facs, diff, own: { [home]: 1 }, gen: { lv: 1, xp: 0 }, sub: [{ lv: 1, xp: 0 }, { lv: 1, xp: 0 }], king: { n: '', go: 1 }, n: 0, won: 0, atk: null, siege: null, sn: 0, end: {}, caps: {}, lost: null });
export const subs = st => st.sub ??= [{ lv: 1, xp: 0 }, { lv: 1, xp: 0 }]; // แม่ทัพรองสองคน on = เคยเกณฑ์แล้ว เซฟก่อน 1.21.0 ไม่มี
export const total = () => CITIES.length;
export const count = st => Object.keys(st.own).length;
export const might = st => { let a = 0, b = 0; for (const n in st.own) st.own[n] === 2 ? b++ : a++; return a + Math.floor(b / 3); }; // กำลังที่ใช้คิดความยากและเสบียงหนุน เมืองที่สวามิภักดิ์ (own = 2) นับสามเมืองเป็นหนึ่ง การยึดเมืองหลวงจึงไม่ทำให้ข้าศึกแข็งขึ้นทันที
const pairs = st => { const own = Object.keys(st.own).map(city).filter(Boolean), L = []; for (const c of CITIES) { if (st.own[c.n]) continue; let b = null; for (const o of own) { const f = frame(o, c); if (!f.err && (!b || f.km < b.km)) b = { n: c.n, from: o.n, km: f.km, r: c.r }; } if (b) L.push(b); } return L.sort((a, b) => a.km - b.km); };
export function targets(st) { // เมืองที่ยกทัพไปถึง ก่อนจบขั้น 1 ไปเมืองบ้านเกิดที่ใกล้ที่สุดได้เสมอ หลังจากนั้นไปเมืองหลวงที่ใกล้ที่สุดได้เสมอแม้อยู่ไกล
  const L = pairs(st), M = new Map(L.filter((p, i) => p.km <= 1300 || i < 8).map(p => [p.n, p])), K = new Set(capitals(st)), r = regionOf(st.home), far = L.find(p => st.end?.[1] ? K.has(p.n) : regionOf(p.n) === r); if (far && !M.has(far.n)) M.set(far.n, { ...far, far: 1 });
  if (st.siege && !M.has(st.siege.from) && !st.own[st.siege.from]) { const f = frame(city(st.home), city(st.siege.from)); if (!f.err) M.set(st.siege.from, { n: st.siege.from, from: st.home, km: f.km, r: city(st.siege.from).r }); } return M;
}
/* ---------- จุดจบของเกม 3 ขั้น และการเสียเมืองหลวง ---------- */
export const capitals = st => [...new Set(Object.keys(CAP).filter(f => f !== st.facs[0]).map(f => CAP[f]))].filter(city); // นับจากอาณาจักรที่มีจริงในเกม เพิ่มอาณาจักรแล้วจำนวนเพิ่มเอง
export const ruler = (st, n) => lord(st.facs[0], n); // อาณาจักรที่ครองเมืองนี้อยู่ตอนนี้
export const isCap = (st, n) => n !== st.home && capitals(st).includes(n);
/* ---------- เมืองเล็กสวามิภักดิ์เมื่อเมืองหลวงแตก ---------- */
const NEAR = [1200, 3000], gap = (a, b) => { const R = Math.PI / 180; return 6371 * Math.acos(Math.min(1, Math.sin(a.lat * R) * Math.sin(b.lat * R) + Math.cos(a.lat * R) * Math.cos(b.lat * R) * Math.cos((a.lon - b.lon) * R))); }; // ไกลจากเมืองหลวงได้กี่กม. [เมืองที่อยู่ในอิทธิพล, เมืองของอาณาจักรเอง] เมืองโพ้นทะเลที่ไกลกว่านี้ไม่ยอมตาม
export function realmOf(st, f) { // เมืองที่จะยอมตามเมื่อเมืองหลวงของ f แตก
  const k = city(CAP[f]); return CITIES.filter(c => c.n !== CAP[f] && !st.own[c.n] && !isCap(st, c.n) && ruler(st, c.n) === f && gap(c, k) < NEAR[lordOf(c.n) === f ? 1 : 0]).map(c => c.n);
}
function submit(st, R) { // st.vas จำว่าเมืองหลวงไหนสวามิภักดิ์ครบแล้ว เซฟก่อน 1.30.0 ที่ยึดเมืองหลวงไว้แล้วได้เมืองเหล่านี้หลังจบศึกถัดไป
  const V = st.vas ??= {}; for (const n in V) if (!st.own[n]) delete V[n]; const me = st.facs[0];
  for (const f in CAP) { const k = CAP[f]; if (f === me || k === st.home || !st.own[k] || V[k] || !city(k)) continue; V[k] = Math.max(1, st.n); const L = realmOf(st, f).filter(n => !Dip.allyOf(st, n)); for (const n of L) st.own[n] = 2; if (L.length) R.push(`${k}แตกแล้ว อีก ${L.length} เมืองของ${FAC[f].name}ยอมสวามิภักดิ์ ได้แก่ ${L.slice(0, 4).join(' ')}${L.length > 4 ? ` และอีก ${L.length - 4} เมือง` : ''}`); }
}
const inReg = r => CITIES.filter(c => regionOf(c.n) === r).length;
export function goals(st) { // [ขั้น, ชื่อ, ทำได้, ต้องการ]
  const r = regionOf(st.home), K = capitals(st); let h = 0; for (const n in st.own) if (regionOf(n) === r) h++; const need = Math.min(20, Math.ceil(inReg(r) * .6));
  return [{ k: 1, n: 'เจ้าแห่ง' + r[1], reg: r[1], have: Math.min(h, need), need }, { k: 2, n: 'จักรพรรดิราช', have: K.filter(n => st.own[n]).length, need: K.length, left: K.filter(n => !st.own[n]) }, { k: 3, n: 'หนึ่งเดียวใต้ฟ้า', have: count(st), need: total() }].map(g => ({ ...g, ok: !!st.end?.[g.k] || g.have >= g.need }));
}
export function sample(k, st) { // แผนที่สมมุติสำหรับดูฉากจบ k จากหน้าแรก โดยไม่แตะเซฟจริง
  st = JSON.parse(JSON.stringify(st)); st.own ??= {}; const r = regionOf(st.home), D = c => Math.hypot(c.lon - city(st.home).lon, c.lat - city(st.home).lat); if (k) for (const c of CITIES.filter(c => regionOf(c.n) === r).sort((a, b) => D(a) - D(b)).slice(0, goals(st)[0].need)) st.own[c.n] = 1; if (k > 1) for (const n of capitals(st)) st.own[n] = 1; if (k > 2) for (const c of CITIES) st.own[c.n] = 1; const m = [3, 14, 31, 84][k]; if (st.n < m) { st.n = m; st.won = Math.round(m * .9); st.gen.lv = Math.max(st.gen.lv, [1, 3, 4, 5][k]); } if (k) st.lost = null; else st.lost ??= { from: near(st, st.home)?.from || 'หงสาวดี', n: st.n }; return st;
}
export const pending = st => { const L = goals(st).filter(g => g.ok && !st.end?.[g.k]); return L.length ? L.at(-1).k : 0; }; // ขั้นสูงสุดที่ทำได้แล้วแต่ยังไม่ได้ดูฉากจบ
export function claim(st) { st.end ??= {}; for (const g of goals(st)) if (g.ok) st.end[g.k] ??= Math.max(1, st.n); }
export const mortal = st => st.diff !== 'easy'; // ระดับง่ายเมืองหลวงไม่มีวันเสีย
export function calm(st) { if (mortal(st)) return; st.siege = null; if (st.atk?.city === st.home) st.atk = null; } // เรียกเมื่อเปลี่ยนระดับ
const SIEGE = { min: 5, gap: 6, p: .3, warn: 2 }; // เริ่มได้เมื่อครองกี่เมือง เว้นกี่ศึก โอกาสต่อศึก เตือนล่วงหน้ากี่ศึก
function near(st, n) { let b = null; for (const q of CITIES) if (!st.own[q.n]) { const f = frame(city(n), q); if (!f.err && (!b || f.km < b.km) && !Dip.allyOf(st, q.n)) b = { city: n, from: q.n, km: f.km }; } return b; }
const soft = st => st.diff === 'easy'; // ระดับง่าย: ข้าศึกแข็งขึ้นช้าลงครึ่งหนึ่งเมื่อครองเมืองมากขึ้น
export const foeLv = st => soft(st) ? Math.min(3, 1 + Math.floor(might(st) / 12)) : Math.min(5, 1 + Math.floor(might(st) / 6));
export function bonus(st) { // ทัพหนุนจากภูมิภาคที่ครอง ไม่นับเมืองหลวง
  const n = {}; for (const c in st.own) if (c !== st.home) { const r = regionOf(c); (n[r[0]] ??= [r, 0])[1]++; } const L = Object.values(n).sort((a, b) => b[1] - a[1]).slice(0, 3), units = L.map(([r, k]) => [r[2], r[3] * (k >= 4 ? 2 : 1)]); return { rice: Math.min(1200, (might(st) - 1) * 60), units, text: L.map(([r], i) => `${stat(st.facs[0], r[2]).name} ${units[i][1]} จาก${r[1]}`) };
}
/* ---------- เล่นต่อเนื่องข้ามสนาม (กติกาในสนามอยู่ใน realm.js) ---------- */
// ทหารที่ข้าศึกมีรออยู่เมื่อเรายกทัพที่เดินต่อมาจากศึกก่อน [สัดส่วนต่อกำลังของเรา, มากสุดกี่ไพร่พล] วัดด้วย CHAIN=1 ของ test/novice.mjs
export const GARR = { easy: [.15, 12], normal: [.3, 30], hard: [.7, 60], brutal: [.9, 80] };
export function bank(st, sv) { const t = cleanTown(sv?.pk), T = sv?.T?.[0]; if (t) st.town = t; if (sv) { const a = cleanArmy(sv.pk?.army); st.army = a && { u: a.u, rice: sv.peace ? a.rice : 0 }; } /* แพ้หรือถอย ทหารที่รอดยังอยู่ แต่เสบียงในสนามเสียไป */ if (T && sv.peace) { st.gen = { lv: T.gen.lv, xp: Math.round(T.gen.xp) }; (T.subs || []).forEach((q, i) => { if (q.id && subs(st)[i]) subs(st)[i].on = 1; }); } } // จำผังเมืองล่าสุด ใช้ทุกครั้งที่ออกจากสนาม ไม่ว่าแพ้ ชนะ หรือทิ้งศึก พร้อมทหารที่เหลือ
export function sweep(st, sim) { // เมืองรายทางที่เดินไปรับหลังสงบศึก
  const g = sim.cities.filter(q => !q.pt && q.own === 0 && !st.own[q.n] && city(q.n) && !isCap(st, q.n) && !Dip.allyOf(st, q.n)).map(q => q.n); for (const n of g) st.own[n] = 1; if (g.includes(st.atk?.from)) st.atk = null; if (g.includes(st.siege?.from)) { st.siege = null; st.sn = st.n; } return g;
}
export function levy(st, a, b) { // เมืองที่ยึดได้และใกล้สนามรบที่สุด 6 เมือง เรียกทัพมาช่วยกลางศึกได้ ครองมากเรียกได้หลายเมือง (กติกาอยู่ใน realm.js)
  const at = city(b), L = Object.keys(st.own).filter(n => n !== st.home && n !== a && n !== b && city(n)).map(n => { const c = city(n), R = Math.PI / 180; return [n, 6371 * Math.acos(Math.min(1, Math.sin(c.lat * R) * Math.sin(at.lat * R) + Math.cos(c.lat * R) * Math.cos(at.lat * R) * Math.cos((c.lon - at.lon) * R)))]; }).sort((p, q) => p[1] - q[1] || (p[0] < q[0] ? -1 : 1)).slice(0, 6); if (!L.length) return null;
  return { max: count(st) >= 12 ? 3 : count(st) >= 5 ? 2 : 1, c: L.map(([n, km]) => { const r = regionOf(n); return [n, r[2], r[3], 20 + Math.min(25, Math.round(km / 80))]; }) };
}
function garrison(st, army) { const [k, mx] = GARR[st.diff] || GARR.normal, p = Math.min(mx, Math.max(0, armyPop(army) - 14) * k), F = [['spear', .3, 1], ['sword', .25, 1], ['bow', .3, 1], ['horse', .15, 2]]; return p < 1 ? [] : F.map(([t, w, c]) => [t, Math.round(p * w / c)]).filter(q => q[1]); }
export function setup(st, a, b, def, army = st.army) { const B = bonus(st), lev = levy(st, a, b), home = def && a === st.home, cap = !def && isCap(st, b) ? { n: b, d: st.diff, lv: Math.min(5, foeLv(st) + (st.diff === 'easy' ? 0 : 1)) } : null, pal = a !== st.home && isCap(st, a); const sty = style(st.facs[0], a, st.home); return { ...(sty !== st.facs[0] ? { sty } : {}), home: st.home, ...(cap ? { cap } : {}), ...(pal ? { pal: 1 } : {}), ...(st.town ? { town: st.town } : {}), ...(army ? { army } : {}), from: a, target: b, def: def ? 1 : 0, lv: [st.gen.lv, foeLv(st)], xp: [st.gen.xp, 0], sub: [subs(st).map(q => ({ ...q })), [1, 1].map(() => ({ lv: Math.max(1, foeLv(st) - 1), xp: 0 }))], ...(kingGoes(st) || kingHome(st) ? { king: { lv: kingLv(count(st)), ...(kingHome(st) ? { home: 1 } : {}) } } : {}), aid: Dip.ready(st), ...(lev ? { lev } : {}), rice: [B.rice + (home ? 400 : 0) + Dip.trade(st) - (st.dip?.debt || 0), soft(st) ? Math.min(450, (might(st) - 1) * 20) : Math.min(900, (might(st) - 1) * 40)], units: [B.units, garrison(st, army)] }; } // ป้องกันเมืองหลวงมีเสบียงคลังหลวงเพิ่ม
export function result(st, c, win, sim, rnd = Math.random) { const R = battle(st, c, win, sim, rnd); return st.lost ? R : Dip.after(st, R, sim, rnd); }
function battle(st, c, win, sim, rnd) { // ปรับแผนที่หลังจบศึก คืนข้อความรายงาน
  const R = [], G = sim.teams[0].gen, K = capitals(st), A = st.atk; st.n++; if (G.lv > st.gen.lv) R.push('แม่ทัพเก็บยศใหม่ไว้ใช้ศึกหน้า'); st.gen = { lv: G.lv, xp: Math.round(G.xp) }; (sim.teams[0].subs || []).forEach((q, i) => { const o = subs(st)[i]; if (!o) return; if (q.lv > o.lv) R.push(`แม่ทัพรองคนที่ ${i + 1} ได้ยศใหม่ไว้ใช้ศึกหน้า`); st.sub[i] = { lv: q.lv, xp: Math.round(q.xp), ...(o.on || q.id ? { on: 1 } : {}) }; }); kingAfter(st, sim, R); st.caps ??= {};
  const mine = Object.keys(st.own), held = c.def && A && c.from === A.city; st.atk = null;
  if (c.def) {
    if (win) { st.won++; R.push(c.from === st.home ? `รักษาเมืองหลวง${c.from}ไว้ได้ ทัพหลวงข้าศึกถอยกลับไปแล้ว` : `รักษาเมือง${c.from}ไว้ได้`); if (c.from === st.home) st.sn = st.n; }
    else if (c.from !== st.home) { delete st.own[c.from]; R.push(`เสียเมือง${c.from}ให้ข้าศึก`); }
    else if (held && mortal(st)) { if (sim.over?.why === 'dom' && !A.last) { st.atk = { ...A, last: 1 }; R.push(`ข้าศึกล้อม${st.home}ไว้ได้ แต่วังยังไม่แตก เหลือโอกาสป้องกันอีกครั้งเดียว`); } else { st.lost = { from: c.target, n: st.n }; st.siege = null; R.push(`เสียเมืองหลวง${st.home} การพิชิตโลกจบลงแล้ว`); return R; } }
  } else if (win) { st.won++; st.own[c.target] = 1; const g0 = sim.cities.filter(q => !q.pt && q.own === 0 && !st.own[q.n] && city(q.n)).map(q => q.n), ally = g0.filter(n => Dip.allyOf(st, n)), ck = g0.filter(n => isCap(st, n) && !ally.includes(n)), g = g0.filter(n => !ally.includes(n) && !ck.includes(n)), bk = ally; for (const n of g) st.own[n] = 1; R.push(`ได้เมือง${c.target}` + (g.length ? ` และเมืองรายทาง ${g.join(' ')}` : '')); if (bk.length) R.push(`คืนเมืองรายทาง ${bk.join(' ')} ให้พันธมิตร`); if (ck.length) R.push(`${ck.join(' ')}เป็นเมืองหลวง ต้องยกทัพไปตีเองจึงจะแตก`); } else R.push(`ยังตีเมือง${c.target}ไม่ได้ กลับไปรวมทัพใหม่ได้`);
  submit(st, R); if (A && !held) { if (A.city === st.home) { if (!st.own[A.from]) st.atk = A; else { st.sn = st.n; R.push(`ยึด${A.from}ได้ ทัพที่จะมาตีเมืองหลวงจึงแตกไป`); } } else if (st.own[A.city]) { delete st.own[A.city]; R.push(`ไม่ได้ไปป้องกันเมือง${A.city} ข้าศึกจึงยึดคืนไป`); } }
  const was = new Set(mine); for (const n of K) if (st.own[n] && !was.has(n)) { st.caps[n] ??= st.n; const left = K.filter(k => !st.own[k]).length; R.push(`${n}เป็นเมืองหลวงที่ยึดได้ ` + (left ? `เหลืออีก ${left} แห่ง` : 'ครบทุกอาณาจักรแล้ว')); }
  const Z = st.siege; if (Z) { if (st.own[Z.from]) { st.siege = null; st.sn = st.n; R.push(`ยึด${Z.from}ได้ ทัพที่จะมาตีเมืองหลวงจึงแตกไป`); } else if (--Z.in <= 0 && !st.atk) { st.siege = null; st.atk = { city: st.home, from: Z.from, km: Z.km }; R.push(`ทัพหลวงข้าศึกจาก${Z.from}มาถึง${st.home}แล้ว ต้องกลับไปป้องกันเมืองหลวง ถ้าวังแตกการพิชิตโลกจะจบลง`); } else R.push(`ทัพหลวงข้าศึกจาก${Z.from}จะถึงเมืองหลวงในอีก ${Math.max(1, Z.in)} ศึก`); }
  if (st.atk || st.siege) return R; const own = Object.keys(st.own).filter(n => n !== st.home);
  if (mortal(st) && own.length + 1 >= SIEGE.min && st.n - (st.sn || 0) >= SIEGE.gap && rnd() < SIEGE.p) { const a = near(st, st.home); if (a) { st.siege = { from: a.from, km: a.km, in: SIEGE.warn }; R.push(`ข้าศึกรวมทัพหลวงที่${a.from} จะมาตีเมืองหลวง${st.home}ในอีก ${SIEGE.warn} ศึก ยึด${a.from}ก่อนได้ทัพนี้จะแตกไป`); return R; } }
  if (own.length >= 2 && rnd() < .32) { const L = own.map(n => near(st, n)).filter(Boolean).sort((a, b) => a.km - b.km).slice(0, 5), a = L[Math.floor(rnd() * L.length)]; if (a) { st.atk = a; R.push(`ข้าศึกจาก${a.from}กำลังยกมาตีเมือง${a.city} ไปป้องกันก่อน ไม่อย่างนั้นจะเสียเมือง`); } }
  return R;
}
// บรรทัดบอกผู้เล่นก่อนยกไปตีเมืองหลวง และจำนวนเมืองที่จะยอมตาม
export const capNote = (st, n) => { const f = ruler(st, n), k = realmOf(st, f).filter(c => !Dip.allyOf(st, c)).length; return `เมืองหลวงของ${FAC[f].name} กำแพงสองชั้น ทหารรักษาวัง ${guards(st.diff)} นาย กษัตริย์คุมทัพเอง` + (k ? ` ตีแตกแล้วอีก ${k} เมืองจะยอมสวามิภักดิ์` : ''); };
