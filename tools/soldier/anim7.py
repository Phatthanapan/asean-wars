"""ท่าเพิ่ม: เป่าลูกดอก ซัดหอก ขว้างหม้อไฟ ขวานด้ามยาว และคนขี่ม้า"""
import anim
from anim import *
def pipe():
    i = P_(BASE, hR=V(0, -.1, 0), G=(-.22, 1.02, .20), D=(.10, .95, .22), U=(.35, -.62, .70), l=.30, two=1, L=(.3, .9, .1), world=0, eR=(-.7, -.7, -.3), eL=(.7, -.7, -.2)); i2 = P_(i, h=V(-.02, -.02, 0), hR=V(0, .1, -.02), nR=V(0, -.25, 0), fR=V(-.16, .069, .03, 0, -.4), fL=V(.13, .069, -.02, 0, .25), G=(-.30, 1.10, .20), D=(-.05, 1, .05), two=0, L=(.345, .875, .09)); w = P_(i, G=(-.22, 1.00, .18), D=(.40, .78, .50))
    am = P_(i, world=1, h=V(0, -.05, 0), hR=V(.0, -.30, 0), sR=V(-.02, -.06, 0), cR=V(-.02, -.04, 0), nR=V(-.06, .38, 0), fR=V(-.13, .069, -.24, 0, -1.0), fL=V(.10, .069, .24, 0, -.05), G=(-.005, 1.545, .235), D=(.02, .10, 1), U=(0, 1, 0), l=.20, eR=(-.85, -.5, 0), eL=(.75, -.65, .1)); br = P_(am, cR=V(-.10, -.04, 0), nR=V(-.02, .38, 0)); bl = P_(am, cR=V(.07, -.04, 0), G=(-.005, 1.535, .25)); q = P_(am, world=0, nR=V(.25, .25, 0), G=(-.12, 1.22, .32), D=(.1, .75, .66), eR=(-.8, -.6, 0))
    L = [dict(G=(-.40, 1.30, .28), D=(.2, .9, .3), two=0, L=(.45, 1.35, .25)), dict(G=(-.55, 1.28, .08), D=(-.4, .9, .1), two=0, L=(.55, 1.30, .1)), dict(G=(-.58, 1.10, -.08), D=(-.25, .96, .02), U=(.9, .2, .1), two=0, L=(.56, 1.20, -.09))]
    return dict(idle=lambda t: breathe(i, t), walk=lambda t: jog(w, t), attack=lambda t: keys([(0, am), (.25, br), (.38, br), (.43, bl), (.56, am), (.70, q), (.82, q), (1, am)], t), die=lambda t: fall(i, L, t), idle2=lambda t: breathe(i2, t))
