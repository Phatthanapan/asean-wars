# สร้างทหารแบบละเอียด

ต้องมี Python 3.13 กับ `bpy numpy scipy scikit-image pillow` และข้อมูล CC0 สองชุด

    pip download anny --no-deps          # แตกแล้วตั้ง MH=.../anny/data/mpfb2
    npm pack ara3d-data                  # แตกแล้วตั้ง SKINS=.../package/assets/textures
    python build.py ay_sword /tmp/sol    # ทีละแบบ ราว 1 นาที ใส่ REUSE=1 ถ้าแก้แค่สี
    python export.py /tmp/sol ../../site/assets ay

- `men.py` รายการทหาร  `kit.py` เสื้อผ้าและอาวุธ  `paint.py` สีและผิว  `anim.py` ท่าทาง
- ดูภาพ: `node test/soldier.mjs out.png '[[["ay_sword"],"",0,0]]'` เทียบกับโมเดลเดิม: `OLD=1 node test/soldiers.mjs old` กับ `node test/soldiers.mjs new`
- ช่วงก้าวใน `anim.py` (CYC) ต้องตรงกับ 3.1/1.5 ใน `main.js` ไม่งั้นเท้าจะไถล
