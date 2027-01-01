// ขนาดจอและเต็มจอ ทุกไฟล์ใช้ vp.w vp.h แทน innerWidth innerHeight
// เหตุผล: Chrome บน iPad เมื่อหลุดจากเต็มจอ บางครั้งยังรายงานขนาดจอแนวตั้งทั้งที่ถือแนวนอน (innerWidth 820 แต่ outerWidth 1180)
// หน้าเว็บจึงแคบและเมนูล่างหลุดขอบ ที่นี่เทียบกับขนาดหน้าต่างจริงแล้วบังคับให้เต็มพื้นที่
const D = document, H = D.documentElement, meta = D.querySelector('meta[name=viewport]'), base = meta.content;
export const ios = /iPad|iPhone|iPod/.test(navigator.userAgent) || (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1);
export const home = navigator.standalone === true || matchMedia('(display-mode:standalone),(display-mode:fullscreen)').matches; // เปิดจากไอคอนหน้าจอโฮม
export const vp = { w: innerWidth, h: innerHeight };
export const isFull = () => !!D.fullscreenElement;
const mem = { get() { try { return JSON.parse(sessionStorage.aw_scr); } catch { return null; } }, set() { try { sessionStorage.aw_scr = JSON.stringify(bars); } catch { } } };
let bars = mem.get(), left = bars != null, force = 0, meant = false; // จำข้ามการโหลดหน้าใหม่ เพราะขนาดค้างอยู่ต่อได้
// bars = ความสูงแถบเบราว์เซอร์ วัดไว้ก่อนเข้าเต็มจอครั้งแรก

function real() { // [กว้าง, สูง] ของพื้นที่ที่เห็นจริง
  const w = innerWidth, h = innerHeight, W = outerWidth, O = outerHeight;
  if (!ios || home || isFull()) return [w, h];
  if (!left) { if (Math.abs(W - w) < 2 && O >= h && O - h < 300) bars = O - h; return [w, h]; }
  if (bars == null || !W || !O) return [w, h];
  const near = (a, b) => Math.abs(a - b) < 2, { width: sw, height: sh } = screen;
  if (!force) { // บังคับเฉพาะเมื่อเห็นว่ากว้างกับสูงสลับกัน การแบ่งครึ่งจอปกติไม่เข้าเงื่อนไขนี้
    const wide = !near(W, w) && (near(w, O) || near(w, Math.min(sw, sh)) || near(w, Math.max(sw, sh))), tall = near(W, w) && h > O + 1;
    if (!wide && !tall) return [w, h];
  }
  if (force !== W) { force = W; meta.content = base.replace('device-width', W); }
  return [W, Math.abs(O - bars - innerHeight) < 60 ? innerHeight : O - bars];
}
function check() { // คืนค่า true เมื่อขนาดเปลี่ยน
  const [w, h] = real(), s = D.body.style, off = Math.abs(w - innerWidth) > 1 || Math.abs(h - innerHeight) > 1, px = off ? w + 'x' + h : '';
  if ((D.body.dataset.vp || '') !== px) { // transform ทำให้ทุกชิ้นที่เป็น fixed ยึดกับ body ที่เรากำหนดขนาดเอง
    if (off) { D.body.dataset.vp = px; s.width = w + 'px'; s.height = h + 'px'; s.transform = 'translate(0)'; } else { delete D.body.dataset.vp; s.width = s.height = s.transform = ''; }
  }
  if (force && (scrollX || scrollY)) scrollTo(0, 0);
  if (w === vp.w && h === vp.h) return false; vp.w = w; vp.h = h; H.style.setProperty('--vh', h + 'px'); return true;
}
const poke = () => { if (check()) dispatchEvent(new Event('resize')); };
H.style.setProperty('--vh', vp.h + 'px'); check();
addEventListener('resize', check); // ลงทะเบียนก่อนไฟล์อื่น ค่าจึงใหม่เสมอเมื่อไฟล์อื่นอ่าน
for (const e of ['orientationchange', 'pageshow']) addEventListener(e, poke);
D.addEventListener('visibilitychange', poke); window.visualViewport?.addEventListener('resize', poke);
if (ios && !home) setInterval(poke, 400); // iPad ไม่ได้ส่ง resize ทุกครั้งที่ขนาดเปลี่ยน

let onLost = () => { };
D.addEventListener('fullscreenchange', () => {
  if (isFull()) { left = true; if (bars != null) mem.set(); if (force) { force = 0; meta.content = base; } } else { const lost = !meant; meant = false; if (lost && ios) onLost(); }
  poke();
});
// iPadOS ใช้การลากนิ้วลงเป็นท่าออกจากเต็มจอ บอกระบบว่าเกมใช้นิ้วนั้นเอง ยกเว้นแถบที่ต้องเลื่อนได้
if (ios) for (const t of ['touchstart', 'touchmove']) D.addEventListener(t, e => {
  if (!isFull() || !e.cancelable) return; const a = e.target.closest?.('#gl,#hud'); if (!a || e.target.closest('#cards')) return;
  if (t === 'touchstart' && e.target.closest('button')) return; e.preventDefault(); // ปุ่มต้องยังกดได้
}, { passive: false });

export function screenUI({ toast }) {
  const q = s => D.querySelector(s), tip = q('#fsb'); let tt;
  const hide = () => { tip.hidden = true; clearTimeout(tt); };
  onLost = () => { tip.hidden = false; clearTimeout(tt); tt = setTimeout(hide, 12000); };
  if (home) for (const b of D.querySelectorAll('[data-a=full]')) b.hidden = true;
  if (!ios || home) for (const b of D.querySelectorAll('.fsi')) b.hidden = true;
  const how = () => { hide(); q('#fsh').hidden = false; };
  return {
    full() {
      hide(); if (isFull()) { meant = true; return D.exitFullscreen(); } if (!H.requestFullscreen) return ios ? how() : toast('อุปกรณ์นี้เปิดเต็มจอไม่ได้');
      H.requestFullscreen().then(() => { if (Math.min(screen.width, screen.height) < 600) screen.orientation?.lock?.('landscape').catch(() => { }); }).catch(() => ios ? how() : toast('อุปกรณ์นี้เปิดเต็มจอไม่ได้')); // จอใหญ่ไม่ล็อกแนว
    },
    fsi: how, fsx: hide, fshx() { q('#fsh').hidden = true; },
  };
}
