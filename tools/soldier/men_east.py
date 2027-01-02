"""ล้านนา ไดเวียด อาเจะฮ์ หมิง ญี่ปุ่น โชซอน โมกุล มาตารัม โปรตุเกส
หลักฐานชุดของทหารเลวหลายแห่งมีน้อย รูปทรงหลักตามโมเดลเดิมของเกม สีและลวดลายแต่งขึ้นให้แยกฝ่ายออก"""
from kit_east import *; from kit7 import macew
from men_sea import HI
W_ = (.84, .80, .77); CO = (.74, .70, .62); BK = (.11, .10, .11); 
MEN, KINDS = {}, {}
def mk(n, kind=None):
    def d(fn): MEN[n] = fn; kind and KINDS.update({n: kind}); return fn
    return d
def base(mus=.66, wt=.44, age=.2, H=1.70, skin=None, **face):
    m = Man(muscle=mus, weight=wt, age=age, H=H, **({'face': face['f']} if 'f' in face else {}))
    if skin: m.skin = skin
    return m
# ---------- ล้านนา: เสื้อหม้อห้อม โพกผ้าขาว สักขาลาย ----------
def lanna(top=None, hat='cloth', **k):
    m = base(**k); m.tat = 1; m.jong(**HI)
    if top == 'vest': m.shirt(sleeve=.14, mat='vest', neck=.100, opening=.030, off=(.014, .016))
    elif top: m.shirt(sleeve=.72, mat=top)
    m.sash(); m.hair(); (turban(m, 'cotton', 'side', cap=True) if hat == 'cloth' else m.kub() if hat == 'kub' else None); m.eyes(); return m
@mk('lanna_sword')
def _(): m = lanna('vest', mus=.76); daab(m); shield(m); scabbard(m, mat='woodsaya'); return m
@mk('lanna_spear')
def _(): m = lanna('indigo', 'kub', age=.35); pike(m, 2.6, .95); return m
@mk('lanna_bow')
def _(): m = lanna('vest', wt=.36, age=.05); bow(m); quiver(m); return m
@mk('lanna_gun')
def _(): m = lanna('indigo', 'kub', mus=.58); musket(m); bandolier(m); return m
@mk('lanna_elite', 'sword')
def _():
    m = base(mus=.82, wt=.38, age=.15); m.tat = 2; m.jong(**HI); m.sash(tail=False); m.hair(); turban(m, 'team', 'back', cap=True); m.eyes(); daab(m); n = len(m.parts); daab(m, 'off')
    for p in m.parts[n:]: p['v'] = np.stack([p['v'][:, 0], p['v'][:, 2], -p['v'][:, 1]], 1)   # ดาบมือซ้าย ตั้งตามแกน y
    return m
@mk('lanna_ewar')
def _(): m = lanna('quilt'); ngao(m); return m
@mk('lanna_elord')
def _(): m = base(mus=.62, wt=.56, age=.42); m.jong(mat='jonggold'); m.shirt(sleeve=1.70, mat='brocade'); m.sash(); collar(m); m.hair(); turban(m, 'cotton', 'side', cap=True); m.headband(mat='brass'); m.eyes(); ngao(m, L=2.35); return m
# ---------- ไดเวียด: เสื้อป้ายข้าง เท้าเปล่า หมวกกรวย ----------
def viet(hat=non, c=W_, hy=.62, **k):
    m = base(**k); m.jong(ky=.50, mat='jong', bag=.030, grow=.12); robe(m, c, hy=hy, flare=.085, trim=(.80, .58, .22)); m.sash(tail=False); m.hair(); hat(m); m.eyes(); return m