def throw(pot=0):
    """ซัดด้วยมือขวา มือซ้ายถือหอกสำรองหรือกาง"""
    E = dict(eR=(-.7, -.7, -.3), N=(.1, .05, 1), LU=(.05, 1, .10)) if not pot else dict(eR=(-.7, -.7, -.3), N=(.2, 0, 1)); C0 = dict(G=(-.27, 1.14, .20), D=(.05, .95, .30)) if not pot else dict(G=(-.19, 1.14, .30), D=(.1, .15, 1)); Lh = (.28, 1.02, .18) if not pot else (.16, 1.06, .30)
    i = P_(BASE, hR=V(0, -.12, 0), nR=V(0, .10, 0), L=Lh, wv=1, **C0, **E); i2 = P_(i, h=V(.03, -.02, 0), hR=V(0, .10, .04), nR=V(.02, -.2, 0), fR=V(-.18, .069, .05, 0, -.5), fL=V(.12, .069, -.05, 0, .2)); w = P_(i, G=(-.30, 1.12, .16), D=(.0, .62, .78)) if not pot else i
    fw = (0, .12, 1) if not pot else (0, .5, .85); up = P_(i, h=V(0, -.05, -.10), hR=V(-.06, -.62, 0), sR=V(-.08, -.18, 0), cR=V(-.10, -.22, 0), nR=V(.02, .90, 0), G=(-.34, 1.60, -.16), D=(.34, .22, .90), L=(.16, 1.38, .46), fR=V(-.14, .069, -.30, 0, -.8), fL=V(.12, .12, .28, -.15, .1), eR=(-.9, .1, -.3)); rl = P_(up, h=V(0, -.09, .14), hR=V(.12, .10, 0), sR=V(.10, .10, 0), cR=V(.12, .18, 0), nR=V(-.10, -.30, 0), G=(-.16, 1.66, .46), D=fw, L=(.34, 1.12, .12), fR=V(-.15, .11, -.34, .35, -.6), fL=V(.12, .069, .46, 0, .05), eR=(-.9, -.1, .1)); of = P_(rl, wv=0, G=(-.10, 1.50, .52)); dn = P_(of, h=V(0, -.10, .14), G=(.02, 1.10, .46), sR=V(.16, .18, 0), cR=V(.16, .22, 0)); gr = P_(i, wv=0); n1 = P_(i, wv=1)
    L = [dict(G=(-.50, 1.45, .15), D=(-.3, .8, .2), L=(.45, 1.35, .25)), dict(G=(-.60, 1.35, .05), D=(-.7, .6, .1), L=(.55, 1.25, .1)), dict(G=(-.62, 1.24, -.10), D=(-.72, .69, .0), L=(.52, 1.02, -.02))]
    return dict(idle=lambda t: breathe(i, t), walk=lambda t: jog(w, t), attack=lambda t: keys([(0, i), (.30, up), (.40, rl), (.43, of), (.52, dn), (.72, gr), (.80, n1), (1, i)], t), die=lambda t: fall(i, L, t), idle2=lambda t: breathe(i2, t, 1.3))
def axe():
    b = anim.clips('katana'); f = lambda g: lambda t: P_(g(t), l=-.34); i = P_(BASE, hR=V(0, .05, 0), nR=V(0, -.05, 0), fR=V(-.15, .069, -.02, 0, -.35), fL=V(.14, .069, .06, 0, .3), G=(-.34, 1.16, .20), D=(.0, 1, .05), s=.10, L=(.345, .875, .09), l=.3, two=0, eR=(-.7, -.7, -.3), eL=(.7, -.7, -.2)); w = P_(i, G=(-.22, 1.02, .16), D=(.34, .74, .58), s=0, l=-.30, two=1)
    return dict(idle=lambda t: breathe(i, t), walk=lambda t: jog(w, t), attack=f(b['attack']), die=b['die'], idle2=lambda t: breathe(P_(i, hR=V(0, -.15, 0), nR=V(0, .3, 0)), t))
