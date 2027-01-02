// ย้ายเซฟไปเครื่องอื่น: รหัส 6 ตัวเมื่อเปิดสองเครื่องพร้อมกัน (ใช้ห้องของ net.js) หรือไฟล์กับข้อความเมื่อเปิดพร้อมกันไม่ได้
// เซฟที่รับมาเป็นข้อมูลจากภายนอก ต้องผ่าน check() ก่อนเขียนลงเครื่องทุกครั้ง ไฟล์นี้ไม่ยุ่งกับสนามรบ
import * as W from './world.js'; import { city } from './geo.js'; import { FAC, UN, BL } from './data.js'; import { DIFF } from './sim.js'; import { SCEN } from './scen.js'; import { isHero } from './heroes.js'; import { clean as cleanDip } from './dip.js'; import { cleanName } from './king.js'; import { okMar } from './march.js'; import { cleanTown, cleanArmy, cleanLevy } from './realm.js'; import { cleanTowns, MAXS } from './towns.js'; import { cleanGov } from './gov.js';
import * as Net from './net.js'; import { VERSION } from './version.js'; import { ios } from './screen.js';
const HEAD = 'AWSAVE1.', MAXT = 3e6, MAXJ = 16e6, own = (o, k) => typeof k === 'string' && Object.hasOwn(o, k), isO = o => !!o && typeof o === 'object' && !Array.isArray(o), int = (v, a, b) => Number.isInteger(v) && v >= a && v <= b, num = v => typeof v === 'number' && Number.isFinite(v);
// save = ศึกที่ค้างทั่วไป csave = ศึกพิชิตโลกที่ค้าง camp = เมืองและยศของโหมดพิชิตโลก ค่ากราฟิกกับเสียงไม่ย้าย เพราะขึ้นกับเครื่อง
const KEYS = ['save', 'csave', 'camp', 'conq', 'hist', 'pick', 'helped', 'scdiff', 'hero'];

/* ---------- แปลงเป็นข้อความ ---------- */
const b64 = b => { let t = ''; for (let i = 0; i < b.length; i += 8192) t += String.fromCharCode(...b.subarray(i, i + 8192)); return btoa(t); };
export async function encode(d) {
  let b = new TextEncoder().encode(JSON.stringify({ g: 'asean-wars' /* ชื่อเดิม ห้ามเปลี่ยน เซฟเก่าใช้ตรวจ */, v: VERSION, t: Date.now(), d })), z = 0;
  if (typeof CompressionStream !== 'undefined') { b = new Uint8Array(await new Response(new Blob([b]).stream().pipeThrough(new CompressionStream('gzip'))).arrayBuffer()); z = 1; }
  return HEAD + z + '.' + b64(b);
}
export async function decode(text) { // คืนเซฟที่ตรวจแล้ว หรือโยน Error ที่มีข้อความให้ผู้เล่นอ่าน
  const s = String(text || ''), bad = () => new Error('ข้อมูลนี้ไม่ใช่เซฟของเกม หรือคัดลอกมาไม่ครบ'); if (s.length > MAXT) throw bad();
  const m = /AWSAVE1\.([01])\.([A-Za-z0-9+/=]+)/.exec(s.replace(/\s+/g, '')); if (!m) throw bad(); let j;
  try {
    let st = new Blob([Uint8Array.from(atob(m[2]), c => c.charCodeAt(0))]).stream(); if (m[1] === '1') st = st.pipeThrough(new DecompressionStream('gzip'));
    const r = st.getReader(), P = []; let n = 0; for (; ;) { const { done, value } = await r.read(); if (done) break; if ((n += value.length) > MAXJ) { r.cancel().catch(() => { }); throw bad(); } P.push(value); } // กันไฟล์ที่คลายแล้วใหญ่ผิดปกติ
    j = JSON.parse(await new Blob(P).text());
  } catch { throw bad(); }
  if (!isO(j) || j.g !== 'asean-wars' || !isO(j.d) || !/^\d{1,3}\.\d{1,3}\.\d{1,3}$/.test(j.v)) throw bad();
  const [a, b] = j.v.split('.').map(Number), [x, y] = VERSION.split('.').map(Number); if (a > x || (a === x && b > y)) throw new Error(`เซฟนี้มาจากเกมเวอร์ชัน ${j.v} แต่เครื่องนี้ใช้ ${VERSION} ให้ปิดแล้วเปิดเกมในเครื่องนี้ใหม่`);
  return { v: j.v, t: num(j.t) ? j.t : 0, d: j.d };
}

