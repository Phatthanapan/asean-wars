// ศึกประวัติศาสตร์และด่านฝึก: สนาม กองทัพ เป้าหมาย และเหตุการณ์ของแต่ละด่าน ไม่ยุ่งกับการวาดภาพ (หน้าจออยู่ใน scenui.js)
// S.sc = { id, v } ค่าใน v ต้องแปลงเป็น JSON ได้ เพราะเซฟไปกับศึก
import { Math } from './dmath.js'; import { MAPS, H, N, CELL, ground } from './world.js'; import { UN, XP, HIST } from './data.js'; import { WarAI } from './war.js';
const Q = Math.SQRT1_2, { abs, max, min, sin, cos, hypot, round, atan2 } = Math, ss = (a, b, x) => { x = min(1, max(0, (x - a) / (b - a))); return x * x * (3 - 2 * x); };
const near1 = (v, L, r = 12) => max(...L.map(f => 1 - ss(r * .45, r, abs(v - f)))), F = L => L.map(([x, z, w, d]) => ({ x, z, w, d }));

/* ---------- สนามเฉพาะศึก: ไม่ขึ้นในรายการแผนที่ของเกมปกติ ---------- */
const island = (x, z) => { const a = hypot(x + 24, z - 14); let d = abs(a - 55) + 2; const fd = max(...FORD_A.map(([p, q]) => 1 - ss(6, 13, hypot(x - p, z - q)))); const t = (x + 24) * Q + (z - 14) * Q, u = abs((x + 24) * Q - (z - 14) * Q); if (abs(t) > 55) d = min(d, u + 2.5 + 2 * sin(t * .09)); return { d, ford: d < 20 && abs(a - 55) < 16 ? fd : 0 }; }, FORD_A = [[31, 9], [-19, -41], [-29, 69]];
const chX = z => 27 * sin(z * .034), SM = {
  s_suri: { name: 'ทุ่งภูเขาทอง', fields: F([[-104, 40, 18, 14], [-46, 100, 14, 16], [10, 92, 16, 12], [-88, -18, 14, 14], [30, 40, 14, 14], [-10, -60, 16, 12]]), roads: [[-76, 76, -18, 61], [-18, 61, 76, -76], [-76, 76, -61, 18], [-61, 18, 76, -76]],
    river(x, z) { const s = (x + z) * Q, u = (x - z) * Q; return { d: abs(u + 56 - 4 * sin(s * .06)) + 3.5, ford: near1(s, [-30, 30]) }; } },
  s_ayut: { name: 'พระนครศรีอยุธยา', bases: [{ x: -24, z: 14 }, { x: 92, z: -86 }], fields: F([[-44, 32, 10, 10], [-6, 32, 10, 10], [84, 46, 16, 14], [-80, -58, 14, 16], [44, -60, 16, 12], [-98, 74, 14, 16]]), roads: [[-24, 14, 31, 9], [31, 9, 100, 14], [-24, 14, -19, -41], [-19, -41, -10, -108], [-24, 14, -29, 69], [-29, 69, -26, 112]], river: island },
  s_chin: { name: 'ปากน้ำเจ้าพระยา', navy: 1, bases: [{ x: 34, z: -62 }, { x: -94, z: 64 }], fields: F([[66, -40, 16, 14], [-70, -30, 16, 14], [64, 10, 14, 14], [-60, -88, 14, 14]]), roads: [[34, -62, 62, 20], [62, 20, 50, 74]],
    river(x, z) { const w = (x - chX(z)) * .88; let d = abs(w) - 5 - 11 * Math.exp(-((z - 8) / 26) * ((z - 8) / 26)); d = max(d, 24 - hypot(w, (z - 8) * .7)); return { d: min(d, 92 - z + 4 * sin(x * .07)), ford: 0 }; } },
  s_satong: { name: 'แม่น้ำสะโตง', bases: [{ x: 84, z: 20 }, { x: -96, z: -84 }], fields: F([[90, 62, 16, 14], [84, -40, 16, 14], [-86, 52, 14, 16], [-74, -56, 14, 14], [-96, 6, 12, 14]]), roads: [[-96, -84, -30, 10], [-88, 70, -30, 10], [-30, 10, 84, 20]],
    river(x, z) { return { d: abs(x - 6 * sin(z * .045)) - 10, ford: near1(z, [10], 15) }; } },
  s_nong: { name: 'หนองสาหร่าย', fields: F([[-92, 30, 16, 14], [-30, 92, 14, 14], [88, -24, 14, 16], [20, -96, 16, 12]]), roads: [[-76, 76, 6, -6], [6, -6, 76, -76], [6, -6, -70, -60]],
    river(x, z) { const p = (a, b, r) => hypot(x - a, z - b) - r - 2 * sin(atan2(z - b, x - a) * 3); return { d: min(p(-30, 4, 9), p(34, 34, 4), p(-62, -50, 2)), ford: 0 }; } },
  s_lovek: { name: 'กรุงละแวก', bases: [{ x: -84, z: 66 }, { x: 40, z: -34 }], fields: F([[-98, 28, 14, 14], [-44, 92, 14, 14], [56, 66, 18, 14], [-40, -88, 16, 14]]), roads: [[-84, 66, -18, 8], [-18, 8, 40, -34], [40, -34, 48, 70]], river(x, z) { return { d: 106 - x + 5 * sin(z * .05), ford: 0 }; } },
};
for (const k in SM) Object.defineProperty(MAPS, k, { value: { desc: '', navy: 0, ...SM[k] } }); // ไม่ enumerable จึงไม่โผล่ในหน้าเลือกแผนที่

/* ---------- เครื่องมือของด่าน ---------- */
const HARD = { easy: .55, normal: 1, hard: 1.3, brutal: 1.55 }, kd = S => HARD[S.opt.diff] || 1, cnt = (S, n) => max(1, round(n * kd(S)));
const GAP = { elephant: 5, general: 5, elegun: 5, cannon: 4.5, cart: 4.5, horse: 3, warboat: 7, gunboat: 8 };
function put(S, team, x, z, L, yaw = 0, set) { // วางกองเป็นแถว หันหน้าไปทาง yaw
  const ids = [], dx = sin(yaw), dz = cos(yaw); let back = 0; for (const [t, n] of L) { const g = GAP[t] || 1.9, w = max(1, min(n, Math.ceil(Math.sqrt(n) * 1.7))); for (let i = 0; i < n; i++) { const c = (i % w - (w - 1) / 2) * g, b = back + Math.floor(i / w) * g, e = S.addU(t, team, x + dz * c - dx * b, z - dx * c - dz * b); e.yaw = yaw; if (set) Object.assign(e, set); ids.push(e.id); } back += Math.ceil(n / w) * g; } return ids;
}
const one = (S, team, t, x, z, yaw, set) => S.ents.get(put(S, team, x, z, [[t, 1]], yaw, set)[0]), hp = (e, n) => { e.hp = e.mhp = n; return e; };
const at = (S, id) => { const e = S.ents.get(id); return e && e.hp > 0 ? e : null; }, live = (S, L) => L.filter(i => at(S, i)), far = (a, b) => hypot(a.x - b.x, a.z - b.z), men = (S, team, p, r, f) => { let n = 0; for (const e of S.ents.values()) if (e.k === 'u' && e.team === team && e.type !== 'cart' && !e.npc && far(e, p) < r && (!f || f(e))) n++; return n; };
const go = (S, ids, x, z, t = 'amove') => { const a = S.ents.get(ids[0]); if (a) S.order(a.team, ids, { t, x, z }); }, hit = (S, id, tid) => { const e = S.ents.get(id); if (e && !(e.o.t === 'attack' && e.o.id === tid)) S.order(e.team, [id], { t: 'attack', id: tid }); };
const push = (S, ids, x, z) => { const L = live(S, ids).filter(i => { const e = S.ents.get(i); return e.o.t === 'idle' && !e.tg && hypot(e.x - x, e.z - z) > 9; }); if (L.length) go(S, L, x, z); }; // คนที่ว่างอยู่ให้เดินต่อไปยังจุดหมาย
const say = (S, t, bad, p) => S.ev.push({ e: 'say', t, bad: bad ? 1 : 0, ...(p ? { at: [p.x, p.z] } : {}) }), lead = (S, team, lv, nm) => { const G = S.teams[team].gen, g = S.gen(team); G.lv = lv; G.xp = XP[lv - 1]; hp(g, round(S.su[team].general.hp * (1 + .22 * (lv - 1)))); if (nm) g.nm = nm; return g; };
function end(S, win, msg) { if (S.over) return; const d = SCEN[S.sc.id]; S.sc.star = win ? [1, ...d.bonus.map(b => b.ok(S, S.sc.v) ? 1 : 0)] : null; S.over = { win: win ? 0 : 1, t: S.t, why: 'sc', msg }; }
function city(S, team, x, z, o = {}) { // เมืองพร้อมกำแพง
  const s = team ? -1 : 1, B = (t, a, b) => S.addB(t, team, x + a * s, z + b * s, 0, 1), hq = B('hq', 0, 0); for (const [t, a, b] of o.b || []) B(t, a, b); if (!o.open) S.wallUp(team, S.ring(team, 1), { free: 1 }); return hq;
}
const gates = (S, team) => [...S.ents.values()].filter(e => e.type === 'gate' && e.team === team), pct = (a, b) => round(max(0, a / b) * 100) + '%', mmss = t => { t = max(0, Math.ceil(t)); return Math.floor(t / 60) + ':' + String(t % 60).padStart(2, '0'); };
const fakeAI = (S, v) => ({ S, i: 1, s: v.da ??= {}, d: { tell: S.opt.diff === 'easy' ? .9 : S.opt.diff === 'hard' ? .65 : .78, h: S.opt.diff === 'hard' } });
const W = 'https://en.wikipedia.org/wiki/', SP = 'https://www.silpa-mag.com/?p=';

