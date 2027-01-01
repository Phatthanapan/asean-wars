// หน้าจอของศึกประวัติศาสตร์และด่านฝึก: การ์ดหน้าแรก หน้าเลือกศึก แถบสอน ปุ่มคำสั่งพิเศษ และหน้าสรุป กติกาอยู่ใน scen.js
import { SCEN, ORDER } from './scen.js'; import { DIFF } from './sim.js';
const $ = q => document.querySelector(q), B = document.body, el = (t, c, x) => { const e = document.createElement(t); if (c) e.className = c; if (x != null) e.textContent = x; return e; };
const LV = ['easy', 'normal', 'hard']; let X, cur = ORDER[0], diff = 'easy', touch = false, st = null, hint = null;
export const def = S => S?.sc ? SCEN[S.sc.id] : null, title = id => Object.hasOwn(SCEN, id) ? (id === 'tut' ? 'ด่านฝึกเล่น' : 'ศึก' + SCEN[id].n) : 'ศึกประวัติศาสตร์';
const done = () => X.store.get('hist') || {}, stars = id => done()[id] || 0, btn = (c, t, fn) => { const b = el('button', c, t); b.onclick = fn; return b; };
const row = (n, k) => { const s = el('span', 'strs'); s.setAttribute('role', 'img'); s.setAttribute('aria-label', k ? `ได้ ${k} จาก ${n} ดาว` : 'ยังไม่ผ่าน'); for (let i = 0; i < n; i++) s.append(el('i', i < k ? 'on' : '', '★')); return s; };

