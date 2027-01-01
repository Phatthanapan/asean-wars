// ภาพทหารแบบละเอียดทีละท่า: node test/soldier.mjs <ไฟล์.png> '<[[["ay_sword"],"",clip,frame,yaw],...]>' [สูง] [ห่าง] [ระยะกล้อง] [lv] [id] [ความสูงที่กล้องมอง]
import { open } from './shot.mjs';
const [out, row, h = 1.7, d = 1.4, z = 6, lv = 2, id = 2, ty = ''] = process.argv.slice(2), o = await open(1500, 620, { deviceScaleFactor: 1.5 }), p = o.p;
await p.goto(`${o.url}viewer.html?pk=m_common&r=${encodeURIComponent(row)}&h=${h}&d=${d}&z=${z}&lv=${lv}&id=${id}&e=.58&sol=${process.env.SOL||''}&ty=${ty}`); await p.waitForFunction(() => document.title === 'ok', null, { timeout: 90e3 }); await p.screenshot({ path: out }); await o.close(); process.exit(0);
