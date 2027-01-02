"""ท่าคนในเรือและคนขับเกวียน เติมท้าย s_<ชุด>.json ที่มีอยู่โดยไม่ต้องปั้นใหม่: python boat.py ../../site/assets [ชุด ...]
<f>_bgun (mus เล็งปืน, match จุดชนวน, cover ปิดหู, steer ถือหางเสือ, drive ขับเกวียน)  <f>_bcap (cap ชี้ดาบ)  <f>_brow (rowR rowL พาย)
ต้องรันซ้ำทุกครั้งที่ export.py สร้าง s_<ชุด>.json ใหม่"""
import sys, os, json, base64; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import anim, anim7; from anim import *
K = 1.12   # ขนาดคนเทียบเรือ ต้องตรงกับ BK ใน soldier3d.js
Rx, Rz = lambda a: axang(X, a), lambda a: axang(Z_, a); lean = lambda p, a: P_(p, sR=p['sR']+V(a*.6, 0, 0), cR=p['cR']+V(a*.4, 0, 0), nR=p['nR']-V(a*.7, 0, 0))
DIE = [dict(G=(-.40, 1.30, .20), L=(.45, 1.35, .25)), dict(G=(-.55, 1.28, .05), L=(.55, 1.28, .1)), dict(G=(-.58, 1.15, -.08), L=(.56, 1.15, -.09))]
def row(J, sd):
    """มือสองข้างตามด้ามพายซึ่งหมุนในโมเดลเรือ (boat ใน units3d.js) จุดหมุนอยู่ราวสะโพก"""
    hp = J['hips']; top, low = V(.14*sd, .52, .36), V(.42*sd, .09, .32); u0 = unit(top-low)
    def at(r, u, ln):
        Q = Rx(r)@Rz(u*sd); pv = V(0, -.01, 0); a, b = (hp+(Q@(q-pv)+pv)/K for q in (top, low)); d = Q@u0; f = Q@V(0, 0, 1); R, L = (b, a) if sd < 0 else (a, b)
        p = P_(BASE, world=1, h=V(0, 0, 0), hR=V(0, 0, 0), sR=V(.10, 0, 0), cR=V(.06, 0, 0), nR=V(-.04, 0, 0), fR=V(-.16, hp[1]-.24, .50, -.1, -.1), fL=V(.16, hp[1]-.24, .50, -.1, .1), kn=(.25, 1., .3), G=R, D=d, L=L, LU=d, N=f, wv=0, ov=0, av=0, eR=(-.9, -.5, -.3), eL=(.9, -.5, -.3)); return lean(p, ln)
    S = lambda t: math.sin(t*2*math.pi); C = lambda t: math.cos(t*2*math.pi)
    return dict(idle=lambda t: at(-.05+.42*.06*S(t), .26+.3*.06*max(0, C(t)), .02*S(t)), walk=lambda t: at(-.05+.42*S(t), .3*max(0, C(t)), .08+.20*S(t)), attack=lambda t: at(-.05, .26, .12), die=lambda t: at(-.05+.42*.4*S(t), .3+.12*max(0, C(t)), .5*t))
def stand(J, who):
    if who == 'mus': c = anim.clips('gun'); a = c['attack']; return dict(idle=lambda t: breathe(a(0), t, .5), walk=lambda t: breathe(a(0), t, .5), attack=a, die=c['die'])
    if who in ('match', 'cover'): c = anim7.gun_crew(who); return {**c, 'walk': c['idle']}
    b = P_(BASE, two=0, eR=(-.8, -.6, -.2), eL=(.8, -.6, -.2))
    if who == 'cap':
        b = P_(b, hR=V(0, -.15, 0), ov=0, N=(1, 0, .1), LU=(0, .15, 1), L=(.27, .95, .10)); i = P_(b, G=(-.30, 1.10, .26), D=(.0, .80, .60)); w = P_(b, G=(-.24, 1.48, .42), D=(.05, .35, .94), nR=V(0, .1, 0)); up = P_(b, G=(-.30, 1.74, .10), D=(.05, .99, -.05), nR=V(-.1, .1, 0)); fw = P_(b, G=(-.22, 1.42, .50), D=(.05, .02, 1), sR=V(.10, .1, 0))
        return dict(idle=lambda t: breathe(i, t), walk=lambda t: breathe(w, t), attack=lambda t: keys([(0, up), (.34, up), (.44, fw), (.72, fw), (1, up)], t), die=lambda t: fall(i, DIE, t))
    if who == 'steer':   # ด้ามหางเสือตรึงกับเรือ จึงใช้พิกัดโลก
        q = lambda k: V(-.10, 1.20, .30)*(1-k)+V(-.55, .30, -.9)*k; d = unit(q(0)-q(1)); i = P_(b, world=1, h=V(0, 0, 0), hR=V(.03, -.10, 0), G=q(.16)/K, D=d, L=q(.02)/K, LU=d, N=(-.5, .0, .8), wv=0, ov=0, av=0, sR=V(.10, 0, 0), nR=V(0, .1, 0)); return {**{c: (lambda t: P_(i, nR=V(.015*math.sin(t*2*math.pi), .1+.16*math.sin(t*2*math.pi+.7), 0))) for c in ('idle', 'walk', 'attack')}, 'die': lambda t: fall(P_(i, world=0), DIE, t)}
    hy = J['hips'][1]; i = P_(b, h=V(0, 0, 0), hR=V(-.06, 0, 0), sR=V(.12, 0, 0), cR=V(.10, 0, 0), nR=V(-.10, 0, 0), fR=V(-.15, hy-.40, .44, .25, -.15), fL=V(.15, hy-.38, .46, .25, .15), kn=(.25, .6, 1.), G=(-.11, 1.08, .36), D=(.35, .1, .93), L=(.11, 1.08, .36), N=(-.9, 0, .2), LU=(-.35, .1, .93), wv=0, ov=0, av=0)   # ขับเกวียน สองมือถือเชือก
    st = lambda p, t: (lambda q: (q.update(h=V(0, 0, 0)), q)[1])(breathe(p, t, .8)); return dict(idle=lambda t: st(i, t), walk=lambda t: P_(st(i, t), sR=V(.12+.03*math.sin(t*4*math.pi), 0, .02*math.sin(t*2*math.pi)), G=V(-.11, 1.08+.015*math.sin(t*4*math.pi), .36), L=V(.11, 1.08+.015*math.sin(t*4*math.pi+.5), .36)), attack=lambda t: st(i, t), die=lambda t: lean(i, .8*float(sm(0, .7, t))))
