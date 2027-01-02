# สร้างทหารแบบละเอียด

ต้องมี Python 3.13 กับ `bpy numpy scipy scikit-image pillow` และข้อมูล CC0 สองชุด

    pip download anny --no-deps          # แตกแล้วตั้ง MH=.../anny/data/mpfb2
    npm pack ara3d-data                  # แตกแล้วตั้ง SKINS=.../package/assets/textures
    python build.py ay_sword /tmp/sol    # ทีละแบบ ราว 1 นาที ใส่ REUSE=1 ถ้าแก้แค่สี
    python export.py /tmp/sol ../../site/assets ay

- `men.py` รายการทหาร  `kit.py` เสื้อผ้าและอาวุธ  `paint.py` สีและผิว  `anim.py` ท่าทาง
- ดูภาพ: `node test/soldier.mjs out.png '[[["ay_sword"],"",0,0]]'` เทียบกับโมเดลเดิม: `OLD=1 node test/soldiers.mjs old` กับ `node test/soldiers.mjs new`
- ช่วงก้าวใน `anim.py` (CYC) ต้องตรงกับ 3.1/1.5 ใน `main.js` ไม่งั้นเท้าจะไถล

คนบนหลังช้างอยู่ชุด `ayr` (`ay_ewar ay_emahout ay_ecrew ay_elord`) ส่งออกด้วย `python export.py /tmp/sol ../../site/assets ayr`
- ท่านั่งอยู่ใน `ride()` ของ `anim.py` ตำแหน่งนั่งอยู่ใน `CREW` ของ `site/js/soldier3d.js`
- ช้างเปล่าคือ `ele_b` และ `eleg_b` ใน `m_common.json` ส่วนกลดและธงคือ `gp_ay` (`python tools/models2.py ayr`)
- เทียบภาพ: `OLD=1 node test/elephants.mjs old` กับ `node test/elephants.mjs new`

อาณาจักรอื่นใช้ชื่อ `<อาณาจักร>_sword _spear _bow _gun _elite _ewar _elord` อยู่ใน `men_sea.py` และ `men_east.py` เสื้อผ้าเพิ่มอยู่ใน `kit_sea.py` และ `kit_east.py`
- ส่งออก: `python export.py /tmp/sol ../../site/assets hongsa` แล้วใส่ชื่ออาณาจักรใน `ARMY` ของ `site/js/soldier3d.js`
- เทียบภาพ: `OLD=1 node test/armies.mjs old hongsa` กับ `node test/armies.mjs new hongsa`
- ถ้าผ้าจำลองพัง `garment.py` จะหยุดพร้อมข้อความ ให้เปลี่ยนรูปร่างคน (`mus`, `wt`) เล็กน้อยแล้วปั้นใหม่

คนขี่ม้าและพลปืนใหญ่ของ 13 อาณาจักรเดิมอยู่ใน `RIDERS` ท้าย `men_east.py` ส่วนใหญ่ใช้ตัวพลหอกและพลปืน เพิ่มแค่ท่าจาก `anim7.py`
- ปืนใหญ่ รถศึก และเกราะม้าแบบไม่มีคนเติมด้วย `python tools/models5.py` ต้องรันซ้ำถ้าสร้าง `m_<อาณาจักร>.json` ใหม่
- ดูภาพ: `node test/riders.mjs new ming,japan` ใส่ `SIDE=1` ถ้าจะดูด้านข้างใกล้ๆ

คนในเรือและคนขับเกวียน: `python boat.py ../../site/assets` เติมท่าท้าย `s_*.json` โดยไม่ต้องปั้นใหม่ ต้องรันซ้ำหลัง `export.py` ทุกครั้ง
- เรือกับเกวียนแบบไม่มีคน: `python tools/models5.py boat:<อาณาจักร>` (`boat:sea` คือ `models.json`) ตำแหน่งคนเก็บใน `crew` ของโมเดลเรือ
- ดูภาพ: `node test/boats.mjs b ayut,viet` ใส่ `ROW=1` ตอนพาย `FIRE=1` ตอนยิง นับความหนักด้วย `node test/boatcost.mjs low`
