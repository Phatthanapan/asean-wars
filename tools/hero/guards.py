"""ทหารองครักษ์ของวีรบุรุษ คนละชุดให้เข้ากับนาย เท้าเปล่าต่างจากนาย เดินประจำเท้าช้างหรือข้างม้า (ชุดแต่งขึ้นใหม่ ไม่มีหลักฐานร่วมสมัยยืนยัน)"""
from heroes import *; import heroes
def base(m, sl=1.62, arm='scale', R1=.155, shoes=False):
    cloth(m, sl); m.sash(tail=True); m.armour(mat=arm); m.collar(R1=R1); m.belt(w=.018); m.ring('fa', 'ha', .84, .030, 'fa', lift=.008); m.ring('sh', 'ft', .78, .020, 'sh', lift=.006); shoes and m.shoes()
def helm(m, mat='hat', spike=.10, nape=None, pet=20, tier=0):
    """หมวกโดมลงรัก ปีกแคบขลิบทอง ยอดแหลม"""
    e, o = m.head_o(.040, -.097); R = axang((1, 0, 0), -.08); m.dome([(.150, -.016), (.152, -.010), (.136, -.002), (.122, .010), (.119, .040), (.110, .074), (.093, .102), (.066, .124), (.034, .136), (1e-4, .140)], o, R, mat=mat, lod=(700, 240, 90))
    G_ = [lathe([(.150, -.020), (.156, -.016), (.155, -.008), (.149, -.006)], 48, o, R), lathe([(.121, .008), (.128, .011), (.127, .024), (.120, .028)], 44, o, R), lathe([(.040, .130), (.048, .136), (.044, .146), (.026, .152), (.022, .162), (.028, .170), (.018, .180), (.009, .190+spike*.4), (1e-4, .190+spike)], 18, o, R)]+m.petals(o, R, .122, .024, .032, pet, w=.0095, out=.004, tip=-.006)
    for k in range(tier): r, y = ((.113, .074), (.072, .119))[k]; G_ += m.petals(o, R, r, y, .026, 16-4*k, w=.0085, out=.003, tip=-.008)
    for x in np.linspace(0, 2*math.pi, 6, endpoint=False): d = V(math.sin(x), 0, math.cos(x)); G_.append(tube([o+R@(d*a+V(0, b, 0)) for a, b in ((.1215, .030), (.1125, .074), (.0955, .102), (.0685, .124), (.040, .136))], .0028, 5))
    m.put('hatgold', join(*G_), 'gold', bone='head', lod=(1900, 480, 110), imp=.9); m.put('hatin', disc([(1e-4, .10), (.09, .06), (.120, .0), (.150, -.016)], 32, o, R), 'redlac', bone='head', lod=(120, 40, 14), imp=.4)
    if nape:
        P = np.zeros((7, 25, 3)); uv = np.zeros((7, 25, 2))
        for i in range(7):
            for j in range(25): t = i/6; x = math.pi+(j/24-.5)*2.7; P[i, j] = o+R@V(math.sin(x)*(.124+.030*t**1.5), -.004-.115*t, math.cos(x)*(.124+.034*t**1.5)); uv[i, j] = ((j/24-.5)*.34, t*.12)
        m.put('nape', bl.subdiv(*grid(P, uv)), nape, bone='head', lod=(360, 120, 40), two=1, imp=1.); m.rims('nape', .0042, lod=(400, 110, 30))
def g_nare():
    """ตำรวจหลวงประจำเท้าช้าง เสื้อแดงเกราะดำทอง หมวกลงรักแดง ดาบและโล่"""
    m = Hero(muscle=.78, weight=.46, age=.16, ideal=.7, H=1.72, face={'head/head-square': .3}); m.pal = dict(tunic='red', hjong='maroon', scale='black', collar='red', hat=(.26, .022, .020)); base(m); m.hair(); m.eyes(); helm(m); daab(m); shield(m); m.swap(rim='gold', boss='gold'); scabbard(m, L=.62, mat='redlac'); return m
def g_suri():
    """องครักษ์หญิง เสื้อน้ำเงินเกราะมุก มวยผมรัดเกี้ยวทอง ถือหอก"""
    m = Hero(sex='female', muscle=.50, weight=.42, age=.06, ideal=.9, H=1.63, face={'head/head-oval': .4, 'eyes/l-eye-scale-incr': .25, 'eyes/r-eye-scale-incr': .25, 'chin/chin-width-decr': .4, 'nose/nose-scale-horiz-decr': .3, 'mouth/mouth-lowerlip-volume-incr': .25}); m.skin = 'young_asian_female'; m.pal = dict(tunic='blue', hjong='navy', scale='pearl', collar='blue', browk=.85); base(m); m.hair(top=.008); m.eyes()
    m.headband(); e, o = m.head_o(.062, -.100); R = axang((1, 0, 0), -.20); c = o+R@V(0, .052, -.040); Q = R@axang((1, 0, 0), -.30); m.put('bun', lathe([(.030, -.020), (.048, .006), (.054, .030), (.045, .055), (.026, .070), (1e-4, .075)], 26, c, Q), 'hair', bone='head', lod=(240, 80, 30), imp=1.1)
    m.put('circ', join(lathe([(.044, .000), (.057, .004), (.059, .014), (.047, .019)], 30, c, Q), *m.petals(c, Q, .054, .012, .030, 14, w=.0085, out=.006, tip=.002), tube([c+Q@V(-.090, .034, 0), c+Q@V(.090, .034, 0)], [.004, .004], 7), *[lathe([(1e-4, -.008), (.008, 0), (1e-4, .012)], 10, c+Q@V(sg*.092, .034, 0), Q@axang((0, 0, 1), -sg*math.pi/2)) for sg in (-1, 1)]), 'gold', bone='head', lod=(900, 260, 70), imp=1.)
    spear(m, L=2.35); m.swap(shaft='shaft', socket='gold'); scabbard(m, L=.52, mat='redlac'); return m
