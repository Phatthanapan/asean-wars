# ASEAN Wars ศึกอยุธยา

เกมวางแผนรบเรียลไทม์สามมิติ ฉากอุษาคเนย์ปลายคริสต์ศตวรรษที่ 16 เล่นในเบราว์เซอร์ได้ทั้งคอมและมือถือ ไม่ต้องติดตั้ง

**เล่นเกม: https://phatthanapan.github.io/asean-wars/**

มี 13 อาณาจักรและแผนที่ 11 แบบ รวมถึงแผนที่โลกจริง เล่นกับบอทได้ 4 ระดับ หรือรบกับเพื่อนคนละเครื่องได้ถึง 4 คน เลือกทีมเองได้ ที่ว่างให้บอทคุม กด "เล่นกับเพื่อน" สร้างห้อง แล้วส่งลิงก์ให้เพื่อน

มือใหม่เริ่มที่ "ฝึกเล่น" ราว 5 นาที หรือเลือก "ศึกประวัติศาสตร์" หกศึก กติกาของแต่ละศึกอยู่ใน `js/scen.js` หน้าจออยู่ใน `js/scenui.js` ทดสอบด้วย `node test/scen.mjs`

![ภาพจากเกม](docs/preview.jpg)

- ดูว่าแต่ละเวอร์ชันเพิ่มอะไร: [CHANGELOG.md](CHANGELOG.md)
- ดาวน์โหลดเวอร์ชันเก่า: [Releases](https://github.com/Phatthanapan/asean-wars/releases)

## โครงไฟล์

- `site/` ตัวเกม เป็นเว็บแบบ static ไม่ต้อง build
- `tools/` สคริปต์สร้างโมเดล เท็กซ์เจอร์ และข้อมูลแผนที่
- `test/` สคริปต์ทดสอบ
- `site/assets/SOUND-CREDITS.md` ที่มาและสัญญาอนุญาตของเสียงทุกไฟล์ (ชุดเสียงรบและบรรยากาศเป็น CC BY-SA 3.0)

ลองในเครื่อง: `python3 -m http.server -d site` แล้วเปิด http://localhost:8000

## ออกเวอร์ชันใหม่

1. เพิ่มรายการบนสุดใน `site/js/version.js`
2. รัน `node tools/changelog.mjs`
3. รวมเข้า `main` แล้ว GitHub จะอัปเดตหน้าเว็บและสร้าง Release ให้เอง

## โหมดรบกับเพื่อนทำงานอย่างไร

- ทุกเครื่องคำนวณศึกเดียวกันเอง และส่งหากันเฉพาะคำสั่ง (`js/lock.js`) เครื่องที่สร้างห้องเป็นศูนย์กลางส่งต่อให้เครื่องอื่น ทุกคำสั่งผ่าน `js/cmds.js`
- โค้ดกติกา (`sim.js`, `war.js`, `world.js`, `geo.js`) ต้องได้ผลตรงกันทุกบิตทุกเบราว์เซอร์ จึงใช้ `Math` จาก `js/dmath.js` ห้ามใช้ `**` หรือ `Math.random` ในกติกา และหน้าจอห้ามแก้ค่าใน `S` โดยตรง
- `js/net.js` นัดพบผ่าน MQTT สาธารณะ (EMQX, HiveMQ, Mosquitto) โดยเข้ารหัสด้วยรหัสห้อง แล้วต่อตรงด้วย WebRTC ถ้าต่อตรงไม่ได้ใช้จุดนัดพบส่งต่อแทน บริการเหล่านี้ฟรีแต่ไม่รับประกันว่าใช้ได้ตลอด
- ทดสอบ: `node test/tactics.mjs`, `node test/tacui.mjs`, `node test/mpsim.mjs`, `node test/net.mjs`, `node test/mp.mjs`, `node test/mp4.mjs` (สามจอกับบอท), `node test/mpworld.mjs` (ต้องมี `three`, `aedes`, `ws`)
- แก้กติกาแล้ว ให้เทียบ `node --preserve-symlinks test/same.mjs` ก่อนและหลัง ศึก 1 ต่อ 1 ต้องได้เลขเดิม และลองหลายฝ่ายด้วย `node --preserve-symlinks test/teams.mjs quad 0011 hard 300 7`

## เสียง

`js/audio.js` คุมเสียงรบและบรรยากาศ `js/music.js` เล่นดนตรีของแต่ละอาณาจักร ไฟล์เสียงสร้างด้วย `tools/audio.py` ทดสอบด้วย `node test/sound.mjs`, `node test/soundgame.mjs` และ `node test/soundios.mjs` โค้ดเสียงห้ามแก้ค่าใน `S` หรือเรียก `S.rnd()` เพราะศึกหลายเครื่องต้องตรงกัน

## แหล่งข้อมูล

Natural Earth, AWS Terrain Tiles, NASA Blue Marble, GeoNames 0 A.D. กับ VCSL (เสียง) และ three.js (MIT) แหล่งอ้างอิงทางประวัติศาสตร์อยู่ในเกมที่ปุ่ม "เรื่องจริงกับเรื่องแต่ง"