export const SCEN = {
  /* ===== 1 ถ่วงเวลาให้พระราชาถอยเข้าเมือง ===== */
  suri: {
    n: 'พระสุริโยทัย', yr: 'พ.ศ. 2091', kind: 'ช่วยพระราชา', map: 's_suri', facs: ['ayut', 'hongsa'], min: '4 นาที',
    brief: ['ทัพตะเบ็งชะเวตี้มาตั้งหน้ากรุง สมเด็จพระมหาจักรพรรดิเสด็จออกไปดูกำลังข้าศึก แล้วถูกล้อมอยู่กลางทุ่ง', 'คุณคุมกองช้างของพระสุริโยทัย ไปให้ถึงพระราชา แล้วเอาช้างเข้าขวางพระเจ้าแปรจนพระราชาถอยเข้าเมืองได้'],
    tip: 'พระเจ้าแปรจะเลิกไล่พระราชาเมื่อช้างพระสุริโยทัยเข้าไปใกล้ ท่าข้ามคลองเป็นที่ยันข้าศึกได้ดี จะท้าชนช้างก็ได้ แต่ถ้าแพ้จะเสียพระสุริโยทัย', bonus: [{ n: 'พระสุริโยทัยปลอดภัย', ok: (S, v) => !!at(S, v.q) }, { n: 'พระราชาเหลือกำลังเกินครึ่ง', ok: (S, v) => { const k = at(S, v.k); return !!k && k.hp > k.mhp * .5; } }],
    win: 'พระมหาจักรพรรดิเข้าเมืองได้', lose: 'เสียพระมหาจักรพรรดิกลางทุ่ง', cam: [4, 34],
    real: 'ฉบับหลวงประเสริฐฯ บันทึกว่าพระอัครมเหสีและพระราชบุตรีสิ้นพระชนม์บนคอช้าง ฉบับพระราชหัตถเลขาเล่าว่าพระสุริโยทัยไสช้างเข้าขวางพระเจ้าแปรแล้วถูกฟัน ส่วนคำให้การชาวกรุงเก่าที่พม่าจดจากเชลยว่าคนที่ออกรบคือพระราชธิดาชื่อบรมดิลก หลักฐานจึงไม่ตรงกันว่าใครสิ้นพระชนม์และรบกับใคร',
    game: 'จำนวนทหาร การถูกล้อมกลางทุ่ง และตอนจบที่พระสุริโยทัยรอดได้ แต่งขึ้นเพื่อให้เล่นได้', src: [['ใครสิ้นพระชนม์กันแน่ (ศิลปวัฒนธรรม)', SP + '143129'], ['เรื่องมหาบรมดิลก', SP + '7191']],
    setup(S, v) {
      city(S, 0, -76, 76, { b: [['house', -17, 4], ['granary', -3, -19], ['tower', 17, -4]] }); const k = one(S, 0, 'elephant', 56, -38, -.8, { npc: 1, nm: 'พระมหาจักรพรรดิ', sm: .5 }); hp(k, 2600); v.k = k.id; put(S, 0, 50, -34, [['spear', 6]], 2.3); put(S, 0, 0, 42, [['general', 1]], 2.3); v.q = lead(S, 0, 2, 'พระสุริโยทัย').id; put(S, 0, -8, 48, [['elephant', 2], ['spear', 10], ['sword', 8], ['bow', 6]], 2.3); put(S, 0, -2, 60, [['horse', 4]], 2.3);
      v.ring = []; for (const [x, z, y] of [[70, -28, -2], [66, -54, -.8], [44, -52, .6]]) v.ring.push(...put(S, 1, x, z, [['sword', cnt(S, 4)], ['bow', cnt(S, 1)]], y)); put(S, 1, 84, -76, [['general', 1]], -.8); v.p = lead(S, 1, 3, 'พระเจ้าแปร').id; { const p = at(S, v.p); hp(p, round(p.mhp * (.8 + .6 * kd(S)))); } v.hunt = put(S, 1, 88, -82, [['elephant', cnt(S, 2)], ['horse', cnt(S, 6)], ['sword', cnt(S, 6)]], -.8); v.ph = 0; v.home = [-76, 76]; v.w = 0;
    },
    tick(S, v) {
      const k = at(S, v.k), q = at(S, v.q), p = at(S, v.p); if (!k) return end(S, 0, 'พระมหาจักรพรรดิสิ้นพระชนม์กลางทุ่ง กรุงศรีอยุธยาเสียขวัญทั้งเมือง');
      if (v.ph === 0) { v.zones = [{ x: k.x, z: k.z, r: 13, c: 0xffd34d }]; for (const i of live(S, v.ring)) if (!S.ents.get(i).tg) hit(S, i, v.k); if (men(S, 0, k, 15) >= 11 || S.t > 80) { v.ph = 1; v.t1 = S.t; v.zones = [{ x: -76, z: 76, r: 22, c: 0x9fe07a }]; say(S, S.t > 80 ? 'พระราชาตีฝ่าออกมาเอง เข้าไปคุ้มกันเร็ว' : 'ถึงองค์พระราชาแล้ว คุ้มกันกลับเข้าเมือง'); S.ev.push({ e: 'wave', team: 1, n: 1, q: 1 }); say(S, 'พระเจ้าแปรไสช้างไล่มาแล้ว เอาช้างพระสุริโยทัยเข้าขวาง', 1, p); } return; }
      if (hypot(k.x + 76, k.z - 76) < 23) return end(S, 1, 'พระมหาจักรพรรดิเสด็จเข้าเมืองได้ ' + (q ? 'และพระสุริโยทัยกลับมาด้วยกัน' : 'ด้วยชีวิตของพระสุริโยทัย'));
      const r = (S.t - v.t1) % 21; if (r > 15) { if (!v.rs) { v.rs = 1; S.order(0, [v.k], { t: 'idle' }); say(S, 'ช้างทรงเหนื่อย ต้องพักครู่หนึ่ง'); } } else if (v.rs || k.o.t === 'idle' || r < 1) { v.rs = 0; go(S, [v.k], -76 + 16, 76 - 4, 'move'); }
      if (p) { const t = q && far(q, p) < 17 ? q.id : v.k; if (t !== v.pt) { v.pt = t; if (t === v.q) say(S, 'พระสุริโยทัยขวางพระเจ้าแปรไว้ได้แล้ว'); } if (p.type && !p.du) { if (S.seen(1, S.ents.get(t))) hit(S, v.p, t); else push(S, [v.p], k.x, k.z); } }
      for (const i of live(S, v.hunt)) { const e = S.ents.get(i); if (e.o.t === 'idle' && !e.tg) go(S, [i], k.x, k.z); } if (S.t - v.t1 > v.w * 20 + 6 && v.w < 8) { v.w++; const a = v.w % 3 === 2, n = p ? 1 : .6; if (v.w === 2) say(S, 'ม้าข้าศึกอ้อมมาดักที่ท่าข้ามคลอง', 1, { x: 10, z: 96 }); v.hunt.push(...(a ? put(S, 1, 30, 104, [['horse', cnt(S, 4 * n)]], -1.8) : put(S, 1, 84, -56, [['sword', cnt(S, 4 * n)], ['spear', cnt(S, 3 * n)], ['horse', cnt(S, 2 * n)]], -.8))); }
    },
    dead(S, v, e) { if (e.id === v.q && !v.qd) { v.qd = 1; say(S, 'พระสุริโยทัยสิ้นพระชนม์บนคอช้าง ทหารที่เหลือพาพระราชากลับให้ได้', 1); } if (e.id === v.p) say(S, 'พระเจ้าแปรล้มแล้ว ทัพหนุนข้าศึกมาน้อยลง'); },
    hud(S, v) { const k = at(S, v.k), q = at(S, v.q), p = at(S, v.p); return { goal: v.ph ? 'ขวางพระเจ้าแปร พาพระราชาเข้าเมือง' : 'ฝ่าไปหาพระราชาให้ถึง', chips: [k && { t: 'พระราชา ' + pct(k.hp, k.mhp), p: k, o: k.hp < k.mhp * .35 ? 'f' : 'o' }, q && { t: 'สุริโยทัย', p: q, o: 'o' }], k: k && v.ph ? 1 - min(1, max(0, hypot(k.x + 76, k.z - 76) - 23) / 150) : 0, a: 'ทางกลับเมือง', b: '' }; },
  },

  /* ===== 2 ตั้งรับในเมืองจนน้ำหลาก ===== */
  krung: {
    n: 'เสียกรุงครั้งที่ 1', yr: 'พ.ศ. 2112', kind: 'รักษาเมือง', map: 's_ayut', facs: ['ayut', 'hongsa'], min: '9 นาที', cap: 64, build: ['wall', 'gate', 'tower', 'house', 'barracks', 'foundry'],
    brief: ['พระเจ้าบุเรงนองล้อมกรุงไว้สามด้าน ข้าศึกตั้งค่ายปืนใหญ่นอกคูเมืองและยกเข้าตีไม่หยุด', 'รักษาวังหลวงให้ได้จนน้ำเหนือหลากท่วมทุ่ง ข้าศึกจะต้องถอย แต่ระวังคนในที่คิดเปิดประตูให้ข้าศึก'],
    tip: 'ออกปล้นค่ายนอกเมืองตอนข้าศึกบางตา ค่ายที่แตกแล้วส่งปืนใหญ่มาไม่ได้อีก', bonus: [{ n: 'ทำลายค่ายข้าศึก 2 ค่าย', ok: (S, v) => live(S, v.cp).length <= 1 }, { n: 'จับไส้ศึกได้ก่อนเปิดประตู', ok: (S, v) => v.tr === 3 }],
    win: 'กรุงรอดถึงหน้าน้ำ', lose: 'เสียกรุง', cam: [-18, 22],
    real: 'กรุงแตกเดือนสิงหาคม พ.ศ. 2112 วันที่ในแต่ละแหล่งไม่ตรงกัน ปืนใหญ่บนกำแพงและการออกปล้นค่ายของฝ่ายอยุธยาทำให้ข้าศึกเข้าถึงกำแพงได้ยาก พงศาวดารเล่าว่าพระยาจักรีทำทีหนีกลับเข้าเมืองแล้วเป็นไส้ศึก วัน วลิต เล่าต่างไปว่าพระวิสุทธิกษัตรีย์ร่วมเปิดประตูด้วย กำแพงด้านตะวันออกตอนนั้นไม่ติดคูเมือง จึงเป็นจุดอ่อน',
    game: 'ในความจริงกรุงแตก ตอนจบที่รอดเพราะน้ำหลากแต่งขึ้น โดยยืมเหตุจากศึกครั้งอื่นที่ข้าศึกถอยเพราะหน้าน้ำ ตำแหน่งค่ายและการดักจับไส้ศึกก็แต่งขึ้น', src: [['สงคราม พ.ศ. 2111–2112', W + 'Burmese%E2%80%93Siamese_War_(1568%E2%80%931569)'], ['เรื่องไส้ศึก (ศิลปวัฒนธรรม)', SP + '34229'], ['กำแพงด้านตะวันออก', SP + '140042']],
    LEN: 540, CP: [[82, 12, 'ตะวันออก'], [-14, -84, 'เหนือ'], [-26, 103, 'ใต้']],
    setup(S, v) {
      city(S, 0, -24, 14, { b: [['house', -16, -2], ['house', 15, -3], ['granary', 1, 17], ['barracks', -4, -18], ['tower', 12, -15], ['tower', 14, 12]] }); const T = S.teams[0]; T.rice = 1700; T.inc = 1.4; put(S, 0, -10, 16, [['general', 1]], 1.6); lead(S, 0, 2); put(S, 0, -12, 6, [['spear', 8], ['sword', 8]], 1.6); put(S, 0, -36, 20, [['bow', 10], ['gun', 4]], 1.6); put(S, 0, -36, 4, [['horse', 4]], 1.6); S.addU('cart', 0, -14, 30); S.addU('cart', 0, -34, 30);
      v.cp = this.CP.map(([x, z]) => S.addB('foundry', 1, x, z, 0, 1).id); this.CP.forEach(([x, z]) => put(S, 1, x + (x > 50 ? -9 : 0), z + (x > 50 ? 0 : z < 0 ? 9 : -9), [['spear', cnt(S, 3)], ['bow', cnt(S, 2)]], atan2(-24 - x, 14 - z))); v.army = []; v.w = 0; v.nx = 42; v.tr = 0; v.lab = 1;
    },
    tick(S, v) {
      const left = this.LEN - S.t, C = { x: -24, z: 14 }, cps = v.cp.map((i, k) => [at(S, i), k]).filter(c => c[0]); if (left <= 0) return end(S, 1, v.tr === 2 ? 'น้ำหลากท่วมทุ่ง ข้าศึกถอยทัพ กรุงรอดแม้มีไส้ศึก' : 'น้ำหลากท่วมทุ่ง ข้าศึกต้องถอยทัพกลับ');
      if (S.t > v.nx && left > 25) { v.w++; v.nx = S.t + max(34, 50 - v.w * 1.5); const [, k] = cps.length ? cps[(v.w - 1) % cps.length] : [{ x: 92, z: 0 }, 0], sz = (2.8 + v.w * .34) * (cps.length ? 1 : .6), L = [['sword', cnt(S, sz * .5)], ['spear', cnt(S, sz * .25)], ['bow', cnt(S, sz * .3)]]; if (v.w > 3) L.push(['gun', cnt(S, sz * .2)]); if (v.w > 4 && v.w % 2) L.push(['elephant', v.w > 8 ? cnt(S, 2) : 1]); const P = this.CP[k], yaw = atan2(C.x - P[0], C.z - P[1]), ids = put(S, 1, P[0] + sin(yaw) * 13, P[1] + cos(yaw) * 13, L, yaw); v.army.push(...ids); go(S, ids, C.x, C.z); S.ev.push({ e: 'wave', team: 1, n: v.w, q: 1 }); say(S, `ข้าศึกยกเข้าตีด้าน${P[2]}`, 1, { x: P[0], z: P[1] }); }
      if (S.t > 50 && round(S.t) % 46 === 20) for (const [, k] of cps) { const P = this.CP[k], g = v.army.filter(i => at(S, i)?.type === 'cannon' && S.ents.get(i).cp === k); if (g.length < (S.t > (S.opt.diff === 'hard' ? 120 : 280) && S.opt.diff !== 'easy' ? 2 : 1)) { const yaw = atan2(C.x - P[0], C.z - P[1]), id = put(S, 1, P[0] + sin(yaw) * 11, P[1] + cos(yaw) * 11, [['cannon', 1]], yaw, { cp: k }); v.army.push(...id); go(S, id, C.x + (P[0] - C.x) * .6, C.z + (P[1] - C.z) * .6); } }
      v.army = live(S, v.army); push(S, v.army.filter(i => S.ents.get(i).type !== 'cannon'), C.x, C.z); for (const i of v.army) { const e = S.ents.get(i); if (e.type === 'cannon' && e.o.t === 'idle' && !e.tg && (S.tick + i) % 10 < 5) { let b = null, bd = 36; for (const w of S.ents.values()) if (w.k === 'b' && !w.team) { const d = far(w, e); if (d < bd) { bd = d; b = w; } } if (b) hit(S, i, b.id); else go(S, [i], C.x, C.z); } }
      // ไส้ศึก: 0 ยังไม่เริ่ม 1 กำลังจะเปิดประตู 2 เปิดแล้ว 3 จับได้
      if (!v.tr && S.t > 270) { const g = gates(S, 0).sort((a, b) => b.x - a.x)[0]; if (!g) v.tr = 2; else { v.tr = 1; v.tg = g.id; v.tt = S.t + 38; v.zones = [{ x: g.x, z: g.z, r: 11, c: 0xff5a3c }]; say(S, 'มีคนลอบส่งสัญญาณที่ประตูตะวันออก ส่งทหาร 6 นายไปเฝ้าใน 38 วินาที', 1, g); } }
      if (v.tr === 1) { const g = at(S, v.tg); if (!g) { v.tr = 2; v.zones = []; } else if (men(S, 0, g, 12) >= 6) { v.hold = (v.hold || 0) + 1; if (v.hold > 5) { v.tr = 3; v.zones = []; say(S, 'จับไส้ศึกได้ที่ประตู แผนเปิดเมืองล้มแล้ว'); } } else v.hold = 0; if (v.tr === 1 && S.t > v.tt) { v.tr = 2; v.zones = []; g.hp = 0; g.sold = 1; say(S, 'ไส้ศึกเปิดประตูตะวันออกแล้ว เอาทหารไปอุดเดี๋ยวนี้', 1, g); const ids = put(S, 1, 62, 11, [['horse', cnt(S, 4)], ['sword', cnt(S, 6)]], -1.5); v.army.push(...ids); go(S, ids, g.x, g.z); } }
      if (left < 45) { if (!v.fl) { v.fl = 1; say(S, 'น้ำเหนือมาแล้ว ยันอีกนิดเดียว'); } S.lv = .7 * ss(45, 0, left); }
    },
    dead(S, v, e) { const k = v.cp.indexOf(e.id); if (k >= 0) say(S, `ค่ายข้าศึกด้าน${this.CP[k][2]}แตกแล้ว`); },
    hud(S, v) { const c = live(S, v.cp), h = [...S.ents.values()].find(e => e.type === 'hq' && !e.team), g = v.tr === 1 && at(S, v.tg); return { goal: g ? `ส่งทหาร 6 นายไปเฝ้าประตูตะวันออก เหลือ ${Math.ceil(v.tt - S.t)} วินาที` : c.length > 1 && S.t > 60 ? 'รักษาวังหลวง และออกปล้นค่ายปืนนอกคูเมือง' : 'รักษาวังหลวงจนน้ำหลาก', chips: [h && { t: 'วัง ' + pct(h.hp, h.mhp), p: h, o: 'o' }, ...v.cp.map((i, k) => at(S, i) && { t: 'ค่าย' + ['ออก', 'เหนือ', 'ใต้'][k], p: S.ents.get(i), o: 'f' })], k: S.t / this.LEN, a: 'น้ำหลากใน', b: mmss(this.LEN - S.t) }; },
  },

  /* ===== 3 ไล่เรือสำเภา ===== */
  chin: {
    n: 'ไล่เรือพระยาจีนจันตุ', yr: 'พ.ศ. 2121', kind: 'ไล่ล่าทางเรือ', map: 's_chin', facs: ['ayut', 'lovek'], min: '4 นาที', cap: 46, train: 1,
    brief: ['พระยาจีนจันตุขุนนางกรุงกัมพูชามาขอพึ่งอยุธยา แล้วลอบลงสำเภาหนีพร้อมข่าวในพระนคร', 'นำกองเรือของพระนเรศวรไล่ให้ทันก่อนถึงทะเล พ้นเกาะกลางน้ำไปแล้วสำเภาจะได้ลมและเร็วขึ้น'],
    tip: 'ปืนใหญ่กับพลธนูที่ริมตลิ่งดักยิงได้ ส่งไปรอที่คุ้งน้ำข้างหน้า และใช้เรือเล็กล่อเรือคุ้มกัน', bonus: [{ n: 'หยุดสำเภาได้ก่อนพ้นเกาะ', ok: (S, v) => v.maxz < 42 }, { n: 'เรือพระที่นั่งไม่จม', ok: (S, v) => !!at(S, v.q) }],
    win: 'หยุดสำเภาได้', lose: 'สำเภาหนีออกทะเล', cam: [-8, -84],
    real: 'เรื่องนี้เล่ากันในฝ่ายไทย ราว พ.ศ. 2121 พระนเรศวรเสด็จลงเรือไล่จนทันใกล้ปากน้ำและยิงสู้กัน กระสุนถูกรางปืนในพระหัตถ์แตก พระเอกาทศรถให้เรือเข้าบังไว้ แล้วสำเภาได้ลมแล่นออกทะเลหนีไปได้ เรายังไม่พบบันทึกฝ่ายอื่นที่ยืนยัน',
    game: 'ความจริงตามเรื่องเล่าคือไล่ไม่ทัน เรือคุ้มกัน ปืนใหญ่ริมตลิ่ง และเกาะกลางน้ำแต่งขึ้น', src: [['พระราชประวัติสมเด็จพระนเรศวร (ทรูปลูกปัญญา)', 'https://www.trueplookpanya.com/blogdiary/26747'], ['Naresuan (อ้าง Wibun และ Chada)', W + 'Naresuan']],
    WP: s => [[chX(-44), -44], [chX(-18), -18], [chX(8) + 25 * s, 8], [chX(36), 36], [chX(58), 58], [chX(74), 78], [chX(74) * .6, 112]],
    setup(S, v) {
      S.addB('dock', 0, ...S.snap('dock', 0, round(chX(-62)) + 13, -62), 0, 1); const dk = [...S.ents.values()][0]; dk.rot = S.dockRot(dk.x, dk.z) ?? 0; S.teams[0].rice = 420; const q = one(S, 0, 'gunboat', chX(-100), -100, .4, { nm: 'เรือพระที่นั่ง' }); hp(q, 900); v.q = q.id; put(S, 0, chX(-106) - 4, -106, [['warboat', 6]], .4);
      put(S, 0, 62, 24, [['cannon', 2], ['bow', 6], ['gun', 2]], -1.5); const j = one(S, 1, 'gunboat', chX(-70), -70, .5, { nm: 'สำเภาพระยาจีนจันตุ', sm: .22, npc: 1, mk: 1 }); hp(j, round(3800 * (.7 + .3 * kd(S)))); v.j = j.id; v.side = S.rnd() < .5 ? 1 : -1; v.wp = 0; v.maxz = -70; v.esc = [...put(S, 1, chX(-60), -58, [['warboat', cnt(S, 2)]], .5)]; v.ph = 0;
    },
    tick(S, v) {
      const j = at(S, v.j); if (!j) return end(S, 1, 'สำเภาพระยาจีนจันตุจมก่อนถึงทะเล ข่าวในพระนครไม่ถึงละแวก'); if (j.hp < j.mhp * .12) return end(S, 1, 'สำเภาเสียหายหนักจนต้องลดใบ จับพระยาจีนจันตุได้'); v.maxz = max(v.maxz, j.z); if (j.z > 106) return end(S, 0, 'สำเภาได้ลมแล่นออกทะเลไป เหมือนที่เรื่องเล่าบันทึกไว้'); if (!men(S, 0, j, 400)) return end(S, 0, 'กองเรือเสียหายหมด สำเภาหนีออกทะเลไปได้');
      const P = this.WP(v.side), w = P[v.wp]; if (hypot(j.x - w[0], j.z - w[1]) < 9 && v.wp < P.length - 1) { v.wp++; S.order(1, [v.j], { t: 'move', x: P[v.wp][0], z: P[v.wp][1] }); } else if (j.o.t !== 'move') S.order(1, [v.j], { t: 'move', x: w[0], z: w[1] });
      if (v.ph === 0 && j.z > -24) { v.ph = 1; v.esc.push(...put(S, 1, chX(36), 34, [['warboat', cnt(S, 2)]], 3)); say(S, 'เรือคุ้มกันของพระยาจีนจันตุออกมาจากหลังเกาะ', 1, { x: chX(34), z: 34 }); } if (v.ph === 1 && j.z > 42) { v.ph = 2; j.sm = .34; say(S, 'สำเภาได้ลมแล้ว แล่นเร็วขึ้นมาก เร่งเรือเข้าไป', 1, j); v.esc.push(...put(S, 1, chX(70), 84, [['warboat', cnt(S, 1)]], 3)); } v.esc = live(S, v.esc); push(S, v.esc, j.x, j.z);
      for (const i of v.esc) { const e = S.ents.get(i); if (far(e, j) > 34) go(S, [i], j.x, j.z); } if (S.t > (v.fire || 0)) { let b = null, bd = 25; for (const e of S.ents.values()) if (!e.team && e.k === 'u') { const d = far(e, j); if (d < bd) { bd = d; b = e; } } if (b) { v.fire = S.t + (S.opt.diff === 'easy' ? 6 : 5.2); j.atk = S.t; S.fire(j, S.su[1].gunboat, b); } }
    },
    dead(S, v, e) { if (e.id === v.q) say(S, 'เรือพระที่นั่งจม ย้ายไปลงเรือของพระเอกาทศรถ ไล่ต่อ', 1); },
    hud(S, v) { const j = at(S, v.j), q = at(S, v.q); return { goal: v.ph > 1 ? 'สำเภาได้ลมแล้ว หยุดให้ได้ก่อนออกทะเล' : 'ไล่ยิงสำเภา และให้ปืนริมตลิ่งดักหน้า', chips: [j && { t: 'สำเภา ' + pct(j.hp - j.mhp * .12, j.mhp * .88), p: j, o: 'f' }, q && { t: 'เรือทรง', p: q, o: 'o' }], k: j ? max(0, min(1, (j.z + 70) / 176)) : 1, a: 'ระยะถึงทะเล', b: j ? round(max(0, 106 - j.z)) * 10 + ' วา' : '' }; },
  },

  /* ===== 4 พาครัวข้ามแม่น้ำ แล้วยิงข้ามฝั่ง ===== */
  satong: {
    n: 'ข้ามแม่น้ำสะโตง', yr: 'พ.ศ. 2127', kind: 'พาครัวข้ามน้ำ', map: 's_satong', facs: ['ayut', 'hongsa'], min: '6 นาที',
    brief: ['พระนเรศวรตัดไมตรีกับหงสาวดีแล้วพาครัวไทยและมอญกลับอยุธยา ทัพหน้าของสุรกรรมาไล่ตามมาติดๆ', 'คุ้มกันเกวียนครัวให้ข้ามแพไปฝั่งตะวันออก ถอยทัพตามแล้วเผาแพทิ้ง จากนั้นพระนเรศวรจะยิงปืนข้ามแม่น้ำใส่สุรกรรมา'],
    tip: 'เกวียนครัวเดินเองจากสามหมู่บ้าน ส่งม้าไปสกัดม้าข้าศึกก่อนถึงเกวียน ตอนยิงข้ามน้ำ ยืนนิ่งให้ปืนเล็งเต็มก่อน', bonus: [{ n: 'เกวียนครัวรอด 8 เล่มขึ้นไป', ok: (S, v) => v.ok >= 8 }, { n: 'ยิงถูกสุรกรรมาในนัดแรก', ok: (S, v) => v.sh === 1 }],
    win: 'สุรกรรมาต้องปืน', lose: 'ถูกไล่ทัน', cam: [-46, 12],
    real: 'พงศาวดารไทยและงานของสมเด็จฯ กรมพระยาดำรงราชานุภาพเล่าว่า พ.ศ. 2127 พระนเรศวรทรงใช้ปืนยาวยิงข้ามแม่น้ำสะโตงถูกสุรกรรมาแม่ทัพหน้าตายบนคอช้าง ข้าศึกจึงถอย ปืนกระบอกนั้นต่อมาเรียกว่าพระแสงปืนต้นข้ามแม่น้ำสะโตง',
    game: 'เราพบเรื่องยิงข้ามแม่น้ำเฉพาะในแหล่งฝ่ายไทย จึงยังยืนยันไม่ได้ พระแสงปืนที่เห็นทุกวันนี้สร้างใหม่สมัยรัชกาลที่ 1 จำนวนเกวียน เวลา และจุดข้ามในเกมแต่งขึ้น', src: [['พระแสงปืนต้นของใหม่สมัยรัตนโกสินทร์', 'https://today.line.me/th/v3/article/RBkJvJm'], ['Naresuan (สรุปงานของกรมพระยาดำรงฯ)', W + 'Naresuan'], ['เรื่องริมฝั่งสะโตง', 'https://mgronline.com/onlinesection/detail/9620000007771']],
    EX: { x: 62, z: 18 }, V: [[-88, 58], [-100, -18], [-78, -78]],
    setup(S, v) {
      put(S, 0, -52, 10, [['general', 1]], -1.6); v.q = lead(S, 0, 3, 'พระนเรศวร').id; put(S, 0, -58, 2, [['spear', 8], ['sword', 6], ['gun', 6]], -1.6); put(S, 0, -50, 26, [['horse', 6]], -1.6); put(S, 0, -58, 22, [['bow', 6]], -1.6); v.cart = []; this.V.forEach(([x, z], k) => { const L = put(S, 0, x, z, [['cart', k ? 3 : 4]], 1.5, { npc: 1, nm: 'ครัวมอญ', sm: .74, o: { t: 'idle' } }); for (const i of L) v.cart.push([i, 8 + k * 32 + L.indexOf(i) * 5]); }); v.ok = 0; v.ph = 0; v.en = []; v.w = 0; v.zones = [{ ...this.EX, r: 13, c: 0x9fe07a }]; v.sh = 0; v.aim = 0;
    },
    tick(S, v) {
      const q = at(S, v.q); if (!q) return end(S, 0, 'พระนเรศวรสิ้นพระชนม์ริมแม่น้ำสะโตง'); const X = this.EX;
      if (v.ph === 0) {
        v.cart = v.cart.filter(c => { const e = at(S, c[0]); if (!e) { v.lost = (v.lost || 0) + 1; return false; } if (far(e, X) < 13) { v.ok++; S.ents.delete(e.id); S.ev.push({ e: 'rm', id: e.id }); if (v.ok === 1 || v.ok === 5) say(S, `ครัวข้ามถึงฝั่งแล้ว ${v.ok} เล่ม`); return false; } if (S.t > c[1] && e.o.t !== 'move') S.order(0, [e.id], { t: 'move', x: X.x, z: X.z }); return true; });
        if ((v.lost || 0) > 5) return end(S, 0, 'เสียเกวียนครัวไปเกินครึ่ง ผู้คนที่ตามมาถูกจับกลับหงสาวดี');
        if (S.t > 16 + v.w * 21 && v.w < 9) { const k = v.w++ % 3, p = [[-112, 84], [-114, 24], [-106, -104]][k], L = put(S, 1, p[0], p[1], v.w % 2 ? [['horse', cnt(S, 3 + v.w * .3)]] : [['sword', cnt(S, 3 + v.w * .4)], ['bow', cnt(S, 2)], ...(v.w > 5 ? [['horse', cnt(S, 2)]] : [])], 1.5); v.en.push(...L); if (v.w === 1) say(S, 'ทัพหน้าข้าศึกตามมาทันแล้ว กันม้าออกจากเกวียน', 1, { x: p[0], z: p[1] }); }
        for (const i of v.en = live(S, v.en)) { const e = S.ents.get(i); if (e.o.t === 'idle' && !e.tg) { let b = q, bd = 1e9; for (const [c] of v.cart) { const g = S.ents.get(c), d = far(g, e); if (d < bd) { bd = d; b = g; } } go(S, [i], b.x, b.z); } }
        if (!v.cart.length) { v.ph = 1; v.t1 = S.t; say(S, `ครัวข้ามได้ ${v.ok} เล่ม ถอยทัพข้ามแพไปฝั่งตะวันออก แล้วเผาแพ`); }
      } else if (v.ph === 1) { push(S, v.en = live(S, v.en), q.x, q.z); if (S.t > v.t1 + (v.w2 || 0) * 20 + 6 && (v.w2 || 0) < 6) { v.w2 = (v.w2 || 0) + 1; const L = put(S, 1, -108, 10, [['sword', cnt(S, 5)], ['horse', cnt(S, 2)], ['elephant', v.w2 > 2 ? 1 : 0]].filter(l => l[1]), 1.5); v.en.push(...L); go(S, L, q.x, q.z); } }
      else { const s = at(S, v.s); if (!s) return end(S, 1, `สุรกรรมาต้องปืนตายบนคอช้าง ข้าศึกถอยทัพ ครัวข้ามได้ ${v.ok} เล่ม`); const left = v.t2 + 170 - S.t; if (left < 0) return end(S, 0, 'ทัพหลวงหงสาวดีต่อแพใหม่ข้ามมาทัน'); const L = [-18, 6, 34, 52, 20, -4], p = L[v.leg % L.length]; if (abs(s.z - p) < 4 || s.o.t === 'idle') { if (S.t > (v.rest || 0)) { v.leg++; v.rest = S.t + 5; S.order(1, [v.s], { t: 'move', x: this.bank(p), z: L[v.leg % L.length] }); } }
        if (S.t > v.bn && !S.over) { v.bn = S.t + (S.opt.diff === 'hard' ? 11 : 13); v.bom = { x: q.x, z: q.z, at: S.t + 2.6 }; say(S, 'ปืนใหญ่ข้าศึกเล็งมาที่พระนเรศวร ขยับออกจากวงแดง', 1); } }
    },
    bank: z => 6 * sin(z * .045) - 31,
    ready(S, v) { const q = at(S, v.q); return q && v.ph === 1 && q.x > 32; },
    fast(S, v) {
      if (v.ph !== 2) return; S.lv = min(.55, .55 * (S.t - v.t2) / 6); const q = at(S, v.q), s = at(S, v.s); if (!q || !s) return; const mv = hypot(q.x - (v.qx ?? q.x), q.z - (v.qz ?? q.z)) > .02; v.qx = q.x; v.qz = q.z; const d = far(q, s); v.far = d > 72 ? 1 : 0; v.aim = mv || v.far || q.tg ? max(0, v.aim - .05) : min(1, v.aim + 1 / 15 / (S.opt.diff === 'easy' ? 6 : 8)); v.zones = [];
      if (v.bom) { v.zones.push({ x: v.bom.x, z: v.bom.z, r: 6, c: 0xff3a20 }); if (S.t > v.bom.at - 1 && !v.bom.f) { v.bom.f = 1; for (let i = 0; i < 4; i++) { const a = S.rnd() * 6.28, r = S.rnd() * 4; S.ev.push({ e: 'rain', x: -40, z: v.bom.z, tx: v.bom.x + cos(a) * r, tz: v.bom.z + sin(a) * r }); } } if (S.t > v.bom.at) { for (const e of S.ents.values()) if (!e.team && e.k === 'u' && far(e, v.bom) < 6) S.hurt(e, e.type === 'general' ? 230 : 60, null); S.ev.push({ e: 'boom', x: v.bom.x, z: v.bom.z }); v.bom = null; } }
      if (v.ht && S.t > v.ht) { v.ht = 0; if (v.hh) { S.ev.push({ e: 'hit', x: s.x, z: s.z, ty: 'elephant' }); s.hp = 0; } else say(S, 'กระสุนเฉียดไป บรรจุปืนใหม่แล้วเล็งให้นานขึ้น', 1); }
    },
    act(S, v) { if (v.ph === 1) return { t: 'เผาแพ', on: this.ready(S, v), why: 'พาพระนเรศวรข้ามไปฝั่งตะวันออกก่อน' }; if (v.ph === 2) return { t: `ยิงปืน ${round(v.aim * 100)}%`, on: v.aim >= .3 && S.t > (v.rl || 0) && !v.ht, why: v.far ? 'ไกลเกินไป เข้าไปใกล้ริมน้ำ' : 'ยืนนิ่งสักครู่ให้ปืนเล็งได้ก่อน' }; return null; },
    cmd(S, v) {
      const a = this.act(S, v); if (!a) return null; if (!a.on) return a.why; const q = at(S, v.q); if (v.ph === 1) { v.ph = 2; v.t2 = S.t; v.bn = S.t + 9; this.shut(S); for (const i of live(S, v.en)) if (S.ents.get(i).x > -24) S.ents.get(i).hp = 0; for (const e of S.ents.values()) if (!e.team && e.k === 'u' && e.x < 24) e.hp = 0; const s = one(S, 1, 'elephant', this.bank(-4) - 4, -10, 1.5, { nm: 'สุรกรรมา', npc: 1, mk: 1, sm: .55 }); v.s = s.id; v.leg = 0; put(S, 1, -52, 10, [['spear', 8], ['gun', 8], ['horse', 4]], 1.5); v.en = []; v.zones = []; say(S, 'แพไหม้หมดแล้ว สุรกรรมามาถึงริมฝั่ง'); say(S, 'พาพระนเรศวรไปริมน้ำ ยืนนิ่งให้เล็งเต็ม แล้วกดยิงปืน'); S.ev.push({ e: 'boom', x: 0, z: 10 }); return null; }
      const s = at(S, v.s); v.sh++; v.rl = S.t + 5; v.hh = S.rnd() < v.aim * v.aim * .97 ? 1 : 0; v.ht = S.t + far(q, s) / 120 + .1; v.aim = 0; q.yaw = atan2(s.x - q.x, s.z - q.z); S.ev.push({ e: 'shot', p: 'shell', x: q.x, z: q.z, tx: s.x + (v.hh ? 0 : 5), tz: s.z + (v.hh ? 0 : 4), dur: far(q, s) / 120, y: 3.6, yaw: q.yaw, from: 'u', hy: 3.4 }); return null;
    },
    shut(S) { for (let c = 0; c < N * N; c++) { const x = (c % N + .5) * CELL - H, z = (Math.floor(c / N) + .5) * CELL - H; if (abs(z - 10) < 20 && abs(x) < 32 && ground(x, z) < -.2 && !S.bb[c]) S.bb[c] = -1; } S.ver++; S.ff.clear(); },
    load(S, v) { if (v.ph === 2) this.shut(S); },
    hud(S, v) { const q = at(S, v.q), s = v.s && at(S, v.s); if (v.ph === 2) return { goal: v.far ? 'พาพระนเรศวรไปยืนริมน้ำให้ใกล้สุรกรรมา' : 'ยืนนิ่งให้เล็งเต็ม แล้วกดยิงปืน', chips: [q && { t: 'นเรศวร ' + pct(q.hp, q.mhp), p: q, o: 'o' }, s && { t: 'สุรกรรมา', p: s, o: 'f' }], k: v.aim, a: 'เล็งปืน', b: mmss(v.t2 + 170 - S.t) }; const c = v.cart[0] && at(S, v.cart[0][0]); return { goal: v.ph ? 'พาพระนเรศวรข้ามแพ แล้วกดเผาแพ' : 'คุ้มกันเกวียนครัวข้ามแพ', chips: [c && { t: `ครัว ${v.cart.length}`, p: c, o: 'o' }, { t: 'แพข้าม', p: { x: 0, z: 10 }, o: 'n' }], k: v.ok / 10, a: 'ข้ามแล้ว', b: `${v.ok}/10` }; },
  },

  /* ===== 5 ฝ่าเข้าไปท้าชนช้าง ===== */
  nong: {
    n: 'ยุทธหัตถี', yr: 'พ.ศ. 2135', kind: 'ท้าชนช้าง', map: 's_nong', facs: ['ayut', 'hongsa'], min: '4 นาที',
    brief: ['ช้างทรงของพระนเรศวรกับพระเอกาทศรถตกมัน วิ่งเตลิดเข้าไปกลางทัพหงสาวดี มีทหารตามทันแค่หยิบมือ', 'ทัพหลวงยังตามมาไม่ถึง ฝ่าเข้าไปให้ใกล้พระมหาอุปราชาแล้วท้าชนช้าง แพ้ชนะศึกนี้ตัดสินที่แม่ทัพ'],
    tip: 'อย่าหยุดสู้กลางทาง เก็บแรงไว้ตีองครักษ์ให้บางลงจนท้าได้ ใช้เรียกขวัญตอนช้างทรงบาดเจ็บ แล้วดูท่าทีช้างข้าศึกก่อนเลือกท่า', bonus: [{ n: 'ชนะด้วยการชนช้าง', ok: (S, v) => !!v.won }, { n: 'ชนะก่อนทัพหลวงมาถึง', ok: (S, v) => !v.main }],
    win: 'ชนะยุทธหัตถี', lose: 'เสียช้างทรงกลางศึก', cam: [-52, 44],
    real: 'พระมหาอุปราชาสิ้นพระชนม์ในศึกนี้ แต่หลักฐานขัดกันว่าอย่างไร พงศาวดารไทยว่าถูกฟันบนคอช้าง พงศาวดารพม่าว่าถูกปืน เดอ คูเตร ว่าถูกหลาวแทงที่คอ เรื่องช้างทรงตกมันมีในบางฉบับ นักวิชาการที่เทียบบันทึกสิบฉบับพบการท้าดวลอย่างเป็นทางการในฉบับไทยเพียงฉบับเดียว',
    game: 'จังหวะเลือกท่า การตีองครักษ์ก่อนท้า จำนวนทหาร และตำแหน่งกองทัพแต่งขึ้น ในเกมจะล้มพระมหาอุปราชาด้วยปืนหรือทหารก็ชนะได้ เพราะหลักฐานยังไม่ลงรอยกัน', src: [['เทียบหลักฐานยุทธหัตถี (The Standard)', 'https://thestandard.co/naresuan-elephant-battle-at-nong-sarai/'], ['Naresuan: ข้อถกเถียงเรื่องการดวล', W + 'Naresuan'], ['ฉากยุทธหัตถีในพระนิพนธ์', SP + '163365']],
    setup(S, v) {
      put(S, 0, -58, 50, [['general', 1]], 2.3); v.q = lead(S, 0, 3, 'พระนเรศวร').id; const g = at(S, v.q); hp(g, round(g.mhp * (S.opt.diff === 'easy' ? 2.9 : 2.15))); v.e = one(S, 0, 'elephant', -52, 56, 2.3, { nm: 'พระเอกาทศรถ' }).id; put(S, 0, -64, 56, [['spear', 6], ['sword', 6], ['gun', 4]], 2.3);
      put(S, 1, 62, -62, [['general', 1]], -.8); v.p = lead(S, 1, 3, 'พระมหาอุปราชา').id; v.gd = []; for (const [x, z, L] of [[46, -66, [['spear', cnt(S, 3)]]], [66, -44, [['spear', cnt(S, 3)]]], [54, -50, [['sword', cnt(S, 5)]]], [70, -68, [['gun', cnt(S, 3)], ['elephant', 1]]]]) v.gd.push(...put(S, 1, x, z, L, -.8)); v.cl = []; for (const [x, z] of [[-20, 32], [-6, -26], [26, 8], [30, -36], [6, 56], [58, -10]]) v.cl.push(put(S, 1, x, z, [['sword', cnt(S, 3)], ['bow', cnt(S, 2)], ...(x > 20 ? [['horse', cnt(S, 1)]] : [])], -.8)); v.w = 0; v.zones = [];
    },
    CALL: 20, GD: 6, guard(S, v) { const p = at(S, v.p); return p ? live(S, v.gd).filter(i => far(S.ents.get(i), p) < 30).length : 0; },
    tick(S, v) {
      const q = at(S, v.q), p = at(S, v.p); if (!p) return end(S, 1, v.won ? 'พระนเรศวรชนะยุทธหัตถี พระมหาอุปราชาสิ้นพระชนม์บนคอช้าง' : 'พระมหาอุปราชาต้องอาวุธล้มลงกลางศึก ใกล้กับเรื่องในพงศาวดารพม่า'); if (!q) return end(S, 0, 'พระนเรศวรสิ้นพระชนม์กลางทัพข้าศึก'); v.zones = S.duel ? [] : [{ x: p.x, z: p.z, r: this.CALL, c: 0xff5a3c }]; if (S.duel) return;
      if (S.t > 14 + v.w * 17 && v.w < 12) { const c = v.cl.map(L => live(S, L)).filter(L => L.length && S.ents.get(L[0]).o.t === 'idle').sort((a, b) => far(S.ents.get(a[0]), q) - far(S.ents.get(b[0]), q))[0]; v.w++; if (c) go(S, c, q.x, q.z); else if (!v.main || v.w < 10) { const L = put(S, 1, 96, -10, [['sword', cnt(S, 3)], ['bow', cnt(S, 1)]], -1.5); v.cl.push(L); go(S, L, q.x, q.z); } if (v.w === 2) say(S, 'ข้าศึกเริ่มโอบเข้ามา รีบฝ่าไปหาพระมหาอุปราชา', 1, p); }
      if (!v.main && S.t > 165) { v.main = 1; put(S, 0, -84, 84, [['elephant', 2], ['spear', 8], ['sword', 8], ['bow', 6], ['horse', 4]], 2.3); say(S, 'ทัพหลวงตามมาถึงแล้ว', 0, { x: -84, z: 84 }); } if (!v.near && far(p, q) < this.CALL + 3) { if (this.guard(S, v) <= this.GD) { v.near = 1; say(S, 'องครักษ์บางลงแล้ว กดท้าชนช้างได้เลย'); } else if (!v.nr) { v.nr = 1; say(S, 'ถึงตัวพระมหาอุปราชาแล้ว แต่องครักษ์ยังขวางอยู่', 1, p); } }
    },
    duel(S, team) { const v = S.sc.v, q = at(S, v.q), p = at(S, v.p); return team ? 'ไม่ท้า' : q && p && far(q, p) > this.CALL ? 'เข้าไปใกล้พระมหาอุปราชากว่านี้ก่อน' : this.guard(S, v) > this.GD ? 'องครักษ์ยังขวางอยู่ ตีให้บางลงก่อน' : null; },
    dead(S, v, e) { if (e.id === v.p && S.ev.some(x => x.e === 'duelend' && x.win === 0)) v.won = 1; },
    hud(S, v) { const q = at(S, v.q), p = at(S, v.p), d = q && p ? far(q, p) : 0, g = this.guard(S, v); return { goal: d <= this.CALL ? g > this.GD ? `ตีองครักษ์ให้บางลงอีก ${g - this.GD} คน` : 'กดท้าชนช้าง' : 'ฝ่าเข้าไปหาพระมหาอุปราชาให้ถึงวงแดง', chips: [q && { t: 'นเรศวร ' + pct(q.hp, q.mhp), p: q, o: q.hp < q.mhp * .35 ? 'f' : 'o' }, p && { t: 'อุปราชา', p, o: 'f' }], k: 1 - min(1, max(0, d - this.CALL) / 145), a: 'ระยะเข้าหา', b: v.main ? 'ทัพหลวงถึงแล้ว' : 'ทัพหลวง ' + mmss(165 - S.t) }; },
  },

  /* ===== 6 ตีเมืองมีกำแพง ===== */
  lovek: {
    n: 'ตีกรุงละแวก', yr: 'พ.ศ. 2136–2137', kind: 'ตีเมือง', map: 's_lovek', facs: ['ayut', 'lovek'], min: '8 นาที', cap: 76, train: 1, build: ['tower'],
    brief: ['ละแวกเสริมกำแพงสองชั้น วางปืนใหญ่และขวาก มีทหารจ้างโปรตุเกสกับสเปนช่วยรักษาเมือง', 'ยึดเนินหน้าเมืองเพื่อพูนดินให้สูงกว่ากำแพงแล้วตั้งปืนยิงเข้าไป จากนั้นพังประตูและตีวังให้แตกก่อนเสบียงหมด'],
    tip: 'ให้ทหาร 8 นายยืนที่เนินจนพูนดินเสร็จ ปืนบนเนินจะยิงกำแพงให้เอง และกันทหารม้าที่ออกมาปล้นปืนใหญ่', bonus: [{ n: 'ตีแตกโดยเหลือเสบียงเกิน 2 นาที', ok: (S, v) => S.t < 360 }, { n: 'รักษาปืนใหญ่ไว้ได้อย่างน้อย 2 กระบอก', ok: (S, v) => live(S, v.can).length > 1 }],
    win: 'ละแวกแตก', lose: 'เสบียงหมดต้องถอยทัพ', cam: [-62, 46],
    real: 'ละแวกแตกต้นเดือนมกราคม ค.ศ. 1594 (ปลาย พ.ศ. 2136 ตามปฏิทินเดิม) ฝ่ายอยุธยาพูนดินสูงกว่ากำแพงเพื่อยิงเข้าเมือง ฝ่ายเขมรสร้างกำแพงชั้นที่สองและจ้างทหารสเปนกับโปรตุเกส หลักฐานเขมรและสเปนว่านักพระสัตถาหนีไปล้านช้าง เรื่องประหารในพิธีปฐมกรรมมีเฉพาะพงศาวดารไทยบางฉบับ และฉบับหลวงประเสริฐฯ ไม่ได้กล่าวไว้',
    game: 'การล้อมจริงกินเวลาราวสามเดือน เกมย่อเหลือแปดนาที จำนวนปืน เส้นกำแพง และกองม้าที่ออกปล้นค่ายแต่งขึ้น', src: [['การเสียกรุงละแวก', W + 'Fall_of_Longvek'], ['พระนเรศวรตีละแวก (ศิลปวัฒนธรรม)', SP + '26633']],
    LEN: 480, HILL: { x: -14, z: 8 },
    setup(S, v) {
      const hq = S.addB('hq', 1, 40, -34, 0, 1); hp(hq, round(3600 * (.7 + .3 * kd(S)))); for (const [t, x, z] of [['house', 56, -50], ['barracks', 42, -54], ['granary', 58, -24], ['tower', 22, -24], ['tower', 42, -14], ['tower', 23, -44], ['tower', 24, -4]]) S.addB(t, 1, x, z, 0, 1); S.wallUp(1, S.ring(1, 1), { free: 1 }); v.in = []; v.in.push(...put(S, 1, 34, -20, [['sword', cnt(S, 8)], ['elite', cnt(S, 4)], ['bow', cnt(S, 7)]], -.9), ...put(S, 1, 26, -34, [['spear', cnt(S, 9)], ['elite', cnt(S, 3)], ['elephant', 1]], -.9)); v.out = put(S, 1, -12, 4, [['spear', cnt(S, 6)], ['bow', cnt(S, 5)], ['sword', cnt(S, 5)]], -.9);
      S.addB('barracks', 0, -96, 62, 0, 1); S.addB('foundry', 0, -74, 84, 0, 1); S.addB('house', 0, -96, 80, 0, 1); S.addB('house', 0, -96, 94, 0, 1); S.addB('stable', 0, -76, 102, 0, 1); S.teams[0].rice = 900; put(S, 0, -64, 50, [['general', 1]], 2.3); lead(S, 0, 3, 'พระนเรศวร'); put(S, 0, -72, 58, [['sword', 12], ['spear', 8], ['gun', 6], ['bow', 6]], 2.3); put(S, 0, -54, 62, [['elephant', 3]], 2.3); v.can = put(S, 0, -78, 48, [['cannon', 3]], 2.3); v.mud = 0; v.zones = [{ ...this.HILL, r: 12, c: 0xffd34d }]; v.w = 0;
    },
    tick(S, v) {
      const left = this.LEN - S.t, h = this.HILL; if (left <= 0) return end(S, 0, 'เสบียงในค่ายหมด ต้องถอยทัพกลับอยุธยา'); if (S.t === 0) return; if (round(left) === 120) say(S, 'เสบียงเหลืออีก 2 นาที', 1);
      if (!v.hill) { const a = men(S, 0, h, 13, e => e.r < 1), b = men(S, 1, h, 13); if (a >= 8 && !b) v.mud = min(1, v.mud + 1 / 22); if (v.mud >= 1) { v.hill = 1; v.zones = []; const t = S.addB('tower', 0, h.x, h.z, 0, 1); t.nm = 'เนินปืน'; v.hb = S.t + 3; say(S, 'พูนดินเสร็จแล้ว ปืนบนเนินเริ่มยิงเข้าเมือง', 0, h); } }
      else if (S.t > v.hb) { const t = [...S.ents.values()].filter(e => e.k === 'b' && e.team === 1 && e.type !== 'hq' && far(e, h) < 62).sort((a, b) => (a.type === 'tower' ? 0 : 6) + far(a, h) - (b.type === 'tower' ? 0 : 6) - far(b, h))[0]; v.hb = S.t + 11; if (t) S.vol.push({ x: t.x, z: t.z, n: 7, at: S.t, dx: (t.x - h.x) / far(t, h), dz: (t.z - h.z) / far(t, h), team: 0 }); }
      if (S.t > 70 + v.w * 62 && v.w < 6) { v.w++; const T = live(S, v.can)[0], t = T ? S.ents.get(T) : S.gen(0) || { x: -70, z: 56 }, g = gates(S, 1)[0], L = put(S, 1, ...(g ? [g.x + (g.rot ? -8 : 0), g.z + (g.rot ? 0 : 8)] : [14, -8]), [['horse', cnt(S, 4)], ['sword', cnt(S, 2)]], -.9); go(S, L, t.x, t.z); v.raid = L; say(S, 'ม้าละแวกออกมาปล้นปืนใหญ่', 1, t); } if (v.raid) { const t = live(S, v.can)[0]; if (t) push(S, v.raid = live(S, v.raid), S.ents.get(t).x, S.ents.get(t).z); }
    },
    dead(S, v, e) { if (e.type === 'gate' && e.team && !v.gd) { v.gd = 1; say(S, 'ประตูเมืองแตกแล้ว บุกเข้าไปที่วัง', 0, e); } },
    fall(S, e) { end(S, !!e.team, e.team ? 'กรุงละแวกแตกแล้ว พระศรีสุพรรณมาธิราชถูกจับ ส่วนนักพระสัตถาหนีไปล้านช้างก่อนแล้ว' : 'เสียค่ายหลวง'); },
    hud(S, v) { const h = [...S.ents.values()].find(e => e.type === 'hq' && e.team), c = live(S, v.can); return { goal: !v.hill ? v.mud ? `กำลังพูนดิน ${round(v.mud * 100)}%` : 'ยึดเนินหน้าเมือง ให้ทหารราบ 8 นายยืนในวง' : v.gd ? 'บุกเข้าไปตีวังละแวก' : 'พังกำแพงหรือประตูแล้วบุกเข้าวัง', chips: [!v.hill && { t: 'เนิน ' + round(v.mud * 100) + '%', p: this.HILL, o: 'n' }, h && { t: 'วัง ' + pct(h.hp, h.mhp), p: h, o: 'f' }, c.length && { t: 'ปืน ' + c.length, p: S.ents.get(c[0]), o: 'o' }], k: max(0, 1 - S.t / this.LEN), a: 'เสบียงเหลือ', b: mmss(this.LEN - S.t) }; },
  },

  /* ===== ด่านฝึก ===== */
  tut: {
    n: 'ฝึกเล่น', yr: '', kind: 'ด่านฝึก', map: 'land', facs: ['ayut', 'hongsa'], min: '5 นาที', train: 1, build: ['barracks', 'house'], bonus: [], brief: [], tip: '', win: 'ฝึกครบแล้ว', lose: 'ลองใหม่อีกครั้ง', cam: [-66, 72], real: '', game: '', src: [],
    points(S) { S.cities.push({ n: 'ท่าข้าว', x: -62, z: 20, own: -1, p: 0, by: -1, key: 1, kd: 'rice', pt: 1 }); },
    setup(S, v) { const B = (t, x, z) => S.addB(t, 0, x, z, 0, 1); B('hq', -76, 76); B('granary', -98, 58); B('house', -93, 80); S.teams[0].rice = 700; S.addU('cart', 0, -88, 56); put(S, 0, -56, 76, [['general', 1]], 2.3); put(S, 0, -60, 68, [['sword', 5], ['bow', 3]], 2.3); v.st = 0; this.enter(S, v); },
    // t = ข้อความจอสัมผัส, m = ข้อความเมาส์, ui = สิ่งที่หน้าจอต้องตรวจเอง, hint = ปุ่มที่ให้กะพริบ, zone = วงในสนาม
    STEP: [
      { t: 'ลากนิ้วเดียวบนสนาม เพื่อเลื่อนดูรอบเมือง', m: 'กด W A S D หรือกดปุ่มกลางเมาส์แล้วลาก เพื่อเลื่อนดูรอบเมือง', ui: 'pan' },
      { t: 'ใช้สองนิ้วถ่างหรือหุบ เพื่อซูมเข้าออก', m: 'หมุนลูกกลิ้งเมาส์ เพื่อซูมเข้าออก', ui: 'zoom' },
      { t: 'กดปุ่มทั้งทัพ เพื่อเลือกทหารทุกคน', p: 'กดปุ่มทหารทั้งหมด เพื่อเลือกทหารทุกคน', m: 'กดปุ่มซ้ายแล้วลากครอบทหาร หรือกด F เพื่อเลือกทั้งทัพ', ui: 'sel', hint: ['#side [data-a=all]'] },
      { t: 'แตะพื้นในวงสีเหลือง เพื่อสั่งให้เดินไป', m: 'คลิกขวาในวงสีเหลือง เพื่อสั่งให้เดินไป', zone: [-45, 58, 8], need: 1, ok: S => men(S, 0, { x: -45, z: 58 }, 10) >= 4 },
      { t: 'แตะที่ตัวข้าศึก เพื่อสั่งโจมตี ล้มให้ครบ 3 นาย', m: 'คลิกขวาที่ตัวข้าศึก เพื่อสั่งโจมตี ล้มให้ครบ 3 นาย', need: 1, foes: 1, ok: (S, v) => !live(S, v.foe).length },
      { t: 'กดสร้าง เลือกค่ายทหาร แล้วกดวาง', p: 'แตะรูปค่ายทหารด้านล่าง แล้วกดวาง', m: 'คลิกรูปค่ายทหารด้านล่าง แล้วคลิกที่ว่างใกล้วังเพื่อวาง', hint: ['#place [data-a=ok]', '#cards [data-k=barracks]', '#buildb', '#unitcmd [data-a=none]'], rice: 300, look: [-66, 72], ok: S => S.has(0, 'barracks') || [...S.ents.values()].some(e => e.type === 'barracks' && !e.team) },
      { t: 'รอค่ายทหารสร้างเสร็จสักครู่', m: 'รอค่ายทหารสร้างเสร็จสักครู่', ok: S => S.has(0, 'barracks') },
      { t: 'แตะค่ายทหาร แล้วแตะรูปทหารดาบ 3 ครั้ง เพื่อฝึกทหาร', m: 'คลิกค่ายทหาร แล้วคลิกรูปทหารดาบ 3 ครั้ง เพื่อฝึกทหาร', hint: ['#cards [data-k=sword]'], on: 'barracks', rice: 250, ok: (S, v) => (v.q0 ??= S.teams[0].made) + 3 <= S.teams[0].made },
      { t: 'แตะยุ้งฉาง แล้วเพิ่มเกวียน 1 เล่ม เกวียนเกี่ยวข้าวเป็นเสบียงให้เอง', m: 'คลิกยุ้งฉาง แล้วเพิ่มเกวียน 1 เล่ม เกวียนเกี่ยวข้าวเป็นเสบียงให้เอง', hint: ['#cards [data-k=cart]'], on: 'granary', rice: 200, ok: S => [...S.ents.values()].some(e => !e.team && (e.type === 'cart' ? 0 : e.type === 'granary' && e.q.length)) || [...S.ents.values()].filter(e => e.type === 'cart').length > 1 },
      { t: 'กดกลองศึก แม่ทัพจะทำให้ทหารรอบตัวตีแรงและเดินเร็วขึ้น', m: 'กดปุ่มกลองศึก หรือกด Z แม่ทัพจะทำให้ทหารรอบตัวตีแรงขึ้น', hint: ['#gen [data-s=drum]', '#bcmd [data-a=none]'], ok: S => (S.teams[0].gen.cd.drum || 0) > 0 },
      { t: 'เลือกทั้งทัพ แล้วแตะที่ธง ยืนในวงจนยึดท่าข้าวได้', m: 'เลือกทั้งทัพ แล้วคลิกขวาที่ธง ยืนในวงจนยึดท่าข้าวได้', zone: [-62, 20, 11], need: 1, hint: [], ok: S => S.cities[0]?.own === 0 },
      { t: 'ขั้นสุดท้าย พาทัพไปพังค่ายซ้อมรบของข้าศึก', m: 'ขั้นสุดท้าย พาทัพไปพังค่ายซ้อมรบของข้าศึก', need: 1, camp: 1, ok: (S, v) => !at(S, v.camp) },
    ],
    enter(S, v) { const s = this.STEP[v.st]; v.zones = s.zone ? [{ x: s.zone[0], z: s.zone[1], r: s.zone[2], c: 0xffe08a }] : []; if (s.rice) S.teams[0].rice = max(S.teams[0].rice, s.rice); if (s.foes) { v.foe = put(S, 1, -18, 26, [['sword', 3]], -.8); for (const i of v.foe) hp(S.ents.get(i), 60).mk = 1; v.zones = [{ x: -18, z: 26, r: 8, c: 0xff5a3c }]; } if (s.camp) { const c = S.addB('barracks', 1, -84, -18, 0, 1); hp(c, 420); v.camp = c.id; put(S, 1, -78, -6, [['sword', 3]], 0); v.zones = [{ x: -84, z: -18, r: 12, c: 0xff5a3c }]; } if (s.on) { const b = [...S.ents.values()].find(e => e.type === s.on && !e.team); if (b) v.zones = [{ x: b.x, z: b.z, r: b.r + 2, c: 0xffe08a }]; } },
    next(S, v) { v.st++; if (v.st >= this.STEP.length) { v.st = this.STEP.length - 1; return end(S, 1, 'คุณใช้คำสั่งพื้นฐานได้ครบแล้ว ลองศึกประวัติศาสตร์หรือรบกับบอทต่อได้เลย'); } this.enter(S, v); S.ev.push({ e: 'step' }); },
    cmd(S, v, c) { if (c.n === v.st && (c.skip || this.STEP[v.st].ui)) this.next(S, v); return null; },
    tick(S, v) { const s = this.STEP[v.st]; if (s.rice && S.teams[0].rice < 150) S.teams[0].rice = s.rice; if (s.need && men(S, 0, { x: 0, z: 0 }, 400) < 4) { put(S, 0, -56, 66, [['sword', 5]], 2.3); say(S, 'ส่งทหารใหม่มาให้ 5 นาย'); } if (s.ok?.(S, v)) this.next(S, v); },
    fall(S, e) { if (!e.team) end(S, 0, 'วังหลวงแตก'); },
    hud(S, v) { return { goal: '', chips: [], k: v.st / this.STEP.length, a: 'ขั้นที่', b: `${v.st + 1}/${this.STEP.length}` }; },
  },
};
export const ORDER = ['suri', 'krung', 'chin', 'satong', 'nong', 'lovek'];
for (const k of ORDER) { const d = SCEN[k]; HIST.push({ h: `${d.n} ${d.yr}`, real: d.real, game: d.game, src: d.src }); }