export function init(x) { // x = สิ่งที่ main.js ให้ยืม
  X = x; touch = x.coarse; addEventListener('pointerdown', e => touch = e.pointerType !== 'mouse', true);
  const box = el('div'); box.id = 'scb'; $('#menu .col').prepend(box);
  const m = el('div', 'modal'); m.id = 'sc'; m.hidden = true; m.innerHTML = '<div class="sheet"><div id="scl"><h2>ศึกประวัติศาสตร์</h2><div id="scli"></div></div><div id="scr"></div></div>'; B.append(m); $('#scl').append(btn('sec', 'กลับหน้าแรก', () => close()));
  const t = el('div'); t.id = 'tut'; t.hidden = true; t.setAttribute('role', 'status'); t.append(el('b'), el('span'), btn('mini-b', 'ข้าม', () => X.cmd({ k: 'sc', n: X.S().sc.v.st, skip: 1 }))); $('#hud').append(t);
  const a = btn('ib gold', '', () => { const r = X.cmd({ k: 'sc' }); if (r) { X.toast(r); X.sfx('bad'); } else hud(X.S()); }); a.id = 'scact'; a.hidden = true; $('#side').prepend(a);
  const e = btn('sec', 'เลือกศึกอื่น', () => { X.toMenu(); open(); }); e.id = 'endsc'; e.hidden = true; $('#end .row').insertBefore(e, $('#end .row').lastChild);
}
const close = () => { $('#sc').hidden = true; menu(); };
export function menu() { // สองการ์ดบนหน้าแรก
  const d = done(), n = ORDER.filter(k => d[k]).length, L = [['ศึกประวัติศาสตร์', n ? `ผ่านแล้ว ${n} จาก ${ORDER.length} ศึก` : 'หกศึกจากพงศาวดาร', () => open()], ['ฝึกเล่น', d.tut ? 'ฝึกครบแล้ว เล่นซ้ำได้' : 'สอนทีละขั้น ราว 5 นาที', () => play('tut', 'easy')]];
  if (!d.tut && !X.store.get('helped')) L.reverse(); $('#scb').replaceChildren(...L.map(([a, b, f], i) => { const c = btn('scc', null, () => { X.initAudio(); f(); }); c.append(el('b', '', a), el('small', '', b)); return c; }));
}
export async function play(id, lv) { $('#sc').hidden = true; await X.launch({ sc: id, facs: [...SCEN[id].facs], map: SCEN[id].map, diff: lv }); }
export function open(id) { const p = X.store.get('scdiff'); if (LV.includes(p)) diff = p; cur = id || ORDER.find(k => !stars(k)) || cur; delete $('#sc').dataset.v; $('#sc').hidden = false; $('#sc').scrollTop = 0; draw(); if (id) $('#sc').dataset.v = 1; }
function draw() {
  $('#scli').replaceChildren(...ORDER.map(k => { const d = SCEN[k], b = btn('sci' + (k === cur ? ' on' : ''), null, () => { cur = k; draw(); $('#sc').dataset.v = 1; $('#scr').scrollTop = 0; $('#sc').scrollTop = 0; X.sfx('ui'); }); b.setAttribute('aria-pressed', k === cur); b.append(el('small', '', d.yr + ' ' + d.kind), el('b', '', d.n), row(3, stars(k))); return b; }));
  const d = SCEN[cur], R = $('#scr'), P = (c, x) => el('p', c, x), h = el('div', 'sch'), t = el('div'), c = X.thumb(d.map), im = el('canvas'); im.width = im.height = c.width; im.getContext('2d').drawImage(c, 0, 0); im.setAttribute('aria-hidden', 'true'); t.append(el('h2', '', d.n), P('scm', `${d.yr} ${d.kind} ราว ${d.min}`)); h.append(t, im);
  const bn = el('ul', 'scbn'); for (const x of [d.win, ...d.bonus.map(b => b.n)]) { const l = el('li'); l.append(el('i', '', '★'), x); bn.append(l); }
  const lv = el('div', 'scd'); for (const k of LV) { const b = btn('lvl' + (k === diff ? ' on' : ''), DIFF[k].name, () => { diff = k; X.store.set('scdiff', k); draw(); }); b.setAttribute('aria-pressed', k === diff); lv.append(b); }
  const ev = el('details'), A = el('p', 'src'); ev.append(el('summary', '', 'เรื่องจริงเป็นอย่างไร')); for (const [n, x, g] of [['มีหลักฐาน ', d.real], ['แต่งเพื่อเกม ', d.game, 1]]) { const p = el('p'); p.append(el('b', g ? 'g' : 'r', n), x); ev.append(p); } links(A, d); ev.append(A);
  const go = el('div', 'row scg'); go.append(lv, btn('big', 'เริ่มศึก', () => { X.initAudio(); play(cur, diff); }), btn('sec scbk', 'ดูศึกอื่น', () => { delete $('#sc').dataset.v; })); R.replaceChildren(h, ...d.brief.map(x => P('', x)), P('sct', d.tip), bn, ev, go);
}
const links = (p, d) => d.src.forEach(([n, u], i) => { const l = el('a', '', n); l.href = u; l.target = '_blank'; l.rel = 'noopener'; if (i) p.append(' · '); p.append(l); });