def bake_boat(J, who):
    C_ = row(J, -1 if who == 'rowR' else 1) if who[:3] == 'row' else stand(J, who); return flipq(np.array([[solve(J, C_[c](f/FR if c != 'die' else f/(FR-1)), 'gun' if who == 'mus' else 'sword') for f in range(FR)] for c in ('idle', 'walk', 'attack', 'die')]))
ROWS = {'ay', 'hongsa', 'lovek', 'lanxang', 'lanna', 'viet', 'aceh', 'ming', 'japan', 'mughal', 'mataram'}   # เรือที่เห็นฝีพาย
ALL = [*ROWS, 'joseon', 'portu', 'arakan', 'makas', 'vijaya', 'otto', 'spain', 'songhai', 'mamluk']
def joints(n):   # ข้อต่อมาจากรูปร่างคนเท่านั้น ไม่ต้องจำลองผ้า
    import kit, men
    class Got(Exception): pass
    I = kit.Man.__init__
    def grab(s, **k): from core import body; e = Got(); e.J = body(**k)['J']; raise e
    kit.Man.__init__ = grab
    try: men.MEN[n]()
    except Got as e: return e.J
    finally: kit.Man.__init__ = I
def main(dst, pks):
    for pk in pks:
        p = f'{dst}/s_{pk}.json'; M = json.load(open(p)); B = bytearray(base64.b64decode(M.pop('_b'))); old = [k for k in M if k.rsplit('_', 1)[1] in ('bgun', 'bcap', 'brow', 'bfer')]
        if old: del B[min(M[k]['anim'] for k in old):]; [M.pop(k) for k in old]
        cap = f'{pk}_rlord' if f'{pk}_rlord' in M else f'{pk}_sword'; J8 = [(f'{pk}_bgun', f'{pk}_gun', ('mus', 'match', 'cover', 'steer', 'drive')), (f'{pk}_bcap', cap, ('cap',))]
        if pk in ROWS: J8.append((f'{pk}_brow', f'{pk}_sword', ('rowR', 'rowL')))
        if pk == 'arakan': J8.append(('arakan_bfer', 'arakan_elite', ('mus', 'match', 'cover')))   # เรือกัลเลยะไข่ใช้พลปืนเฟรินจี
        for n, src, sets in J8:
            J = joints(src); h = next((M[k]['hip'] for k in M if (M[k].get('of') == src or k == src) and 'hip' in M[k]), None); assert h is None or np.abs(np.array(h)-J['hips']).max() < 1e-4, (src, h, J['hips'])
            q = np.concatenate([bake_boat(J, s) for s in sets]); q[..., :4] *= 32767; q[..., 4:] *= 8192
            while len(B) % 4: B.append(0)
            M[n] = dict(nb=len(BN), anim=len(B), clips=4, sets={s: i for i, s in enumerate(sets)}, hip=[float(x) for x in J['hips']], of=src); B.extend(np.clip(np.round(q), -32767, 32767).astype(np.int16).tobytes())
        M['_b'] = base64.b64encode(bytes(B)).decode(); json.dump(M, open(p, 'w'), separators=(',', ':')); print(pk, cap, os.path.getsize(p)//1024, 'KB', flush=True)
if __name__ == '__main__': main(sys.argv[1], sys.argv[2:] or ALL)
