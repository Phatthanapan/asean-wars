"""หงสาวดี ละแวก ล้านช้าง อย่างละ 5 แบบ กับคนหน้าและแม่ทัพบนหลังช้าง
ที่มา: เสื้อนวมพม่า (taikpon) และหมวกทองราชองครักษ์สมัยบุเรงนองจากบทความ Royal Burmese Army ของวิกิพีเดีย ชายเขมรหลังเมืองพระนครนุ่งจงกระเบนถลกถึงต้นขา ผมยาว ไม่สวมเสื้อ
จากบทความ Khmer traditional clothing ส่วนรายละเอียดทรงโล่ สีผ้า ลายสัก ศิราภรณ์ และชุดพรางของล้านช้างแต่งขึ้นให้แยกฝ่ายออก"""
from kit_sea import *
HI = dict(ky=.74, grow=.12)
def port(elite=True, hat=morion):
    m = Man(muscle=.62, weight=.50, age=.28, H=1.72, face=CAUC); m.skin = 'middleage_caucasian_male'; m.jong(ky=m.J['shR'][1]+.03, mat='puff', bag=.075, hem=.006); m.shirt(sleeve=1.78, mat='doublet', hy=m.J['hips'][1]-.02, off=(.008, .010)); m.sash(tail=False); breastplate(m); boots(m); ruff(m); m.hair(); m.eyes(); hat(m); musket(m); scabbard(m, L=.80, r=.014, mat='leather', c=(.215, .965, .05), d=(.10, -.62, -.78)); return m
# หงสาวดี: มวยผมโพกผ้า สักขา เสื้อนวม
def h_sword():
    m = Man(muscle=.78, weight=.42, age=.12); m.tat = 1; m.jong(**HI); m.sash(); m.kraben(); m.hair(); topknot(m); turban(m); m.eyes(); daab(m); shield(m); scabbard(m, mat='woodsaya'); return m
def h_spear():
    m = Man(muscle=.62, weight=.46, age=.30); m.tat = 1; m.jong(**HI); m.shirt(sleeve=1.62, mat='quilt'); m.sash(); m.hair(); topknot(m); turban(m); m.eyes(); spear(m); scabbard(m, L=.42, mat='woodsaya'); return m
def h_bow():
    m = Man(muscle=.72, weight=.38, age=.05); m.tat = 1; m.jong(**HI); crossband(m, both=False); m.sash(); m.hair(); topknot(m); turban(m, 'team'); m.eyes(); bow(m); quiver(m); return m
def h_gun():
    m = Man(muscle=.58, weight=.44, age=.22); m.tat = 1; m.jong(**HI); m.shirt(sleeve=.80, mat='shirt'); m.sash(); m.hair(); topknot(m); turban(m, 'team', 'back'); m.eyes(); musket(m); bandolier(m); return m
def h_war():
    m = Man(muscle=.70, weight=.46, age=.25); m.jong(); m.shirt(sleeve=1.62, mat='quilt'); m.sash(); m.hair(); topknot(m); turban(m); m.eyes(); ngao(m); return m
def h_lord():
    m = Man(muscle=.66, weight=.56, age=.42); m.jong(mat='jonggold'); m.shirt(sleeve=1.70, mat='brocade'); m.sash(); collar(m); m.hair(); m.eyes(); helm(m, plume=True); ngao(m, L=2.35); scabbard(m, L=.66); return m
# ละแวก: เปลือยอกคาดผ้าไขว้ มวยผม โล่ยาว
def k_sword():
    m = Man(muscle=.82, weight=.40, age=.12, face={'head/head-square': .3}); m.jong(ky=.60, mat='jong'); crossband(m); m.sash(); m.kraben(); m.armcloth(); m.hair(); topknot(m, .070); m.headband(mat='brass'); m.eyes(); daab(m); tallshield(m); return m
def k_spear():
    m = Man(muscle=.70, weight=.44, age=.30); m.jong(ky=.60); m.shirt(sleeve=.14, mat='vest', neck=.100, opening=.030, off=(.014, .016)); m.sash(); m.kraben(); m.hair(); topknot(m, .070); m.headband(); m.eyes(); spear(m); scabbard(m, L=.42, mat='woodsaya'); return m
