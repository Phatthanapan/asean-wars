// โหมดพิชิตแผนที่โลก: เมืองที่ตีได้ส่งเสบียงและทัพหนุน แม่ทัพเก็บยศ ข้าศึกยกมาตีคืน (ไม่ยุ่งกับการวาดภาพ)
import { CITIES, city, frame } from './geo.js'; import { stat, lordOf, LAND, FAR } from './data.js';
// เจ้าของเมือง: เมืองในเขตของตัวเองหรือเมืองที่ไม่มีเจ้าของ ใช้อาณาจักรอื่นที่ใกล้ที่สุด
export const lord = (me, n) => { const l = lordOf(n); if (l && l !== me) return l; const c = city(n), R = Math.PI / 180; let b = 'hongsa', bd = -2; for (const f in LAND) if (f !== me) for (const m of LAND[f].split(' ')) { if (FAR.has(m)) continue; const q = city(m); if (!q) continue; const d = Math.sin(c.lat * R) * Math.sin(q.lat * R) + Math.cos(c.lat * R) * Math.cos(q.lat * R) * Math.cos((c.lon - q.lon) * R); if (d > bd) { bd = d; b = f; } } return b; };
const REG = [['ele', 'อุษาคเนย์', 'elephant', 1, c => c.lon > 90 && c.lon < 142 && c.lat < 23], ['gun', 'เอเชียตะวันออก', 'gun', 2, c => c.lon > 97 && c.lat >= 23], ['ind', 'อินเดีย', 'elephant', 1, c => c.lon > 66 && c.lat < 36], ['cav', 'เอเชียกลางและอาหรับ', 'horse', 2, c => c.lon > 30 && c.lat > 12], ['can', 'ยุโรป', 'cannon', 1, c => c.lon > -26 && c.lat > 36], ['spr', 'แอฟริกา', 'spear', 4, c => c.lon > -26], ['bow', 'อเมริกาและแปซิฟิก', 'bow', 4, () => true]];
export const regionOf = n => { const c = city(n); return REG.find(r => r[4](c)); };
export const fresh = (home, facs, diff) => ({ v: 1, home, facs, diff, own: { [home]: 1 }, gen: { lv: 1, xp: 0 }, n: 0, won: 0, atk: null });
export const total = () => CITIES.length;
export const count = st => Object.keys(st.own).length;
const pairs = st => { const own = Object.keys(st.own).map(city).filter(Boolean), L = []; for (const c of CITIES) { if (st.own[c.n]) continue; let b = null; for (const o of own) { const f = frame(o, c); if (!f.err && (!b || f.km < b.km)) b = { n: c.n, from: o.n, km: f.km, r: c.r }; } if (b) L.push(b); } return L.sort((a, b) => a.km - b.km); };
export const targets = st => new Map(pairs(st).filter((p, i) => p.km <= 1300 || i < 8).map(p => [p.n, p]));
const soft = st => st.diff === 'easy'; // ระดับง่าย: ข้าศึกแข็งขึ้นช้าลงครึ่งหนึ่งเมื่อครองเมืองมากขึ้น
export const foeLv = st => soft(st) ? Math.min(3, 1 + Math.floor(count(st) / 12)) : Math.min(5, 1 + Math.floor(count(st) / 6));
export function bonus(st) { // ทัพหนุนจากภูมิภาคที่ครอง ไม่นับเมืองหลวง
  const n = {}; for (const c in st.own) if (c !== st.home) { const r = regionOf(c); (n[r[0]] ??= [r, 0])[1]++; } const L = Object.values(n).sort((a, b) => b[1] - a[1]).slice(0, 3), units = L.map(([r, k]) => [r[2], r[3] * (k >= 4 ? 2 : 1)]); return { rice: Math.min(1200, (count(st) - 1) * 60), units, text: L.map(([r], i) => `${stat(st.facs[0], r[2]).name} ${units[i][1]} จาก${r[1]}`) };
}
export function setup(st, a, b, def) { const B = bonus(st); return { from: a, target: b, def: def ? 1 : 0, lv: [st.gen.lv, foeLv(st)], xp: [st.gen.xp, 0], rice: [B.rice, soft(st) ? Math.min(450, (count(st) - 1) * 20) : Math.min(900, (count(st) - 1) * 40)], units: [B.units, []] }; }
export function result(st, c, win, sim, rnd = Math.random) { // ปรับแผนที่หลังจบศึก คืนข้อความรายงาน
  const R = [], G = sim.teams[0].gen; st.n++; if (G.lv > st.gen.lv) R.push('แม่ทัพเก็บยศใหม่ไว้ใช้ศึกหน้า'); st.gen = { lv: G.lv, xp: Math.round(G.xp) };
  if (c.def) { if (win) { st.won++; R.push(`รักษาเมือง${c.from}ไว้ได้`); } else if (c.from !== st.home) { delete st.own[c.from]; R.push(`เสียเมือง${c.from}ให้ข้าศึก`); } } else if (win) { st.won++; st.own[c.target] = 1; const g = sim.cities.filter(q => !q.pt && q.own === 0 && !st.own[q.n] && city(q.n)).map(q => q.n); for (const n of g) st.own[n] = 1; R.push(`ได้เมือง${c.target}` + (g.length ? ` และเมืองรายทาง ${g.join(' ')}` : '')); } else R.push(`ยังตีเมือง${c.target}ไม่ได้ กลับไปรวมทัพใหม่ได้`);
  if (st.atk && !(c.def && c.from === st.atk.city)) { if (st.own[st.atk.city]) { delete st.own[st.atk.city]; R.push(`ไม่ได้ไปป้องกันเมือง${st.atk.city} ข้าศึกจึงยึดคืนไป`); } } st.atk = null;
  const own = Object.keys(st.own).filter(n => n !== st.home); if (own.length >= 2 && rnd() < .32) { const L = own.map(n => { let b = null; for (const q of CITIES) if (!st.own[q.n]) { const f = frame(city(n), q); if (!f.err && (!b || f.km < b.km)) b = { city: n, from: q.n, km: f.km }; } return b; }).filter(Boolean).sort((a, b) => a.km - b.km).slice(0, 5); const a = L[Math.floor(rnd() * L.length)]; if (a) { st.atk = a; R.push(`ข้าศึกจาก${a.from}กำลังยกมาตีเมือง${a.city} ไปป้องกันก่อน ไม่อย่างนั้นจะเสียเมือง`); } }
  return R;
}
