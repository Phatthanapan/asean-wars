// กษัตริย์ของผู้เล่นในโหมดพิชิตโลก เก็บใน st.king = { n: พระนามที่ผู้เล่นตั้ง, go: 0 เริ่มศึกในวัง (เรียกออกศึกกลางสนามได้), rest: พักถึงศึกที่ } ไฟล์นี้ไม่ยุ่งกับหน้าจอ หน้าตั้งชื่ออยู่ใน kingui.js
import { FAC } from './data.js';
export const NAMEMAX = 20, KREST = 2; // ความยาวพระนามนับเป็นตัวอักษรที่ตาเห็น และพักกี่ศึกเมื่อบาดเจ็บ
const seg = typeof Intl !== 'undefined' && Intl.Segmenter ? new Intl.Segmenter('th', { granularity: 'grapheme' }) : null, glyphs = s => seg ? [...seg.segment(s)].map(x => x.segment) : [...s];
// ชื่อที่พิมพ์หรือมาจากเซฟที่นำเข้า: ตัดอักขระที่มองไม่เห็น ตัวกลับทิศ วงเล็บแหลม และสระวรรณยุกต์ที่ซ้อนผิดปกติ หน้าจอต้องแสดงด้วย textContent หรือ fillText เท่านั้น
export function cleanName(v) { if (typeof v !== 'string') return ''; const s = v.slice(0, 300).normalize('NFC').replace(/[\s\u2028\u2029]+/gu, ' ').replace(/[\p{C}<>]/gu, '').replace(/(\p{M}{3})\p{M}+/gu, '$1').replace(/^\p{M}+/u, '').trim(); return glyphs(s).slice(0, NAMEMAX).join('').slice(0, 80).trim(); }
const TITLED = /^(กษัตริย์|พระ|สมเด็จ|เจ้า|ขุน|ท้าว|พ่อขุน|สุลต่าน|จักรพรรดิ|ราชินี|king\b|queen\b|emperor\b|sultan\b)/i;
export const kingOf = st => st.king ??= { n: '', go: 1 };
export const kingName = st => st?.king?.n || `กษัตริย์แห่ง${FAC[st.facs[0]].name}`; // ชื่อสั้น ใช้เป็นป้าย
export const kingFull = st => { const n = st?.king?.n; return !n ? kingName(st) : TITLED.test(n) ? n : /^[\x20-\x7e]+$/.test(n) ? 'กษัตริย์ ' + n : 'กษัตริย์' + n; }; // ใช้ในประโยค
export const kingLv = n => Math.min(5, 2 + Math.floor(n / 8)); // ยิ่งครองเมืองมาก ยิ่งทรงอำนาจ
export const kingRest = st => Math.max(0, (st.king?.rest || 0) - st.n);
export const kingGoes = st => !!st.king && st.king.go !== 0 && !kingRest(st);
export const kingHome = st => !!st.king && st.king.go === 0 && !kingRest(st); // เริ่มศึกในวัง
export function kingAfter(st, sim, R) { // เรียกหลังจบศึก: ถ้ากษัตริย์ลงสนามแล้วล้ม ทรงบาดเจ็บ ไม่สิ้นพระชนม์
  const K = sim.teams[0].king; if (!K || !st.king) return; if (!K.home && !sim.gen(0, 3)) { st.king.rest = st.n + KREST; R.push(`${kingFull(st)}บาดเจ็บ ต้องพักรักษาพระองค์ ${KREST} ศึก`); }
}