EXTRA.update(pipe=pipe, jav=throw, pot=lambda: throw(1), axe=axe); SOLVE.update(pipe='gun', jav='sword', pot='sword', axe='katana')
# ---------- คนขี่ม้า: สะโพกอยู่กับที่ ม้าพาไปเอง  who = lance saber bow pistol lead ----------
def horse_ride(J, who, seat='horse'):
    hy = J['hips'][1]; a, b, c, pt, yw = dict(horse=(.315, -.66, .06, -.12, .18), camel=(.30, -.34, .52, .25, .10), deck=(.20, -.30, .46, .3, .2))[seat]; base = dict(h=V(0, 0, 0), hR=V(0, 0, 0), sR=V(.05, 0, 0), cR=V(.03, 0, 0), nR=V(-.06, 0, 0), fR=V(-a, hy+b, c, pt, -yw), fL=V(a, hy+b, c, pt, yw), kn=(.55, .30, 1.))
    sw = lambda p, t, k=1.: (lambda q, a: (q.update(sR=q['sR']+V(-.05*math.sin(a), 0, 0)*k, cR=q['cR']+V(.03*math.sin(a+.6), 0, 0)*k, nR=q['nR']+V(.03*math.sin(a+1), 0, 0)*k), q)[1])(P_(p), t*2*math.pi); R_ = dict(eR=(-.9, -.5, -.3), eL=(.85, -.6, .0))
    if who == 'lance':
        i = P_(base, G=(-.30, 1.06, .16), D=(.02, .93, .30), s=0, l=.3, two=0, L=(.10, 1.02, .34), LD=(.2, .2, 1), **R_); w = P_(i, G=(-.27, 1.10, .08), D=(.05, .30, .95), s=-.05); up = P_(w, sR=V(-.05, -.18, 0), cR=V(-.05, -.18, 0), nR=V(0, .30, 0), G=(-.30, 1.16, -.16), D=(.10, .06, 1)); md = P_(w, sR=V(.14, .12, 0), cR=V(.14, .12, 0), nR=V(-.20, -.18, 0), G=(-.18, 1.14, .42), D=(.02, -.12, 1)); dn = md
    elif who == 'pistol':
        i = P_(base, G=(-.26, 1.06, .26), D=(.10, .88, .45), L=(.14, 1.02, .34), N=(.1, 0, 1), LU=(.2, .2, 1), **R_); w = i; up = P_(i, cR=V(0, -.25, 0), nR=V(.02, .22, 0), G=(-.20, 1.42, .50), D=(.05, .02, 1), eR=(-.9, -.4, 0)); md = P_(up, G=(-.21, 1.50, .44), D=(.04, .30, 1)); dn = up
    elif who == 'zamb': # พลปืนหมุนบนอูฐ สองมือจับท้ายปืน
        i = P_(base, G=(-.09, 1.17, .30), D=(.2, .3, .9), L=(.09, 1.15, .28), N=(-.9, 0, .2), LU=(-.2, .3, .9), wv=0, ov=0, av=0, **R_); w = i; up = P_(i, sR=V(.10, 0, 0), cR=V(.08, 0, 0), nR=V(-.04, .06, 0)); md = P_(i, sR=V(-.08, 0, 0), cR=V(-.06, 0, 0)); dn = i
    elif who == 'bow':
        E = dict(dr=0, rl=0, av=1, world=0, eR=(-.9, -.25, -.4)); i = P_(base, L=(.26, 1.06, .34), Z=(-.10, .55, .85), U=(.10, .85, -.50), G=(-.05, 1.20, .12), **E); w = i; ns = P_(i, sR=V(0, -.35, 0), cR=V(0, -.40, 0), nR=V(0, .70, 0), L=(.45, 1.38, .42), Z=(.55, .05, .84), U=(0, 1, -.05), G=(-.16, 1.42, -.06), eR=(-.6, .15, -.8)); dw = P_(ns, dr=1); rl = P_(dw, rl=1, av=0, G=(-.22, 1.40, -.14)); lo = P_(ns, av=0)
    else:
        i = P_(base, G=(-.30, 1.08, .24), D=(.02, .90, .28), L=(.24, 1.08, .24), N=(.45, .05, .9), **R_); w = P_(i, G=(-.32, 1.12, .20), D=(-.05, .92, .10)); up = P_(i, sR=V(-.06, -.15, 0), cR=V(-.08, -.15, 0), nR=V(.04, .25, 0), G=(-.32, 1.62, .04), D=(-.15, .75, -.55), eR=(-.9, .1, 0)); md = P_(up, sR=V(.12, .1, 0), cR=V(.10, .05, 0), nR=V(-.10, 0, 0), G=(-.34, 1.44, .44), D=(-.20, .40, .90)); dn = P_(md, sR=V(.18, -.1, -.08), cR=V(.14, -.1, -.08), G=(-.40, 1.02, .36), D=(-.35, -.55, .76))
    def die(t): return lerp(i, P_(i, sR=V(.32, 0, .3), cR=V(.30, 0, .2), nR=V(.35, .2, .2)), float(sm(0, .7, t)))
    if who == 'bow': att = lambda t: keys([(0, i), (.14, ns), (.42, dw), (.50, dw), (.53, rl), (.64, rl), (.74, lo), (.92, P_(i, av=0)), (.97, i), (1, i)], t)
    elif who == 'pistol': att = lambda t: keys([(0, i), (.25, up), (.40, up), (.43, md), (.60, dn), (1, i)], t)
    else: att = lambda t: keys([(0, w), (.32, up), (.42, md), (.52, dn), (.62, dn), (1, w)], t)
    return dict(idle=lambda t: (lambda q: (q.update(h=V(0, 0, 0)), q)[1])(breathe(i, t, .8)), walk=lambda t: sw(w, t), attack=att, die=die)
