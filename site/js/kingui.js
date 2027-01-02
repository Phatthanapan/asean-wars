// หน้าราชสำนักของโหมดพิชิตแผนที่โลก: ตั้งพระนามกษัตริย์ เลือกว่าจะนำทัพเองไหม และดูยศแม่ทัพทุกคน กติกาอยู่ใน king.js หน้าตาอยู่ใน king.css
import { FAC, RANK, XP } from './data.js'; import * as Camp from './camp.js'; import { cleanName, kingOf, kingFull, kingLv, kingRest, NAMEMAX } from './king.js';
const el = (t, c, x) => { const e = document.createElement(t); if (c) e.className = c; if (x != null) e.textContent = x; return e; }, btn = (c, t, f) => { const b = el('button', c, t); b.onclick = f; return b; };
export function kingUI({ icons, dressed, sfx, save }) { // save(st) เก็บเซฟ
  const M = el('div', 'modal'); M.id = 'king'; M.hidden = true; M.setAttribute('role', 'dialog'); M.setAttribute('aria-modal', 'true'); M.setAttribute('aria-label', 'ราชสำนัก'); document.body.append(M);
  return { open(st, { first, done } = {}) {
    const K = kingOf(st), f = st.facs[0], own = Camp.count(st), lv = kingLv(own), rest = kingRest(st), S = el('div', 'sheet'), im = el('img', 'kgp'), F = el('form', 'kgf'), I = el('input'), P = el('p', 'kgs'), nm = el('h3'); let go = K.go !== 0;
    im.alt = ''; const face = () => { const s = icons[f + 'general'] || icons[f + 'hq']; if (s) im.src = s; }; face(); if (!icons[f + 'general']) dressed(f).then(face).catch(() => 0);
    I.type = 'text'; I.id = 'kgn'; I.value = K.n || ''; I.placeholder = 'พิมพ์ชื่อที่ต้องการ'; I.autocomplete = 'off'; I.spellcheck = false; I.maxLength = 80; I.enterKeyHint = 'done'; const lb = el('label', '', 'พระนามกษัตริย์'); lb.htmlFor = 'kgn'; const hint = el('small', '', `ไทยหรืออังกฤษก็ได้ ไม่เกิน ${NAMEMAX} ตัวอักษร เปลี่ยนทีหลังได้`);
    const show = () => { nm.textContent = kingFull({ ...st, king: { ...K, n: cleanName(I.value) } }); }; I.oninput = show; show();
    const end = ok => { if (ok) { K.n = cleanName(I.value); K.go = go ? 1 : 0; } save(st); M.hidden = true; M.replaceChildren(); done?.(); };
    F.onsubmit = e => { e.preventDefault(); I.blur(); sfx('gong', .8); end(1); };
    const G = el('div', 'chips'), chips = () => { G.replaceChildren(...[[1, 'นำทัพเอง'], [0, 'อยู่ในวัง']].map(([v, t]) => { const b = btn('chip' + (go === !!v ? ' on' : ''), t, () => { go = !!v; sfx('ui'); chips(); }); b.type = 'button'; b.setAttribute('aria-pressed', go === !!v); return b; })); P.textContent = rest ? `ทรงบาดเจ็บ ต้องพักอีก ${rest} ศึก` : go ? `ลงสนามพร้อมองครักษ์สี่นาย ทหารรอบพระองค์ไม่เสียขวัญ ถ้าล้มจะบาดเจ็บและพัก 2 ศึก ไม่ทำให้แพ้ทั้งเกม` : 'แม่ทัพคุมศึกแทน'; }; chips();
    const head = el('div', 'kgh'), ht = el('div'); ht.append(nm, el('span', '', `${FAC[f].name} ครอง ${own} เมือง อำนาจขั้น ${lv} จาก 5` + (lv < 5 ? ` ขั้นต่อไปเมื่อครอง ${(lv - 1) * 8} เมือง` : ''))); head.append(im, ht);
    const ul = el('ul', 'kgl'), row = (t, g, on) => { const li = el('li', on ? '' : 'off'), lo = XP[g.lv - 1], hi = XP[g.lv], i = el('i'); i.style.setProperty('--k', hi ? Math.min(1, (g.xp - lo) / (hi - lo)) : 1); li.append(el('b', '', t), el('span', '', on ? RANK[f][g.lv - 1] : 'เกณฑ์ได้ที่วังระหว่างศึก'), el('small', '', on ? hi ? `แต้มรบ ${Math.floor(g.xp)} จาก ${hi}` : 'ยศสูงสุดแล้ว' : ''), i); return li; }; ul.append(row('แม่ทัพหลัก', st.gen, 1), ...Camp.subs(st).map((g, i) => row(`แม่ทัพรอง ${i + 1}`, g, g.on)));
    const r = el('div', 'row'), ok = el('button', 'big', first ? 'เริ่มครองราชย์' : 'บันทึก'); ok.type = 'submit'; r.append(ok); if (!first) { const x = btn('sec', 'ปิด', () => end(0)); x.type = 'button'; r.append(x); }
    F.append(lb, I, hint, el('b', 'kgq', 'ในศึก'), G, P); if (!first) F.append(el('b', 'kgq', 'แม่ทัพ'), ul); F.append(r); S.append(el('h2', '', first ? 'ตั้งพระนามกษัตริย์' : 'ราชสำนัก'), head, F); M.replaceChildren(S); M.hidden = false; M.scrollTop = 0;
  } };
}
