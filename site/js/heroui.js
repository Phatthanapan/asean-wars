// หน้าสะสมวีรบุรุษ: ดูเงื่อนไข ดูความสามารถ และเลือกคนที่จะเป็นแม่ทัพ เก็บไว้ในช่อง hero ของเซฟ { got: { ชื่อ: 1 }, pick }
import { HERO, GDN, isHero, earned } from './heroes.js';
const REAL = {
  nare: 'สมเด็จพระนเรศวรมหาราชทรงชนช้างเมื่อ พ.ศ. 2135 หลักฐานแต่ละฝ่ายเล่าผลการรบไม่ตรงกัน เครื่องทรงในเกมออกแบบเอง',
  suri: 'พงศาวดารเล่าว่าสมเด็จพระสุริโยทัยสิ้นพระชนม์บนคอช้างเมื่อ พ.ศ. 2091 แต่หลักฐานแต่ละฉบับระบุตัวบุคคลไม่ตรงกัน ชุดในเกมออกแบบเอง',
  bayi: 'พระเจ้าบุเรงนองล้อมกรุงศรีอยุธยาระหว่าง พ.ศ. 2111 ถึง 2112 กรุงแตกเพราะมีคนในเปิดประตูเมือง หมวกและเกราะในเกมออกแบบเอง',
  yama: 'ยามาดะ นางามาซะ เป็นหัวหน้าชาวญี่ปุ่นในอยุธยา ได้เป็นออกญาเสนาภิมุขในสมัยพระเจ้าทรงธรรม ช่วงหลังศึกในเกมราว 30 ปี ชุดเกราะในเกมออกแบบเอง',
  gold: 'คติพระเจ้าจักรพรรดิราชมีจริงในความคิดของกษัตริย์แถบนี้ ส่วนชุดทองเป็นของแต่งเพื่อเกม',
};
export const face = h => `assets/hp_${h}.webp`;
export function heroUI({ $, el, store, sfx, changed }) {
  const get = () => { const v = store.get('hero'); return v && typeof v === 'object' ? { got: v.got || {}, pick: isHero(v.pick) ? v.pick : null, nw: isHero(v.nw) ? v.nw : null } : { got: {}, pick: null, nw: null }; };
  let cur = 'nare', back = null;
  function sync() { // รวมสิ่งที่เซฟนี้ทำได้แล้ว คืนคนที่เพิ่งปลดล็อก
    const v = get(), n = earned(store.get('hist'), store.get('camp')).filter(h => !v.got[h]); if (n.length) { for (const h of n) v.got[h] = 1; v.nw = n[0]; store.set('hero', v); } return n;
  }
  const has = h => !!get().got[h], pick = () => { const v = get(); return v.pick && v.got[v.pick] ? v.pick : null; }, label = h => h ? HERO[h].name : 'แม่ทัพธรรมดา';
  const choose = h => { const v = get(); v.pick = h; store.set('hero', v); sfx('gong', .5); draw(); changed?.(); };
  const pic = (h, c) => { const i = el('img', c); i.src = face(h); i.alt = ''; i.loading = 'lazy'; return i; };
  function draw() {
    const p = pick(), n = Object.keys(HERO).filter(has).length; $('#hrn').textContent = n ? `ปลดล็อกแล้ว ${n} จาก ${Object.keys(HERO).length}` : 'ปลดล็อกได้จากการเล่น ไม่มีการจ่ายเงินและไม่มีการสุ่ม';
    $('#hrl').replaceChildren(...Object.keys(HERO).map(h => { const b = el('button', 'hrc' + (h === cur ? ' on' : '') + (has(h) ? '' : ' lk')); b.setAttribute('aria-pressed', h === cur); b.append(pic(h), el('b', '', HERO[h].sh), el('small', '', h === p ? 'แม่ทัพของคุณ' : has(h) ? 'ปลดล็อกแล้ว' : 'ยังไม่ปลดล็อก')); b.onclick = () => { cur = h; sfx('ui'); draw(); }; return b; }));
    const H = HERO[cur], got = has(cur), D = $('#hrd'), t = el('div', 'hrt'), P = (c, x) => el('p', c, x); t.append(el('h3', '', H.name), P('hrs', H.sp), P('', H.fx), P('', `องครักษ์: ${H.gd} ${GDN}`)); { const q = P('hrh' + (got ? ' ok' : '')); q.append(el('b', '', got ? 'ปลดล็อกแล้ว ' : 'วิธีปลดล็อก '), H.how + (H.alt ? ' ' + H.alt : '')); t.append(q); } t.append(P('hrr', REAL[cur]));
    const b = el('button', 'big', !got ? 'ยังไม่ปลดล็อก' : p === cur ? 'กลับไปใช้แม่ทัพธรรมดา' : H.skin ? 'ใส่ชุดนี้' : 'ใช้เป็นแม่ทัพ'); b.disabled = !got; b.onclick = () => choose(p === cur ? null : cur); t.append(b); D.replaceChildren(pic(cur, got ? '' : 'lk'), t);
  }
  const open = (h, then) => { sync(); const v = get(); cur = h || v.nw || pick() || Object.keys(HERO).find(has) || 'nare'; back = then || null; if (v.nw) { v.nw = null; store.set('hero', v); changed?.(); } draw(); $('#hero').hidden = false; $('#hero').scrollTop = 0; }, close = () => { $('#hero').hidden = true; back?.(); };
  const fill = b => { const w = get().nw; if (w) { const t = el('span'); t.append(el('b', '', `ปลดล็อก${HERO[w].name}แล้ว`), el('small', '', 'แตะเพื่อดูและเลือกใช้')); b.classList.add('nw'); return b.replaceChildren(pic(w), t, el('i', '', 'ดู')); } b.classList.remove('nw'); const p = pick(), n = Object.keys(HERO).filter(has).length, t = el('span'); t.append(el('b', '', p ? HERO[p].name : 'แม่ทัพธรรมดา'), el('small', '', p ? HERO[p].sp : n ? `มีวีรบุรุษให้เลือก ${n} คน` : 'ปลดล็อกวีรบุรุษได้จากการเล่น')); b.replaceChildren(...(p ? [pic(p)] : []), t, el('i', '', p || n ? 'เปลี่ยน' : 'ดู')); };
  const won = L => L.map(h => { const b = el('button', 'hrb nw'), t = el('span'); t.append(el('b', '', `ปลดล็อก${HERO[h].name}แล้ว`), el('small', '', HERO[h].sp)); b.append(pic(h), t, el('i', '', 'ดู')); b.onclick = () => open(h); return b; }); // ปุ่มในหน้าสรุปศึก
  return { sync, pick, has, label, open, close, fill, won };
}
