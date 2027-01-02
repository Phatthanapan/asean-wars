// เหตุการณ์ระหว่างศึกในโหมดพิชิตแผนที่โลก: เกิดหลังจบศึก ให้เลือกวิธีรับมือเมื่อไรก็ได้ก่อนจบศึกหน้า ไม่เลือกก็เป็นไปตามทางเดิมของมัน (กติกาล้วน ไม่ยุ่งกับหน้าจอ)
// เก็บใน st.evt = { in: { k ชนิด, c เมือง, n เกิดหลังศึกที่, a, b อาณาจักรที่เกี่ยว }, mod: { rice, cut, add } ผลที่รอใช้ในศึกหน้า, last: เกิดล่าสุดศึกที่, old: ชนิดล่าสุด }
import { city, CITIES } from './geo.js'; import { FAC, CAP, UN, stat } from './data.js'; import { allies } from './dip.js'; import * as Rival from './rival.js';
export const GAP = 2, ODDS = .5; // เว้นอย่างน้อยกี่ศึก และโอกาสต่อศึก
const easy = st => st.diff === 'easy', own = st => Object.keys(st.own).filter(n => n !== st.home && city(n)), pick = (L, rnd) => L[Math.floor(rnd() * L.length)], nm = f => FAC[f].name;
const loose = st => own(st).filter(n => !st.gov?.[n] && !Object.values(CAP).includes(n)); // เมืองที่ไม่มีเจ้าเมืองเฝ้าและไม่ใช่เมืองหลวง
// at(st, rnd) = เมืองที่เกิดเหตุ null = ยังเกิดไม่ได้   o = ทางเลือก { b ปุ่ม, rice, cut สัดส่วนทหารที่เสีย, add ทหารที่ได้, lose เสียเมือง, save เมืองพันธมิตรรอด, t ผลที่เล่า }   d = ทางที่เกิดเองเมื่อไม่เลือก
const sick = st => easy(st) ? .08 : .15;
export const EV = {
  crop: { w: 3, ic: 'granary', at: (st, r) => pick(Object.keys(st.own), r), h: e => `ข้าวอุดมที่${e.c}`, p: () => 'ปีนี้ฝนดี ข้าวล้นยุ้ง ชาวเมืองถามว่าจะให้ทำอย่างไรกับข้าวที่เหลือ', d: 0, o: () => [{ b: 'เก็บเข้าคลังหลวง', rice: 300, t: 'ข้าวขึ้นเกวียนตามทัพไปแล้ว' }, { b: 'แจกจ่ายชาวเมือง', add: [['spear', 6], ['bow', 4]], t: 'ชายฉกรรจ์ซาบซึ้ง ขอสมัครเข้าทัพ' }] },
  sick: { w: 2, ic: 'wat', army: 1, at: (st, r) => pick(Object.keys(st.own), r), h: e => `โรคระบาดที่${e.c}`, p: () => 'ไข้ระบาดในเมืองและลามเข้าค่ายทหาร หมอหลวงขอเสบียงและยา', d: 1, o: st => [{ b: 'ตั้งโรงหมอหลวง', rice: -250, t: 'หมอหลวงคุมโรคไว้ได้ ทหารปลอดภัย' }, { b: 'แยกคนป่วยออกจากทัพ', cut: sick(st), t: 'ทัพเดินต่อโดยทิ้งคนป่วยไว้ข้างหลัง' }] },
  rebel: { w: 2, ic: 'barracks', min: 6, at: (st, r) => pick(loose(st).filter(n => n !== st.atk?.city), r), h: e => `${e.c}คิดก่อกบฏ`, p: (st, e) => `เมืองนี้ไม่มีเจ้าเมืองเฝ้า ขุนนางเก่าจึงปลุกชาวเมืองให้กลับไปหา${nm(Rival.ruler({ ...st, own: {} }, e.c))}`, d: st => easy(st) ? 3 : 2, o: st => [{ b: 'ส่งเสบียงปลอบขวัญ', rice: -200, t: 'ชาวเมืองสงบลงและยอมอยู่ใต้ธงเรา' }, { b: 'แบ่งทหารไปปราบ', cut: .1, t: 'กบฏแตกพ่าย เมืองยังเป็นของเรา' }, { b: 'ปล่อยเมืองไป', lose: 1, t: 'เมืองเปลี่ยนธงไปแล้ว' }, ...(easy(st) ? [{ b: '', hide: 1, t: 'ชาวเมืองสงบลงเอง' }] : [])] },
  trade: { w: 2, ic: 'foreign', at: (st, r) => pick(Object.keys(st.own), r), h: e => `พ่อค้าปืนมาที่${e.c}`, p: () => 'เรือสินค้าจากแดนไกลเทียบท่า พ่อค้าเสนอขายปืนพร้อมคนยิง', d: 2, o: () => [{ b: 'ซื้อปืนไฟ', rice: -200, add: [['gun', 5]], t: 'พลปืนจะเข้าทัพในศึกหน้า' }, { b: 'ซื้อปืนใหญ่', rice: -300, add: [['cannon', 2]], t: 'ปืนใหญ่จะเข้าทัพในศึกหน้า' }, { b: 'ไม่ซื้อ', t: 'พ่อค้าแล่นเรือต่อไป' }] },
  flood: { w: 2, ic: 'house', army: 1, at: (st, r) => pick(Object.keys(st.own), r), h: e => `น้ำหลากที่${e.c}`, p: () => 'น้ำเหนือบ่ามาเร็วกว่าทุกปี นาข้าวกำลังจะจม', d: 1, o: st => [{ b: 'ให้ทหารทำคันกั้นน้ำ', cut: easy(st) ? .05 : .08, t: 'นารอด แต่ทหารส่วนหนึ่งต้องอยู่ซ่อมคันดิน' }, { b: 'ยอมเสียนา', rice: -200, t: 'ข้าวจมไปกับน้ำ ทัพยังครบ' }] },
  leave: { w: 2, ic: 'house', army: 1, at: (st, r) => pick(Object.keys(st.own), r), h: () => 'ทหารอยากกลับไปเกี่ยวข้าว', p: (st, e) => `รบติดต่อกันมานาน ทหารชาว${e.c}ขอกลับบ้านในฤดูเก็บเกี่ยว`, d: 1, o: () => [{ b: 'ให้กลับบ้าน', cut: .12, rice: 300, t: 'ทหารกลับไปเกี่ยวข้าว และส่งข้าวมาเลี้ยงทัพ' }, { b: 'จ่ายเบี้ยเลี้ยงให้อยู่ต่อ', rice: -150, t: 'ทหารรับเบี้ยเลี้ยงและอยู่ต่อ' }] },
  flee: { w: 0, ic: 'house', h: e => `คนลี้ภัยมาถึง${e.c}`, p: (st, e) => `ชาวเมืองหนีศึกระหว่าง${nm(e.a)}กับ${nm(e.b)}มาขอพึ่งเรา`, d: 1, o: () => [{ b: 'รับไว้ทั้งหมด', rice: -120, add: [['spear', 6], ['sword', 4]], t: 'คนหนุ่มในกลุ่มขออาสาเข้าทัพ' }, { b: 'ให้เสบียงแล้วส่งเดินทางต่อ', t: 'ขบวนคนลี้ภัยเดินทางต่อไป' }] },
  ally: { w: 0, ic: 'hq', fac: 'b', h: e => `${nm(e.a)}กำลังตี${e.c}`, p: (st, e) => `${nm(e.b)}พันธมิตรของเราส่งม้าเร็วมาขอความช่วยเหลือ` + (CAP[e.b] === e.c ? ` เมืองนี้เป็นเมืองหลวง ถ้าแตก${nm(e.b)}จะสิ้นอำนาจและพันธมิตรจบลง` : ''), d: 1, o: (st, e) => [{ b: 'ส่งเสบียงไปช่วย', rice: -200, save: 1, t: `${e.c}ยืนหยัดไว้ได้ ${nm(e.b)}ขอบคุณเรา` }, { b: 'ไม่ช่วย', fall: 1, t: `${nm(e.a)}ยึด${e.c}ไปแล้ว` }] },
};
const box = st => st.evt ??= { in: null, mod: null, last: 0 }, N = o => o.reduce((a, q) => a + q[1], 0);
export const now = st => st.evt?.in || null;
export const head = (st, e = now(st)) => EV[e.k].h(e), body = (st, e = now(st)) => EV[e.k].p(st, e);
export const options = (st, e = now(st)) => EV[e.k].o(st, e).filter(o => !o.hide);
const dflt = (st, e) => { const d = EV[e.k].d; return typeof d === 'function' ? d(st) : d; };
export const deflt = st => EV[now(st).k].o(st, now(st))[dflt(st, now(st))]; // สิ่งที่จะเกิดถ้าไม่เลือก
export function effect(st, o) { // ผลต่อเรา เขียนให้เห็นก่อนกด
  const L = []; if (o.rice) L.push(`เสบียงศึกหน้า ${o.rice > 0 ? '+' : '−'}${Math.abs(o.rice)}`); if (o.cut) L.push(`เสียทหารราว ${Math.round(o.cut * 100)}%`); if (o.add) L.push('ได้' + o.add.map(([t, n]) => `${stat(st.facs[0], t).name} ${n}`).join(' ')); if (o.lose) L.push('เสียเมืองนี้'); if (o.save) L.push('เมืองรอด'); if (o.fall) L.push('พันธมิตรเสียเมืองนี้'); return L.join(' ') || 'ไม่มีผลกับทัพ';
}
function apply(st, e, o) { // ลงผล คืนข้อความ
  const B = box(st), m = B.mod ??= { rice: 0, cut: 0, add: [] }; if (o.rice) m.rice += o.rice; if (o.cut) m.cut = Math.min(.4, m.cut + o.cut); if (o.add) m.add.push(...o.add.map(q => [...q])); let t = o.t;
  if (o.lose && st.own[e.c] && e.c !== st.home) { const to = Rival.ruler({ ...st, own: {} }, e.c); delete st.own[e.c]; if (st.gov) delete st.gov[e.c]; Rival.lose(st, e.c, to); if (st.atk?.city === e.c) st.atk = null; t = `${e.c}เปลี่ยนไปอยู่ใต้ธง${nm(to)}แล้ว`; }
  if (o.fall && Rival.ruler(st, e.c) === e.b && !st.own[e.c]) Rival.take(st, e.a, e.c, e.b); if (o.save) { Rival.tell(st, { k: 'held', c: e.c, a: e.a, b: e.b }); const a = st.dip?.al?.[e.b]; if (a) a.n = st.n; } // ช่วยแล้วเขาไม่ตัดไมตรีไปอีกพักหนึ่ง
  B.in = null; return t;
}
const valid = (st, e) => city(e.c) && (['ally'].includes(e.k) ? !st.own[e.c] && !!st.dip?.al?.[e.b] && Rival.ruler(st, e.c) === e.b && !Rival.gone(st, e.a) : !!st.own[e.c]); // สถานการณ์เปลี่ยนไปแล้วหรือยัง
export function choose(st, i) { const e = now(st); if (!e) return null; if (!valid(st, e)) { st.evt.in = null; return 'เรื่องนี้จบไปแล้ว'; } const o = options(st, e)[i]; return o ? apply(st, e, o) : null; }
const force = (st, sim) => { const a = sim?.rlPack?.()?.army || st.army; let n = 0; for (const k in a?.u || {}) if (k !== 'cart' && UN[k]) n += a.u[k] * UN[k].pop; return n; };
export function after(st, R, sim, rnd = Math.random) { // เรียกหลังจบทุกศึก เพิ่มข้อความลงใน R
  const B = box(st), e = B.in; if (e && !valid(st, e)) B.in = null; else if (e && st.n > e.n) { const o = EV[e.k].o(st, e)[dflt(st, e)]; R.push(`${head(st, e)}: ${apply(st, e, o)}`); }
  const W = Rival.step(st, rnd, { on: B.in || st.n < 3 ? 1 : 0, c: B.in?.c }), hl = Rival.headline(st, W.news); if (!B.in) { const q = W.ally ? { k: 'ally', ...W.ally } : roll(st, W.news, sim, rnd); if (q) { B.in = { ...q, n: st.n }; B.last = st.n; B.old = q.k; R.unshift(`${head(st)} เปิดข่าวโลกเพื่อเลือกวิธีรับมือ`); } }
  if (hl) R.push('ข่าวโลก ' + hl); return R;
}
function roll(st, news, sim, rnd) {
  const B = st.evt; if (st.n < 2 || st.n - (B.last || -9) < GAP || rnd() >= ODDS) return null; const big = force(st, sim) >= 14, hm = city(st.home), w = news.find(q => (q.k === 'take' || q.k === 'fall') && Math.hypot(city(q.c).lon - hm.lon, city(q.c).lat - hm.lat) < 30);
  if (w && B.old !== 'flee' && rnd() < .5) { const c = city(w.c), t = Object.keys(st.own).map(city).filter(Boolean).sort((a, b) => Math.hypot(a.lon - c.lon, a.lat - c.lat) - Math.hypot(b.lon - c.lon, b.lat - c.lat))[0]; if (t) return { k: 'flee', c: t.n, a: w.a, b: w.b }; }
  const K = Object.keys(EV).filter(k => EV[k].w && k !== B.old && (!EV[k].army || big) && Object.keys(st.own).length >= (EV[k].min || 1)); let s = K.reduce((a, k) => a + EV[k].w, 0) * rnd(), k = K[0]; for (k of K) if ((s -= EV[k].w) < 0) break; const c = EV[k].at(st, rnd), P = sim?.opt?.camp; return c && !(k === 'rebel' && P && [P.from, P.target].includes(c)) ? { k, c } : null;
}
export function spoils(st, c, army) { // ใส่ผลที่รออยู่ลงในศึกที่กำลังจะเริ่ม c = { rice, units } ของเรา คืน { rice, units, army }
  const m = st.evt?.mod; if (!m) return { ...c, army }; const a = army && { ...army, rice: Math.max(0, (army.rice || 0) + m.rice), u: Object.fromEntries(Object.entries(army.u).map(([t, n]) => [t, t === 'cart' ? n : n - Math.round(n * m.cut)])) }; return { ...c, rice: c.rice + m.rice, units: [...c.units, ...m.add], army: a };
}
export const spent = st => { if (st.evt) st.evt.mod = null; }; // ศึกเริ่มแล้ว ผลใช้ไปแล้ว
export const waiting = st => { const m = st.evt?.mod; return m ? effect(st, { rice: m.rice, cut: m.cut, add: N(m.add) ? Object.entries(m.add.reduce((o, [t, n]) => (o[t] = (o[t] || 0) + n, o), {})) : null }) : ''; };
export function clean(v, n, me) { // ตรวจช่องนี้ในเซฟที่รับมาจากเครื่องอื่น
  const O = x => x && typeof x === 'object' && !Array.isArray(x), I = x => Number.isInteger(x) && x >= 0 && x <= 1e6, F = f => typeof f === 'string' && f !== me && Object.hasOwn(FAC, f); if (!O(v)) return undefined; const o = { in: null, mod: null, last: I(v.last) ? Math.min(v.last, n) : 0 }, e = v.in, m = v.mod; if (typeof v.old === 'string' && Object.hasOwn(EV, v.old)) o.old = v.old;
  if (O(e) && typeof e.k === 'string' && Object.hasOwn(EV, e.k) && typeof e.c === 'string' && city(e.c) && I(e.n) && (!['ally', 'flee'].includes(e.k) || (F(e.a) && F(e.b) && e.a !== e.b))) o.in = { k: e.k, c: e.c, n: Math.min(e.n, n), ...(F(e.a) && F(e.b) ? { a: e.a, b: e.b } : {}), ...(e.seen ? { seen: 1 } : {}) };
  if (O(m)) o.mod = { rice: Number.isInteger(m.rice) ? Math.max(-900, Math.min(900, m.rice)) : 0, cut: typeof m.cut === 'number' && m.cut > 0 ? Math.min(.4, m.cut) : 0, add: (Array.isArray(m.add) ? m.add : []).filter(q => Array.isArray(q) && typeof q[0] === 'string' && Object.hasOwn(UN, q[0]) && q[0] !== 'general' && Number.isInteger(q[1]) && q[1] > 0 && q[1] < 13).slice(0, 6).map(q => [q[0], q[1]]) }; return o;
}