vturb = lambda m: (topknot(m, .045), turban(m, 'team', 'back'))
@mk('viet_sword')
def _(): m = viet(mus=.72); sabre(m, L=.66, w=.024, curve=.03); shield(m); scabbard(m, L=.64, mat='lacquer'); return m
@mk('viet_spear')
def _(): m = viet(age=.35); pike(m, 2.6, .95); return m
@mk('viet_bow')
def _(): m = viet(vturb, age=.05, wt=.36); bow(m); quiver(m); return m
@mk('viet_gun')
def _(): m = viet(mus=.56); musket(m); bandolier(m); return m
@mk('viet_elite', 'gun')
def _(): m = viet(vturb, c=(.56, .10, .07), mus=.72); m.parts[[p['name'] for p in m.parts].index('shirt')]['att'] = (0, 0, 0); pauldrons(m); musket(m); bandolier(m); scabbard(m, L=.60, mat='lacquer'); return m
@mk('viet_ewar')
def _(): m = viet(); glaive(m); return m
@mk('viet_elord')
def _(): m = base(mus=.62, wt=.56, age=.42); m.jong(ky=.50); robe(m, W_, hy=.56, trim=(.80, .58, .22), lattice=1); m.sash(); pauldrons(m, 'brass', att=None); m.hair(); helm(m, plume=True); m.eyes(); glaive(m); return m
# ---------- อาเจะฮ์: ผ้าโพกใหญ่ เสื้อแขนยาว โสร่งสั้นทับกางเกง ----------
def aceh(c=W_, att=T_, tall=0, **k):
    m = base(**k); m.jong(ky=.40, mat='jong', bag=.030, grow=.12); tunic(m, c, att); skirt(m, (.30, .13, .08), hy=.66, flare=.055, plaid=1); m.sash(); turban2(m, tall=tall); m.hair(); m.eyes(); return m
@mk('aceh_sword')
def _(): m = aceh(mus=.74); sabre(m, L=.60, w=.030, curve=-.05, belly=.5); shield(m); kris(m); return m
@mk('aceh_spear')
def _(): m = aceh(CO, (0, 0, 0), age=.35); pike(m, 2.6, .95); kris(m); return m
@mk('aceh_bow')
def _(): m = aceh(age=.05, wt=.36); bow(m); quiver(m); return m
@mk('aceh_gun')
def _(): m = aceh(CO, (0, 0, 0), mus=.56); musket(m); bandolier(m); return m
@mk('aceh_elite', 'gun')
def _():
    m = base(mus=.66, wt=.48, age=.28, H=1.72, f=CAUC, skin='middleage_caucasian_male'); m.jong(ky=.34, mat='jong', bag=.060); robe(m, (.46, .07, .05), att=(0, 0, 0), hy=.60, trim=(.80, .58, .22)); m.sash(); boots(m); m.hair(); y, z = eye(m); o = V(0, y+.036, z-.095); m.put('hatgold', lathe([(.108, -.008), (.114, -.002), (.113, .040), (.106, .045)], 40, o), 'brass', bone='head', lod=(120, 48, 20))
    m.put('hat', tube([o+V(0, .02, 0), o+V(0, .10, -.01), o+V(0, .17, -.04), o+V(0, .15, -.13), o+V(0, .02, -.175), o+V(0, -.14, -.175)], [.104, .100, .085, .080, .085, .075], 18, sub=4, flat=.95), 'linen', bone='head', lod=(420, 150, 54)); m.eyes(); musket(m); bandolier(m); scabbard(m, L=.66, mat='leather'); return m
@mk('aceh_ewar')
def _(): m = aceh(mus=.70); pike(m, 2.4, .9); return m
@mk('aceh_elord')
def _(): m = base(mus=.62, wt=.56, age=.42); m.jong(ky=.40, mat='jonggold'); m.shirt(sleeve=1.70, mat='brocade'); skirt(m, (.46, .07, .05), hy=.62, flare=.06, lattice=1); m.sash(); collar(m); turban2(m, c=(.84, .82, .76), att=(0, 0, 0), jewel=True); m.hair(); m.eyes(); pike(m, 2.4, .9); return m
# ---------- หมิง: หมวกเหล็กพู่แดง เกราะผ้าหมุด รองเท้าผ้า ----------
def ming(arm=True, hat='helm', **k):
    m = base(**k); m.jong(ky=.34, mat='hakama', bag=.040, hem=.008); robe(m, W_, hy=.56 if arm else .50, flare=.085, trim=(.80, .58, .22), stud=arm); m.sash(tail=False)
    if arm: pauldrons(m)
    boots(m, top=.30, mat='lacquer'); m.hair(); (flap(m), helm(m, 'steelhat', spike=.06, plume=True)) if hat == 'helm' else felt(m, tassel='red'); m.eyes(); return m
