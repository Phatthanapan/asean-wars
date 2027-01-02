// พิชิตแผนที่โลกแบบต่อเนื่อง: ยึดเมืองแล้วอยู่ในสนามเดิมต่อได้ (peace) และสิ่งปลูกสร้าง ทัพ เสบียง อัปเกรด ตามไปสนามถัดไป
// กติกาล้วน ไม่ยุ่งกับหน้าจอ เมธอดขึ้นต้นด้วย rl ใช้เฉพาะศึกพิชิตโลกที่เป็นเมืองใหญ่ (this.rl) หน้าจออยู่ใน realmui.js
// ผังที่เก็บ st.town = { m: สนามที่เก็บมา, b: [[ชนิด, u, v, หัน]], cut: อาคารตั้งต้นที่ผู้เล่นรื้อ, up } พิกัด u, v วัดจากวังเหมือน city.js จึงวางลงเมืองไหนก็ได้
import { Math } from './dmath.js'; import { MAP, N, H, CELL } from './world.js'; import { UN, BL } from './data.js'; import { UPG, UPMAX } from './tactics.js'; import { HALF, CORE, GRAN, TOW } from './city.js';
export const MAXB = 70, MAXW = 260, MAXRICE = 4000, REACH = 96; // อาคารและกำแพงที่จำได้ เสบียงที่ขนไปได้ และอาคารที่ไกลวังเกินนี้จะย้ายเข้ามาเมื่อไปสนามอื่น
const cell = (x, z) => Math.floor((z + H) / CELL) * N + Math.floor((x + H) / CELL), isW = t => t === 'wall' || t === 'gate', own = (o, k) => typeof k === 'string' && Object.hasOwn(o, k);
const core = k => [...CORE, ...MAP.plan[k].gr.map(g => ['granary', ...GRAN[g]]), ...TOW.map(t => ['tower', ...t])];
const num = v => typeof v === 'number' && Number.isFinite(v), item = q => Array.isArray(q) && own(BL, q[0]) && q[0] !== 'hq' && num(q[1]) && num(q[2]) && Math.abs(q[1]) < 400 && Math.abs(q[2]) < 400;
// เรียกทัพจากเมืองที่ยึดได้ระหว่างศึก: เรียกได้ตั้งแต่วินาที from เว้น gap วินาทีต่อเมือง ทหารที่มาเป็นของเรา สั่งได้เอง และตามไปศึกหน้าด้วย
export const LEVY = { from: 120, gap: 75, base: [['spear', 4], ['bow', 3]] };
const levPop = q => LEVY.base.reduce((a, [t, n]) => a + n * UN[t].pop, 0) + q[2] * UN[q[1]].pop;
export const cleanLevy = L => { const M = Array.isArray(L?.c) ? L.c.filter(q => Array.isArray(q) && typeof q[0] === 'string' && own(UN, q[1]) && Number.isInteger(q[2]) && q[2] > 0 && q[2] < 9 && num(q[3]) && q[3] > 0 && q[3] < 99).slice(0, 6).map(q => [q[0].slice(0, 60), ...q.slice(1, 4)]) : []; return M.length && Number.isInteger(L.max) && L.max > 0 && L.max < 4 ? { c: M, max: L.max } : null; }; // c = [เมือง, ทหารประจำถิ่น, กี่นาย, เดินทางกี่วินาที]
export function cleanTown(t) { // ผังจากเซฟที่นำเข้า เก็บเฉพาะช่องที่รู้จัก
  if (!t || typeof t !== 'object' || !Array.isArray(t.b)) return null; const L = t.b.filter(item).map(q => [q[0], q[1], q[2], ...([1, 2, 3].includes(q[3]) ? [q[3]] : q[3] ? [1] : [])]), up = {}; for (const k in UPG) up[k] = Number.isInteger(t.up?.[k]) ? Math.max(0, Math.min(UPMAX, t.up[k])) : 0;
  return { m: typeof t.m === 'string' ? t.m.slice(0, 90) : '', b: [...L.filter(q => !isW(q[0])).slice(0, MAXB), ...L.filter(q => isW(q[0])).slice(0, MAXW)], cut: (Array.isArray(t.cut) ? t.cut : []).filter(item).slice(0, 40).map(q => q.slice(0, 3)), up };
}
export function cleanArmy(a) { if (!a || typeof a !== 'object') return null; const u = {}; for (const k in UN) if (k !== 'general' && Number.isInteger(a.u?.[k]) && a.u[k] > 0) u[k] = Math.min(150, a.u[k]); return { u, rice: num(a.rice) ? Math.max(0, Math.min(MAXRICE, a.rice)) : 0 }; }
export const armyPop = a => { let n = 0; for (const k in a?.u || {}) if (k !== 'cart' && UN[k]) n += a.u[k] * UN[k].pop; return n; };