/* ---------- ตรวจเซฟที่รับมา ---------- */
function tidy(v, c, dep = 0) { // โครงสร้างทั่วไป: ไม่ลึกหรือใหญ่เกิน ไม่มีชื่อช่องที่ใช้เจาะระบบ
  if (++c.n > 9e5 || dep > 16) throw 0; if (v === null || typeof v === 'boolean') return; if (typeof v === 'number') { if (!Number.isFinite(v)) throw 0; return; }
  if (typeof v === 'string') { if (v.length > 300 && !(v.length <= 2e5 && /^[01]+$/.test(v)) && !(v.length <= MAXS && /^[\w-]+$/.test(v))) throw 0; /* ข้อความยาว: แผนที่ที่เปิดแล้ว และผังเมืองย่อ */ return; }
  if (Array.isArray(v)) { for (const x of v) tidy(x, c, dep + 1); return; } for (const k of Object.keys(v)) { if (k.length > 90 || k === '__proto__' || k === 'constructor' || k === 'prototype') throw 0; tidy(v[k], c, dep + 1); }
}
const okMap = m => typeof m === 'string' && m.length < 90 && (own(W.MAPS, m) || (W.isWorld(m) && /^w:[^|@]+\|[^|@]+(@(2c|[34]))?$/.test(m) && W.baseId(m).slice(2).split('|').every(n => city(n))));
const okFacs = L => Array.isArray(L) && L.length > 1 && L.length < 5 && L.every(f => own(FAC, f)) && new Set(L).size === L.length, okSides = (L, n) => L == null || (Array.isArray(L) && L.length === n && L.every(v => int(v, 0, 3)));
function battle(s) { // ศึกที่ค้างหนึ่งศึก
  const n = s?.facs?.length, gen = g => isO(g) && int(g.lv, 1, 9) && num(g.xp) && isO(g.cd) && (g.hero == null || isHero(g.hero)) && (g.hs == null || int(g.hs, 0, 1)) && (g.rn == null || num(g.rn)) && (g.id == null || int(g.id, 0, 1e9)) && (g.k == null || g.k === 1) && ['home', 'way'].every(k => g[k] == null || int(g[k], 0, 1)) && (g.hp == null || (num(g.hp) && g.hp >= 0 && g.hp <= 1)) && (g.at == null || num(g.at)) && (g.gn == null || int(g.gn, 0, 9)); if (!isO(s) || s.over || !okFacs(s.facs) || !okSides(s.sides, n) || !(s.seats == null || (Array.isArray(s.seats) && s.seats.length === n && s.seats.every(v => int(v, 0, 9))))) return false;
  if (!okMap(s.map || 'land') || !own(DIFF, s.diff || 'easy') || !(s.me == null || int(s.me, 0, n - 1)) || !num(s.t) || s.t < 0 || !int(s.tick, 0, 1e9) || !int(s.id, 1, 1e9)) return false;
  if (!Array.isArray(s.T) || s.T.length !== n || !s.T.every(t => isO(t) && num(t.rice) && gen(t.gen) && (t.subs == null || (Array.isArray(t.subs) && t.subs.length < 3 && t.subs.every(gen))) && (t.king == null || gen(t.king)) && (t.aid == null || (isO(t.aid) && int(t.aid.of, 0, n - 1) && ['with', 'hit'].includes(t.aid.m) && num(t.aid.at))) && typeof t.exp === 'string' && /^[01]+$/.test(t.exp) && t.exp.length === s.T[0].exp.length && Number.isInteger(Math.sqrt(t.exp.length)))) return false;
  if (!Array.isArray(s.rice) || !s.rice.every(num) || !(s.dom == null || (Array.isArray(s.dom) && s.dom.every(num))) || !(s.cities == null || (Array.isArray(s.cities) && s.cities.every(c => Array.isArray(c) && typeof c[0] === 'string' && int(c[1], -1, n - 1))))) return false;
  if (!(s.sc == null || (isO(s.sc) && own(SCEN, s.sc.id))) || !(s.ais == null || (Array.isArray(s.ais) && s.ais.every(a => a == null || (isO(a) && own(DIFF, a.d)))))) return false;
  if (s.camp != null && !(isO(s.camp) && city(s.camp.from) && city(s.camp.target) && (s.camp.aid == null || (Array.isArray(s.camp.aid) && s.camp.aid.length < 4 && s.camp.aid.every(f => own(FAC, f)))))) return false;
  if (s.camp) { const list = v => (cleanTown({ b: v })?.b || []).slice(0, 400); if (s.camp.sty != null && !own(FAC, s.camp.sty)) delete s.camp.sty; if (s.camp.home != null && !city(s.camp.home)) delete s.camp.home; delete s.camp.town; delete s.camp.army; for (const k of ['ret', 'visit']) if (s.camp[k]) s.camp[k] = 1; if (s.camp.gar) { s.camp.gar = cleanArmy({ u: s.camp.gar })?.u || {}; s.camp.g0 = cleanArmy({ u: s.camp.g0 })?.u || {}; } if (s.camp.lev) { s.camp.lev = cleanLevy(s.camp.lev); if (!s.camp.lev || s.camp.lev.c.some(q => !city(q[0]))) delete s.camp.lev; } if (s.T[0].lev) s.T[0].lev = Array.isArray(s.T[0].lev) ? s.T[0].lev.filter(l => Array.isArray(l) && typeof l[0] === 'string' && num(l[1])).slice(0, 3).map(l => [l[0].slice(0, 60), l[1], l[2] ? 1 : 0]) : []; if (s.pk) { const a = cleanArmy(s.pk.army), t = cleanTown(s.pk); const w = s.pk.tw; if (t && a) s.pk = { ...t, ...(isO(w) ? { tw: { a: list(w.a), c: (Array.isArray(w.c) ? list(w.c) : []).slice(0, 40), f: list(w.f) } } : {}), army: a }; else delete s.pk; } const T = s.T[0]; if (T.wait) T.wait = cleanArmy({ u: T.wait })?.u || {}; if (T.pend) T.pend = list(T.pend); if (T.dead) T.dead = list(T.dead); if (s.peace) s.peace = 1; else delete s.peace; } // ช่องของการเล่นต่อเนื่อง เซฟก่อน 1.27.0 ไม่มี
  if (!okMar(s.mar, n) || !(s.marId == null || int(s.marId, 0, 1e9))) return false;
  const ids = new Set(); return Array.isArray(s.ents) && s.ents.length > 0 && s.ents.length < 5000 && s.ents.every(e => isO(e) && int(e.id, 1, s.id) && !ids.has(e.id) && ids.add(e.id) && (e.k === 'u' ? own(UN, e.type) && isO(e.o) && typeof e.o.t === 'string' && (e.o.m == null || (num(e.o.a) && num(e.o.s) && [e.o.w, e.o.e].every(v => v == null || num(v)) && (e.o.c == null || (Array.isArray(e.o.c) && e.o.c.every(num))))) : e.k === 'b' && own(BL, e.type) && num(e.prog) && Array.isArray(e.q) && (e.sy == null || own(FAC, e.sy))) && int(e.team, 0, n - 1) && num(e.x) && num(e.z) && Math.abs(e.x) < 1000 && Math.abs(e.z) < 1000 && num(e.hp) && num(e.mhp) && (e.gs == null || (int(e.gs, 1, 3) && !!(e.gs === 3 ? s.T[e.team].king : s.T[e.team].subs?.[e.gs - 1]))));
}
function campaign(c) { // สร้างใหม่จากเฉพาะช่องที่รู้จัก
  if (!isO(c) || !city(c.home) || !okFacs(c.facs) || !own(DIFF, c.diff) || !isO(c.own) || !isO(c.gen) || !int(c.gen.lv, 1, 9) || !num(c.gen.xp)) return null;
  const o = { v: 1, home: c.home, facs: c.facs, diff: c.diff, own: { [c.home]: 1 }, gen: { lv: c.gen.lv, xp: c.gen.xp }, n: int(c.n, 0, 1e6) ? c.n : 0, won: int(c.won, 0, 1e6) ? c.won : 0, atk: null }; for (const k in c.own) if (city(k)) o.own[k] = 1;
  const lim = (x, hi) => int(x, 0, hi) ? x : 0, sub = (v, f) => Object.fromEntries(Object.entries(isO(v) ? v : {}).filter(f)), X = { // ช่องของฉากจบ เซฟก่อน 1.8.0 ไม่มี
    sn: v => lim(v, 1e6), end: v => sub(v, ([k, n]) => '123'.includes(k) && int(n, 1, 1e6)), caps: v => sub(v, ([k, n]) => city(k) && int(n, 0, 1e6)), lost: v => isO(v) && city(v.from) ? { from: v.from, n: lim(v.n, 1e6) } : null,
    siege: v => isO(v) && city(v.from) && !own(o.own, v.from) && int(v.in, 1, 9) ? { from: v.from, km: num(v.km) ? v.km : 0, in: v.in } : null }; for (const k in c) if (own(X, k)) o[k] = X[k](c[k]); if (c.dip) { const d = cleanDip(c.dip, o.n); if (d) { for (const f of [o.facs[0]]) { delete d.al[f]; if (d.in?.f === f) delete d.in; } o.dip = d; } }
  if (Array.isArray(c.sub)) o.sub = [0, 1].map(i => { const q = c.sub[i]; return isO(q) && int(q.lv, 1, 5) && num(q.xp) ? { lv: q.lv, xp: q.xp, ...(q.on ? { on: 1 } : {}) } : { lv: 1, xp: 0 }; }); if (isO(c.king)) o.king = { n: cleanName(c.king.n), go: c.king.go === 0 ? 0 : 1, ...(int(c.king.rest, 1, o.n + 9) ? { rest: c.king.rest } : {}) };
  if (c.town) { const t = cleanTown(c.town); if (t) o.town = t; } if (c.army) { const q = cleanArmy(c.army); if (q) o.army = q; } if (c.towns) { const t = cleanTowns(c.towns); if (t) o.towns = t; } if (c.gov) { const g = cleanGov(c.gov, o); if (g) o.gov = g; } if (c.ref) { const r = cleanArmy({ u: c.ref }); if (r) o.ref = r.u; }
  const a = c.atk; if (isO(a) && own(o.own, a.city) && city(a.from) && !own(o.own, a.from)) o.atk = { city: a.city, from: a.from, km: num(a.km) ? a.km : 0, ...(a.last ? { last: 1 } : {}) }; return o;
}
export const needGeo = d => !!(d.camp || d.csave || d.conq || W.isWorld(d.save?.map) || W.isWorld(d.pick?.map)); // ต้องรู้ชื่อเมืองก่อนตรวจ
export function check(d) { // คืน { ช่อง: ค่า } เฉพาะที่ใช้ได้ โยน Error ถ้ามีส่วนสำคัญเสีย
  const bad = () => new Error('เซฟนี้เสียหาย จึงไม่ได้นำเข้า เซฟในเครื่องนี้ยังอยู่ครบ'), o = {}; try { tidy(d, { n: 0 }); } catch { throw bad(); }
  if (d.save) { if (!battle(d.save) || d.save.camp) throw bad(); o.save = d.save; } if (d.camp && !(o.camp = campaign(d.camp))) throw bad(); if (d.csave) { if (!battle(d.csave) || !d.csave.camp) throw bad(); o.csave = d.csave; }
  const pickBy = (v, f) => { const r = {}; if (isO(v)) for (const k in v) if (f(k, v[k])) r[k] = v[k]; return Object.keys(r).length ? r : null; };
  const c = pickBy(d.conq, (k, v) => city(k) && own(FAC, v)), h = pickBy(d.hist, (k, v) => own(SCEN, k) && int(v, 1, 3)); if (c) o.conq = c; if (h) o.hist = h; const hr = isO(d.hero) && pickBy(d.hero.got, (k, v) => isHero(k) && v === 1); if (hr) o.hero = { got: hr, pick: isHero(d.hero.pick) && hr[d.hero.pick] ? d.hero.pick : null }; if (d.helped) o.helped = 1; if (own(DIFF, d.scdiff)) o.scdiff = d.scdiff;
  const p = d.pick; if (isO(p) && okFacs(p.facs) && okSides(p.sides, p.facs.length) && okMap(p.map) && own(DIFF, p.diff)) o.pick = { facs: p.facs, sides: p.sides || undefined, map: p.map, diff: p.diff }; return o;
}

