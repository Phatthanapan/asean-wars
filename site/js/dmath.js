// คณิตศาสตร์ที่ให้ผลตรงกันทุกบิตในทุกเบราว์เซอร์ ใช้เฉพาะ + - * / และ sqrt ซึ่งมาตรฐานกำหนดผลไว้แน่นอน
// โหมดเล่นกับเพื่อนให้สองเครื่องคำนวณศึกเดียวกัน sin, cos, atan2, hypot ของแต่ละเบราว์เซอร์ต่างกันได้ที่หลักท้าย จึงใช้ของเบราว์เซอร์ไม่ได้
const M = {}; for (const k of Object.getOwnPropertyNames(Math)) M[k] = Math[k];
const { sqrt, floor, abs, PI } = Math, P1 = 1.57079632673412561417, P2 = 6.07710050650619224932e-11, LN2 = .6931471805599453;
const ks = x => { const z = x * x; return x + x * z * (-1.66666666666666324348e-01 + z * (8.33333333332248946124e-03 + z * (-1.98412698298579493134e-04 + z * (2.75573137070700676789e-06 + z * (-2.50507602534068634195e-08 + z * 1.58969099521155010221e-10))))); };
const kc = x => { const z = x * x; return 1 - .5 * z + z * z * (4.16666666666666019037e-02 + z * (-1.38888888888741095749e-03 + z * (2.48015872894767294178e-05 + z * (-2.75573143513906633035e-07 + z * (2.08757232129817482790e-09 + z * -1.13596475577881948265e-11))))); };
const trig = (x, q) => { const k = floor(x / (PI / 2) + .5), r = x - k * P1 - k * P2, n = ((k + q) % 4 + 4) % 4; return n === 0 ? ks(r) : n === 1 ? kc(r) : n === 2 ? -ks(r) : -kc(r); };
const at0 = x => { // 0 <= x <= 1
  let b = 0; if (x > .4142135623730951) { b = PI / 4; x = (x - 1) / (x + 1); } const h = x / (1 + sqrt(1 + x * x)), z = h * h; let s = 0; for (let i = 25; i >= 1; i -= 2) s = 1 / i - z * s; return b + 2 * h * s; };
M.sin = x => trig(x, 0); M.cos = x => trig(x, 1);
M.atan2 = (y, x) => { const a = abs(x), b = abs(y); if (!a && !b) return 0; let r = a >= b ? at0(b / a) : PI / 2 - at0(a / b); if (x < 0) r = PI - r; return y < 0 ? -r : r; };
M.hypot = (x, y, z = 0) => sqrt(x * x + y * y + z * z);
M.exp = x => { const k = floor(x / LN2 + .5), r = x - k * LN2; let s = 1, t = 1; for (let i = 1; i < 18; i++) s += t *= r / i; for (let i = abs(k); i > 0; i--) s = k > 0 ? s * 2 : s / 2; return s; };
M.pow = M.tan = M.log = M.atan = M.cbrt = () => { throw new Error('ฟังก์ชันนี้ผลต่างกันตามเบราว์เซอร์ เพิ่มใน dmath.js ก่อนใช้'); };
export { M as Math };