@mk('ming_sword')
def _(): m = ming(mus=.72); sabre(m, L=.70, w=.022, curve=.06); disk(m, R=.36, dome=.10, boss='rattan'); return m
@mk('ming_spear')
def _(): m = ming(age=.35); pike(m, 3.1, 1.1); return m
@mk('ming_bow')
def _(): m = ming(False, 'felt', age=.05); recurve(m); quiver(m); return m
@mk('ming_gun')
def _(): m = ming(False, 'felt', mus=.56); musket(m); bandolier(m); return m
@mk('ming_elite', 'spear')
def _(): m = ming(mus=.78); langxian(m); return m
# ---------- ญี่ปุ่น: เกราะลงรัก ----------
def japan(hat='jin', top=(.84, .82, .78), **k):
    m = base(**{**dict(H=1.67), **k}); m.jong(ky=m.J['shR'][1]-.085, mat='hakama', bag=.050, hem=.020); m.shirt(sleeve=1.02, mat='kimono', hy=m.J['hips'][1]-.02, off=(.008, .010)); m.sash(tail=False); cuirass(m); m.hair(); m.eyes(); (jingasa(m) if hat == 'jin' else kabuto(m, hat == 'horn')); m.armoured = 1; return m
@mk('japan_sword', 'katana')
def _(): m = japan('kab', mus=.70); sode(m); katana(m); scabbard(m, L=.72, r=.0165, c=(.215, .965, .07), d=(.06, -.30, -.95)); return m
@mk('japan_spear')
def _(): m = japan(age=.35); sashimono(m); pike(m, 3.3, 1.2, tass=False); return m
@mk('japan_bow')
def _(): m = japan(age=.05); longbow(m); quiver(m); return m
@mk('japan_gun')
def _(): m = japan(); sashimono(m); musket(m); return m
@mk('japan_elite', 'spear')
def _(): m = japan('horn', mus=.76); sode(m); sashimono(m, 1.1, .16); glaive(m, 2.3, .95); scabbard(m, L=.72, r=.0165, c=(.215, .965, .07), d=(.06, -.30, -.95)); return m
@mk('japan_elegun', 'gun')
def _(): m = japan('kab', mus=.84, wt=.56); sode(m); handcannon(m); return m
# ---------- โชซอน: เสื้อขาวแขนยาว เสื้อกั๊กสี หมวกสักหลาดดำ ----------
def joseon(arm=False, **k):
    m = base(**k); m.jong(ky=.34, mat='linen', bag=.045, hem=.008); robe(m, W_, hy=.56, flare=.085, trim=(.84, .82, .78) if not arm else (.80, .58, .22), sleevec=None if arm else (.80, .78, .73), stud=arm); m.sash(tail=not arm)
    if arm: pauldrons(m)
    boots(m, top=.26, mat='lacquer'); m.hair(); (flap(m), helm(m, 'lacq', spike=.10, plume=True)) if arm else felt(m, brim=.19, crown=.12); m.eyes(); return m
@mk('joseon_sword')
def _(): m = joseon(True, mus=.72); sabre(m, L=.68, w=.019, curve=.05); disk(m, R=.30, c=(.36, .07, .05)); return m
@mk('joseon_spear')
def _(): m = joseon(age=.35); pike(m, 3.0, 1.05); return m
@mk('joseon_bow')
def _(): m = joseon(age=.05); recurve(m, .54); quiver(m); return m
@mk('joseon_gun')
def _(): m = joseon(mus=.56); musket(m); bandolier(m); return m
@mk('joseon_elite', 'bow')
def _(): m = joseon(True, mus=.72); recurve(m, .58); quiver(m); scabbard(m, L=.66, mat='lacquer'); return m
# ---------- โมกุล: เสื้อจามา ผ้าโพก โล่ดาล ----------
def mughal(c=W_, att=T_, mail=False, **k):
    m = base(**{**dict(skin='middleage_asian_male', H=1.71), **k}); m.dark = .80; m.jong(ky=.20, mat='linen', bag=.022, hem=.006, grow=.10); robe(m, c, att=att, hy=.50, flare=.125, trim=(.80, .58, .22), mail=mail); m.sash(); boots(m, top=.11); m.hair(); turban2(m, *(((.84, .82, .76), (0, 0, 0)) if att == T_ else ())); m.eyes(); return m
