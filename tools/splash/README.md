# ภาพหน้าโหลดและไอคอน

ทุกภาพถ่ายจากโมเดลในเกม ต้องมีโมเดลวีรบุรุษ (`site/assets/h_nare*`, `site/js/hero3d.js`) และ Pillow กับ NumPy รันจากโฟลเดอร์หลักของ repo

```
node test/keyart.mjs /tmp/land.png 1280 720 1.5 '{"ex":0.62,"p":[-6.0,1.15,11.5],"l":[-6.0,3.75,-6],"f":36,"sk":[0.30,0.17,-1],"hz_":[0.42,0.17,0.07],"env":0.16,"hy":-0.22}'
node test/keyart.mjs /tmp/port.png 450 975 2.4 '{"ex":0.62,"p":[-6.0,1.1,13.2],"l":[-4.05,2.75,-6],"f":48,"sk":[0.25,0.2,-1],"hz_":[0.42,0.17,0.07],"env":0.16}'
node test/iconart.mjs /tmp/id 0,1.5,5.2 0,2.4,0 0 40 1
python3 tools/splash/cut.py /tmp/id
python3 tools/splash/icon_cut.py
node tools/splash/icon.mjs
python3 tools/splash/pack.py
```

`pack.py` เขียน `site/assets/splash-*.webp` และ `site/assets/app-*.png` เปลี่ยนภาพไอคอนเมื่อใดให้เปลี่ยนชื่อไฟล์ด้วย Chrome จึงรู้ว่ามีไอคอนใหม่
