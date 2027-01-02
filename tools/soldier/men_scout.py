"""หน่วยแมวเซาและหน่วยเทียบเท่า 20 อาณาจักร: เสื้อผ้าสีหม่นไม่มีเกราะ มีดสั้น ย่อตัวเดิน
ทรงผม ผ้าโพก และทรงเสื้อตามทหารของอาณาจักรนั้นในเกม ไม่พบภาพหรือบันทึกชุดของหน่วยสอดแนมโดยตรง (เย่ปู้โซวและชิโนบิมีบันทึกว่าปลอมตัวเป็นชาวบ้านหรือคนเลี้ยงสัตว์) สีชุดจึงแต่งขึ้น
สีฝ่ายอยู่ที่ผ้าโพกหรือผ้าคาดเอวเท่านั้น"""
from kit_east import *
import kit7 as k7; from men7 import AR, MK, VI, OT, ES, SO, MA, ank, salvar
from anim import *; import anim
HI = dict(ky=.74, grow=.12)
DIM = (.25, .24, .21); EARTH = (.36, .29, .20); SLATE = (.20, .22, .26)
def dirk(m, L=.30, w=.019, curve=.02, sheath=True):
    """มีดสั้นแทงประชิด กับฝักที่เอว"""
    sabre(m, L=L, w=w, curve=curve, belly=.2, hl=.11, tipk=.3, guard=.022)
    if sheath: scabbard(m, L=L+.04, r=.0155, mat='woodsaya', c=(.175, .985, .07), d=(.10, -.72, -.55))
def rope(m):
    """เชือกปีนกำแพงขดสะพายไหล่"""
    crossband(m, 'cord', w=.020, both=False)
def bag(m, mat='leather'): k7.satchel(m, mat, n=0) if 0 else m.put('pouch', box((-.185, .93, .035), (.030, .055, .060), axang((0, 1, 0), -.25), .3), mat, bone='hips', lod=(40, 20, 10), imp=.6)
MEN = {}
def mk(f): 
    def d(fn): MEN[('ay' if f == 'ayut' else f)+'_scout'] = fn; return fn
    return d
def man(mus=.70, wt=.34, age=.15, H=1.66, skin=None, f=None):
    m = Man(muscle=mus, weight=wt, age=age, H=H, **({'face': f} if f else {}))
    if skin: m.skin = skin
    return m
