"""พาหนะของวีรบุรุษ และสีของแต่ละคน"""
import gear, beast
def ele():
    m = gear.Mount(); m.beast(); m.saddle(); m.head(); m.harness(); m.seat(); m.flags(y=4.75, h=.80, w=.56)
    for p in m.parts: p['ex'] = 7 if p['name'] in ('flag', 'pole', 'finial') else 0
    return m.parts
MOUNT = dict(mt_ele=ele)
PAL = dict(nare=dict(saddle='red', headcloth='red', strap='maroon', tassel='red'))
ANIM = dict(mt_ele=beast.solve)
SEAT = dict(mt_ele='body')
POSE = dict(nare=('ngao', 'neck'))
