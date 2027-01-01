"""พาหนะของวีรบุรุษ และสีของแต่ละคน"""
import gear, beast, horse
def tag(m):
    for p in m.parts: p['ex'] = 7 if p['name'] in ('flag', 'pole', 'finial', 'para', 'parap', 'paraf') else 0
    return m.parts
def base(): m = gear.Mount(); m.beast(); m.saddle(); m.head(); m.harness(); m.seat(); m.flags(y=4.75, h=.80, w=.56); return m
def ele(): return tag(base())
def ele_s(): m = base(); m.parasol(); return tag(m)            # พระกลดเดี่ยว
def ele_g(): m = base(); m.parasol(tiers=3); return tag(m)     # ฉัตรทองสามชั้น
MOUNT = dict(mt_ele=ele, mt_eles=ele_s, mt_eleg=ele_g, mt_horse=horse.horse)
MT = dict(nare='mt_ele', suri='mt_eles', bayi='mt_ele', gold='mt_eleg', yama='mt_horse')
PAL = dict(nare=dict(saddle='red', headcloth='red', strap='maroon', tassel='red'),
    suri=dict(saddle='blue', headcloth='blue', strap='navy', tassel='cream', parasol='cream', hide=(.385, .345, .320), fleck=.6),
    bayi=dict(saddle='dgreen', headcloth='dgreen', strap='umber', tassel='honey', hide=(.640, .545, .475), fleck=.75, dust=.4),   # ช้างเผือก
    gold=dict(saddle='honey', headcloth='honey', strap='maroon', tassel='honey', parasol='honey', hide=(.300, .270, .255)),
    yama=dict(saddle='maroon', strap='maroon', tassel='red', coat=(.060, .032, .022)))
ANIM = dict(mt_ele=beast.solve, mt_eles=beast.solve, mt_eleg=beast.solve, mt_horse=horse.solve)
SEAT = dict.fromkeys(MOUNT, 'body')
POSE = dict(nare=('ngao', 'neck'), suri=('ngao', 'neck'), bayi=('ngao', 'neck'), gold=('ngao', 'neck'), yama=('katana', 'saddle'))
