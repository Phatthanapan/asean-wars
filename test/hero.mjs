// ภาพวีรบุรุษ: node test/hero.mjs <ไฟล์.png> <ชื่อ> <ท่า> <เฟรม> <หัน> <ตา x,y,z> <มอง x,y,z> [กว้าง] [สูง]
import { open } from './shot.mjs';
const [out, h, c = 0, f = 0, y = .5, e = '0,3,12', l = '0,2,0', w = 1000, H = 800, lv = 2] = process.argv.slice(2), o = await open(+w, +H, { deviceScaleFactor: +process.env.DPR || 1 }), p = o.p;
await p.goto(`${o.url}viewer.html?pk=m_common&r=${encodeURIComponent(JSON.stringify([[[h], '', +c, +f, +y]]))}&h=3&d=1&z=9&lv=${lv}&e=.62&eye=${e}&look=${l}${process.env.BG ? '&solo=1&bg=' + process.env.BG : ''}`); await p.waitForFunction(() => document.title === 'ok', null, { timeout: 90e3 }); await p.screenshot({ path: out }); await o.close(); process.exit(0);