/* ---------- รวมกับเซฟในเครื่อง ---------- */
export function plan(inc, cur) { // ดาวกับเมืองที่เคยยึดเอาของทั้งสองเครื่องรวมกัน ส่วนศึกที่ค้างกับโหมดพิชิตโลกมีได้อย่างละหนึ่ง จึงต้องทับ
  const w = {}, lose = {}, diff = k => cur[k] && JSON.stringify(cur[k]) !== JSON.stringify(inc[k] ?? null);
  if (inc.camp || inc.csave) { w.camp = inc.camp || null; w.csave = inc.csave || null; for (const k of ['camp', 'csave']) if (diff(k)) lose[k] = cur[k]; } // สองช่องนี้เป็นเรื่องเดียวกัน ต้องมาคู่กันเสมอ
  if (inc.save) { w.save = inc.save; if (diff('save')) lose.save = cur.save; }
  if (inc.hist) { w.hist = { ...cur.hist }; for (const k in inc.hist) w.hist[k] = Math.max(w.hist[k] || 0, inc.hist[k]); } if (inc.hero) w.hero = { got: { ...cur.hero?.got, ...inc.hero.got }, pick: inc.hero.pick || cur.hero?.pick || null }; if (inc.conq) w.conq = { ...cur.conq, ...inc.conq }; for (const k of ['helped', 'scdiff', 'pick']) if (inc[k] && !cur[k]) w[k] = inc[k]; return { w, lose };
}
export function write(w, ls = localStorage) { // เขียนครบทุกช่องหรือไม่เขียนเลย
  const K = Object.keys(w), old = K.map(k => ls.getItem('aw_' + k)), put = (k, v) => v == null ? ls.removeItem('aw_' + k) : ls.setItem('aw_' + k, v);
  try { for (const k of K) ls.removeItem('aw_' + k); for (const k of K) put(k, w[k] == null ? null : JSON.stringify(w[k])); return true; } catch (e) { console.error(e); try { for (const k of K) ls.removeItem('aw_' + k); K.forEach((k, i) => put(k, old[i])); } catch { } return false; }
}