@mk('mughal_sword')
def _(): m = mughal(mus=.72); sabre(m, L=.72, w=.022, curve=.15); disk(m, R=.25, c=(.10, .08, .07), knobs=4); return m
@mk('mughal_spear')
def _(): m = mughal((.42, .42, .43), (.6, 0, 0), mail=True, age=.35); pike(m, 2.7, .95); return m
@mk('mughal_bow')
def _(): m = mughal(age=.05); recurve(m); quiver(m); return m
@mk('mughal_gun')
def _(): m = mughal(CO, (0, 0, 0)); musket(m); bandolier(m); return m
@mk('mughal_ewar')
def _(): m = mughal(mus=.70); pike(m, 2.5, .9); return m
@mk('mughal_elord')
def _(): m = base(mus=.62, wt=.56, age=.42, skin='middleage_asian_male'); m.dark = .84; m.jong(ky=.20, mat='linen', bag=.022, hem=.006, grow=.10); robe(m, W_, hy=.50, flare=.125, trim=(.80, .58, .22), lattice=1); m.sash(); collar(m); boots(m, top=.11); m.hair(); turban2(m, (.84, .82, .76), (0, 0, 0), jewel=True); m.eyes(); pike(m, 2.5, .9); return m
# ---------- มาตารัม: ผ้าบาติก กริชเหน็บหลัง ----------
def java(top=None, hat='iket', **k):
    m = base(**k); m.jong(ky=.56, mat='jong', bag=.030, grow=.12)
    if top == 'vest': m.shirt(sleeve=.14, mat='vest', neck=.100, opening=.030, off=(.014, .016))
    elif top: tunic(m, top, sleeve=.80)
    skirt(m, (.66, .55, .38), 'batik', hy=.58, flare=.065); m.sash(); kris(m); m.hair(); (turban(m, 'batik', 'back', cap=True) if hat == 'iket' else kuluk(m)); m.eyes(); return m
@mk('mataram_sword')
def _(): m = java('vest', mus=.74); sabre(m, L=.54, w=.032, curve=.04, belly=.5); shield(m); return m
@mk('mataram_spear')
def _(): m = java(None, mus=.74, age=.3); m.armcloth(); pike(m, 3.5, 1.2); return m
@mk('mataram_bow')
def _(): m = java('vest', age=.05); bow(m); quiver(m); return m
@mk('mataram_gun')
def _(): m = java(BK, mus=.72, wt=.40, age=.12); musket(m); bandolier(m); return m
@mk('mataram_elite', 'sword')
def _(): m = java(None, 'kuluk', mus=.84, wt=.36); crossband(m, both=False); m.armcloth('brass'); sabre(m, L=.50, w=.026, curve=.02, belly=.3); disk(m, R=.20, c=(.36, .07, .05)); return m
@mk('mataram_ewar')
def _(): m = java('vest', mus=.76, wt=.40, age=.3); pike(m, 2.5, .9); return m
@mk('mataram_elord')
def _(): m = base(mus=.62, wt=.56, age=.42); m.jong(ky=.56, mat='jonggold'); skirt(m, (.66, .55, .38), 'batik', hy=.50, flare=.075); m.sash(); collar(m); m.armcloth('brass'); kris(m); m.hair(); kuluk(m, c=(.80, .78, .73)); m.eyes(); pike(m, 2.5, .9); return m
# ---------- โปรตุเกส ----------
def portu(steel=False, hat=morion, **k):
    m = base(**{**dict(mus=.64, wt=.48, H=1.73, f=CAUC, skin='middleage_caucasian_male'), **k}); m.jong(ky=m.J['shR'][1]+.03, mat='puff', bag=.080, hem=.006); m.shirt(sleeve=1.78, mat='doublet', hy=m.J['hips'][1]-.02, off=(.008, .010)); m.sash(tail=False); steel and breastplate(m); boots(m); ruff(m); m.hair(); hat(m); m.eyes(); return m
