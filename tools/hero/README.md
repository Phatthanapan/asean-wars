# สร้างวีรบุรุษแบบละเอียด

ใช้เครื่องมือและข้อมูล CC0 ชุดเดียวกับ `tools/soldier/` (ดู README ที่นั่น)

    python build.py suri /tmp/hero              # คน ราว 3 นาที
    python build.py mt_eles /tmp/hero suri      # ช้างหรือม้าของคนนั้น
    python build.py g_suri /tmp/hero            # องครักษ์ของคนนั้น (ใช้ SZ=1024)
    python export.py /tmp/hero ../../site/assets suri mt_eles   # รวมคน พาหนะ และองครักษ์เป็นชุดเดียว

- ใส่ `REUSE=1` ถ้าแก้แค่สี `SZ=1024` ถ้าอยากได้ภาพร่างเร็วๆ
- คู่ที่ใช้: `nare mt_ele`, `suri mt_eles`, `bayi mt_eleb`, `yama mt_horse`, `gold mt_eleg`, `kayut mt_elek`
- `heroes.py` คนและเครื่องทรง  `gear.py` เครื่องประดับและอาวุธ  `beast.py` ช้าง  `horse.py` ม้า  `chat.py` ฉัตรและร่มยศ  `guards.py` องครักษ์  `mounts.py` สีและเครื่องผูก  `hpaint.py` สีและผิว
- ดูภาพ: `node test/hero.mjs out.png suri` และในสนามรบจริง `node test/heropic.mjs suri /tmp/pic`
- ภาพในหน้าสะสม: `node test/heroface.mjs` ได้ `site/assets/hp_*.webp`
- กติกาและเงื่อนไขปลดล็อกอยู่ใน `site/js/heroes.js` ทดสอบด้วย `node test/heroes.mjs`
- กษัตริย์ของโหมดพิชิตโลกใช้ชื่อ `k` + อาณาจักร อยุธยาอยู่ใน `heroes.py` อีก 19 อาณาจักรอยู่ใน `kings.py` (ตัวคนและองครักษ์) กับ `kmounts.py` (พาหนะ สี และตราธง คู่ที่ใช้อยู่ใน `K`) ตำแหน่งนั่งอยู่ใน `LOOK` ของ `site/js/hero3d.js` ดูภาพและความหนักด้วย `node test/kinglook.mjs ayut /tmp`
- พาหนะแบบเดียวกันต่างแค่สี ให้สร้างตัวแรกเต็มก่อน แล้วสร้างตัวถัดไปด้วย `REUSE=1` จะเร็วกว่ามาก ตรวจว่าปั้นได้โดยไม่ลงสีด้วย `python3.13 kings.py khongsa`
