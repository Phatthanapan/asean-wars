"""ท่านั่งของวีรบุรุษบนพาหนะ เงื้อที่ .32 ฟันลงที่ .50 ตรงกับพาหนะ"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'soldier'))
from anim import *
def seat(J, k):
    hy = J['hips'][1]; a, b, c, pt, yw, kn = dict(neck=(.40, -.60, .06, .30, .35, (.75, .35, 1.)), saddle=(.34, -.70, .10, -.05, .25, (.55, .10, 1.)))[k]
    return dict(h=V(0, 0, 0), hR=V(0, 0, 0), sR=V(.02, 0, 0), cR=V(.0, 0, 0), nR=V(-.02, 0, 0), fR=V(-a, hy+b, c, pt, -yw), fL=V(a, hy+b, c, pt, yw), kn=kn)
def clips_(J, who, k):
    B = seat(J, k); i = P_(B, G=(-.34, .98, .22), D=(-.10, .97, .14), s=0, l=.40, two=0, L=(.24, .88, .27), LD=(.9, .1, .35), eR=(-.9, -.5, -.3), eL=(.85, -.5, -.1), nR=V(-.02, .10, 0))
    up = P_(i, sR=V(-.08, -.15, 0), cR=V(-.10, -.20, 0), nR=V(.05, .30, 0), G=(-.24, 1.48, .06), D=(-.10, .90, -.42), two=1, eR=(-.9, .1, 0)); md = P_(up, sR=V(.08, .05, 0), cR=V(.08, .05, 0), nR=V(-.05, -.05, 0), G=(-.16, 1.36, .40), D=(-.08, .55, .83)); dn = P_(md, sR=V(.12, -.15, .08), cR=V(.10, -.10, .06), nR=V(-.10, -.05, 0), G=(-.36, 1.24, .36), D=(-.62, -.10, .78))
    def sw(p, t, k=1.): q = P_(p); a = t*2*math.pi; q['hR'] = q['hR']+V(.03*math.sin(2*a), 0, -.03*math.sin(a))*k; q['sR'] = q['sR']+V(-.025*math.sin(2*a), 0, .04*math.sin(a))*k; q['nR'] = q['nR']+V(0, .05*math.sin(a), .0)*k; return q
    def idle(t): q = sw(breathe(i, t, .8), t, .2); q['h'] = V(0, 0, 0); return q
    return dict(idle=idle, walk=lambda t: sw(i, t), attack=lambda t: keys([(0, i), (.32, up), (.42, md), (.50, dn), (.66, dn), (1, i)], t), die=lambda t: lerp(i, P_(i, sR=V(.32, 0, .2), cR=V(.30, 0, .1), nR=V(.35, .2, .2)), float(sm(0, .7, t))))
KIND = dict(ngao='spear', katana='katana')
def bake(J, kind): C_ = clips_(J, *kind); return flipq(np.array([[solve(J, C_[c](f/FR if c != 'die' else f/(FR-1)), 'spear') for f in range(FR)] for c in ('idle', 'walk', 'attack', 'die')]))