/* ---------- จุดต่อกับ sim.js ---------- */
export const scMake = (id, old) => Object.hasOwn(SCEN, id) ? { id, v: old?.v || {} } : null;
export const Scen = {
  scInit(old) { const d = SCEN[this.sc.id]; this.cities = []; this.bb.fill(0); d.points?.(this, this.sc.v); this.hasFlood = false; if (old) d.load?.(this, this.sc.v); else d.setup(this, this.sc.v); },
  scStep() { const d = SCEN[this.sc.id], v = this.sc.v; if (this.over) return; const q = this.duel; if (q) { if (q.st === 'ask' && this.t > q.end - 7.5) this.answer(1, 1); else if (q.st === 'pick') WarAI.duelAI.call(fakeAI(this, v)); } d.fast?.(this, v); if (!this.over && this.tick % 15 === 7) d.tick(this, v); },
  scDead(e) { const d = SCEN[this.sc.id]; d.dead?.(this, this.sc.v, e); if (e.type === 'hq') d.fall ? d.fall(this, e) : end(this, !!e.team, e.team ? 'วังข้าศึกแตกแล้ว' : 'วังหลวงแตก ข้าศึกเข้าเมืองได้'); },
  scCap() { return SCEN[this.sc.id].cap || 0; },
  scDuel(team) { const d = SCEN[this.sc.id]; return d.duel?.(this, team) || null; },
  scCmd(c) { const d = SCEN[this.sc.id]; return d.cmd ? d.cmd(this, this.sc.v, c) : null; },
  scBars(c) { const d = SCEN[this.sc.id]; if (c.k === 'build' || c.k === 'wall') { const t = c.k === 'wall' ? 'wall' : c.t; return d.build?.includes(t) ? null : c.k === 'wall' ? { n: 0, g: 0, err: 'ศึกนี้สร้างกำแพงไม่ได้' } : 'ศึกนี้สร้างอาคารนี้ไม่ได้'; } return null; },
};
