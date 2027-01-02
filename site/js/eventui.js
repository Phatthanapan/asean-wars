// หน้าข่าวโลกของโหมดพิชิตแผนที่โลก: เหตุการณ์ที่รอเลือก สงครามของอาณาจักรอื่น และข่าวล่าสุด กติกาอยู่ใน event.js กับ rival.js หน้าตาอยู่ใน event.css
import * as Ev from './event.js'; import * as Rival from './rival.js'; import { FAC } from './data.js';
const el = (t, c, x) => { const e = document.createElement(t); if (c) e.className = c; if (x != null) e.textContent = x; return e; }, btn = (c, t, f) => { const b = el('button', c, t); b.onclick = f; return b; };
export const newsTab = st => Ev.now(st) ? ['รอเราตัดสินใจ', true] : [(k => k ? `ใหม่ ${k}` : 'ล่าสุด')((st.rw?.log || []).filter(e => e.n === st.n).length), false]; // ข้อความบนปุ่มในแผนที่โลก
export function newsUI({ icons, dressed, sfx, save }) { // save(st) เก็บเซฟหลังเลือก
  const M = el('div', 'modal'); M.id = 'news'; M.hidden = true; M.setAttribute('role', 'dialog'); M.setAttribute('aria-modal', 'true'); M.setAttribute('aria-label', 'ข่าวโลก'); document.body.append(M); let st, O, say, dirty;
  const shut = () => { M.hidden = true; M.replaceChildren(); O.close?.(dirty); }, pic = (f, k) => { const i = el('img'); i.alt = ''; const set = () => { const s = icons[f + k] || icons[f + 'hq']; if (s) i.src = s; }; set(); if (!icons[f + k]) dressed(f).then(set).catch(() => 0); return i; };
  function event() {
    const e = Ev.now(st), D = Ev.EV[e.k], f = e[D.fac] || st.facs[0], s = el('section', 'nev'), t = el('div'), L = el('div', 'neo'), d = Ev.deflt(st); s.style.setProperty('--c', FAC[f].css); t.append(el('h3', '', Ev.head(st)), el('p', '', Ev.body(st)));
    Ev.options(st).forEach((o, i) => { const b = btn('neb', '', () => { const r = Ev.choose(st, i); if (!r) return; say = r; dirty = 1; sfx(o.lose || o.fall ? 'bad' : 'gong', .8); save(st); draw(); M.scrollTop = 0; M.querySelector('.dt button').focus({ preventScroll: true }); }); b.append(el('b', '', o.b), el('small', '', Ev.effect(st, o))); L.append(b); });
    s.append(pic(f, D.ic), t, L, el('p', 'ned', 'ไม่ต้องรีบ เลือกได้จนกว่าจะจบศึกหน้า ' + (d.hide ? 'ถ้าไม่เลือก ' + d.t : `ถ้าไม่เลือกจะเท่ากับเลือก "${d.b}"`))); return s;
  }
  function draw() {
    const S = el('div', 'sheet'), top = el('div', 'dt'), W = st.rw || { w: [], log: [] }, w = Ev.waiting(st); top.append(el('h2', '', 'ข่าวโลก'), btn('sec', 'ปิด', shut)); S.append(top); if (say) { const p = el('p', 'dsay ok', say); p.setAttribute('role', 'status'); S.append(p); } if (Ev.now(st)) S.append(event()); if (w) S.append(el('p', 'new', 'รอใช้ในศึกหน้า ' + w));
    if (W.w.length) { const u = el('ul', 'nwr'); for (const q of W.w) { const li = el('li'); li.style.setProperty('--a', FAC[q.a].css); li.style.setProperty('--b', FAC[q.b].css); li.append(el('b', '', FAC[q.a].name), el('span', '', 'รบกับ'), el('b', '', FAC[q.b].name)); u.append(li); } S.append(el('h3', '', 'สงครามตอนนี้'), u); }
    const L = [...W.log].reverse().filter(e => e.k !== 'war').slice(0, 12); S.append(el('h3', '', 'เมืองที่เปลี่ยนมือ')); if (!L.length) S.append(el('p', 'dsub', 'ยังไม่มีข่าว อาณาจักรอื่นจะเริ่มแย่งเมืองกันหลังเรารบศึกแรก')); const u = el('ul', 'nl');
    for (const e of L) { const li = el('li'), a = st.n - e.n, b = O.look ? btn('nlb', '', () => { const g = O.look; shut(); g(e.c); }) : el('div', 'nlb'); b.style.setProperty('--c', FAC[e.k === 'held' ? e.b : e.a].css); b.append(el('span', '', Rival.line(e)), el('small', '', a < 1 ? 'ศึกล่าสุด' : `${a} ศึกก่อน`)); li.append(b); u.append(li); } S.append(u); M.replaceChildren(S);
  }
  return { open(s, o = {}) { st = s; O = o; say = null; dirty = 0; if (Ev.now(st) && !Ev.now(st).seen) { Ev.now(st).seen = 1; save(st); } draw(); M.hidden = false; M.scrollTop = 0; } };
}
