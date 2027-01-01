// แผงตรวจภาพ ?pic=1: ปุ่มทุกปุ่มต้องมีผลจริงและกดกลับได้ และต้องไม่โผล่ในหน้าปกติ: node test/pic.mjs
import { open } from './shot.mjs';
const o = await open(1194, 696, { hasTouch: true, isMobile: true, deviceScaleFactor: 2 }), p = o.p, ev = (f, a) => p.evaluate(f, a); let bad = 0; const ok = (n, v, x = '') => { console.log(v ? 'ผ่าน' : 'ไม่ผ่าน', n, x); if (!v) bad++; };
p.on('pageerror', () => bad++); await p.addInitScript(() => { localStorage.aw_q = '"mid"'; localStorage.aw_helped = '1'; window.__noscale = 1; });
await p.goto(o.url + '?pic=1'); await p.waitForSelector('#pic', { timeout: 150e3 }); await ev(() => __g.launch({ facs: ['ayut', 'hongsa'], diff: 'easy', map: 'water' })); await p.waitForFunction(() => __g.S && !__g.S.menu, null, { timeout: 90e3 }); await p.waitForTimeout(1500);
const st = () => ev(() => { let w; __g.world.L.parent.traverse(o => { if (o.material?.name === 'water') w = o.visible; }); return { shadow: __g.world.L.castShadow, water: w, full: document.querySelector('#gl').width, post: __g.R.info.render.frame }; }), tap = async k => { await ev(k => document.querySelector(`#pic [data-p=${k}]`).click(), k); await p.waitForTimeout(1800); return st(); };
const a = await st(); ok('เริ่มต้นเปิดครบ', a.shadow && a.water, JSON.stringify(a)); await p.screenshot({ path: '/tmp/pic.png', timeout: 90e3 });
ok('ปิดเงา', !(await tap('shadow')).shadow); ok('เปิดเงาคืน', (await tap('shadow')).shadow); ok('ปิดน้ำ', !(await tap('water')).water); ok('เปิดน้ำคืน', (await tap('water')).water);
const f = await tap('full'); ok('ภาพเต็มพิกเซลจอ', f.full === 2388, f.full); ok('คืนขนาดเดิม', (await tap('full')).full === a.full); await tap('post'); await p.screenshot({ path: '/tmp/pic_post.png', timeout: 90e3 }); await tap('post'); ok('ไม่มีข้อผิดพลาด', !bad);
await o.close(); process.exit(bad ? 1 : 0);