def k_bow():
    m = Man(muscle=.72, weight=.36, age=.05); m.jong(ky=.60); crossband(m); m.sash(); m.armcloth(); m.hair(); topknot(m, .070); m.headband(); m.eyes(); bow(m); quiver(m); return m
def k_gun():
    m = Man(muscle=.58, weight=.44, age=.22); m.jong(ky=.60); m.shirt(sleeve=.45, mat='shirt'); m.sash(); m.hair(); turban(m, 'krama', 'back', cap=True); m.eyes(); musket(m); bandolier(m); return m
def k_war():
    m = Man(muscle=.76, weight=.44, age=.25); m.jong(); crossband(m); m.sash(); m.armcloth(mat='brass'); m.hair(); topknot(m, .070); m.headband(mat='brass'); m.eyes(); ngao(m); return m
def k_lord():
    m = Man(muscle=.72, weight=.56, age=.42); m.jong(mat='jonggold'); m.shirt(sleeve=.60, mat='brocade'); m.sash(); collar(m); m.hair(); m.eyes(); crownhat(m); ngao(m, L=2.35); scabbard(m, L=.66); return m
# ล้านช้าง: เสื้อหม้อห้อม โพกผ้า สักขาลาย
def l_sword():
    m = Man(muscle=.74, weight=.42, age=.12); m.tat = 1; m.jong(**HI); m.shirt(sleeve=.14, mat='indigo', neck=.100, opening=.030, off=(.014, .016)); m.sash(); m.hair(); turban(m, 'team', 'side', cap=True); m.eyes(); daab(m); shield(m); scabbard(m, mat='woodsaya'); return m
def l_spear():
    m = Man(muscle=.62, weight=.46, age=.35); m.tat = 1; m.jong(**HI); m.shirt(sleeve=.72, mat='indigo'); m.sash(); m.hair(); turban(m, 'team', 'side', cap=True); m.eyes(); spear(m); scabbard(m, L=.42, mat='woodsaya'); return m
def l_bow():
    m = Man(muscle=.72, weight=.36, age=.05); m.tat = 2; m.jong(**HI); m.sash(); m.armcloth(); m.hair(); turban(m, 'team', 'back'); m.eyes(); bow(m); quiver(m); scabbard(m, L=.42, mat='woodsaya'); return m
def l_gun():
    m = Man(muscle=.58, weight=.44, age=.22); m.jong(); m.shirt(sleeve=.72, mat='indigo'); m.sash(); m.hair(); turban(m, 'cotton', 'side', cap=True); m.eyes(); musket(m); bandolier(m); return m
def l_elite():
    m = Man(muscle=.66, weight=.38, age=.10); m.tat = 1; m.jong(ky=.60); m.shirt(sleeve=.72, mat='moss'); m.sash(tail=False); m.hair(); turban(m, 'moss', 'back', cap=True); leaves(m); m.eyes(); crossbow(m); quiver(m); scabbard(m, L=.42, mat='woodsaya'); return m
def l_war():
    m = Man(muscle=.70, weight=.44, age=.25); m.tat = 1; m.jong(**HI); m.shirt(sleeve=.50, mat='quilt'); m.sash(); m.hair(); turban(m, 'team', 'side', cap=True); m.eyes(); ngao(m); return m
def l_lord():
    m = Man(muscle=.64, weight=.56, age=.42); m.jong(mat='jonggold'); m.shirt(sleeve=1.70, mat='brocade'); m.sash(); collar(m); m.hair(); turban(m, 'cotton', 'none', cap=True); m.headband(mat='brass'); m.eyes(); ngao(m, L=2.35); scabbard(m, L=.66); return m
MEN = {}
for f, d in dict(hongsa=dict(sword=h_sword, spear=h_spear, bow=h_bow, gun=h_gun, elite=port, ewar=h_war, elord=h_lord), lovek=dict(sword=k_sword, spear=k_spear, bow=k_bow, gun=k_gun, elite=port, ewar=k_war, elord=k_lord), lanxang=dict(sword=l_sword, spear=l_spear, bow=l_bow, gun=l_gun, elite=l_elite, ewar=l_war, elord=l_lord)).items():
    for u, fn in d.items(): MEN[f'{f}_{u}'] = fn
KINDS = dict(hongsa_elite='gun', lovek_elite='gun', lanxang_elite='gun')