phat = lambda m: felt(m, brim=.185, c=(.16, .12, .10), crown=.115, tassel=None)
@mk('portu_sword')
def _(): m = portu(mus=.72); rapier(m); disk(m, R=.28, mat='steelhat', rim='iron', boss='iron'); return m
@mk('portu_spear')
def _(): m = portu(True, age=.35); pike(m, 3.9, 1.35, tass=False); return m
@mk('portu_bow', 'gun')
def _(): m = portu(hat=phat, age=.05); crossbow(m); quiver(m); return m
@mk('portu_gun')
def _(): m = portu(hat=phat); musket(m); bandolier(m); return m
@mk('portu_elite', 'sword')
def _(): m = portu(True, mus=.74); pauldrons(m, 'steelhat', att=None); skirt(m, (.5, .5, .5), 'steelhat', hy=.72, flare=.06, att=(.9, 0, 0)); rapier(m); disk(m, R=.32, mat='steelhat', rim='brass', boss='brass'); return m
@mk('portu_elephant', 'katana')
def _(): m = portu(True, mus=.84, wt=.54); montante(m); return m
# ---------- คนขี่ม้าที่มีชุดของตัวเอง: แม่ทัพ ทหารม้าหนัก ----------
@mk('ming_rlord')
def _(): m = base(mus=.66, wt=.54, age=.42); m.jong(ky=.34, mat='hakama', bag=.040, hem=.008); robe(m, W_, hy=.52, flare=.085, trim=(.80, .58, .22), lattice=1); m.sash(tail=False); pauldrons(m, 'brass', att=None); boots(m, top=.34, mat='lacquer'); m.hair(); flap(m); helm(m, 'brass', spike=.09, plume=True); m.eyes(); sabre(m, L=.76, w=.024, curve=.07); scabbard(m, L=.70, mat='lacquer'); return m
@mk('japan_rlord')
def _(): m = japan('horn', mus=.72, wt=.52, age=.40); sode(m); katana(m); scabbard(m, L=.72, r=.0165, c=(.215, .965, .07), d=(.06, -.30, -.95)); return m
@mk('joseon_rheavy')
def _(): m = joseon(True, mus=.74, age=.3); pike(m, 2.9, 1.05); return m
@mk('joseon_rlord')
def _(): m = base(mus=.66, wt=.54, age=.42); m.jong(ky=.34, mat='linen', bag=.045, hem=.008); robe(m, W_, hy=.54, flare=.085, trim=(.80, .58, .22), lattice=1); m.sash(tail=False); pauldrons(m, 'brass', att=None); boots(m, top=.30, mat='lacquer'); m.hair(); flap(m); helm(m, 'lacq', spike=.14, plume=True); m.eyes(); sabre(m, L=.72, w=.021, curve=.06); scabbard(m, L=.66, mat='lacquer'); return m
@mk('mughal_relite')
def _(): m = mughal((.42, .42, .43), (.5, 0, 0), mail=True, mus=.76, wt=.50, age=.32); macew(m); disk(m, R=.25, c=(.10, .08, .07), knobs=4); return m
@mk('portu_rlord')
def _(): m = portu(True, mus=.70, wt=.54); pauldrons(m, 'steelhat', att=None); crossband(m, 'team', w=.045, both=False); rapier(m); return m
H_ = lambda n, who, src=None, seat='horse': (n, src or n, {'h': ('h', who, seat)})
def riders(f, gun='gun'): return [H_(f'{f}_rhorse', 'lance', f'{f}_spear'), (f'{f}_ccrew', f'{f}_{gun}', dict(match=('crew', 'match'), cover=('crew', 'cover')))]   # ทหารม้าใช้ตัวพลหอก พลปืนใหญ่ใช้ตัวพลปืน เพิ่มแค่ท่า
RIDERS = {f: riders(f) for f in ('ay', 'hongsa', 'lovek', 'lanxang', 'lanna', 'viet', 'aceh', 'ming', 'japan', 'joseon', 'mughal', 'mataram', 'portu')}
for _f in ('ming', 'japan', 'joseon', 'portu'): RIDERS[_f].append(H_(_f+'_rlord', 'saber'))
RIDERS['joseon'].append(H_('joseon_rheavy', 'lance')); RIDERS['mughal'] += [H_('mughal_relite', 'saber'), H_('mughal_rcamel', 'zamb', 'mughal_gun', 'camel')]