def g_bayi():
    """ทหารรักษาพระองค์หงสาวดี เกราะน้ำตาลทอง เสื้อเขียว หมวกยอดมีแผ่นคลุมคอ ดาบสองมือ"""
    m = Hero(muscle=.84, weight=.47, age=.28, ideal=.7, H=1.73, face={'head/head-square': .4}); m.skin = 'middleage_asian_male'; m.pal = dict(tunic='dgreen', hjong='umber', scale='umber', collar='dgreen', mous=.9, hat=(.022, .085, .055)); base(m, R1=.165); m.hair(); m.eyes(); helm(m, spike=.15, nape='scale'); daab(m); [p.update(v=p['v']*V(1, 1, 1.22)) for p in m.parts if p['name'] in ('blade', 'hilt')]; [p.update(v=np.where(p['v'][:, 2:] > 0, p['v']+V(0, 0, .030), p['v']-V(0, 0, .035))) for p in m.parts if p['name'] == 'collar' and p['mat'] == 'brass']; scabbard(m, L=.78, mat='redlac'); return m
def g_gold():
    """องครักษ์ชุดทอง เกราะเกล็ดทองทั้งตัว ถือของ้าว"""
    m = Hero(muscle=.74, weight=.47, age=.20, ideal=.8, H=1.74, face={'head/head-oval': .3}); m.pal = dict(tunic='maroon', hjong='maroon', scale='gold', collar='honey'); base(m, R1=.170); m.hair(); m.eyes(); helm(m, mat='gilt', spike=.20, nape='scale', tier=2); kit.ngao(m, L=2.30, back=.90); m.swap(shaft='shaft', socket='gold'); scabbard(m, L=.60, mat='redlac'); return m
def g_yama():
    """ซามูไรติดตาม เกราะลงรักร้อยเชือกแดง หมวกไม่มีจันทร์เสี้ยว"""
    m = Hero(muscle=.72, weight=.48, age=.24, ideal=.6, H=1.68, face={'head/head-square': .2}); m.pal = dict(tunic='navy', hjong='black', lace='red', collar='red', legs=(.020, .022, .034)); m.jong(mat='hjong', bag=.028, hem=.018); m.shirt(sleeve=1.62, mat='tunic', neck=.082); m.parts[-1]['cuff'] = np.linalg.norm(m.J['faL']-m.J['uaL'])*1.62; m.sash(tail=False); m.armour(mat='lace'); m.parts[[p['name'] for p in m.parts].index('dou')]['row'] = .050; m.collar(R1=.140); m.kusazuri(); m.sode(); m.ring('fa', 'ha', .72, .060, 'fa', lift=.007, mat='black'); m.ring('sh', 'ft', .50, .100, 'sh', lift=.010, mat='black'); m.ring('sh', 'ft', .22, .012, 'sh', lift=.012); m.hair(); m.eyes(); m.kabuto(); m.parts = [p for p in m.parts if p['name'] not in ('crest',)]; katana(m); m.swap(tsuba='gold', hilt='tsuka'); scabbard(m, L=.72, r=.0165, c=(.215, .965, .07), d=(.06, -.30, -.95)); m.swap(saya='redlac'); return m
def g_kayut():
    """มหาดเล็กรักษาพระองค์ เสื้องาช้าง เกราะทอง หมวกทองยอดแหลม ดาบและโล่แดงทอง"""
    m = Hero(muscle=.78, weight=.46, age=.18, ideal=.8, H=1.73, face={'head/head-square': .2}); m.pal = dict(tunic='ivory', hjong='red', scale='gold', collar='red'); base(m, R1=.165); m.hair(); m.eyes(); helm(m, mat='gilt', spike=.16, nape='scale', tier=1); daab(m); shield(m); m.swap(rim='gold', boss='gold'); scabbard(m, L=.62, mat='redlac'); return m
GUARD = dict(g_nare=g_nare, g_suri=g_suri, g_bayi=g_bayi, g_gold=g_gold, g_yama=g_yama, g_kayut=g_kayut)
KIND = dict(g_nare='sword', g_suri='spear', g_bayi='katana', g_gold='spear', g_yama='katana', g_kayut='sword')   # ท่าทางจาก tools/soldier/anim.py
heroes.HERO.update(GUARD)
