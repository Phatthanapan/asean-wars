// ถ่ายภาพที่ขนาดจอ iPad เพื่อหาลายเส้นคลื่น: node test/wave.mjs <ชื่อ> [mid|high] [ระยะกล้อง] [res]
// JIT=1 จำลองการ์ดจอที่ปัดเศษตำแหน่งพิกเซลต่างจากเครื่องทดสอบ, POST=ไฟล์ ใช้ post.js ตัวอื่นแทนเพื่อเทียบก่อนกับหลัง, HASH=#pic เปิดแผงตรวจภาพ
import fs from 'fs'; import { open } from './shot.mjs';
const [tag = 'wave', lv = 'mid', d = 78, res = 1] = process.argv.slice(2), o = await open(1194, 696, { hasTouch: true, isMobile: true, deviceScaleFactor: 2 }), p = o.p, { JIT, POST, HASH = '', OUT = '/tmp' } = process.env;
await p.route('**/js/post.js', r => { let s = fs.readFileSync(POST || 'site/js/post.js', 'utf8'); if (!s.includes('calmShadow')) s += '\nexport const calmShadow = () => { };'; if (JIT) s = s.replace('u=position.xy*.5+.5;', 'u=position.xy*.5+.5+vec2(position.y,position.x)*4e-6;'); r.fulfill({ body: s, contentType: 'text/javascript' }); });
await p.addInitScript(lv => { localStorage.aw_q = JSON.stringify(lv); localStorage.aw_helped = '1'; window.__noscale = 1; }, lv);
await p.goto(o.url + HASH); await p.waitForFunction(() => window.__g && !document.querySelector('#menu').hidden, null, { timeout: 200e3 });
await p.evaluate(() => __g.launch({ facs: ['ayut', 'hongsa'], diff: 'easy', map: 'water' })); await p.waitForFunction(() => __g.S && !__g.S.menu, null, { timeout: 150e3 });
await p.evaluate(([d, res]) => { __g.view.d = +d; if (+res !== 1) __g.res = +res; }, [d, res]); await p.waitForTimeout(4000); await p.screenshot({ path: `${OUT}/${tag}.png`, timeout: 120e3 });
console.log(tag, 'เสร็จ'); await o.close(); process.exit(0);
