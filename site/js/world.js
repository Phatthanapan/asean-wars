// ภูมิประเทศ แม่น้ำ ต้นไม้ นาข้าว แสง และหมอกสงคราม
import * as THREE from 'three';
import { Sky } from 'three/addons/objects/Sky.js';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { Math } from './dmath.js';
import { region, geoReady, setGeo } from './geo.js'; import { cheb } from './city.js';
export const U = { fogT: { value: null }, mS: { value: 240 }, time: { value: 0 }, pad: { value: null }, hT: { value: null }, lv: { value: 0 }, hz: { value: new THREE.Color(.40, .37, .29) } }, CELL = 2; export let WL = 0; // ระดับน้ำปัจจุบัน
export let SIZE = 240, H = 120, N = 120; // แผนที่โลกจริงใหญ่กว่านี้ ดู setMap
export function rng(s) { return () => { s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
const h2 = (x, y) => { let n = Math.imul(x, 374761393) + Math.imul(y, 668265263) | 0; n = Math.imul(n ^ n >>> 13, 1274126177); return ((n ^ n >>> 16) >>> 0) / 4294967296; };
export function vn(x, y) { const i = Math.floor(x), j = Math.floor(y), u = x - i, v = y - j, a = u * u * (3 - 2 * u), b = v * v * (3 - 2 * v); return (h2(i, j) * (1 - a) + h2(i + 1, j) * a) * (1 - b) + (h2(i, j + 1) * (1 - a) + h2(i + 1, j + 1) * a) * b; }
const fbm = (x, y, o = 4) => { let s = 0, a = .5; for (let i = 0; i < o; i++) { s += a * vn(x, y); x = x * 2.03 + 17; y = y * 2.03 + 31; a *= .5; } return s; };
const ss = (a, b, x) => { x = Math.min(1, Math.max(0, (x - a) / (b - a))); return x * x * (3 - 2 * x); };
const B0 = [{ x: -76, z: 76 }, { x: 76, z: -76 }]; export let BASES = B0;
// แผนที่: ทุกแผนที่สมมาตรผ่านจุดศูนย์กลาง เพื่อความยุติธรรมทั้งสองฝ่าย
const Q2 = Math.SQRT1_2, near1 = (v, L) => Math.max(...L.map(f => 1 - ss(5, 13, Math.abs(v - f)))), mir = F => [...F, ...F.map(f => [-f[0], -f[1], f[2], f[3]])].map(([x, z, w, d]) => ({ x, z, w, d }));
const arcF = [5, -95].map(a => [-76 + 48 * Math.cos(a * Math.PI / 180), 76 + 48 * Math.sin(a * Math.PI / 180)]), mainF = [[35.4, 35.4], [-35.4, -35.4]];
export const MAPS = {
  land: {
    name: 'สองฝั่งน้ำ', desc: 'ทุ่งกว้าง แม่น้ำสายเดียว เน้นทัพบก', navy: 0, fields: mir([[-104, 40, 22, 14], [-46, 94, 14, 20], [-96, -14, 16, 14], [-14, 46, 14, 12], [30, 98, 16, 12]]),
    roads: [-34, 34].flatMap(f => BASES.map(b => [b.x, b.z, f * Q2, f * Q2])),
    river(x, z) { const s = (x + z) * Q2, d = Math.abs((x - z) * Q2 - 9 * Math.sin(s * .045) - 3.5 * Math.sin(s * .11)); return { d: d - 2 * Math.sin(s * .07), ford: near1(s, [-104, -34, 34, 104]) }; },
  },
  water: {
    name: 'ศึกลุ่มน้ำ', desc: 'คลองล้อมเมือง แม่น้ำใหญ่ เกาะกลางน้ำ ใช้ทัพเรือได้เต็มที่', navy: 1, fields: mir([[-104, 60, 12, 14], [-60, 104, 14, 10], [-100, 6, 16, 14], [-6, 100, 14, 16], [-56, 8, 12, 12], [-8, 56, 12, 12]]),
    roads: [[-76, 76, ...arcF[0]], [-76, 76, ...arcF[1]], [...arcF[0], ...mainF[0]], [...arcF[1], ...mainF[1]]].flatMap(r => [r, r.map(v => -v)]),
    river(x, z) {
      const s = (x + z) * Q2; let d = Math.abs((x - z) * Q2 - 4 * Math.sin(s * .05)) - 3.5 - 11 * Math.exp(-(s / 30) * (s / 30)); d = Math.max(d, 26 - Math.hypot(x, z)); let fd = near1(s, [-50, 50]); // แม่น้ำหลักกับเกาะ
      const [a, b] = x < z ? [x, z] : [-x, -z], rx = a + 76, rz = b - 76, arc = Math.abs(Math.hypot(rx, rz) - 48) + 2.5; if (arc < d) { d = arc; fd = Math.max(...arcF.map(f => 1 - ss(5, 11, Math.hypot(a - f[0], b - f[1])))); } // คลองคูเมือง
      const t = Math.max(0, Math.min(1, (a + 42 - (b - 42)) / 42)), con = Math.hypot(a + 42 - 21 * t, b - 42 + 21 * t) + 2.5; if (con < d) { d = con; fd = 1 - ss(4, 10, Math.abs(t - .72) * 29.7); } // คลองเชื่อม
      return { d, ford: fd };
    },
  },
  pass: {
    name: 'ช่องเขาเจดีย์', desc: 'ภูเขากั้นกลาง มีช่องผ่านสามช่อง เหมาะกับการตั้งกำแพงปิดด่าน', navy: 0, fields: mir([[-104, 40, 18, 14], [-44, 100, 14, 18], [-100, -6, 16, 14], [-2, 100, 14, 16], [-54, 8, 14, 12], [-8, 56, 12, 14]]),
    roads: [-66, 0, 66].flatMap(f => BASES.map(b => [b.x, b.z, f * Q2, f * Q2])),
    river(x, z) { return { d: Math.min(Math.hypot(x + 24, z - 76), Math.hypot(x - 24, z + 76), Math.hypot(x + 76, z - 24), Math.hypot(x - 76, z + 24)) + 3, ford: 0 }; },
    rock(x, z) { const s = (x + z) * Q2, u = (x - z) * Q2 - 5 * Math.sin(s * .07), w = 11 + 3 * Math.cos(s * .19); let g = Math.min(...[-66, 0, 66].map(f => ss(f ? 9 : 7, f ? 15 : 13, Math.abs(s - f)))); return (1 - ss(w - 4, w + 2, Math.abs(u))) * g; },
  },
  delta: {
    name: 'ศึกปากน้ำ', desc: 'แม่น้ำกว้างคั่นสองเมือง ข้ามทางบกได้แค่สองท่า ทัพเรือชี้ขาด', navy: 1, fields: mir([[-104, 44, 16, 14], [-44, 104, 14, 16], [-102, 6, 16, 14], [-6, 102, 14, 16], [-66, 22, 12, 12], [-22, 66, 12, 12]]),
    roads: [-62, 62].flatMap(f => BASES.map(b => [b.x, b.z, f * Q2, f * Q2])),
    river(x, z) { const s = (x + z) * Q2; let d = Math.abs((x - z) * Q2 - 3 * Math.sin(s * .05)) - 12, fd = near1(s, [-62, 62]); const [a, b] = x < z ? [x, z] : [-x, -z], t = Math.max(0, Math.min(1, ((b - a) / 2 - 12) / 39)), c = Math.hypot(a + 12 + 39 * t, b - 12 - 39 * t); if (c < d) { d = c; fd = 0; } return { d, ford: fd }; },
  },
  siege: {
    name: 'ศึกล้อมกรุง', desc: 'ทั้งสองฝ่ายเริ่มด้วยกำแพงเมืองครบวงและหอรบ ต้องใช้ปืนใหญ่กับช้าง', navy: 0, walls: 1, fields: mir([[-24, 94, 14, 16], [-96, 20, 16, 14], [-20, 64, 14, 12], [-64, 16, 12, 14], [-100, -6, 14, 12], [-2, 100, 12, 14]]),
    roads: [-46, 46].flatMap(f => BASES.map(b => [b.x, b.z, f * Q2, f * Q2])),
    river(x, z) { return { d: Math.hypot(x, z) - 8 - 2.5 * Math.sin(Math.atan2(z, x) * 4), ford: 0 }; },
  },
};
// แผนที่สี่ฝ่าย: bases เรียงซ้ายล่าง ขวาบน ซ้ายบน ขวาล่าง (0 กับ 1 อยู่ตรงข้ามกัน) ทุกฐานได้ผังเดียวกันแบบกลับด้าน
const mir4 = F => [[1, 1], [-1, -1], [1, -1], [-1, 1]].flatMap(([a, b]) => F.map(([x, z, w, d]) => ({ x: x * a, z: z * b, w, d }))), B4 = [[-102, 102], [102, -102], [-102, -102], [102, 102]].map(([x, z]) => ({ x, z }));
MAPS.quad = {
  name: 'ศึกสี่กรุง', desc: 'สนามใหญ่ แม่น้ำสองสายตัดกันกลางสนาม กรุงอยู่คนละมุม เล่นได้ถึง 4 ฝ่าย', navy: 0, size: 300, bases: B4, fields: mir4([[-130, 62, 22, 14], [-62, 130, 14, 22], [-128, 30, 16, 14], [-30, 128, 14, 16], [-58, 60, 14, 14]]),
  pts: [['ด่านกลาง', 0, 0, 'gate'], ['ท่าข้าวเหนือ', 24, -76, 'rice'], ['ท่าข้าวใต้', -24, 76, 'rice'], ['ท่าข้าวตะวันออก', 76, 24, 'rice'], ['ท่าข้าวตะวันตก', -76, -24, 'rice']],
  roads: B4.flatMap(({ x, z }) => [[x, z, 0, 0], [x, z, 0, z], [x, z, x, 0], [x, z, 0, z / 2], [x, z, x / 2, 0]]),
  river(x, z) { const a = Math.abs(x - 5 * Math.sin(z * .05)), b = Math.abs(z + 5 * Math.sin(x * .05)), d = Math.max(Math.min(a, b) - .5, 34 - Math.hypot(x, z)); return { d, ford: near1(Math.abs(a < b ? z : x), [51, 102]) }; },
};
// ทะเลสาบกลางสนามกับอ่าวเขาหินปูน (2 ฝ่าย) สมมาตรผ่านจุดศูนย์กลาง
const us = (x, z) => [(x - z) * Q2, (x + z) * Q2], xzL = L => L.map(([u, s, r]) => [(u + s) * Q2, (s - u) * Q2, r]);
MAPS.lake = {
  name: 'ทะเลสาบใหญ่', desc: 'ทะเลสาบกลางสนาม มีเกาะและสันทางลุยน้ำ ทัพบกอ้อมได้สองทาง เรือคุมกลาง', navy: 1, fields: mir([[-104, 42, 16, 14], [-42, 104, 14, 16], [-102, 4, 16, 14], [-4, 102, 14, 16], [-66, 20, 12, 12], [-20, 66, 12, 12]]),
  pts: [['ด่านเกาะกลาง', 0, 0, 'gate'], ['ท่าข้าวเหนือ', -66, -66, 'rice'], ['ท่าข้าวใต้', 66, 66, 'rice']],
  roads: [-84, 84].flatMap(f => B0.map(b => [b.x, b.z, f * Q2, f * Q2])),
  river(x, z) { const [u, s] = us(x, z), q = Math.hypot(u / 31, s / 60); let d = (q - 1) * 34 + 5.5 + 1.6 * Math.sin(Math.atan2(u / 31, s / 60) * 6), fd = 1 - ss(4, 11, Math.abs(u)); d = Math.max(d, 32 - Math.hypot(u, s)); const t = Math.max(0, Math.min(1, (Math.abs(u) - 22) / 48)), c = Math.hypot(Math.abs(u) - 22 - 48 * t, s) + 1; if (c < d) { d = c; fd = 0; } return { d, ford: fd }; },
};
const karstP = xzL([[0, 0, 11], [-7, 21, 5.5], [7, -21, 5.5], [3, 72, 7], [-3, -72, 7], [-6, 92, 6], [6, -92, 6], [8, 118, 9], [-8, -118, 9], [-44, 62, 8], [44, -62, 8], [-44, -62, 8], [44, 62, 8], [-38, 50, 4.5], [38, -50, 4.5], [-38, -50, 4.5], [38, 50, 4.5]]);
MAPS.karst = {
  name: 'อ่าวเขาหินปูน', desc: 'อ่าวตื้นเต็มด้วยเกาะหินสูง เรือต้องเลาะช่องแคบ ทหารลุยน้ำข้ามได้สองทาง', navy: 1, fields: mir([[-104, 44, 16, 14], [-44, 104, 14, 16], [-104, 4, 14, 14], [-4, 104, 14, 14], [-66, 22, 12, 12], [-22, 66, 12, 12]]),
  pts: [['ด่านท่าลุย', 31, 31, 'gate'], ['ด่านท่าลุยเหนือ', -31, -31, 'gate'], ['ท่าข้าวตะวันตก', -74, -38, 'rice'], ['ท่าข้าวตะวันออก', 74, 38, 'rice']],
  roads: [-44, 44].flatMap(f => B0.map(b => [b.x, b.z, f * Q2, f * Q2])),
  river(x, z) { const [u, s] = us(x, z); let d = Math.abs(u - 4 * Math.sin(s * .06)) - 13 - 3 * Math.cos(s * .09), fd = near1(s, [-44, 44]); const t = Math.max(0, Math.min(1, (Math.abs(u) - 14) / 52)), c = Math.hypot(Math.abs(u) - 14 - 52 * t, s) + .5; if (c < d) { d = c; fd = 0; } return { d, ford: fd }; },
  rock(x, z) { let m = 0; for (const [a, b, r] of karstP) { const e = Math.hypot(x - a, z - b); if (e < r + 2) m = Math.max(m, 1 - ss(r - 2.5, r + 1.5, e)); } return m; },
};
// สามนคร: สามฐานห่างกันเท่ากันรอบจุดศูนย์กลาง แม่น้ำสามสายมาบรรจบกัน
const rot3 = (F, k) => { const a = [0, 120, 240][k] * Math.PI / 180, c = Math.cos(a), n = Math.sin(a); return F.map(([x, z, ...o]) => [Math.round(x * c + z * n), Math.round(z * c - x * n), ...o]); }, all3 = F => [0, 1, 2].flatMap(k => rot3(F, k)), B3 = all3([[-84, 84]]).map(([x, z]) => ({ x, z })), R3 = [75, 195, 315].map(a => [Math.cos(a * Math.PI / 180), Math.sin(a * Math.PI / 180)]);
MAPS.tri = {
  name: 'ศึกสามนคร', desc: 'แม่น้ำสามสายบรรจบกลางสนาม สามกรุงห่างกันเท่ากัน เล่นได้ถึง 3 ฝ่าย มีทัพเรือ', navy: 1, size: 300, bases: B3, asym: 1, fields: all3([[-130, 46, 15, 15], [-46, 130, 15, 15], [-108, 20, 15, 15], [-20, 108, 15, 15], [-24, 72, 14, 14], [-72, 24, 14, 14]]).map(([x, z, w, d]) => ({ x, z, w, d })),
  pts: [['ด่านสบน้ำ', 0, 0, 'gate'], ...[['ท่าข้าวตะวันออก', 75], ['ท่าข้าวเหนือ', 195], ['ท่าข้าวใต้', 315]].map(([n, a]) => [n, Math.round(102 * Math.cos((a + 11) * Math.PI / 180)), Math.round(102 * Math.sin((a + 11) * Math.PI / 180)), 'rice'])],
  roads: B3.flatMap(b => [-.5, .5].flatMap(k => { const x = b.x * .42 - b.z * k * .5, z = b.z * .42 + b.x * k * .5; return [[b.x, b.z, x, z], [x, z, 0, 0]]; })).concat(R3.flatMap(([c, n]) => B3.filter(b => b.x * c + b.z * n > 0).map(b => [b.x, b.z, c * 80, n * 80]))),
  river(x, z) { let d = 1e9, fd = 0; for (const [c, n] of R3) { const a = x * c + z * n, w = a > 0 ? Math.abs(x * n - z * c - 5 * Math.sin(a * .06)) - 2.5 : Math.hypot(x, z); if (w < d) { d = w; fd = near1(a, [80, 128]); } } const h = Math.hypot(x, z), g = Math.abs(h - 32) - 1; let D = Math.min(h > 32 ? d : 1e9, g), f = g < d || h < 32 ? 0 : fd; for (const b of B3) { const l = Math.hypot(b.x, b.z), c = b.x / l, n = b.z / l, a = x * c + z * n, v = Math.abs(x * n - z * c); if (a > 0 && g < 18) f = Math.max(f, 1 - ss(4, 10, Math.abs(v * .866 - a * .5))); const t = Math.max(0, Math.min(1, (a - 34) / 48)), q = Math.hypot(a - 34 - 48 * t, v); if (q < D) { D = q; f = a < 46 ? f : 0; } } return { d: D, ford: f }; },
};
const ab4 = (x, z) => [Math.abs(x), Math.abs(z)];
MAPS.isle4 = {
  name: 'ศึกสี่เกาะ', desc: 'ร่องน้ำลึกแบ่งสนามเป็นสี่เกาะ มีทางลุยน้ำไม่กี่จุด ทัพเรือสำคัญมาก เล่นได้ถึง 4 ฝ่าย', navy: 1, size: 320, bases: [[-108, 108], [108, -108], [-108, -108], [108, 108]].map(([x, z]) => ({ x, z })), fields: mir4([[-138, 66, 16, 16], [-66, 138, 16, 16], [-136, 36, 16, 14], [-36, 136, 14, 16], [-90, 44, 14, 14], [-44, 90, 14, 14]]),
  pts: [['ด่านเกาะกลาง', 0, 0, 'gate'], ['ท่าข้าวเหนือ', 24, -82, 'rice'], ['ท่าข้าวใต้', -24, 82, 'rice'], ['ท่าข้าวตะวันออก', 82, 24, 'rice'], ['ท่าข้าวตะวันตก', -82, -24, 'rice']],
  roads: [[-1, 1], [1, -1], [-1, -1], [1, 1]].flatMap(([i, j]) => [[i * 108, j * 108, i * 112, 0], [i * 108, j * 108, 0, j * 112], [i * 108, j * 108, i * 48, j * 24], [i * 48, j * 24, 0, 0]]),
  river(x, z) { const [a, b] = ab4(x, z), h = Math.hypot(x, z), m = Math.min(a, b), l = Math.max(a, b), cr = m - 3.5 - 1.5 * Math.sin(l * .09), g = Math.abs(h - 48) - 2; let d = h > 48 ? Math.min(cr, g) : g, f = g < cr || h < 48 ? 1 - ss(4, 10, Math.abs(m * .894 - l * .447)) : near1(l, [112]); const t = Math.max(0, Math.min(1, ((a + b) / 2 - 36) / 40)), c = Math.hypot(a - 36 - 40 * t, b - 36 - 40 * t); if (c < d) { d = c; f = 0; } return { d, ford: f }; },
};
MAPS.valley4 = {
  name: 'หุบเขาสี่ด่าน', desc: 'เทือกเขากั้นสี่หุบ มีช่องเขาให้ตั้งกำแพงปิด ที่ราบกลางเป็นของใครก็ได้ เล่นได้ถึง 4 ฝ่าย', navy: 0, size: 300, bases: B4, fields: mir4([[-130, 62, 18, 14], [-62, 130, 14, 18], [-130, 34, 16, 14], [-34, 130, 14, 16], [-92, 42, 14, 14], [-42, 92, 14, 14]]),
  pts: [['ด่านกลางหุบ', 0, 0, 'gate'], ['ด่านเขาเหนือ', 0, -98, 'gate'], ['ด่านเขาใต้', 0, 98, 'gate'], ['ท่าข้าวตะวันออก', 98, 0, 'rice'], ['ท่าข้าวตะวันตก', -98, 0, 'rice']],
  roads: B4.flatMap(({ x, z }) => [[x, z, 0, 0], [x, z, x, 0], [x, z, 0, z]]),
  river(x, z) { const [a, b] = ab4(x, z); return { d: Math.hypot(a - 64, b - 64) + 2 + 2 * Math.sin(Math.atan2(b - 64, a - 64) * 3), ford: 0 }; },
  rock(x, z) { const [a, b] = ab4(x, z), m = Math.min(a, b), l = Math.max(a, b), w = 10 + 2.5 * Math.cos(l * .2); return (1 - ss(w - 4, w + 2, m)) * ss(40, 48, l) * ss(9, 15, Math.abs(l - 98)); },
};
// สนามของฉากจบ (ending.js, cine.js) ไม่ขึ้นในรายการแผนที่ เพราะ enumerable เป็นเท็จ: กรุงทางเหนือ ถนนหลวงลงใต้ แม่น้ำขนานทางตะวันออก ภูเขาเป็นฉากหลัง
Object.defineProperty(MAPS, 'fin', { enumerable: false, value: {
  name: 'ฉากจบ', desc: '', navy: 1, walls: 1, asym: 1, bases: [{ x: -4, z: -62 }, { x: -96, z: 96 }], fields: [[-34, 24, 26, 16], [-34, 46, 26, 16], [-34, 68, 26, 16], [-66, 34, 24, 18], [-66, 60, 24, 18], [22, 60, 12, 20], [22, 84, 12, 18]].map(([x, z, w, d]) => ({ x, z, w, d })), pts: [],
  roads: [[-4, -62, -4, 125]], river(x, z) { return { d: Math.abs(x - 56 - 5 * Math.sin(z * .035)) - 9, ford: 0 }; },
  rock(x, z) { return ss(-98, -116, z) * ss(.34, .6, vn(x * .045 + 3, z * .05 + 7) + .25); },
} });
export const seatsOf = id => isW(id) ? parseInt(id.split('@')[1] || 2) : (MAPS[id]?.bases || B0).length, baseId = id => id.split('@')[0]; // แผนที่นี้มีกี่ฐาน
export let MAP = MAPS.land, mapId = 'land', FIELDS = MAP.fields; export const river = (x, z) => MAP.river(x, z), rocky = (x, z) => MAP.rock ? MAP.rock(x, z) : 0;
export const roadD = (x, z, wob) => { if (MAP.roadD) return MAP.roadD(x, z); let m = 1e9; for (const [ax, az, bx, bz] of MAP.roads) { const t = Math.max(0, Math.min(1, ((x - ax) * (bx - ax) + (z - az) * (bz - az)) / ((bx - ax) * (bx - ax) + (bz - az) * (bz - az)))), w = wob ? 24 * Math.sin(t * 7 + bx) * t * (1 - t) * (MAP.navy ? .4 : 1) : 0; m = Math.min(m, Math.hypot(x - ax - (bx - ax) * t + w, z - az - (bz - az) * t + w)); } return m; };
const symN = (x, z, f, o) => (fbm(x * f + 50, z * f + 50, o) + fbm(-x * f + 50, -z * f + 50, o)) / 2;
export function groundRaw(x, z) {
  const r = river(x, z), n = symN(x, z, .022, 4); let h = 1.3 + (n - .45) * 9; h = Math.max(h, 1.0 + (n - .3) * 1.2);
  for (const b of BASES) h = h + (1.9 - h) * (1 - (MAP.big ? ss(80, 96, cheb(b, x, z)) : ss(24, 42, Math.hypot(x - b.x, z - b.z))));
  for (const f of FIELDS) { const dx = Math.max(0, Math.abs(x - f.x) - f.w / 2), dz = Math.max(0, Math.abs(z - f.z) - f.d / 2); h += (1.15 - h) * (1 - ss(1, 9, Math.hypot(dx, dz))); }
  const k = ss(5.5, 17.5, r.d), bed = -2.6 + 2.0 * r.ford + (vn(x * .3, z * .3) - .5) * .14; h = bed + (h - bed) * k;
  const e = Math.max(Math.abs(x), Math.abs(z)); h += ss(H - 4, H + 60, e) * (6 + 16 * fbm(x * .03, z * .03, 3)) * ss(8, 26, r.d); if (MAP.rock) { const q = rocky(x, z); if (q > 0) h += q * (7 + 11 * symN(x, z, .11, 4)) + q * q * 3.5 * symN(x, z, .33, 2); } return h;
}
let GN, HG; const fillH = () => { // กริดความสูง ละเอียด 1 หน่วย
GN = N * 2 + 1; HG = new Float32Array(GN * GN); for (let j = 0; j < GN; j++) for (let i = 0; i < GN; i++) HG[j * GN + i] = groundRaw(i - H, j - H); }; fillH();
const reg = new Map(), isW = id => typeof id === 'string' && id.startsWith('w:'); export const worldId = (a, b, n = 2) => `w:${a}|${b}` + (n > 2 ? '@' + Math.min(4, n) : ''), campId = (a, b) => worldId(a, b) + '@2c', mapOf = id => { if (!isW(id)) return MAPS[id] || MAPS.land; if (!geoReady()) return null; if (!reg.has(id)) { if (reg.size > 2) reg.clear(); reg.set(id, region(...baseId(id).slice(2).split('|'), vn, seatsOf(id), id.endsWith('c') ? 1 : 0)); } return reg.get(id); }, mapName = id => isW(id) ? baseId(id).slice(2).replace('|', ' ไป ') : (MAPS[id] || MAPS.land).name, isWorld = isW;
export function setMap(id) { if (!isW(id) && !MAPS[id]) id = 'land'; if (id === mapId) return false; const m = mapOf(id); if (!m) throw new Error('ยังไม่ได้โหลดแผนที่โลก'); mapId = id; MAP = m; FIELDS = m.fields; BASES = m.bases || B0; SIZE = m.size || 240; H = SIZE / 2; N = SIZE / CELL; U.mS.value = SIZE; fogSize(); fillH(); return true; }
export async function loadGeo() { if (geoReady()) return; const g = f => fetch('assets/' + f).then(r => { if (!r.ok) throw new Error(f + ' ' + r.status); return f.endsWith('json') ? r.json() : r.blob(); }), px = async (b, w, h, ch) => { const u = URL.createObjectURL(b), im = new Image(); im.src = u; await im.decode(); const c = document.createElement('canvas'); c.width = w; c.height = h; const x = c.getContext('2d', { willReadFrequently: true }); x.drawImage(im, 0, 0, w, h); URL.revokeObjectURL(u); const d = x.getImageData(0, 0, w, h).data, o = new Uint8Array(w * h * ch); for (let i = 0; i < w * h; i++) for (let k = 0; k < ch; k++) o[i * ch + k] = d[i * 4 + k]; return [o, im]; }; const [j, e, bm, m] = await Promise.all([g('world.json'), g('elev.webp'), g('biome.webp'), g('earth.webp')]); const [E] = await px(e, 2048, 1024, 1), [B] = await px(bm, 1024, 512, 3); { const u = URL.createObjectURL(m), im = new Image(); im.src = u; await im.decode(); earth = im; } setGeo(j, E, B); } export let earth = null; export const geoOk = geoReady;
export const mapPreview = (id, n, cb) => { const o = MAP, f = FIELDS; const oB = BASES, oH = H; MAP = MAPS[id]; const Z = MAP.size || 240; H = Z / 2; BASES = MAP.bases || B0; FIELDS = MAP.fields; for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) { const x = (i + .5) / n * Z - H, z = (j + .5) / n * Z - H; cb(i, j, groundRaw(x, z), FIELDS.some(q => Math.abs(x - q.x) < q.w / 2 && Math.abs(z - q.z) < q.d / 2), BASES.findIndex(b => Math.hypot(x - b.x, z - b.z) < 9), rocky(x, z) > .42); } MAP = o; FIELDS = f; BASES = oB; H = oH; };
export function ground(x, z) { let u = Math.min(GN - 1.001, Math.max(0, x + H)), v = Math.min(GN - 1.001, Math.max(0, z + H)); const i = u | 0, j = v | 0; u -= i; v -= j; const o = j * GN + i; return (HG[o] * (1 - u) + HG[o + 1] * u) * (1 - v) + (HG[o + GN] * (1 - u) + HG[o + GN + 1] * u) * v; }
export const waterBlocked = (x, z) => ground(x, z) < -.75 || rocky(x, z) > .42, boatBlocked = (x, z) => ground(x, z) > -.45 || Math.max(Math.abs(x), Math.abs(z)) > H - 3 || !!MAP.moat?.(x, z);

/* ---------- หมอกสงคราม ---------- */
export let FN = 120, fogTex; let fdata; function fogSize() { if (fogTex && FN === N) return; FN = N; fdata = new Uint8Array(FN * FN * 4); fogTex?.dispose(); fogTex = new THREE.DataTexture(fdata, FN, FN); fogTex.magFilter = fogTex.minFilter = THREE.LinearFilter; fogTex.needsUpdate = true; U.fogT.value = fogTex; }
export function updateFogTex(vis, exp, k) { for (let i = 0; i < FN * FN; i++) { const o = i * 4; fdata[o] += (exp[i] * 255 - fdata[o]) * k; fdata[o + 1] += (vis[i] * 255 - fdata[o + 1]) * k; } fogTex.needsUpdate = true; }
fogSize();
// เงาเมฆลอยผ่านช้าๆ ใช้ร่วมกันทั้งพื้นและหน่วยรบ
export const CLOUD = `float cloudS(vec2 p){ p=p*.020+vec2(cT*.011,cT*.006); float n=sin(p.x*1.7+sin(p.y*1.3)*1.4)+sin(p.y*1.9+sin(p.x*1.1+1.7)*1.6)+.45*sin((p.x+p.y)*3.3+sin(p.x*4.1)); return mix(.70,1.06,smoothstep(-1.5,-.1,n)); }`;
export const FOGC = `uniform sampler2D fogT; uniform float cT,mS,lvl; uniform vec3 hzC; varying vec3 vWP; ${CLOUD} vec3 warFog(vec3 c){ c*=cloudS(vWP.xz); float hz=distance(cameraPosition,vWP)/max(cameraPosition.y,12.); c=mix(c,hzC,smoothstep(1.25,3.1,hz)*.34); vec2 f=texture2D(fogT,vWP.xz/mS+.5).rg; vec2 e=abs(vWP.xz)/mS*2.; float o=smoothstep(1.,1.25,max(e.x,e.y)); f=mix(f,vec2(1.,.35),o*f.r); c*=mix(.40,1.,f.g); return mix(vec3(.016,.019,.022),c,smoothstep(.05,.9,f.r)); }`;
export function fogify(m, { wind = 0, vs = '', fs } = {}) {
  const prev = fs; m.onBeforeCompile = s => {
    Object.assign(s.uniforms, { fogT: U.fogT, mS: U.mS, time: U.time, cT: U.time, pad: U.pad, hT: U.hT, lvl: U.lv, hzC: U.hz });
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vWP; uniform float time;\n' + (vs.pars || ''))
      .replace('#include <project_vertex>', `vec4 wp0=vec4(transformed,1.);\n#ifdef USE_INSTANCING\n wp0=instanceMatrix*wp0;\n#endif\n wp0=modelMatrix*wp0; vWP=wp0.xyz; ${wind ? `{ float ww=${wind.toFixed(3)}*WIND; transformed.x+=ww*sin(time*1.3+wp0.x*.25+wp0.z*.2); transformed.z+=ww*.6*sin(time*1.7+wp0.z*.3); transformed.y+=ww*.35*sin(time*2.9+wp0.x*2.+position.y*3.); }` : ''}\n#include <project_vertex>`);
    if (vs.main) s.vertexShader = s.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\n' + vs.main);
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\n' + FOGC).replace('#include <opaque_fragment>', 'outgoingLight=warFog(outgoingLight);\n#include <opaque_fragment>');
    prev?.(s);
  }; m.customProgramCacheKey = () => (m.name || '') + wind; return m;
}
export async function buildWorld(scene, renderer, q, onp) {
  const TL = new THREE.TextureLoader(), an = Math.min(q.aniso, renderer.capabilities.getMaxAnisotropy()); let done = 0; const T = {};
  const load = (n, ext, srgb) => fetch(`assets/${n}.${ext}`).then(r => { if (!r.ok) throw new Error(n + ' ' + r.status); return r.blob(); }).then(b => { const u = URL.createObjectURL(b); return TL.loadAsync(u).finally(() => URL.revokeObjectURL(u)); }).then(t => { if (ext === 'jpg') t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = an; if (srgb) t.colorSpace = THREE.SRGBColorSpace; T[n] = t; onp(++done / 31); });
  const base = ['grass', 'dirt', 'dry', 'mud', 'wood', 'tile', 'thatch', 'brick', 'plaster', 'bark', 'hide'];
  await Promise.all([...base.map(n => load(n, 'jpg', n !== 'hide')), ...base.map(n => load(n + '_n', 'jpg')), load('water_n', 'jpg'), ...['leaf', 'bamboo', 'frond', 'fan', 'tuft', 'rice', 'smoke'].map(n => load(n, 'webp', true))]);
  /* แสง: แดดบ่ายคล้อย */
  const sun = new THREE.Vector3(-.62, .66, .42).normalize(), sky = new Sky(); sky.scale.setScalar(1000); const su = sky.material.uniforms; su.turbidity.value = 5; su.rayleigh.value = 1.6; su.mieCoefficient.value = .004; su.mieDirectionalG.value = .8; su.sunPosition.value.copy(sun);
  const sc = new THREE.Scene(); sc.add(sky); const gp = new THREE.Mesh(new THREE.CircleGeometry(900, 24).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ color: 0x4a4a2c })); gp.position.y = -6; sc.add(gp);
  const pm = new THREE.PMREMGenerator(renderer); scene.environment = pm.fromScene(sc, 0, .1, 2000).texture; scene.environmentIntensity = .16; scene.background = new THREE.Color(.016, .019, .022);
  const L = new THREE.DirectionalLight(0xffdcaa, 5.2); L.castShadow = q.shadow > 0; L.shadow.mapSize.set(q.shadow || 512, q.shadow || 512); L.shadow.bias = -.0006; L.shadow.normalBias = .06; L.shadow.radius = 2.2; scene.add(L, L.target);
  const focusSun = (x, z, r) => { const tx = r * 2 / (q.shadow || 512); L.shadow.normalBias = Math.max(.06, tx * 2.2); L.shadow.bias = -Math.max(.0006, tx * 2.2 / 220); /* ระยะกันเงาทับตัวเองต้องโตตามขนาดช่องเงา ไม่งั้นซูมออกแล้วเป็นริ้ว */ x = Math.round(x / tx) * tx; z = Math.round(z / tx) * tx; L.target.position.set(x, 0, z); L.position.set(x, 0, z).addScaledVector(sun, 120); const c = L.shadow.camera; if (Math.abs(c.right - r) > .5) { c.left = c.bottom = -r; c.right = c.top = r; c.near = 20; c.far = 240; c.updateProjectionMatrix(); } };

  /* แผนที่ลานดินรอบอาคาร (R) และเงาสัมผัส (G) */
  const pc = document.createElement('canvas'); pc.width = pc.height = 960; const px = pc.getContext('2d', { willReadFrequently: false }); px.fillStyle = '#000'; px.fillRect(0, 0, 960, 960); const padT = new THREE.CanvasTexture(pc); padT.flipY = false; U.pad.value = padT;
  const blob = (x, z, r, col, a) => { const s = 960 / SIZE, X = (x + H) * s, Y = (z + H) * s, g = px.createRadialGradient(X, Y, 0, X, Y, r * s); g.addColorStop(0, `rgba(${col},${a})`); g.addColorStop(.6, `rgba(${col},${a * .75})`); g.addColorStop(1, `rgba(${col},0)`); px.globalCompositeOperation = 'lighter'; px.fillStyle = g; px.fillRect(X - r * s, Y - r * s, r * 2 * s, r * 2 * s); padT.needsUpdate = true; };
  const rectPad = (x, z, w, d, rot) => { const s = 960 / SIZE, soft = (W, D, col, v, f) => { const n = 7; px.fillStyle = `rgba(${col},${v / n})`; for (let i = 0; i < n; i++) { const g = f * s / 4 * (i / (n - 1) - .5); px.fillRect(-(W * s) / 2 - g, -(D * s) / 2 - g, W * s + g * 2, D * s + g * 2); } }; px.save(); px.globalCompositeOperation = 'lighter'; px.translate((x + H) * s, (z + H) * s); px.rotate(-rot); soft(w + 2.5, d + 2.5, '255,0,0', .84, 20); soft(w - 2.5, d - 2.5, '0,255,0', .7, 16); px.restore(); padT.needsUpdate = true; };
  /* พื้นดิน */
  
  const tm = new THREE.MeshStandardMaterial({ roughness: 1, name: 'terrain' }); Object.assign(U, { g0: { value: T.grass }, g1: { value: T.dry }, g2: { value: T.dirt }, g3: { value: T.mud }, n0: { value: T.grass_n }, n1: { value: T.dry_n }, n2: { value: T.dirt_n }, n3: { value: T.mud_n } });
  fogify(tm, { vs: { pars: 'attribute vec4 splat; attribute vec2 bio; varying vec4 vS; varying vec2 vB;', main: 'vS=splat; vB=bio;' }, fs: s => {
    for (const k of ['g0', 'g1', 'g2', 'g3', 'n0', 'n1', 'n2', 'n3']) s.uniforms[k] = U[k];
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec4 vS; varying vec2 vB; uniform sampler2D g0,g1,g2,g3,n0,n1,n2,n3,pad; uniform float time; float wetK; vec3 tN; vec2 r2(vec2 p){return vec2(p.x*.8-p.y*.6,p.x*.6+p.y*.8);} ')
      .replace('#include <color_fragment>', `vec2 p=vWP.xz; vec2 uv=p*.105, ub=r2(p)*.031; vec2 pd=texture2D(pad,p/mS+.5).rg; float inb=step(max(abs(p.x),abs(p.y)),mS*.5); pd*=inb;
 float mac=texture2D(g2,p*.009).r, mc2=texture2D(g3,r2(p)*.021).r;
 vec3 a=texture2D(g0,uv).rgb, b=texture2D(g1,uv*1.1).rgb, c=texture2D(g2,uv*.9).rgb, d=texture2D(g3,uv*.8).rgb;
 a=mix(a,texture2D(g0,ub).rgb*1.15,.42); b=mix(b,texture2D(g1,ub).rgb*1.1,.4); c=mix(c,texture2D(g2,ub).rgb,.35); d=mix(d,texture2D(g3,ub).rgb,.35);
 float la=dot(a,vec3(1.)),lb=dot(b,vec3(1.)),lc=dot(c,vec3(1.));
 vec4 w=vec4(1.,vS.x,max(vS.y,pd.r*1.05),vS.z); w.y=smoothstep(.25,.75,w.y+(lb-la)*.7+(mac-.2)*.9); w.z=smoothstep(.35,.65,w.z+(lc-.62)*.55-(la-.35)*.35); w.w=smoothstep(.3,.7,w.w+(mc2-.13)*1.2);
 vec3 col=mix(a,b,w.y); col=mix(col,c,w.z); col=mix(col,d,w.w); col*=mix(.80,1.32,smoothstep(.10,.38,mac)); col*=mix(vec3(1.),vec3(1.10,1.0,.80),smoothstep(.10,.22,mc2)*.6);
 if(vB.x+vB.y>.01){ float sl=dot(b,vec3(.45)); vec3 sn=vec3(.50,.36,.19)*(.62+.9*sl)*mix(.85,1.15,smoothstep(.10,.38,mac)); col=mix(col,sn,smoothstep(.15,.75,vB.x+(mc2-.13)*1.4)*(1.-w.w)*(1.-pd.r*.6)); vec3 sw=vec3(.66,.70,.76)*(.80+.5*la); col=mix(col,sw,smoothstep(.25,.7,vB.y+(la-.35)*.5)*(1.-w.w*.8)*(1.-pd.r*.7)); }
 if(vS.w>.01){ vec3 k1=texture2D(g3,vec2(vWP.x+vWP.z*.6,vWP.y*1.3)*.07).rgb, k2=texture2D(g2,vec2(vWP.z-vWP.x*.5,vWP.y*.5)*.19).rgb; float kl=dot(k1,vec3(.5))+dot(k2,vec3(.35)); vec3 rk=vec3(.165,.155,.13)*(.3+1.9*kl); rk=mix(rk,a*.9,smoothstep(.35,.7,mac*1.6+la*.35)*.8); col=mix(col,rk,smoothstep(.12,.42,vS.w+(lc-.5)*.2)); }
 wetK=1.-smoothstep(.0,.55,vWP.y-lvl); col*=mix(1.,.42,wetK); col*=1.-pd.g*.62; diffuseColor.rgb=col*1.18;
 vec3 q=texture2D(n0,uv).xyz*2.-1.; q=mix(q,texture2D(n1,uv*1.1).xyz*2.-1.,w.y); q=mix(q,texture2D(n2,uv*.9).xyz*2.-1.,w.z); q=mix(q,texture2D(n3,uv*.8).xyz*2.-1.,w.w); tN=q;`)
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor=mix(.95,.38,wetK*step(-.2,vWP.y-lvl));')
      .replace('#include <normal_fragment_maps>', 'normal=normalize(normal+mat3(viewMatrix)*vec3(tN.x,0.,-tN.y)*.85);');
  } });
  /* น้ำ */
  U.wN = { value: T.water_n };
  const wm = new THREE.MeshStandardMaterial({ name: 'water', transparent: true, roughness: .12, metalness: 0, envMapIntensity: .6 }); const rf = q.refl ? new THREE.WebGLRenderTarget(4, 4, { type: THREE.HalfFloatType }) : null; U.rT = { value: rf?.texture ?? null }; U.rM = { value: new THREE.Matrix4() };
  fogify(wm, { fs: s => {
    s.uniforms.wN = U.wN; s.uniforms.rT = U.rT; s.uniforms.rM = U.rM; s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nuniform sampler2D hT,wN,rT; uniform mat4 rM; uniform float time; float dep; vec3 wR;')
      .replace('#include <color_fragment>', `vec2 p=vWP.xz; dep=lvl-texture2D(hT,p/(mS+80.)+.5).r; vec2 fl=vec2(.7071)*time*.045; vec3 wa=texture2D(wN,p*.045-fl).xyz*2.-1., wb=texture2D(wN,vec2(p.x*.8-p.y*.6,p.x*.6+p.y*.8)*.11-fl*1.7+.3).xyz*2.-1.; vec3 wc=texture2D(wN,p*.31+fl*2.3).xyz*2.-1.; vec3 wn=wa+wb+wc*.55; wR=wn;
 float k=smoothstep(.0,2.2,dep); diffuseColor.rgb=mix(vec3(.135,.120,.062),vec3(.040,.058,.032),k); float fz=texture2D(wN,p*.16+fl).x; float foam=smoothstep(.30,.0,dep+(fz-.5)*.45+.06*sin(time*1.1+p.x*.3))*smoothstep(-.12,.06,dep); diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.34,.30,.22),foam*.4); diffuseColor.a=max(smoothstep(-.02,.95,dep)*.94,foam*.3)*step(-.12,dep);`)
      .replace('#include <normal_fragment_maps>', 'normal=normalize(mat3(viewMatrix)*vec3(wn.x*.17,1.,-wn.y*.17));')
      .replace('outgoingLight=warFog(outgoingLight);', `{ vec3 vw=normalize(cameraPosition-vWP); float fr=.20+.80*pow(1.-max(vw.y,0.),4.); vec3 rs=mix(vec3(.40,.42,.38),vec3(.30,.40,.48),clamp(vw.y+wR.y*.25,0.,1.))*(.72+.5*clamp(.5+wR.x*.5,0.,1.));
 ${rf ? 'vec4 rq=rM*vec4(vWP.x,lvl,vWP.z,1.); vec4 rx=texture2D(rT,rq.xy/rq.w+((texture2D(wN,vWP.xz*.085+vec2(time*.013,-time*.019),1.5).xy+texture2D(wN,vWP.zx*.06-vec2(time*.011,time*.008),1.5).xy)-1.)*vec2(.022,.034)); rs=mix(rs,rx.rgb/max(rx.a,.01),clamp(rx.a,0.,1.)*.92); fr=min(1.,fr+rx.a*.10);' : ''} outgoingLight=mix(outgoingLight,rs*mix(.75,1.,cloudS(vWP.xz)),fr*smoothstep(.0,.55,dep)); float gl=pow(max(0.,dot(normalize(vec3(wR.x*.30,1.,-wR.y*.30)),normalize(vw+vec3(${sun.x.toFixed(3)},${sun.y.toFixed(3)},${sun.z.toFixed(3)})))),240.); outgoingLight+=vec3(1.,.82,.55)*gl*1.6; } outgoingLight=warFog(outgoingLight);`);
  } });

  /* ---------- พืชพรรณ ---------- */
  const R = rng(4242), rr = (a, b) => a + (b - a) * R();
  const col3 = (g, f) => { const n = g.attributes.position.count, c = new Float32Array(n * 3); for (let i = 0; i < n; i++) { const v = f(i); c.set(v, i * 3); } g.setAttribute('color', new THREE.BufferAttribute(c, 3)); return g; };
  function tube(pts, r0, r1, n = 7) { const c = new THREE.CatmullRomCurve3(pts), s = Math.max(3, pts.length * 2), g = new THREE.TubeGeometry(c, s, 1, n), p = g.attributes.position; for (let i = 0; i <= s; i++) { const o = c.getPointAt(i / s), r = r0 + (r1 - r0) * i / s + (i === 0 ? r0 * .5 : 0); for (let j = 0; j <= n; j++) { const k = i * (n + 1) + j; p.setXYZ(k, o.x + (p.getX(k) - o.x) * r, o.y + (p.getY(k) - o.y) * r, o.z + (p.getZ(k) - o.z) * r); } } const uv = g.attributes.uv; for (let i = 0; i < uv.count; i++) uv.setXY(i, uv.getY(i) * 2, uv.getX(i) * 5); return g; }
  const V = (x, y, z) => new THREE.Vector3(x, y, z);
  function card(c, sz, nrm, cen, crownR, wq = 1) { // ใบไม้หนึ่งแผ่น แสงคิดแบบทรงพุ่ม
    const g = new THREE.PlaneGeometry(sz, sz * wq), qn = new THREE.Quaternion().setFromUnitVectors(V(0, 0, 1), nrm).multiply(new THREE.Quaternion().setFromAxisAngle(V(0, 0, 1), rr(0, 6.28))); g.applyQuaternion(qn); g.translate(c.x, c.y, c.z); const p = g.attributes.position, n = g.attributes.normal; const cs = [];
    for (let i = 0; i < 4; i++) { const d = V(p.getX(i), p.getY(i), p.getZ(i)).sub(cen); const l = d.length() / crownR; d.normalize(); d.y += .35; d.normalize(); n.setXYZ(i, d.x, d.y, d.z); const k = Math.min(1.12, .28 + .72 * l * (.72 + .4 * d.y)); cs.push([k * rr(.95, 1.05), k, k * .95]); } return col3(g, i => cs[i]);
  }
  function broad() { const b = [], l = [], ht = rr(3.4, 4.6), cs = []; b.push(tube([V(0, -.5, 0), V(.12, ht * .5, .1), V(0, ht, 0)], .42, .28, 9)); for (let i = 0; i < 7; i++) { const a = i / 7 * 6.28 + rr(-.3, .3), q = i ? rr(1.8, 2.9) : 0, e = V(Math.cos(a) * q, ht + rr(1.3, 3.0), Math.sin(a) * q); b.push(tube([V(0, ht * .82, 0), V(e.x * .4, ht + .7, e.z * .4), e], .19, .05, 5)); cs.push([e, rr(1.7, 2.3)]); } const cen = V(0, ht + 1.0, 0); for (const [c, r] of cs) for (let i = 0; i < 15; i++) { const d = V(rr(-1, 1), rr(-.6, 1), rr(-1, 1)).normalize(); l.push(card(c.clone().addScaledVector(d, r * rr(.55, 1)), rr(1.7, 2.6), d.clone().add(V(rr(-.5, .5), rr(-.1, .7), rr(-.5, .5))).normalize(), cen, 4.9)); } return [mergeGeometries(b), mergeGeometries(l), 'leaf']; }
  function bamboo() { const b = [], l = []; for (let i = 0; i < 15; i++) { const a = rr(0, 6.28), q = rr(.1, .8), hh = rr(5, 8), lean = rr(.8, 2.4), dx = Math.cos(a), dz = Math.sin(a); b.push(tube([V(dx * q, -.2, dz * q), V(dx * (q + lean * .25), hh * .6, dz * (q + lean * .25)), V(dx * (q + lean), hh, dz * (q + lean))], .055, .02, 4)); for (let k = 0; k < 4; k++) { const t = rr(.45, 1.02), w = q + lean * t * t; l.push(card(V(dx * w + rr(-.4, .4), hh * t, dz * w + rr(-.4, .4)), rr(1.5, 2.2), V(rr(-1, 1), rr(0, 1), rr(-1, 1)).normalize(), V(0, 2.5, 0), 5)); } } return [mergeGeometries(b), mergeGeometries(l), 'bamboo']; }
  function palm(fan) {
    const hh = fan ? 8.5 : 7.4, bend = fan ? .15 : 1.3, top = V(bend, hh, 0), b = [tube([V(0, -.4, 0), V(bend * .15, hh * .4, 0), V(bend * .55, hh * .75, 0), top], fan ? .24 : .2, fan ? .19 : .12, 8)], l = [], n = fan ? 26 : 19;
    for (let i = 0; i < n; i++) {
      const a = i * 2.4 + rr(-.2, .2), el = fan ? 1.25 - i / n * 2.2 : 1.05 - i / n * 1.7, L = fan ? rr(1.7, 2.1) : rr(2.9, 3.6), W = fan ? L * 1.05 : 1.15, seg = fan ? 2 : 6, g = new THREE.PlaneGeometry(W, L, 2, seg), p = g.attributes.position; const k = .45 + .55 * Math.max(0, (el + 1) / 2.1);
      for (let v = 0; v < p.count; v++) { const t = p.getY(v) / L + .5, x = p.getX(v), dr = fan ? .4 : 1.35, ang = el - dr * t * .55, rad = L * t * (fan ? 1 : .94); const y = rad * Math.sin(ang) - Math.abs(x) * (fan ? .18 : .55), o = rad * Math.cos(ang); p.setXYZ(v, x, y, o); }
      g.computeVertexNormals(); const nn = g.attributes.normal; for (let v = 0; v < nn.count; v++) { nn.setXYZ(v, nn.getX(v) * .4, Math.abs(nn.getY(v)) + .5, nn.getZ(v) * .4 + .3); } g.rotateY(a); g.translate(top.x, top.y, 0); g.normalizeNormals(); l.push(col3(g, () => [k, k, k * .95]));
    }
    if (!fan) for (let i = 0; i < 6; i++) { const s = new THREE.IcosahedronGeometry(.17, 1); s.translate(top.x + Math.cos(i) * .28, top.y - .22, Math.sin(i) * .28); b.push(mergeIdx(s)); } return [mergeGeometries(b), mergeGeometries(l), fan ? 'fan' : 'frond'];
  }
  const mergeIdx = g => { g.setIndex([...Array(g.attributes.position.count).keys()]); return g; };
  function bush() { const l = [], cen = V(0, -.2, 0); for (let i = 0; i < 9; i++) { const d = V(rr(-1, 1), rr(.1, 1), rr(-1, 1)).normalize(); l.push(card(d.clone().multiplyScalar(rr(.4, .8)), rr(1.1, 1.6), d.add(V(0, .4, 0)).normalize(), cen, 1.5)); } return [tube([V(0, -.2, 0), V(0, .3, 0), V(0, .6, 0)], .05, .03, 3), mergeGeometries(l), 'leaf']; }
  const kinds = [broad(), broad(), bamboo(), palm(false), palm(true), bush()], barkM = fogify(new THREE.MeshStandardMaterial({ name: 'bark', map: T.bark, normalMap: T.bark_n, roughness: .95 }));
  const leafM = {}; for (const k of ['leaf', 'bamboo', 'frond', 'fan']) leafM[k] = fogify(new THREE.MeshStandardMaterial({ name: 'leaf', map: T[k], alphaTest: .42, side: THREE.DoubleSide, vertexColors: true, roughness: 1, envMapIntensity: .8, color: k === 'leaf' ? 0xf2f0d8 : 0xffffff }), { wind: .16, vs: { pars: '#define WIND smoothstep(1.,7.,position.y)' }, fs: s => { s.fragmentShader = s.fragmentShader.replace('#include <normal_fragment_begin>', 'vec3 normal=normalize(vNormal); vec3 nonPerturbedNormal=normal; float faceDirection=1.;').replace('#include <opaque_fragment>', 'outgoingLight+=diffuseColor.rgb*vec3(.20,.21,.06);\n#include <opaque_fragment>'); } });
  /* กอหญ้า */
  const cross = (w, h) => { const g = mergeGeometries([0, 1, 2].map(i => new THREE.PlaneGeometry(w, h).translate(0, h / 2, 0).rotateX(.62).translate(0, 0, .08).rotateY(i * 2.09))), n = g.attributes.normal; for (let i = 0; i < n.count; i++) n.setXYZ(i, 0, 1, 0); return col3(g, i => { const k = g.attributes.position.getY(i) > .1 ? 1.3 : 1.05; return [k, k, k]; }); };
  const tm2 = (t, nm) => fogify(new THREE.MeshStandardMaterial({ name: nm, map: t, alphaTest: .35, side: THREE.DoubleSide, vertexColors: true, roughness: .9 }), { wind: .10, vs: { pars: '#define WIND step(.1,position.y)' }, fs: s => { s.fragmentShader = s.fragmentShader.replace('#include <normal_fragment_begin>', 'vec3 normal=normalize(vNormal); vec3 nonPerturbedNormal=normal; float faceDirection=1.;'); } });
  const M = new THREE.Matrix4(), Q = new THREE.Quaternion(), Y = V(0, 1, 0), cc = new THREE.Color();
  const white = g => { const c = new Float32Array(g.attributes.position.count * 3).fill(1); g.setAttribute('color', new THREE.BufferAttribute(c, 3)); return g; };
  const padG = white(new THREE.CircleGeometry(1, 11, .25, 5.8).rotateX(-Math.PI / 2)), budG = white(mergeGeometries([0, 1, 2, 3, 4, 5].map(i => new THREE.SphereGeometry(.16, 5, 4).scale(.55, 1.25, .28).translate(0, .16, .09).rotateX(.25).rotateY(i * 1.047).translate(0, .18, 0)))), padM = fogify(new THREE.MeshStandardMaterial({ name: 'lotus', vertexColors: true, roughness: .55, side: THREE.DoubleSide }));
  const rockG = new THREE.IcosahedronGeometry(1, 2), rockM = fogify(new THREE.MeshStandardMaterial({ name: 'rock', map: T.plaster, normalMap: T.mud_n, color: 0x8d8375, roughness: .95 })); { const p = rockG.attributes.position; for (let i = 0; i < p.count; i++) { const k = .72 + .5 * vn(p.getX(i) * 1.7 + 9, p.getY(i) * 1.7 + p.getZ(i) * 2.1 + 5); p.setXYZ(i, p.getX(i) * k * 1.25, p.getY(i) * k, p.getZ(i) * k); } rockG.computeVertexNormals(); }
  const gM = tm2(T.tuft, 'tuft'), rm = tm2(T.rice, 'rice'); let G, cur = null, curId = '', noRef = [], under, wtr, lotus = [], br = null;
  const vc = new THREE.PerspectiveCamera(), underM = fogify(new THREE.MeshBasicMaterial({ name: 'under', color: 0x2a2c14, side: THREE.DoubleSide })), cp = new THREE.Plane(), c4 = new THREE.Vector4(), q4 = new THREE.Vector4();
  const reflect = (cam, tx, ty, tz, hide) => { // ภาพสะท้อนน้ำ: กล้องกระจกใต้ผิวน้ำ
    const w = Math.max(64, renderer.domElement.width >> 1), h = Math.max(64, renderer.domElement.height >> 1); if (rf.width !== w || rf.height !== h) rf.setSize(w, h); vc.position.set(cam.position.x, 2 * WL - cam.position.y, cam.position.z); vc.up.set(0, 1, 0).applyQuaternion(cam.quaternion); vc.up.y *= -1; vc.lookAt(tx, 2 * WL - ty, tz); vc.far = cam.far; vc.updateMatrixWorld(); vc.projectionMatrix.copy(cam.projectionMatrix); vc.matrixWorldInverse.copy(vc.matrixWorld).invert();
    U.rM.value.set(.5, 0, 0, .5, 0, .5, 0, .5, 0, 0, .5, .5, 0, 0, 0, 1).multiply(vc.projectionMatrix).multiply(vc.matrixWorldInverse); cp.set(Y, .02 - WL).applyMatrix4(vc.matrixWorldInverse); c4.set(cp.normal.x, cp.normal.y, cp.normal.z, cp.constant); const e = vc.projectionMatrix.elements; q4.set((Math.sign(c4.x) + e[8]) / e[0], (Math.sign(c4.y) + e[9]) / e[5], -1, (1 + e[10]) / e[14]); c4.multiplyScalar(2 / c4.dot(q4)); e[2] = c4.x; e[6] = c4.y; e[10] = c4.z + 1; e[14] = c4.w; vc.projectionMatrixInverse.copy(vc.projectionMatrix).invert();
    const off = [...noRef, ...hide].filter(o => o.visible); for (const o of off) o.visible = false; under.visible = true; const bg = scene.background, au = renderer.shadowMap.autoUpdate; scene.background = null; renderer.shadowMap.autoUpdate = false; renderer.setRenderTarget(rf); renderer.setClearColor(0, 0); renderer.clear(); renderer.render(scene, vc); renderer.setRenderTarget(null); renderer.shadowMap.autoUpdate = au; scene.background = bg; under.visible = false; for (const o of off) o.visible = true;
  };
  const setRice = (i, a) => { const p = cur.paddies[i]; for (let k = 0; k < q.rice; k++) { const [x, z, r, s] = p.j[k], v = a <= 0 ? .001 : s * (.35 + .75 * a); p.im.setMatrixAt(p.o + k, M.compose(V(x, ground(x, z) - .04, z), Q.setFromAxisAngle(Y, r), V(v ? s : 0, v, s))); } p.im.instanceMatrix.needsUpdate = true; };
  const pads0 = () => { px.globalCompositeOperation = 'source-over'; px.fillStyle = '#000'; px.fillRect(0, 0, 960, 960); for (const t of cur.trees) blob(t.x, t.z, (t.k === 5 ? 1.5 : 2.6) * t.s, '0,255,0', t.k === 5 ? .5 : .42); padT.needsUpdate = true; };
  const loadMap = id => {
    setMap(id); if (curId === mapId) return false; curId = mapId; if (G) { scene.remove(G); const keep = new Set([padG, budG, rockG, ...kinds.flatMap(k => [k[0], k[1]])]); G.traverse(o => { if (o.geometry && !keep.has(o.geometry)) o.geometry.dispose(); if (o.isInstancedMesh) o.dispose(); }); U.hT.value?.dispose(); } G = new THREE.Group(); scene.add(G);
  const big = SIZE > 240, TS = SIZE + 140, seg = Math.round(q.terrain * (big ? 1.55 : 1)), bd = H + 52, RG = big ? 9 : 5, cell = bd * 2 / RG, tg = new THREE.PlaneGeometry(TS, TS, seg, seg).rotateX(-Math.PI / 2), P = tg.attributes.position, sp = new Float32Array(P.count * 4), bo = new Float32Array(P.count * 2);
  for (let i = 0; i < P.count; i++) {
    const x = P.getX(i), z = P.getZ(i), h = groundRaw(x, z); P.setY(i, h); const r = river(x, z), n = fbm(x * .05 + 9, z * .05 + 4, 4), n2 = fbm(x * .16 + 3, z * .16 + 8, 3);
    let mud = 1 - ss(.25, 1.0, h + (n2 - .45) * .7), dry = ss(.47, .60, n), dirt = ss(.60, .68, n2) * .7; let fld = 0;
    for (const f of FIELDS) { const dx = Math.abs(x - f.x) - f.w / 2, dz = Math.abs(z - f.z) - f.d / 2; fld = Math.max(fld, 1 - ss(-.3, 1.4, Math.max(dx, dz) + (n2 - .4) * 1.5)); }
    mud = Math.max(mud, fld * .85); for (const b of BASES) dirt = Math.max(dirt, (1 - ss(8, 24, Math.hypot(x - b.x, z - b.z) + (n2 - .45) * 26)) * .85);
    dirt = Math.max(dirt, (1 - ss(1.2, 3.4, roadD(x, z, 1) + (n2 - .45) * 3)) * .92);
    if (MAP.world) { const sa = MAP.sand(x, z), sn = MAP.snow(x, z); dry = Math.max(dry * .8, .75 - MAP.veg(x, z)); bo[i * 2] = Math.max(sa, MAP.navy || r.ford < 1 ? (1 - ss(13, 19, r.d)) * .8 * (1 - sn) : 0); bo[i * 2 + 1] = sn; }
    sp.set([dry, dirt, mud, rocky(x, z)], i * 4);
  }
  tg.computeVertexNormals(); tg.setAttribute('splat', new THREE.BufferAttribute(sp, 4)); tg.setAttribute('bio', new THREE.BufferAttribute(bo, 2));
  const terr = new THREE.Mesh(tg, tm); terr.receiveShadow = true; G.add(terr); under = new THREE.Mesh(tg, underM); under.visible = false; G.add(under);
  const hd = new Float32Array(256 * 256 * 4); for (let j = 0; j < 256; j++) for (let i = 0; i < 256; i++) hd[(j * 256 + i) * 4] = groundRaw((i + .5) / 256 * (SIZE + 80) - H - 40, (j + .5) / 256 * (SIZE + 80) - H - 40); const hf = new Uint16Array(hd.length); for (let i = 0; i < hd.length; i++) hf[i] = THREE.DataUtils.toHalfFloat(hd[i]); const hT = new THREE.DataTexture(hf, 256, 256, THREE.RGBAFormat, THREE.HalfFloatType); hT.magFilter = hT.minFilter = THREE.LinearFilter; hT.needsUpdate = true; U.hT.value = hT; 
  lotus = []; br = null; wtr = new THREE.Mesh(new THREE.PlaneGeometry(TS, TS).rotateX(-Math.PI / 2), wm); wtr.position.y = .02; wtr.receiveShadow = true; wtr.renderOrder = 1; G.add(wtr); noRef = [terr, wtr];
  const trees = [], clear = (x, z, r) => { for (const b of BASES) if (MAP.big ? cheb(b, x, z) < (r < 0 ? 12 : 78) : Math.hypot(x - b.x, z - b.z) < 30 + r) return false; for (const f of FIELDS) if (Math.abs(x - f.x) < f.w / 2 + 2 + r && Math.abs(z - f.z) < f.d / 2 + 2 + r) return false; return true; };
  const treeN = MAP.world ? 0 : q.trees; const road = (x, z) => roadD(x, z) < 5;
  for (let i = 0; i < 9000 && trees.length < treeN; i++) { const x = rr(-H + 3, MAP.asym ? H - 3 : 0), z = rr(-H + 3, H - 3), r = river(x, z), f = fbm(x * .035 + 70, z * .035 + 20, 3); if (r.d < 14 || !clear(x, z, 2) || road(x, z) || rocky(x, z) > .2) continue; if (R() > ss(.42, .60, f) * .9 + .05) continue; if (trees.some(t => (t.x - x) ** 2 + (t.z - z) ** 2 < 11)) continue; const k = R(), kd = r.d < 24 ? (k < .5 ? 3 : k < .8 ? 2 : 5) : k < .52 ? (R() < .5 ? 0 : 1) : k < .68 ? 2 : k < .78 ? 3 : k < .88 ? 4 : 5; const s = rr(.8, 1.25), ry = rr(0, 6.28); trees.push({ x, z, k: kd, s, ry }); if (!MAP.asym) trees.push({ x: -x, z: -z, k: kd, s, ry: ry + 1 }); }
  if (MAP.world) { const R3 = rng(88), cold = Math.abs(MAP.lat) > 42, lim = q.trees * 2.3; for (let i = 0; i < 30000 && trees.length < lim; i++) { const x = (R3() * 2 - 1) * (H - 3), z = (R3() * 2 - 1) * (H - 3), v = MAP.veg(x, z), sa = MAP.sand(x, z), sn = MAP.snow(x, z), r = river(x, z), f = fbm(x * .035 + 70, z * .035 + 20, 3), k = R3(), a = R3(), s = .8 + R3() * .45, ry = R3() * 6.28; if (r.d < 16 || !clear(x, z, 2) || MAP.cities.some(c => Math.hypot(c.x - x, c.z - z) < (MAP.big ? 25 : 13)) || MAP.plan?.some(p => p.lots.some(q => Math.abs(q.x - x) < 7 && Math.abs(q.z - z) < 7)) || road(x, z)) continue; if (a > (ss(.38, .58, f) * .9 + .06) * (.1 + v) * (1 - sa * .85) * (1 - sn * .5) + rocky(x, z) * v * .6) continue; if (trees.some(t => (t.x - x) ** 2 + (t.z - z) ** 2 < 11)) continue; trees.push({ x, z, k: cold ? (k < .48 ? 0 : k < .92 ? 1 : 5) : sa > .5 ? (k < .7 ? 3 : 5) : r.d < 26 ? (k < .5 ? 3 : k < .7 ? 0 : 5) : k < .6 ? (k < .3 ? 0 : 1) : k < .72 ? 2 : k < .80 ? 3 : k < .88 ? 4 : 5, s, ry, c: sn }); } if (MAP.plan) for (const p of MAP.plan) for (const t of p.trees) trees.push({ x: t.x, z: t.z, k: MAP.sand(t.x, t.z) > .5 && !cold ? 3 : Math.abs(MAP.lat) > 30 ? (t.n < .5 ? 0 : 1) : t.n < .3 ? 0 : t.n < .55 ? 1 : t.n < .8 ? 3 : 4, s: .7 + t.n * .35, ry: t.n * 6, c: MAP.snow(t.x, t.z) }); }
  if (MAP.rock && !MAP.world) { const R2 = rng(71), lim = trees.length + q.trees * .5; for (let i = 0; i < 6000 && trees.length < lim; i++) { const x = -H + 3 + R2() * (H - 3), z = -H + 3 + R2() * (2 * H - 6), k = rocky(x, z), a = R2(), s = .6 + R2() * .5, y = R2() * 6.28; if (k < .35 || trees.some(t => (t.x - x) ** 2 + (t.z - z) ** 2 < 9)) continue; const kd = a < .5 ? 0 : a < .85 ? 1 : 2; trees.push({ x, z, k: kd, s, ry: y }, { x: -x, z: -z, k: kd, s, ry: y + 1 }); } }
  const inN = trees.length; for (let i = 0; i < 2600 && trees.length < inN + q.border; i++) { const a = rr(-bd, bd), b = rr(-bd, bd), vg = MAP.world ? MAP.veg(a, b) * (1 - MAP.sand(a, b)) : 1, cold = MAP.world && Math.abs(MAP.lat) > 42, e = Math.max(Math.abs(a), Math.abs(b)); if (e < H + 3 || river(a, b).d < 15) continue; if (R() > (1.5 - (e - H) / 55) * (vg < 1 ? vg + .06 : 1)) continue; trees.push({ x: a, z: b, k: R() < .7 || cold ? (R() < .5 ? 0 : 1) : 2 + (R() * 4 | 0), s: rr(.9, 1.5), ry: rr(0, 6.28), out: 1 }); }
  
  kinds.forEach(([bg, lg, lk], ki) => { for (let g = 0; g < RG * RG; g++) { const L_ = trees.filter(t => t.k === ki && Math.floor((t.x + bd) / cell) + RG * Math.floor((t.z + bd) / cell) === g); if (!L_.length) continue; for (const [ge, ma, lf] of [[bg, barkM, 0], [lg, leafM[lk], 1]]) { const im = new THREE.InstancedMesh(ge, ma, L_.length); L_.forEach((t, i) => { (t.im ??= []).push([im, i]); im.setMatrixAt(i, M.compose(V(t.x, groundRaw(t.x, t.z) - .1, t.z), Q.setFromAxisAngle(Y, t.ry), V(t.s, t.s, t.s))); if (lf) { const n = vn(t.x * .2, t.z * .2), v = .82 + .3 * h2(t.x * 7 | 0, t.z * 7 | 0); im.setColorAt(i, t.c > .3 ? cc.setRGB(v * 1.6, v * 1.6, v * 1.9) : cc.setRGB(v * (.9 + .35 * n), v, v * .85)); } }); im.castShadow = !(ki === 5) && !L_.every(t => t.out); im.receiveShadow = true; im.computeBoundingSphere(); G.add(im); } } });
  if (MAP.rock) { const R = rng(55), rr = (a, b) => a + (b - a) * R(), o = []; for (let i = 0; i < 9000 && o.length < q.trees * (big ? 3 : 1.4); i++) { const x = rr(-H, MAP.world ? H : 0), z = rr(-H, H), k = rocky(x, z); if (k < .25 || R() > .25 + k * .5) continue; const s = rr(.9, 2.6) * (.6 + k * .6), y = rr(.6, 1.5), a = rr(0, 6.28); o.push([x, z, s, y, a]); if (!MAP.world) o.push([-x, -z, s, y, a + 1]); } if (o.length) { const im = new THREE.InstancedMesh(rockG, rockM, o.length); o.forEach(([x, z, s, y, a], i) => { im.setMatrixAt(i, M.compose(V(x, groundRaw(x, z) - s * .25, z), Q.setFromAxisAngle(Y, a), V(s, s * y, s))); const v = .42 + .25 * vn(x, z); im.setColorAt(i, cc.setRGB(v, v * .98, v * .92)); }); im.castShadow = im.receiveShadow = true; im.computeBoundingSphere(); G.add(im); } }
  /* บัวริมตลิ่ง กอกก และก้อนหิน */
  if (q.lotus && !(MAP.world && Math.abs(MAP.lat) > 32)) { const R = rng(99), rr = (a, b) => a + (b - a) * R(); // สุ่มแยก ไม่ให้ต้นไม้เดิมขยับ
    const spot = (n, lo, hi, f) => { const o = []; for (let i = 0; i < n * 60 && o.length < n; i++) { const x = rr(-H, H), z = rr(-H, H), h = ground(x, z); if (h < lo || h > hi || fbm(x * .09 + f, z * .09 + 5, 3) < .47 || river(x, z).ford > .2) continue; for (let k = 0; k < 4 && o.length < n; k++) { const a = x + rr(-1.6, 1.6), b = z + rr(-1.6, 1.6), g = ground(a, b); if (g > lo && g < hi) o.push([a, g, b]); } } return o; };
    const inst = (ge, ma, L_, f, sh) => { if (!L_.length) return; const im = new THREE.InstancedMesh(ge, ma, L_.length); L_.forEach((p, i) => { const [y, s, sy, c] = f(p); im.setMatrixAt(i, M.compose(V(p[0], y, p[2]), Q.setFromAxisAngle(Y, rr(0, 6.28)), V(s, sy, s))); im.setColorAt(i, cc.setRGB(...c)); }); im.receiveShadow = ge !== budG; im.castShadow = !!sh; im.computeBoundingSphere(); G.add(im); return im; };
    const l1 = inst(padG, padM, spot(q.lotus, -1.9, -.75, 31), () => { const s = rr(.28, .62), v = rr(.7, 1.15); return [.055 + rr(0, .02), s, 1, [.10 * v, .19 * v, .055 * v]]; }), l2 = inst(budG, padM, spot(q.lotus / 7 | 0, -1.7, -.75, 31), () => { const s = rr(.8, 1.2); return [.05, s, s, R() < .5 ? [.85, .30, .42] : [.9, .82, .78]]; }, 1); lotus = [l1, l2].filter(Boolean);
    inst(cross(1.15, .85), gM, spot(q.lotus * 1.3 | 0, -.55, .22, 77), p => { const v = rr(.6, .95); return [Math.max(p[1], -.3) - .05, rr(.7, 1.1), rr(1.5, 2.6), [v * .95, v, v * .6]]; }, 1);
    inst(rockG, rockM, spot(q.lotus / 4 | 0, -.35, .9, 12), p => { const s = rr(.18, .62), v = rr(.55, .9); return [p[1] - s * .15, s, s * rr(.5, .9), [v, v * .95, v * .86]]; }, 1);
  }
  const gG = cross(1.15, .85), GR = big ? 11 : 6, gc = SIZE / GR, bins = Array.from({ length: GR * GR }, () => []);
  for (let i = 0, gn = q.grass * (big ? 2.6 : 1); i < gn; i++) { const x = rr(-H, H), z = rr(-H, H), h = ground(x, z); if (h < .75 || road(x, z) || !clear(x, z, -1)) { if (!(h > .05 && h < .75 && R() < .5)) continue; } if (fbm(x * .16 + 3, z * .16 + 8, 3) > .56 || rocky(x, z) > .3 || MAP.world && R() < MAP.sand(x, z) * .9 + MAP.snow(x, z) * 1.2) continue; bins[Math.floor((x + H) / gc) + GR * Math.floor((z + H) / gc)].push([x, h, z]); }
  bins.forEach(b => { if (!b.length) return; const im = new THREE.InstancedMesh(gG, gM, b.length); b.forEach(([x, h, z], i) => { const s = rr(.55, 1.15); im.setMatrixAt(i, M.compose(V(x, h - .05, z), Q.setFromAxisAngle(Y, rr(0, 3.14)), V(s, s * rr(.7, 1.1), s))); const v = rr(.7, 1.1); im.setColorAt(i, cc.setRGB(v * rr(.9, 1.2), v, v * .8)); }); im.receiveShadow = true; im.computeBoundingSphere(); G.add(im); noRef.push(im); });
  /* ข้าว: หนึ่งช่องนา 2x2 หน่วย มีกอข้าว 5 กอ ย่อขยายตามผลผลิต */
  const paddies = []; for (const f of FIELDS) for (let x = f.x - f.w / 2 + 1; x < f.x + f.w / 2; x += 2) for (let z = f.z - f.d / 2 + 1; z < f.z + f.d / 2; z += 2) paddies.push({ x, z, f: FIELDS.indexOf(f) });
  const per = q.rice, rg = cross(1.45, 1.25), riceI = FIELDS.map((f, fi) => { const c = paddies.filter(p => p.f === fi), im = new THREE.InstancedMesh(rg, rm, c.length * per); c.forEach((p, i) => { p.im = im; p.o = i * per; p.j = []; for (let k = 0; k < per; k++) { p.j.push([p.x + ((k % 2) - .5) * 1 + rr(-.25, .25), p.z + ((k >> 1) % 2 - .5) * 1 + rr(-.25, .25), rr(0, 3.14), rr(.8, 1.1)]); im.setColorAt(p.o + k, cc.setRGB(rr(.95, 1.25), rr(.9, 1.1), .8)); } }); im.receiveShadow = true; im.frustumCulled = true; G.add(im); return im; });
    cur = { paddies, trees: trees.filter(t => !t.out) }; paddies.forEach((p, i) => setRice(i, 1)); pads0(); riceI.forEach(m => m.computeBoundingSphere());
  return true; };
  const fell = (x, z, r) => { for (const t of cur.trees) if (Math.hypot(t.x - x, t.z - z) < r) for (const [im, i] of t.im || []) { im.setMatrixAt(i, M.makeScale(0, 0, 0)); im.instanceMatrix.needsUpdate = true; } };
  const plankM = fogify(new THREE.MeshStandardMaterial({ name: 'plank', map: T.wood, normalMap: T.wood_n, color: new THREE.Color(1.5, 1.75, 1.15), roughness: .95 }));
  const water = lv => { WL = lv; U.lv.value = lv; wtr.position.y = .02 + lv; for (const l of lotus) l.position.y = lv; if (br) { br.visible = lv > .03; br.position.y = lv; } };
  const raft = L => { if (br) { G.remove(br); br.geometry.dispose(); br.dispose(); br = null; } if (!L?.length) return; const c = L.map(k => [(k % N + .5) * 2 - H, (Math.floor(k / N) + .5) * 2 - H]).filter(([x, z]) => ground(x, z) < .75); br = new THREE.InstancedMesh(mergeGeometries([-.68, 0, .68].map(o => new THREE.BoxGeometry(2.02, .14, .62).translate(0, .06, o)).concat([-.7, .7].map(o => new THREE.CylinderGeometry(.16, .16, 2, 6).rotateX(Math.PI / 2).translate(o, -.08, 0)))), plankM, Math.max(1, c.length)); c.forEach(([x, z], i) => br.setMatrixAt(i, M.compose(V(x, .02 * (i % 3), z), Q.setFromAxisAngle(Y, (i % 5 - 2) * .012), V(1, 1, 1)))); br.receiveShadow = true; br.castShadow = true; br.computeBoundingSphere(); G.add(br); br.visible = WL > .03; br.position.y = WL; };
  return { T, water, raft, fell, sun, L, focusSun, rectPad, blob, pads0, loadMap, reflect: rf && reflect, get paddies() { return cur.paddies; }, setRice };
}
