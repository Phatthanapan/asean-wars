"""ชุดและอาวุธของหงสาวดี ละแวก ล้านช้าง และทหารโปรตุเกส"""
from kit import *; import bpy
CAUC = {'macrodetails/asian-male-young': -1, 'macrodetails/caucasian-male-young': 1}
def eye(m): e = m.b['eyes']['helper-l-eye'][0]; return e[1], e[2]
def topknot(m, tall=.055, back=-.10):
    """มวยผมกลางกระหม่อม"""
    y, z = eye(m); c = V(0, y+.125, z+back); m.put('knot2', join(tube([c, c+V(0, .018, -.004), c+V(0, tall*.6, -.008), c+V(0, tall, -.010), c+V(0, tall+.012, -.010)], [.020, .026, .036, .026, .006], 12, sub=3), tube([c+V(0, .010, -.003), c+V(0, .022, -.005)], [.030, .030], 12)), 'hair', bone='head', lod=(170, 60, 20))
def turban(m, mat='cotton', knot='side', h=.070, cap=False):
    """ผ้าโพกศีรษะ พันหลายทบ"""
    y, z = eye(m); m.band('turban', y+.020, y+.020+h, .030, mat, tilt=.12, fold=.0045, nf=3, bones='head', imp=1.2, lod=(420, 150, 60), xz=.215, res=.006)
    if cap: m.put('turbancap', disc([(.100, .0), (.088, .030), (.055, .050), (.02, .058), (1e-4, .060)], 24, (0, y+.070, z-.095), axang((1, 0, 0), -.10)), mat, bone='head', lod=(90, 36, 14), imp=.6)
    if knot == 'side': q = V(.088, y+.060, z-.06); m.put('turbanend', join(tube([q, q+V(.030, .030, .0), q+V(.045, .075, -.01), q+V(.040, .110, -.02)], [.012, .020, .022, .004], 8, flat=.4, up=(0, 0, 1), sub=3), tube([q, q+V(.035, .005, -.01), q+V(.06, -.02, -.03)], [.012, .018, .005], 8, flat=.4, up=(0, 0, 1), sub=3)), mat, bone='head', lod=(130, 46, 14))
    elif knot == 'back': q = V(0, y+.040, z-.205); m.put('turbanend', join(tube([q, q+V(.02, -.05, -.025), q+V(.03, -.13, -.025)], [.012, .024, .016], 8, flat=.35, up=(0, 0, 1), sub=3), tube([q, q+V(-.02, -.04, -.02), q+V(-.035, -.10, -.02)], [.012, .022, .014], 8, flat=.35, up=(0, 0, 1), sub=3)), mat, bone='head', lod=(120, 44, 14))
def crossband(m, mat='team', w=.030, both=True):
    """ผ้าคาดอกไขว้ แนบตามลำตัว"""
    src = m.sg[0] if hasattr(m, 'sg') else m.B.P[(m.isarm(m.B.P) < .5) | ((m.arm(m.B.P) < .22) & (m.B.P[:, 1] > m.J['uaL'][1]-.10))]; t = cKDTree(src); c = V(0, 1.17, -.005)
    for k, sg in enumerate((1, -1) if both else (1,)):
        P = []
        for a in np.linspace(0, 2*math.pi, 48, endpoint=False):
            dirn = unit(V(sg*.72, .69, 0))*math.cos(a)+V(0, 0, 1)*math.sin(a); s_ = np.linspace(.04, .42, 60); dd = t.query(c+dirn*s_[:, None])[0]; q = np.where(dd < .016)[0]; P.append(c+dirn*(s_[q.max()] if len(q) else .2))
        P = np.array(P)
        for _ in range(3): P = .5*P+.25*(np.roll(P, 1, 0)+np.roll(P, -1, 0))
        P += unit(P-c)*(.012+.004*k); Q = np.concatenate([P, P[:1]]); N = unit(Q-c); T = unit(np.gradient(Q, axis=0)); S = np.cross(N, T); G = np.stack([Q-S*w, Q-S*w*.8+N*.006, Q+N*.003, Q+S*w*.8+N*.006, Q+S*w], 1); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]; uv = np.stack([np.repeat(np.array([[0, .01, .03, .05, .06]]), len(Q), 0), np.repeat(L[:, None], 5, 1)], -1); g = grid(G, uv); n = np.cross(g[0][g[1][0, 1]]-g[0][g[1][0, 0]], g[0][g[1][0, 2]]-g[0][g[1][0, 0]])
        if n@N[0] < 0: g = (g[0], g[1][:, ::-1], g[2][:, ::-1])
        m.put(f'cross{k}', g, mat, smooth=3, lod=(190, 80, 36), imp=.8)