@mk('ayut')
def _(): m = man(.74, .34, .12); m.tat = 1; m.jong(**HI, mat='brown'); m.shirt(sleeve=.14, mat='moss', neck=.100, opening=.030, off=(.014, .016)); m.sash(mat='brown', tail=False); rope(m); m.armcloth(); m.hair(); turban(m, 'team', 'back', cap=True); m.eyes(); dirk(m, .34, .022, .03); bag(m); return m
@mk('hongsa')
def _(): m = man(.72, .36, .2); m.tat = 1; m.jong(**HI, mat='brown'); m.shirt(sleeve=.72, mat='black'); m.sash(mat='brown', tail=False); rope(m); m.hair(); topknot(m); turban(m, 'team'); m.eyes(); dirk(m, .34, .022, .04); bag(m); return m
@mk('lovek')
def _(): m = man(.78, .34, .15); m.jong(ky=.66, mat='black', grow=.12); rope(m); m.sash(mat='krama', tail=True); m.armcloth(); m.hair(); turban(m, 'krama', 'back', cap=True); m.eyes(); dirk(m, .36, .024, .05); bag(m); return m
@mk('lanxang')
def _(): m = man(.66, .34, .1); m.tat = 1; m.jong(**HI, mat='moss'); m.shirt(sleeve=.72, mat='brown'); m.sash(tail=False); m.hair(); turban(m, 'moss', 'back', cap=True); leaves(m); m.eyes(); dirk(m, .34, .022, .03); bag(m); return m
@mk('lanna')
def _(): m = man(.74, .34, .18); m.tat = 1; m.jong(**HI, mat='black'); m.shirt(sleeve=.14, mat='moss', neck=.100, opening=.030, off=(.014, .016)); m.sash(tail=False); rope(m); m.hair(); turban(m, 'indigo', 'side', cap=True); m.eyes(); dirk(m, .38, .022, .03); return m
@mk('viet')
def _(): m = man(.66, .34, .1); m.jong(ky=.50, mat='brown', bag=.030, grow=.12); tunic(m, EARTH, sleeve=1.5); m.sash(tail=False); rope(m); m.hair(); topknot(m, .045); turban(m, 'team', 'back'); m.eyes(); dirk(m); bag(m); return m
@mk('aceh')
def _(): m = man(.70, .36, .2); m.jong(ky=.40, mat='black', bag=.030, grow=.12); tunic(m, DIM); skirt(m, (.16, .13, .12), hy=.68, flare=.05, plaid=1); m.sash(tail=False); m.hair(); turban(m, 'team', 'side', cap=True); m.eyes(); dirk(m, .30, .020, -.02); kris(m); return m
@mk('ming')
def _(): m = man(.70, .38, .25, 1.70); m.jong(ky=.34, mat='hakama', bag=.040, hem=.008); robe(m, DIM, att=(0, 0, 0), hy=.62, flare=.070); m.sash(tail=False); boots(m, top=.26, mat='lacquer'); rope(m); m.hair(); felt(m, brim=.135, c=(.20, .17, .13), crown=.10, tassel=None); m.eyes(); dirk(m, .40, .022, .05); bag(m); return m
@mk('japan')
def _(): m = man(.68, .34, .18, 1.62); m.jong(ky=m.J['shR'][1]-.10, mat='hakama', bag=.030, hem=.010); m.shirt(sleeve=1.10, mat='kimono', hy=m.J['hips'][1]-.02, off=(.008, .010)); m.sash(tail=False); rope(m); m.hair(); turban(m, 'indigo', 'back', cap=True); m.eyes(); dirk(m, .36, .0165, .02); bag(m); return m
@mk('joseon')
def _(): m = man(.68, .36, .2, 1.69); m.jong(ky=.34, mat='brown', bag=.045, hem=.008); robe(m, EARTH, att=(0, 0, 0), hy=.66, flare=.065); m.sash(tail=False); boots(m, top=.24, mat='leather'); m.hair(); topknot(m, .05); m.headband(); rope(m); m.eyes(); dirk(m, .36, .019, .02); bag(m); return m
@mk('mughal')
def _(): m = man(.68, .34, .2, 1.70, 'middleage_asian_male'); m.dark = .80; m.jong(ky=.24, mat='brown', bag=.026, hem=.006, grow=.10); tunic(m, EARTH, hy=m.J['hips'][1]-.16); m.sash(tail=False); boots(m, top=.11); rope(m); m.hair(); turban2(m, c=(.84, .80, .77)); m.eyes(); dirk(m, .30, .024, .06); bag(m); return m
@mk('mataram')
def _(): m = man(.74, .34, .15, 1.64); m.jong(ky=.56, mat='black', bag=.030, grow=.12); tunic(m, (.13, .12, .13), sleeve=.80); skirt(m, (.66, .55, .38), 'batik', hy=.70, flare=.05); m.sash(tail=False); kris(m); m.hair(); turban(m, 'batik', 'back', cap=True); m.eyes(); dirk(m, .32, .018, .0, sheath=False); return m
@mk('portu')
def _(): m = man(.64, .38, .22, 1.70, 'middleage_caucasian_male', CAUC); m.jong(ky=.40, mat='brown', bag=.040, hem=.010); m.shirt(sleeve=1.78, mat='olive', hy=m.J['hips'][1]-.06, off=(.008, .010)); m.sash(tail=False); boots(m); rope(m); m.hair(); felt(m, brim=.150, c=(.16, .12, .10), crown=.11, tassel=None); m.eyes(); dirk(m, .34, .014, 0); bag(m); return m
@mk('arakan')
def _(): m = AR(.72, .34, .15); m.jong(mat='indigo'); m.shirt(sleeve=.5, mat='brown'); m.sash(tail=False); rope(m); m.hair(); m.turban('turbant', n=3, fat=.015, cap='hair', h=.055, tilt=.26); m.eyes(); dirk(m, .34, .022, .03); bag(m); return m
@mk('makas')
def _(): m = MK(.74, .32, .1, 1.64); m.jong(ky=ank(m)+.14, mat='black', bag=.03); m.skirt(m.J['shR'][1]+.24, 'check', flare=.05); m.sash(tail=False); rope(m); m.armcloth(); m.hair(); m.destar(); m.eyes(); dirk(m, .30, .020, 0); return m
@mk('vijaya')
def _(): m = VI(.74, .34, .15); m.dhoti('brown'); rope(m); m.sash(tail=False); m.armcloth(); m.hair(); m.turban('turbant', n=3, fat=.016, cap='hair', h=.055); m.beard(0); m.eyes(); dirk(m, .30, .026, .02); bag(m); return m
@mk('otto')
def _(): m = OT(.68, .38, .2, 1.70); salvar(m, 'brown'); m.shoes(.14, 'boot'); m.shirt(sleeve=1.78, mat='olive', hy=m.J['hips'][1]-.12); m.sash(tail=False); rope(m); m.hair(); m.turban('turbant', n=3, fat=.018, cap='black', h=.06); m.beard(0); m.eyes(); dirk(m, .34, .022, .07); bag(m); return m
@mk('spain')
def _(): m = ES(.66, .38, .22, 1.70, hose=(.20, .16, .12)); m.jong(ky=m.J['shR'][1]+.02, mat='brown', bag=.045, hem=.012); m.shoes(.30, 'boot', off=.012); m.shirt(sleeve=1.78, mat='black', hy=m.J['hips'][1]-.06); m.sash(tail=False); rope(m); m.hair(); m.beard(0); m.turban('brown', n=1, fat=.020, cap='brown', h=.085, tilt=.10, tail=False); m.eyes(); dirk(m, .34, .014, 0); bag(m); return m
@mk('songhai')
def _(): m = SO(.76, .34, .12, 1.73); m.jong(ky=m.J['shR'][1]-.06, mat='indigo', bag=.05); m.shirt(sleeve=.20, mat='brown', hy=m.J['hips'][1]-.10, off=(.016, .020)); m.sash(tail=False); rope(m); m.hair(top=.006); m.turban('turbant', n=4, fat=.017, cap='indigo', h=.07); m.eyes(); dirk(m, .32, .022, 0); bag(m); return m
@mk('mamluk')
def _(): m = MA(.68, .36, .2, 1.70); salvar(m, 'black'); m.shoes(.14, 'boot'); m.robe(m.J['shR'][1]+.16, sleeve=1.78, mat='brown'); m.sash(tail=False); rope(m); m.hair(); m.turban('turbant', n=4, fat=.018, cap='black', h=.06); m.beard(1); m.eyes(); dirk(m, .32, .022, .05); bag(m); return m
KINDS = {n: 'scout' for n in MEN}
# ---------- ท่าย่อง: ตัวต่ำ เข่างอ มีดชิดตัว ----------
def sneak():
    low = dict(G=(-.24, 1.02, .30), D=(.45, .10, .88), L=(.27, 1.05, .32), N=(.2, 0, 1), eR=(-.8, -.6, -.2), eL=(.8, -.6, -.1))
    i = P_(BASE, h=V(0, -.40, -.04), hR=V(.26, -.12, 0), sR=V(.20, 0, 0), cR=V(.14, 0, 0), nR=V(-.50, .12, 0), fR=V(-.16, .125, -.30, .62, -.25), fL=V(.15, .069, .22, 0, .18), **low)      # หมอบเข่าเกือบติดพื้น
    i2 = P_(i, h=V(.01, -.38, -.03), hR=V(.22, .12, 0), nR=V(-.46, -.45, 0), G=(-.27, .98, .24), L=(.10, 1.36, .36))                                   # ป้องตามอง
    w = P_(BASE, sR=V(.10, 0, 0), nR=V(-.20, 0, 0), **{**low, 'G': (-.27, 1.00, .22)})
    def walk(t):
        q = jog(w, t, .62); q['h'] = q['h']+V(0, -.155, -.02)
        for s in 'RL': f = q['f'+s]; q['f'+s] = V(f[0]*1.12, .069+(f[1]-.069)*.72, f[2], f[3]*.8, f[4])
        return q
    def idle2(t): a = math.sin(t*2*math.pi); q = breathe(i2, t); q['nR'] = q['nR']+V(0, .45+.45*a, 0); return q
    rd = P_(i, h=V(0, -.20, -.06), hR=V(.10, -.45, 0), sR=V(.12, -.1, 0), nR=V(-.15, .5, 0), G=(-.36, 1.08, -.02), D=(.10, .12, 1)); st = P_(rd, h=V(0, -.19, .16), hR=V(.18, .25, 0), sR=V(.14, .15, 0), cR=V(.12, .2, 0), nR=V(-.25, -.35, 0), fL=V(.13, .069, .46, 0, .05), G=(-.06, 1.20, .60), D=(.05, .18, 1), L=(.34, 1.05, .02))
    L = [dict(G=(-.46, 1.40, .18), D=(-.3, .8, .2), L=(.45, 1.35, .25)), dict(G=(-.60, 1.32, .05), D=(-.7, .6, .1), L=(.55, 1.25, .1)), dict(G=(-.62, 1.24, -.08), D=(-.72, .69, .0), L=(.55, 1.12, -.06))]
    return dict(idle=lambda t: breathe(i, t), walk=walk, attack=lambda t: keys([(0, rd), (.28, P_(rd, h=V(0, -.20, -.10))), (.42, st), (.56, st), (1, i)], t), die=lambda t: fall(P_(BASE, **low), L, t), idle2=idle2)
anim.EXTRA['scout'] = sneak; anim.SOLVE['scout'] = 'sword'
