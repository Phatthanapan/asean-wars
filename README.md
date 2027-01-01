# ASEAN Wars ศึกอยุธยา

เกมวางแผนรบเรียลไทม์สามมิติ ฉากอุษาคเนย์ปลายคริสต์ศตวรรษที่ 16 เล่นในเบราว์เซอร์ได้ทั้งคอมและมือถือ ไม่ต้องติดตั้ง

**เล่นเกม: https://phatthanapan.github.io/asean-wars/**

ตอนนี้เล่นกับบอทได้ 4 ระดับ ยังไม่มีโหมดเล่นกับเพื่อนแบบออนไลน์

![ภาพจากเกม](docs/preview.jpg)

- ดูว่าแต่ละเวอร์ชันเพิ่มอะไร: [CHANGELOG.md](CHANGELOG.md)
- ดาวน์โหลดเวอร์ชันเก่า: [Releases](https://github.com/Phatthanapan/asean-wars/releases)

## โครงไฟล์

- `site/` ตัวเกม เป็นเว็บแบบ static ไม่ต้อง build
- `tools/` สคริปต์สร้างโมเดล เท็กซ์เจอร์ และข้อมูลแผนที่
- `test/` สคริปต์ทดสอบ

ลองในเครื่อง: `python3 -m http.server -d site` แล้วเปิด http://localhost:8000

## ออกเวอร์ชันใหม่

1. เพิ่มรายการบนสุดใน `site/js/version.js`
2. รัน `node tools/changelog.mjs`
3. รวมเข้า `main` แล้ว GitHub จะอัปเดตหน้าเว็บและสร้าง Release ให้เอง

## แหล่งข้อมูล

Natural Earth, AWS Terrain Tiles, NASA Blue Marble, GeoNames และ three.js (MIT) แหล่งอ้างอิงทางประวัติศาสตร์อยู่ในเกมที่ปุ่ม "เรื่องจริงกับเรื่องแต่ง"