/* ---------- หน้าจอ ---------- */
export function moveUI({ $, el, store, ready, refresh, describe, ask }) {
  let room = null, text = '', sent = 0, t0 = 0, iv = 0, tell = null, busy = 0, gen = 0;
  const all = () => { const d = {}; for (const k of KEYS) { const v = store.get(k); if (v) d[k] = v; } for (const k of ['save', 'csave']) if (d[k]?.over || !d[k]?.ents) delete d[k]; if (!d.camp) delete d.csave; return d; }, some = d => !!(d.save || d.camp || d.hist || d.conq || d.hero);
  const note = (t, bad) => { const n = $('#mvn'); if (n.textContent !== t) n.textContent = t; n.hidden = !t; n.classList.toggle('bad', !!bad); };
  const list = (b, d) => b.replaceChildren(...describe(d).map(t => el('li', '', t)));
  const close = () => { clearInterval(iv); const r = room; room = null; if (r) setTimeout(() => r.close(), 1200); }; // รอให้ข้อความสุดท้ายไปถึงก่อน
  const step = k => { $('#mv0').hidden = k !== 0; $('#mv1').hidden = k !== 1; $('#mvx').textContent = k === 2 ? 'เสร็จแล้ว' : k ? 'ยกเลิก' : 'ปิด'; $('#mvx').className = k === 2 ? 'big' : 'sec'; };
  const home = (t = '', bad) => { close(); tell = null; step(0); note(t, bad); };
  function open() {
    home(); $('#mvs').hidden = false; $('#mvs').scrollTop = 0; $('#mvc').value = ''; const d = all(), has = some(d); text = ''; list($('#mvl'), d); $('#mvl').hidden = !has; $('#mvno').hidden = has;
    for (const q of ['#mvsend', '#mvsave', '#mvcopy', '#mvshare']) $(q).disabled = true; $('#mvshare').hidden = true; if (!has) return;
    const g = ++gen; encode(d).then(t => { if (g !== gen) return; text = t; for (const q of ['#mvsend', '#mvsave', '#mvcopy', '#mvshare']) $(q).disabled = false; $('#mvshare').hidden = ios || !matchMedia('(pointer:coarse)').matches || !canShare(); }).catch(e => { console.error(e); note('เตรียมเซฟไม่สำเร็จ ปิดแล้วเปิดหน้านี้ใหม่', 1); });
  }
  const file = () => new File([text], `mandala-wars-${new Date().toISOString().slice(0, 10)}.txt`, { type: 'text/plain' }), canShare = () => { try { return !!navigator.canShare?.({ files: [file()] }); } catch { return false; } };
  const down = () => { const a = el('a'), f = file(); a.href = URL.createObjectURL(f); a.download = f.name; document.body.append(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(a.href), 60000); note(`บันทึกไฟล์ ${f.name} แล้ว ส่งไปอีกเครื่อง แล้วกด "เลือกไฟล์เซฟ" ที่เครื่องนั้น`); };
  const share = () => navigator.share({ files: [file()] }).then(() => note('ส่งไฟล์แล้ว เปิดเกมที่อีกเครื่อง แล้วกด "เลือกไฟล์เซฟ"'), e => { if (e?.name !== 'AbortError') down(); });
  function join(code, host) {
    close(); t0 = Date.now(); sent = 0; tell = null; let R = null; const on = f => (...a) => { if (room === R) f(...a); };
    R = room = new Net.Room({ code: 'save:' + code, host, pid: Net.newId(), ver: 'save1', max: 1, on: { peer: on(l => { if (host) { sent ||= 1; l.send({ c: 'sv', x: text }); } tick(); }), msg: on(m => msg(m, host)), gone: on(() => { if (sent < 2) sent = 0; tick(); }), full: on(() => home('รหัสนี้มีเครื่องอื่นรับอยู่แล้ว กดส่งเซฟใหม่เพื่อเอารหัสใหม่', 1)), state: on(tick) }, ...(window.__net || {}) });
    $('#mvcode').hidden = $('#mvhow').hidden = !host; $('#mvcode').textContent = code; step(1); iv = setInterval(tick, 1000); tick();
  }
  function tick() { // ข้อความสถานะระหว่างรอ
    const r = room; if (!r) return; if (tell) return note(...tell); const w = Date.now() - t0 > 12000;
    if (r.err) note('เครื่องนี้ใช้รหัสไม่ได้ ใช้ไฟล์แทน', 1); else if (!r.up && !r.online) note(w ? 'ต่ออินเทอร์เน็ตไปยังจุดนัดพบไม่ได้ ตรวจเน็ต หรือใช้ไฟล์แทน' : 'กำลังเตรียมรหัส', w);
    else if (r.host) note(sent ? 'เจอกันแล้ว กำลังส่งเซฟ' : 'รออีกเครื่องใส่รหัส เปิดหน้านี้ค้างไว้'); else note(r.up ? 'เจอกันแล้ว กำลังรับเซฟ' : w ? 'ยังไม่เจออีกเครื่อง ตรวจรหัส และให้เครื่องนั้นเปิดหน้าส่งเซฟค้างไว้' : 'กำลังหาอีกเครื่อง', !r.up && w);
  }
  function msg(m, host) {
    if (!host) { if (m.c === 'sv' && !busy) { room.send({ c: 'got' }); take(m.x); } return; }
    if (m.c === 'got') { sent = 2; tell = ['อีกเครื่องได้รับเซฟแล้ว ไปกดยืนยันที่เครื่องนั้น']; tick(); } else if (m.c === 'done') { close(); step(2); $('#mvcode').hidden = $('#mvhow').hidden = true; note('ย้ายเซฟเสร็จแล้ว เล่นต่อที่อีกเครื่องได้เลย เซฟในเครื่องนี้ยังอยู่เหมือนเดิม'); } else if (m.c === 'no') home('อีกเครื่องไม่ได้ใช้เซฟนี้ เซฟในเครื่องนี้ยังอยู่เหมือนเดิม');
  }
  async function take(x) { // ตรวจ แล้วถามก่อนเขียนทับทุกครั้ง
    if (busy) return; busy = 1; const reply = c => room?.send({ c }); try {
      const j = await decode(x); if (!isO(j.d)) throw new Error('เซฟนี้เสียหาย'); if (needGeo(j.d) && !await ready()) throw new Error('โหลดแผนที่โลกไม่สำเร็จ จึงยังตรวจเซฟไม่ได้ ตรวจอินเทอร์เน็ตแล้วลองใหม่'); if ($('#mvs').hidden) { reply('no'); return; }
      const inc = check(j.d); if (!some(inc)) throw new Error('เซฟที่รับมาว่างเปล่า'); const { w, lose } = plan(inc, all()), L = describe(lose), when = j.t ? new Date(j.t).toLocaleString('th-TH', { dateStyle: 'medium', timeStyle: 'short' }) : '';
      const yes = await new Promise(r => ask('ใช้เซฟนี้ในเครื่องนี้ไหม', [['เซฟที่รับมา' + (when ? ` (${when})` : ''), describe(inc)], L.length ? ['สิ่งที่จะหายจากเครื่องนี้', L, 1] : ['ไม่มีอะไรในเครื่องนี้หาย', []]], [[L.length ? 'ใช้เซฟที่รับมาแทน' : 'ใช้เซฟนี้', 'big', () => r(1)], ['ไม่ใช้ เก็บของเดิม', 'sec', () => r(0)]]));
      if (!yes) { reply('no'); home('ไม่ได้เปลี่ยนอะไรในเครื่องนี้'); } else if (!write(w)) { reply('no'); home('ที่เก็บข้อมูลของเบราว์เซอร์ไม่พอหรือถูกปิดไว้ เซฟเดิมยังอยู่ครบ', 1); } else { reply('done'); close(); refresh(); step(2); $('#mvcode').hidden = $('#mvhow').hidden = true; note('ย้ายเซฟมาแล้ว กดเสร็จแล้ว จากนั้นกดเล่นต่อในหน้าแรก'); }
    } catch (e) { reply('no'); home(e?.message || 'รับเซฟไม่สำเร็จ', 1); } finally { busy = 0; }
  }
  const typed = () => { const v = $('#mvc').value, c = Net.cleanCode(v); if (/AWSAVE/.test(v)) return take(v); if (!Net.okCode(c)) return note('รหัสมี 6 ตัว ตรวจดูอีกครั้ง', 1); join(c, false); };
  $('#mvc').addEventListener('keydown', e => { if (e.key === 'Enter') typed(); }); $('#mvc').addEventListener('paste', e => { const t = e.clipboardData?.getData('text') || ''; if (/AWSAVE/.test(t)) { e.preventDefault(); take(t); } });
  $('#mvfile').addEventListener('change', e => { const f = e.target.files[0]; e.target.value = ''; if (!f) return; if (f.size > MAXT) return note('ไฟล์นี้ใหญ่เกินกว่าจะเป็นเซฟของเกม', 1); f.text().then(take, () => note('อ่านไฟล์ไม่ได้ ลองเลือกใหม่', 1)); });
  return {
    mv: open, mvx() { gen++; close(); $('#mvs').hidden = true; }, mvsend() { if (text) join(Net.newCode(), true); }, mvjoin: typed, mvsave() { if (text) ios && canShare() ? share() : down(); }, mvshare() { if (text) share(); }, mvload() { $('#mvfile').click(); },
    mvcopy() { if (text) (navigator.clipboard?.writeText(text) ?? Promise.reject()).then(() => note('คัดลอกเซฟแล้ว เปิดเกมอีกที่หนึ่งในเครื่องนี้ แล้วกด "วางเซฟที่คัดลอก"'), () => note('เบราว์เซอร์นี้คัดลอกไม่ได้ ใช้ไฟล์แทน', 1)); },
    mvpaste() { (navigator.clipboard?.readText?.() ?? Promise.reject()).then(take, () => note('เบราว์เซอร์ไม่ให้อ่านที่คัดลอกไว้ แตะค้างในช่องรหัสแล้วเลือกวางแทน', 1)); },
  };
}