def collar(m, mat='brass'):
    """กรองคอแผ่นโลหะ"""
    y = m.J['uaL'][1]; B = m.B; keep = lambda p: (np.hypot(p[:, 0]*.9, p[:, 2]-.010) < .135) & (np.hypot(p[:, 0]*.9, p[:, 2]-.010) > .070) & (p[:, 1] > y-.12) & (p[:, 1] < y+.085) & (m.isarm(p) < .5)
    v, f = shell(B, (-.20, y-.16, -.20), (.20, y+.14, .22), lambda P: .016+0*P[:, 0], keep, res=.008, smooth=5); o = bl.mesh('k', v, f); bl.unwrap(o, frontback(v, f)); g = bl.get(o); bpy.data.objects.remove(o); m.put('collar', g, mat, lod=(300, 110, 44), smooth=10)
def tallshield(m, w=.25, h=.47):
    """โล่ยาวโค้ง ขอบทอง"""
    a = np.linspace(-1, 1, 11); b = np.linspace(-1, 1, 13); P = lambda off: np.array([[(x*w*(1-.10*abs(y)**3), y*h, .075-.085*x*x-.02*y*y+off) for x in a] for y in b]); uv = np.stack(np.meshgrid(a*w, b*h), -1)
    m.put('shield', grid(P(0), uv), 'tallshield', bone='off', lod=(220, 90, 40), w=w, h=h); m.put('shieldback', grid(P(-.012), uv, flip=True), 'rattanback', bone='off', lod=(110, 50, 24), imp=.4)
    Q = P(-.006); E = [Q[0, i] for i in range(11)]+[Q[j, -1] for j in range(1, 13)]+[Q[-1, i] for i in range(9, -1, -1)]+[Q[j, 0] for j in range(11, -1, -1)]; m.put('rim', tube(E, .011, 6, cap=False), 'brass', bone='off', lod=(300, 110, 50), imp=.5); m.put('boss', disc([(.055, .0), (.050, .014), (.030, .030), (1e-4, .038)], 20, (0, 0, .070), YZ.T if False else np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]], float)), 'brass', bone='off', lod=(100, 36, 14)); m.put('grip', tube([(0, -.09, .05), (0, -.05, .0), (0, .05, .0), (0, .09, .05)], .011, 7, sub=3), 'wood', bone='off', lod=(50, 0, 0), imp=.4)
def crossbow(m):
    """หน้าไม้ คันไม้ไผ่"""
    m.put('stock', tube([(0, -.050, -.24), (0, -.030, -.12), (0, 0, 0), (0, .008, .20), (0, .010, .56)], [.030, .026, .021, .020, .017], 10, flat=.75, up=(0, 1, 0), sub=3), 'gunwood', bone='wpn', lod=(150, 60, 26), imp=.7)
    a = np.linspace(-1, 1, 15); P = [(.46*x, .022, .50-.16*x*x) for x in a]; m.put('prod', tube(P, [.007+.011*(1-abs(x))**.5 for x in a], 8, sub=2), 'bowwood', bone='wpn', lod=(200, 80, 30), imp=.7); m.put('bstring', tube([P[0], (0, .030, .16), P[-1]], .0024, 4, cap=False), 'cord', bone='wpn', lod=(16, 10, 6), imp=.3)
    m.put('bolt', tube([(0, .034, .16), (0, .034, .60), (0, .034, .66)], [.0045, .0045, .0005], 5), 'arrow', bone='wpn', lod=(30, 12, 6), imp=.3); m.put('trig', tube([(0, -.012, .06), (0, -.055, .03)], [.006, .004], 5), 'iron', bone='wpn', lod=(16, 6, 0), imp=.3)