/* ---------- ระหว่างรบ ---------- */
export function begin(S) { // เรียกทุกครั้งที่เปิดสนาม
  const d = def(S); st = null; mark(null); for (const k of ['sc', 'nobuild', 'nores', 'nogen']) delete B.dataset[k]; $('#tut').hidden = true; $('#scact').hidden = true; if (!d) return; B.dataset.sc = S.sc.id; if (!d.build?.length) B.dataset.nobuild = 1; if (!d.build?.length && !d.train) B.dataset.nores = 1; if (![...S.ents.values()].some(e => e.team === S.view && (e.type === 'general' || e.type === 'hq'))) B.dataset.nogen = 1; $('#dpt').replaceChildren();
}
export const can = (S, t) => !S.sc || !!def(S).build?.includes(t);
const mark = e => { if (hint === e) return; hint?.classList.remove('pulse'); hint = e; e?.classList.add('pulse'); }, seen = e => e && e.getClientRects().length && getComputedStyle(e).visibility !== 'hidden';
const set = (e, t) => { if (e.textContent !== t) e.textContent = t; };
export function hud(S) { // แทนแถบจุดยุทธศาสตร์ด้วยเป้าหมายของศึก
  const d = def(S), v = S.sc.v, h = d.hud(S, v), L = h.chips.filter(Boolean), box = $('#dpt'); while (box.children.length > L.length) box.lastChild.remove(); while (box.children.length < L.length) box.append(el('button', 'kp'));
  L.forEach((c, i) => { const b = box.children[i]; set(b, c.t); b.dataset.o = c.o; b.onclick = () => X.look(c.p.x, c.p.z); }); $('#dbar').style.setProperty('--a', h.k); set($('#da'), h.a || ''); set($('#db'), h.b || ''); $('#fl').hidden = true;
  const a = !S.over && d.act?.(S, v), A = $('#scact'); A.hidden = !a; if (a) { set(A, a.t); A.classList.toggle('off', !a.on); } if (S.sc.id === 'tut') tut(S, d, v);
}
export const goal = S => def(S).hud(S, S.sc.v).goal;
function tut(S, d, v) {
  const s = d.STEP[v.st], V = X.view, T = $('#tut'); T.hidden = !!S.over; if (S.over) return mark(null); if (!st || st.n !== v.st) { st = { n: v.st, x: V.x, z: V.z, d: V.d }; if (!s.on) X.shut(); const z = v.zones[0]; if (z) X.look(z.x, z.z); else if (s.look) X.look(...s.look); if (z || s.look) V.d = Math.max(V.d, 62); st.d = V.d; }
  const t = !touch ? s.m : B.classList.contains('mob') ? s.t : s.p || s.t; set(T.children[0], `${v.st + 1}/${d.STEP.length}`); set(T.children[1], t); mark((s.hint || []).map($).find(seen) || null);
  if (s.ui === 'pan' && Math.hypot(V.x - st.x, V.z - st.z) > 14 || s.ui === 'zoom' && Math.abs(V.d - st.d) > 9 || s.ui === 'sel' && X.picked() >= 4) { X.cmd({ k: 'sc', n: v.st }); X.sfx('ui'); }
}
export function event(v) { // คืน true เมื่อจัดการแล้ว
  if (v.e === 'say') { X.toast(v.t, v.bad, v.at ? () => X.look(...v.at) : null, 6500); X.sfx(v.bad ? 'drum' : 'gong', .7); if (v.at) X.ping(...v.at); return true; }
  if (v.e === 'step') { X.sfx('gong', .6); return true; } return v.e === 'wave' && !!v.q;
}

/* ---------- หน้าสรุป ---------- */
export function save(S, w) { if (!w) return; const d = done(), n = S.sc.star?.reduce((a, b) => a + b, 0) || 1; if (n > (d[S.sc.id] || 0)) { d[S.sc.id] = n; X.store.set('hist', d); } if (S.sc.id === 'tut') X.store.set('helped', 1); }
export function ended(S, w) {
  const d = def(S), P = $('#endr'), tu = S.sc.id === 'tut'; $('#endsc').hidden = !d; if (!d) return; $('#endsc').textContent = tu ? 'ดูศึกประวัติศาสตร์' : 'เลือกศึกอื่น'; $('#endsc').className = tu ? 'big' : 'sec'; $('#end [data-a=again]').className = tu ? 'sec' : 'big'; $('#end [data-a=again]').textContent = tu ? 'ฝึกอีกครั้ง' : 'รบอีกครั้ง'; $('#endh').textContent = w ? d.win : d.lose; $('#endp').textContent = S.over.msg || ''; P.replaceChildren(); P.hidden = tu; $('#end table').hidden = tu; if (tu) return;
  const u = el('ul', 'scbn'); [d.win, ...d.bonus.map(b => b.n)].forEach((t, i) => { const l = el('li', S.sc.star?.[i] ? 'on' : ''); l.append(el('i', '', '★'), t); u.append(l); }); const r = el('p'); r.append(el('b', 'r', 'เรื่องจริง '), d.real); const s = el('p', 'src'); links(s, d); P.append(u, r, s);
}
export const endReset = () => { $('#endsc').hidden = true; $('#end table').hidden = false; const a = $('#end [data-a=again]'); a.className = 'big'; a.textContent = 'รบอีกครั้ง'; };
