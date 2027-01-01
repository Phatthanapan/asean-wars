// หน้าจอระหว่างรบบนมือถือ: ย้ายปุ่มไปชิดขอบล่าง แผงสร้างเปิดเมื่อกด ทำงานเฉพาะจอสัมผัสขนาดเล็ก หน้าตาอยู่ใน mobile.css
import { vp } from './screen.js';
const $ = q => document.querySelector(q), mq = matchMedia('(pointer:coarse)'), B = document.body;
const ICON = {
  build: 'M14 4l6 6-3 3-2-2-8 9-3-3 9-8-2-2z', all: 'M6 21V3M6 4h12l-3 4 3 4H6', home: 'M3 11l9-7 9 7M6 9v11h12V9M10 20v-6h4v6',
  box: 'M4 8V4h4M16 4h4v4M20 16v4h-4M8 20H4v-4M9 12h6M12 9v6', fleet: 'M3 15h18l-3 5H6zM12 15V3l6 8h-6', bigmap: 'M14 4h6v6M20 4l-7 7M10 20H4v-6M4 20l7-7', menu: 'M4 6h16M4 12h16M4 18h16',
};
const SHORT = { build: 'สร้าง', all: 'ทั้งทัพ', box: 'ครอบ', home: 'ฐาน', fleet: 'เรือ', bigmap: '', menu: '' };
function dress(b, k) { // ใส่ไอคอนกับป้ายสั้น ป้ายเต็มยังอยู่สำหรับจอใหญ่
  const t = b.textContent, mk = (c, x) => { const s = document.createElement('span'); s.className = c; s.textContent = x; return s; }; b.setAttribute('aria-label', t); b.replaceChildren(mk('lg', t), mk('sm', SHORT[k]));
  b.insertAdjacentHTML('afterbegin', `<svg class="sm" viewBox="0 0 24 24" aria-hidden="true"><path d="${ICON[k]}"/></svg>`);
}
const button = (id, t, fn) => { const b = document.createElement('button'); b.id = id; b.textContent = t; b.onclick = fn; return b; };
export function mobile({ select, sfx }) {
  const open = v => { B.classList.toggle('build', v); $('#buildb').classList.toggle('on', v); };
  const bb = button('buildb', 'สร้างอาคาร', () => { if (B.dataset.mode) $('#place [data-a=no]').click(); select([]); open(true); $('#cards').scrollLeft = 0; }); bb.className = 'ib'; $('#side').append(bb); dress(bb, 'build');
  for (const k of ['all', 'home', 'fleet', 'bigmap']) dress($(`#side [data-a=${k}]`), k); dress($('#side [data-m=box]'), 'box'); dress($('#top [data-a=menu]'), 'menu');
  const x = button('buildx', '✕', () => { open(false); sfx('ui'); }); x.setAttribute('aria-label', 'ปิดรายการอาคาร'); $('#pan').append(x);
  $('#cards').addEventListener('click', () => { if (B.dataset.mode) open(false); }); $('#gl').addEventListener('pointerdown', () => open(false));
  new MutationObserver(() => { if (B.dataset.pan !== 'n') open(false); }).observe(B, { attributes: true, attributeFilter: ['data-pan'] });
  // คำแนะนำโผล่ชั่วคราวเมื่อเปลี่ยน แตะแถบเสบียงเพื่อดูอีกครั้ง
  const goal = $('#goal'); let gt; const tell = () => { goal.classList.remove('off'); clearTimeout(gt); gt = setTimeout(() => goal.classList.add('off'), 9000); };
  new MutationObserver(tell).observe(goal, { childList: true }); new MutationObserver(() => { if (!$('#hud').hidden) { open(false); tell(); } }).observe($('#hud'), { attributes: true, attributeFilter: ['hidden'] }); $('#top .res').addEventListener('click', tell);
  const fit = () => { const on = mq.matches && Math.min(vp.w, vp.h) <= 500; if (B.classList.contains('mob') === on) return; B.classList.toggle('mob', on); if (on) $('#top').insertBefore($('#dom'), $('#clock').parentNode); else $('#hud').insertBefore($('#dom'), $('#toast')); };
  fit(); addEventListener('resize', fit); mq.addEventListener('change', fit);
}
