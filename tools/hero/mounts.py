"""พาหนะของวีรบุรุษ และสีของแต่ละคน"""
import gear, beast, horse, chat; from core import V
def tag(m):
    for p in m.parts: p['ex'] = 7 if p['name'] in ('flag', 'pole', 'finial', 'para', 'parap', 'paraf') else 0
    return m.parts
def base(y=4.60, h=.74): m = gear.Mount(); m.beast(); m.saddle(); m.head(); m.harness(); m.seat(); m.flags(y=y, h=h, w=.56); return m
def ele(): m = base(); chat.chat(m, 9); return tag(m)          # เศวตฉัตรเก้าชั้น ของกษัตริย์
def ele_s(): m = base(); chat.chat(m, 7, r0=.48, r1=.15, gap=(.100, .235)); return tag(m)   # เจ็ดชั้น ของพระอัครมเหสี
def ele_g(): m = base(); chat.chat(m, 9, r0=.54, r1=.13); return tag(m)   # ฉัตรทองเก้าชั้น
def ele_k():                                                   # ช้างเผือกทรงของกษัตริย์ เศวตฉัตรเก้าชั้นใหญ่กว่าแม่ทัพ
    m = base(y=4.72, h=.84); chat.chat(m, 9, r0=.62, r1=.14, y0=4.70, gap=(.092, .220)); return tag(m)
def ele_b():                                                   # ร่มขาวสามคันแบบพม่า ไม่ซ้อนชั้น
    m = base(y=4.30, h=.66); chat.single(m, V(0, 2.72, -1.02), V(0, 5.30, -1.20), .66, rows=2)
    for sd in (-1, 1): chat.single(m, V(sd*.26, 2.72, -.98), V(sd*.66, 4.78, -1.02), .44, H=.085, lod=(700, 220, 80), k=.8, drops=12)
    return tag(m)
def horse_(): import types; P = horse.horse(); m = gear.Mount(); m.parts = P; chat.single(m, V(-.13, 1.30, -.36), V(-.34, 3.62, -.56), .56, H=.11, pole='redlac', rows=2, k=.85); return tag(m)   # สัปทนแดงคันเดียว ของขุนนาง
MOUNT = dict(mt_ele=ele, mt_eles=ele_s, mt_eleg=ele_g, mt_eleb=ele_b, mt_horse=horse_, mt_elek=ele_k)
MT = dict(nare='mt_ele', suri='mt_eles', bayi='mt_eleb', gold='mt_eleg', yama='mt_horse', kayut='mt_elek')
PAL = dict(nare=dict(saddle='red', headcloth='red', strap='maroon', tassel='red', parasol='silk'),
    suri=dict(saddle='blue', headcloth='blue', strap='navy', tassel='honey', parasol='silk', hide=(.385, .345, .320), fleck=.6),
    bayi=dict(saddle='dgreen', headcloth='dgreen', strap='umber', tassel='honey', parasol='silk', hide=(.640, .545, .475), fleck=.75, dust=.4),   # ช้างเผือก
    gold=dict(saddle='honey', headcloth='honey', strap='maroon', tassel='honey', parasol='honey', hide=(.300, .270, .255)),
    yama=dict(saddle='maroon', strap='maroon', tassel='red', parasol='red', coat=(.150, .056, .024)))
PAL['kayut'] = dict(saddle='red', headcloth='red', strap='maroon', tassel='honey', parasol='silk', hide=(.560, .440, .370), fleck=.6, dust=.3)   # ช้างเผือก
ANIM = dict(mt_elek=beast.solve, mt_ele=beast.solve, mt_eles=beast.solve, mt_eleg=beast.solve, mt_eleb=beast.solve, mt_horse=horse.solve)
SEAT = dict.fromkeys(MOUNT, 'body')
POSE = dict(nare=('ngao', 'neck'), suri=('ngao', 'neck'), bayi=('ngao', 'neck'), gold=('ngao', 'neck'), yama=('katana', 'saddle'), kayut=('ngao', 'neck'))