def leaves(m):
    """ใบไม้พรางตัวเหน็บผ้าโพกกับบ่า"""
    r = np.random.default_rng(7); y, z = eye(m); H = []
    for i in range(13): a = -2.6+i*.43; o = V(.100*math.sin(a), y+.055, z-.095+.110*math.cos(a)); d = unit(V(math.sin(a)*.8, .8+.5*r.random(), math.cos(a)*.8)); l = .10+.05*r.random(); H.append(tube([o, o+d*l*.3, o+d*l*.7, o+d*l], [.003, .016, .015, .001], 5, flat=.15, up=(r.normal(), 0, r.normal())))
    m.put('leafh', join(*H), 'leaf', bone='head', lod=(300, 104, 40), imp=.6); J = m.J
    for S in 'RL':
        c = J['ua'+S]+V(0, .050, 0); sg = -1 if S == 'R' else 1; H = [tube([c+V(0, 0, k*.03), c+V(sg*.05, .03, k*.045), c+V(sg*.11, .01-.02*abs(k), k*.06), c+V(sg*.15, -.04, k*.07)], [.003, .017, .016, .001], 5, flat=.15, up=(0, 1, .3)) for k in (-2, -1, 0, 1, 2)]; m.put('leaf'+S, join(*H), 'leaf', bone='cl'+S, lod=(130, 46, 18), imp=.6)
def helm(m, mat='brass', spike=.10, plume=False):
    """หมวกโลหะยอดแหลม มีปีกแคบ"""
    y, z = eye(m); o = (0, y+.030, z-.095); R = axang((1, 0, 0), .05); m.put('hat', disc([(.136, -.006), (.138, .002), (.116, .012), (.114, .045), (.100, .082), (.072, .110), (.040, .128), (.018, .138), (1e-4, .140)], 40, o, R), mat, bone='head', lod=(300, 110, 46), imp=1.1); m.put('hatin', disc([(1e-4, .08), (.08, .04), (.135, -.004)], 24, o, R), 'strawin', bone='head', lod=(50, 24, 12), imp=.25)
    m.put('spike', lathe([(.020, .132), (.030, .142), (.015, .156), (.020, .168), (.006, .168+spike), (1e-4, .172+spike)], 12, o, R), 'brass', bone='head', lod=(110, 40, 16))
    if plume: q = V(*o)+R@V(0, .168+spike*.6, 0); m.put('plume', tube([q, q+V(0, .05, -.03), q+V(0, .04, -.09), q+V(0, -.05, -.13)], [.006, .022, .024, .004], 8, sub=3), 'team', bone='head', lod=(90, 32, 10))
def crownhat(m, tiers=3):
    """ศิราภรณ์ขุนนางเขมร ทรงกรวยซ้อนชั้น"""
    y, z = eye(m); o = (0, y+.040, z-.095); R = axang((1, 0, 0), -.06); pr = [(.116, -.008), (.121, .0), (.117, .020), (.110, .024)]; r = .102; h = .028
    for i in range(tiers): pr += [(r, h), (r*1.05, h+.006), (r*.98, h+.014), (r*.86, h+.030)]; r *= .72; h += .034
    pr += [(r, h), (r*.6, h+.03), (.008, h+.075), (1e-4, h+.10)]; m.put('hat', lathe(pr, 32, o, R), 'brass', bone='head', lod=(520, 190, 70), imp=1.3)
def boots(m, top=.40, mat='leather'):
    for S, sg in (('R', -1), ('L', 1)):
        v, f = shell(m.B, (min(0, sg*.34), -.03, -.20), (max(0, sg*.34), top+.06, .30), lambda P: .010+.012*sm(top-.06, top, P[:, 1])+.006*sm(.05, .0, P[:, 1]), lambda p: (p[:, 1] < top) & (p[:, 0]*sg > .0), res=.010, smooth=10); o = bl.mesh('bt', v, f); bl.unwrap(o, frontback(v, f)); g = bl.get(o); bpy.data.objects.remove(o); m.put('boot'+S, g, mat, lod=(420, 150, 54), smooth=8, imp=.7, sg=sg)