# ---------- พลปืนใหญ่: เดินเข็น ยืนรอ จุดชนวน ล้ม  who = match (ถือไม้ชนวน) cover (ก้มปิดหู) ----------
def gun_crew(who, step=.80):
    b = P_(BASE, wv=0, ov=0, av=0, two=0, eR=(-.8, -.6, -.2), eL=(.8, -.6, -.2)); s = 1 if who == 'match' else -1
    i = P_(b, hR=V(0, .25*s, 0), nR=V(.05, .2*s, 0), G=(-.27, .88, .12), D=(0, .15, 1), L=(.27, .88, .12), N=(1, 0, .1), LU=(0, .15, 1)); pu = P_(b, G=(-.20, 1.12, .50), D=(.9, .2, .1), L=(.20, 1.12, .50), N=(0, 0, 1), LU=(-.9, .2, .1))
    if who == 'match': a = P_(i, h=V(0, -.10, .05), hR=V(.15, .5, 0), cR=V(.12, .15, 0), nR=V(-.1, 0, 0), G=(-.10, 1.16, .56), D=(.1, .9, .2), fR=V(-.16, .069, -.26, 0, -.3), fL=V(.14, .069, .28, 0, .5)); r = P_(a, h=V(0, -.06, -.08), hR=V(-.08, .5, 0), cR=V(-.10, .1, 0), nR=V(.05, .3, 0), G=(-.24, 1.20, .34))
    else: a = P_(i, h=V(0, -.20, 0), hR=V(.25, -.3, 0), sR=V(.15, 0, 0), cR=V(.15, 0, 0), nR=V(.10, 0, 0), G=(-.15, 1.53, .10), D=(0, .9, -.3), L=(.15, 1.53, .10), N=(1, 0, 0), LU=(0, .9, -.3), eR=(-.9, .1, .3), eL=(.9, .1, .3)); r = P_(a, h=V(0, -.26, -.03))
    def walk(t):
        q = jog(pu, t, .42)
        for S in 'RL': q['f'+S] = q['f'+S]*V(1, 1, step, 1, 1)
        return q
    L = [dict(G=(-.40, 1.30, .20), L=(.45, 1.35, .25)), dict(G=(-.55, 1.28, .05), L=(.55, 1.28, .1)), dict(G=(-.58, 1.15, -.08), L=(.56, 1.15, -.09))]
    return dict(idle=lambda t: breathe(i, t), walk=walk, attack=lambda t: keys([(0, a), (.40, a), (.44, r), (.56, r), (.72, i), (.90, i), (1, a)], t), die=lambda t: fall(i, L, t))
def bake_crew(J, who): C_ = gun_crew(who); return flipq(np.array([[solve(J, C_[c](f/FR if c != 'die' else f/(FR-1)), 'sword') for f in range(FR)] for c in ('idle', 'walk', 'attack', 'die')]))
def bake_horse(J, who, string=None, seat='horse'):
    C_ = horse_ride(J, who, seat); k = {'lance': 'spear', 'bow': 'bow'}.get(who, 'sword'); return flipq(np.array([[solve(J, C_[c](f/FR if c != 'die' else f/(FR-1)), k, string) for f in range(FR)] for c in ('idle', 'walk', 'attack', 'die')]))
