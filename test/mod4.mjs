// ภาพโมเดลเรียงแถว: node test/mod4.mjs out.png m_otto '[[["cb_otto"],"cannon",0,0,0.8]]' [ระยะกล้อง] [สูง] [ห่าง]
import { open } from './shot.mjs';
const [out, pk, r, z = 12, h = 2.5, d = 4, ty = ''] = process.argv.slice(2), o = await open(1600, 700, { deviceScaleFactor: 1 }), p = o.p; p.on('pageerror', e => console.log('ERR', e.message));
await p.goto(`${o.url}viewer.html?pk=${pk}&r=${encodeURIComponent(r)}&h=${h}&d=${d}&z=${z}&e=.58&ty=${ty}`); await p.waitForFunction(() => document.title === 'ok', null, { timeout: 100e3 }); await p.screenshot({ path: out }); await o.close(); process.exit(0);