const flag = e => { const f = (e.rot ? 1 : 0) | (e.lo ? 2 : 0); return f ? [f] : []; }; // 1 = หมุน 2 = อาคารที่ยึดมากับเมือง (e.lo) อยู่กับเมืองนั้นเมืองเดียว ไม่ตามทัพไป
export const Realm = {
  // ยึดเมืองได้แล้ว: ศึกจบแต่สนามยังอยู่ ทหารข้าศึกวางอาวุธ อาคารและกำแพงที่เหลือเป็นของเรา
  rlWin() {
    this.over = null; this.peace = 1; this.duel = null; this.vol = []; this.tail = []; this.shots = [];
    const t0 = this.side.findIndex((_, i) => this.foe(i, 0)); let hq = 0;
    for (const e of [...this.ents.values()]) { e.du = 0; if (!this.foe(e.team, 0)) { e.tg = 0; continue; }
      if (e.k === 'u') { this.ents.delete(e.id); this.ev.push({ e: 'rm', id: e.id }); continue; } if (e.prog < 1 || e.hp <= 0) { if (e.hp > 0) { e.hp = 0; e.sold = 1; } continue; }
      this.unstamp(e); const k = e.hp / e.mhp, s = this.sb[0][e.type]; e.team = 0; e.cap = 1; if (!isW(e.type) && e.type !== 'hq') e.lo = 1; e.sy ||= this.teams[t0].fac; e.mhp = s.hp; e.hp = s.hp * k; e.q = []; e.qp = 0; e.rs = null; e.rally = null; e.rep = false; delete e.op; this.stamp(e); this.ev.push({ e: 'own', id: e.id }); if (e.type === 'hq') hq = 1; }
    if (this.rl && !hq) { const b = this.base[t0], h = this.addB('hq', 0, b.x, b.z, 0, 0); h.cap = 1; h.prog = .05; } // วังที่แตกถูกบูรณะขึ้นใหม่ตามแบบของเมืองนั้น
    this.teams.forEach((T, i) => { if (this.foe(i, 0)) { T.out = 1; T.outAt = this.t; T.gid = 0; T.pop = T.cap = 0; } }); for (const c of this.cities) if (c.own >= 0 && this.foe(c.own, 0)) c.own = -1; this.teams[0].alarm = null; const X = this.teams[0].exp; this.base.forEach((b, i) => { if (this.foe(i, 0)) for (let c = 0; c < N * N; c++) if (Math.abs((c % N + .5) * CELL - H - b.x) < 84 && Math.abs((Math.floor(c / N) + .5) * CELL - H - b.z) < 84) X[c] = 1; }); this.ver++; this.ff.clear(); this.count(); this.vision();
  },
  rlStyle(team, x, z) { // แบบอาคารของเมืองที่จุดนี้ null = แบบของอาณาจักรเจ้าของ
    if (!this.rl || team !== 0) return null; const A = this.base[0], i = this.side.findIndex((_, k) => this.foe(k, 0)), F = this.base[i]; if (this.peace && F && Math.hypot(F.x - x, F.z - z) < Math.hypot(A.x - x, A.z - z)) return this.teams[i].fac; return this.opt.camp?.sty || null;
  },
  rlDead(e) { if (this.rl && e.k === 'b' && e.team === 0 && !e.sold && !e.cap && e.type !== 'hq') this.teams[0].dead?.push([e.type, e.x, e.z, ...flag(e)]); }, // ที่ข้าศึกพังไว้ ชาวเมืองซ่อมให้ก่อนศึกหน้า ส่วนที่เรารื้อเองหายไปเลย
  rlPack() { // สิ่งที่ตามไปสนามหน้า
    if (!this.rl) return null; const T = this.teams[0], A = this.base[0], F = this.opt.camp?.visit ? null : this.base.find((_, i) => this.foe(i, 0)), seen = [], L = [], LA = [], LF = [], // L = แบบกลางที่ตามทัพไป LA, LF = ผังของเมืองที่ตั้งทัพและเมืองที่ยึดได้ ดู towns.js
      C0 = core(A.k), C1 = F ? core(F.k) : [], near = (a, b) => a[0] === b[0] && Math.abs(a[1] - b[1]) < 1.5 && Math.abs(a[2] - b[2]) < 1.5;
    const put = (t, x, z, r) => { const b = this.peace && F && Math.hypot(F.x - x, F.z - z) < Math.hypot(A.x - x, A.z - z) ? F : A, q = [t, (x - b.x) * b.sx, (z - b.z) * b.sz, ...(r ? [r] : [])], K = b === A ? LA : LF; if (b === A) seen.push(q); // ที่สร้างรอบเมืองซึ่งยึดได้ วัดจากวังของเมืองนั้น เพราะศึกหน้าเราออกจากเมืองนั้น
      if ((b === A ? C0 : C1).some(c => near(c, q)) || (isW(t) && Math.abs(Math.max(Math.abs(q[1]), Math.abs(q[2])) - HALF) < 1 && (t === 'wall' || Math.min(Math.abs(q[1]), Math.abs(q[2])) < 1)) || K.some(p => near(p, q))) return; K.push(q); if (!(r & 2) && !L.some(p => near(p, q))) L.push(q); };
    for (const e of this.ents.values()) if (e.k === 'b' && e.team === 0 && !(e.cap && isW(e.type)) && e.hp > 0 && e.type !== 'hq') put(e.type, e.x, e.z, flag(e)[0]); for (const d of T.dead || []) put(...d); for (const q of T.pend || []) { if (!LA.some(p => near(p, q))) LA.push(q); if (!(q[3] & 2) && !L.some(p => near(p, q))) L.push(q); } const cut = T.dead ? C0.filter(c => !seen.some(q => near(c, q))) : [];
    const u = { ...T.wait }; let rice = T.rice; for (const l of T.lev || []) { const q = !l[2] && this.rlLevy().find(q => q[0] === l[0]); if (q) for (const [t, n] of [[q[1], q[2]], ...LEVY.base]) u[t] = (u[t] || 0) + n; } /* ทัพที่เรียกไว้แต่ยังเดินไม่ถึงก็ตามไปด้วย */ for (const e of this.ents.values()) { if (e.team !== 0 || e.hp <= 0) continue; if (e.k === 'u') { if (!e.sam && !e.npc && e.type !== 'general') u[e.type] = (u[e.type] || 0) + 1; } else { for (const t of e.q) rice += this.su[0][t].cost; if (e.rs) rice += e.rs.c; } }
    return { ...cleanTown({ m: this.map, b: L, cut, up: T.up }), tw: { a: LA, c: cut, f: LF }, army: { u, rice: Math.round(Math.min(MAXRICE, rice)) } };
  },
  rlStart(c) { const t = cleanTown(c.town), a = cleanArmy(c.army); if (t) this.rlBuild(t); if (a) this.rlArmy(a); if (this.rl && c.visit) this.rlVisit(); },
  rlVisit() { // เข้าเมืองของเราเฉยๆ ไม่มีศึก อีกฝั่งของสนามเป็นที่ว่าง
    const X = new Set(this.base.filter((_, i) => this.foe(i, 0))); for (const e of [...this.ents.values()]) if (this.foe(e.team, 0)) { this.ents.delete(e.id); if (e.k === 'b') this.unstamp(e); } this.peace = 1; this.teams.forEach((T, i) => { if (this.foe(i, 0)) { T.out = 1; T.outAt = this.t; T.gid = 0; T.pop = T.cap = 0; } });
    (this.lots || []).forEach((l, i) => { if (this.gone.has(i) || ![...X].some(b => Math.hypot(b.x - l.x, b.z - l.z) < 130)) return; this.gone.add(i); for (const c of this.lotCells(l)) if (this.bb[c] === -2) this.bb[c] = 0; }); this.ver++; this.ff.clear();
  },
  rlBuild(t) { // วางผังเดิมลงเมืองนี้ ที่เดิมใช้ไม่ได้ก็ขยับไปใกล้สุดที่วางได้ ที่วางไม่ได้เลยเก็บไว้ใน pend รอสนามหน้า
    const T = this.teams[0], b = this.base[0], foe = this.base.filter((_, i) => this.foe(i, 0)), same = t.m === this.map, pend = T.pend = [], at = ([, u, v]) => [b.x + u * b.sx, b.z + v * b.sz]; Object.assign(T.up, t.up);
    for (const q of t.cut) { const [x, z] = at(q); for (const e of [...this.ents.values()]) if (e.k === 'b' && e.team === 0 && e.type === q[0] && Math.abs(e.x - x) < 1.5 && Math.abs(e.z - z) < 1.5) { this.ents.delete(e.id); this.unstamp(e); } }
    const way = () => { const h = this.free(b.x + b.sx * 16, b.z, 0, 0), D = this.field(cell(...h), 0, 0, 0, 1); return cs => cs.some(c => [c, c - 1, c + 1, c - N, c + N].some(q => D[q] < 1e9)); }, fit = (type, x, z) => { if (foe.some(f => Math.hypot(f.x - x, f.z - z) < (same ? 72 : 100))) return false; this.lax = 1; const r = this.canPlace(type, 0, x, z); this.lax = 0; return !r && way()(this.cells(type, x, z)) && !this.seals(this.cells(type, x, z), 0); };
    const add = (q, x, z) => { const e = this.addB(q[0], 0, x, z, q[0] === 'dock' ? this.dockRot(x, z) : 0, 1); if (q[3] & 2) e.lo = 1; }, late = [], W = [], G = [];
    for (const q of t.b) { const [x, z] = at(q).map(Math.round), far = Math.max(Math.abs(q[1]), Math.abs(q[2])) > REACH; if (isW(q[0])) { if (same || !far) (q[0] === 'wall' ? W : G).push([q, x, z]); } else if (q[0] === 'dock' && !this.navy) pend.push(q); else if ((same || !far) && fit(q[0], x, z)) add(q, x, z); else late.push(q); }
    // กำแพงและประตูที่ต่อเติม ถ้าภูมิประเทศใหม่ทำให้กำแพงปิดทางเดินทัพ ไม่วางทั้งชุดนั้น
    const made = [], n0 = this.ents.size, goal = [...foe, ...this.cities.filter(c => c.key)].map(p => this.free(p.x + 3, p.z, 0)), open = () => { const g = way(); return goal.map(p => g([cell(...p)])); }, o0 = W.length || G.length ? open() : [];
    for (const [q, x, z] of W) if (this.canWall(0, x, z, 1)) pend.push(q); else made.push([q, this.addB('wall', 0, x, z, 0, 1)]); for (const [q, x, z] of G) { const r = q[3] & 1 ? Math.PI / 2 : 0; if (this.canGate(0, x, z, r, 1)) pend.push(q); else this.putGate(0, x, z, r, 1); }
    if (made.length && open().some((v, i) => o0[i] && !v)) for (const [q, e] of made) { if (!this.ents.has(e.id)) continue; this.ents.delete(e.id); this.unstamp(e); pend.push(q); }
    for (const q of late) { const k = Math.min(1, REACH / Math.max(Math.abs(q[1]), Math.abs(q[2]), 1)), [x, z] = at([0, q[1] * k, q[2] * k]).map(Math.round); let hit = null; if (q[0] === 'dock') { this.lax = 1; for (let r = 0; r < 80 && !hit; r += 12) for (let a = 0; a < (r ? 10 : 1) && !hit; a++) { const p = this.snap('dock', 0, x + Math.cos(a * .6283) * r, z + Math.sin(a * .6283) * r); if (!this.canPlace('dock', 0, ...p)) hit = p; } this.lax = 0; if (hit && !fit('dock', ...hit)) hit = null; }
      else for (let r = 3; r < 78 && !hit; r += 3) for (let a = 0, n = 8 + r / 3; a < n && !hit; a++) { const X = Math.round(x + Math.cos(a / n * 6.2832) * r), Z = Math.round(z + Math.sin(a / n * 6.2832) * r); if (fit(q[0], X, Z)) hit = [X, Z]; } hit ? add(q, ...hit) : pend.push(q); }
  },
  rlLevy() { const L = this.rl && this.opt.camp?.lev; return L ? L.c : []; }, // เมืองที่ส่งทัพมาช่วยศึกนี้ได้
  rlLeft() { return this.rlLevy().length ? Math.max(0, Math.min(this.opt.camp.lev.max, this.rlLevy().length) - (this.teams[0].lev?.length || 0)) : 0; },
  rlReady() { const L = this.teams[0].lev; return L?.length ? L.at(-1)[1] + LEVY.gap : LEVY.from; }, // เรียกครั้งถัดไปได้เมื่อไร
  rlCallWhy(team, n) {
    const q = this.rlLevy().find(q => q[0] === n); if (team !== 0 || !q) return 'เรียกทัพจากเมืองนี้ไม่ได้'; if (this.peace) return 'สงบศึกแล้ว เรียกได้อีกครั้งในศึกหน้า'; if (this.teams[0].lev?.some(l => l[0] === n)) return `${n}ส่งทัพมาแล้วในศึกนี้`; if (!this.rlLeft()) return 'เรียกทัพครบแล้วในศึกนี้'; const w = this.rlReady() - this.t; if (w > 0) return `ม้าเร็วยังไม่พร้อม รออีก ${Math.ceil(w)} วินาที`;
    return this.teams[0].pop + levPop(q) > this.popmax ? `ไพร่พลใกล้เต็ม ${this.popmax} แล้ว ทัพหนุนต้องการอีก ${levPop(q)}` : null;
  },
  rlCall(team, n) { const r = this.rlCallWhy(team, n); if (r) return r; const q = this.rlLevy().find(q => q[0] === n); (this.teams[0].lev ??= []).push([n, this.t, 0]); this.ev.push({ e: 'lev', s: 'call', n, w: q[3] }); return null; },
  rlCallStep() { // ทุกวินาที ทัพที่ถึงเวลาเดินเข้ามาจากขอบสนามที่ใกล้เมืองเรา แล้วเดินต่อมาหน้าเมืองเอง
    for (const l of this.teams[0].lev || []) { if (l[2]) continue; const q = this.rlLevy().find(q => q[0] === l[0]); if (!q) { l[2] = 1; continue; } if (this.t < l[1] + q[3]) continue; l[2] = 1; const [x, z] = this.aidGate(0), d = Math.hypot(x, z) || 1, fx = -x / d, fz = -z / d, ids = []; let k = 0;
      for (const [t, n] of [[q[1], q[2]], ...LEVY.base]) for (let j = 0; j < n; j++, k++) { const a = (k % 5 - 2) * 3, r = Math.floor(k / 5) * 3.4, e = this.addU(t, 0, x - fz * a + fx * r, z + fx * a + fz * r); e.yaw = Math.atan2(fx, fz); ids.push(e.id); } this.teams[0].made += k; this.count(); const b = this.base[0], p = this.free(b.x + b.sx * 20, b.z, 0, 0); this.order(0, ids, { t: 'amove', x: p[0], z: p[1] }); this.ev.push({ e: 'lev', s: 'in', n: l[0], k, x, z, ids }); }
  },
  rlArmy(a) { // ทัพที่เดินมาด้วยแทนทหารตั้งต้น เรือที่มาสนามไม่มีน้ำ และคนที่เกินเพดานไพร่พล รอใน T.wait แล้วตามไปสนามหน้า
    const T = this.teams[0], b = this.base[0]; if (armyPop(a) >= 9) for (const e of [...this.ents.values()]) if (e.team === 0 && (e.type === 'sword' || e.type === 'bow') && !e.sam) this.ents.delete(e.id); let p = 0, k = 0; for (const e of this.ents.values()) if (e.team === 0 && e.k === 'u' && !e.sam) p += UN[e.type].pop; T.rice = Math.max(T.rice, a.rice);
    for (const t in a.u) { const U = UN[t]; const w = T.wait ??= {}; if (U.boat && !this.navy) { w[t] = a.u[t]; continue; } for (let i = t === 'cart' ? 1 : 0; i < a.u[t]; i++) { if (p + U.pop > this.popmax) { w[t] = a.u[t] - i; break; } const g = k++ * 2.39996, r = 15 + Math.sqrt(k) * 2.6; this.addU(t, 0, b.x + Math.cos(g) * r, b.z + Math.sin(g) * r); p += U.pop; } }
  },
};