def breastplate(m):
    """เกราะอกเหล็กแบบยุโรป มีสันกลางอก"""
    sy = m.J['uaL'][1]; lo = m.wy+.005; sh = [p for p in m.parts if p['name'] == 'shirt'][0]; d = np.clip(m.B.sd(sh['v'])-.014, 0, None)*sm(lo-.05, lo, sh['v'][:, 1])*(m.isarm(sh['v']) < .5); sh['v'] = sh['v']-m.B.N[m.B.t.query(sh['v'])[1]]*d[:, None]
    def keep(p): ax = np.abs(p[:, 0]); return (p[:, 1] > lo) & (p[:, 1] < sy-.035+.085*sm(.06, .11, ax)) & (m.isarm(p) < .42) & (ax < .19) & (np.hypot(p[:, 0]*.9, p[:, 2]-.01) > .075)
    v, f = shell(m.B, (-.30, lo-.04, -.28), (.30, sy+.14, .30), lambda P: .028+.022*np.exp(-(P[:, 0]/.055)**2)*(P[:, 2] > 0)*sm(sy, sy-.20, P[:, 1]), keep, res=.009, smooth=10); o = bl.mesh('c', v, f); bl.unwrap(o, frontback(v, f)); g = bl.get(o); bpy.data.objects.remove(o); m.put('dou', bl.subdiv(*g), 'plate', lod=(900, 300, 110), smooth=30, y0=lo, y1=sy)
def morion(m):
    """หมวกเหล็กมอริออน ปีกงอนหน้าหลัง มีสันกลาง"""
    y, z = eye(m); o = V(0, y+.038, z-.090); g = disc([(.176, .0), (.178, .004), (.150, .004), (.118, .012), (.114, .050), (.098, .092), (.066, .122), (.03, .136), (1e-4, .139)], 48); v = g[0].copy(); r = np.hypot(v[:, 0], v[:, 2]); k = sm(.112, .176, r); v[:, 1] += k*(.085*(v[:, 2]/.176)**2-.022*(v[:, 0]/.176)**2); v[:, 2] *= 1+.16*k; v[:, 0] *= 1-.10*k; m.put('hat', (v+o, g[1], g[2]), 'steelhat', bone='head', lod=(380, 140, 60), imp=1.1)
    g = disc([(1e-4, .07), (.08, .035), (.176, -.003)], 32); v = g[0].copy(); r = np.hypot(v[:, 0], v[:, 2]); k = sm(.112, .176, r); v[:, 1] += k*(.085*(v[:, 2]/.176)**2-.022*(v[:, 0]/.176)**2); v[:, 2] *= 1+.16*k; v[:, 0] *= 1-.10*k; m.put('hatin', (v+o, g[1], g[2]), 'strawin', bone='head', lod=(110, 48, 24), imp=.25)
    a = np.linspace(-1.25, 1.25, 13); m.put('crest', tube([o+V(0, .010+.140*math.cos(t), .118*math.sin(t)) for t in a], [.004+.034*max(0, math.cos(t*1.2)) for t in a], 8, flat=.16, up=(0, 1, 0) if False else (0, 0, 1)), 'steelhat', bone='head', lod=(150, 56, 20))
    q = o+V(.06, .05, -.09); m.put('plume', tube([q, q+V(.02, .09, -.03), q+V(.03, .12, -.10), q+V(.03, .05, -.17)], [.006, .024, .026, .004], 8, sub=3), 'team', bone='head', lod=(90, 32, 10))
def ruff(m):
    y = m.J['uaL'][1]+.070; a = np.linspace(0, 2*math.pi, 72, endpoint=False); w = np.sin(a*14)*.012; P = np.stack([np.stack([r*np.sin(a)*.95, y+h+w*k, .008+r*np.cos(a)], -1) for r, h, k in ((.066, .012, .2), (.085, .016, .8), (.112, .012, 1), (.112, .002, 1), (.085, -.004, .8), (.066, -.006, .2))]); uv = np.stack(np.meshgrid(a*.1, [0, .02, .047, .057, .084, .1]), -1); m.put('ruff', grid(P, uv, True), 'linen', bone='neck', lod=(420, 150, 50), imp=.5)
