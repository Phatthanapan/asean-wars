"""ท่าทางทหาร 24 เฟรมต่อท่า: เท้าติดพื้นตามช่วงก้าวของเกม มือจับอาวุธด้วย IK"""
from core import *
FR = 24
X, Y_, Z_ = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)
def eul(r): return axang(Y_, r[1])@axang(X, r[0])@axang(Z_, r[2])   # ก้ม(+) หัน เอียง เป็นเรเดียน
def fr2(a, b): a = unit(a); b = unit(b-a*(a@b)); return np.stack([a, b, np.cross(a, b)], 1)   # แกนแรกตรงเป๊ะ
def quat(R):
    t = np.trace(R)
    if t > 0: s = math.sqrt(t+1)*2; q = [(R[2, 1]-R[1, 2])/s, (R[0, 2]-R[2, 0])/s, (R[1, 0]-R[0, 1])/s, s/4]
    else:
        i = int(np.argmax(np.diag(R))); j, k = (i+1) % 3, (i+2) % 3; s = math.sqrt(max(1e-12, 1+R[i, i]-R[j, j]-R[k, k]))*2; q = [0]*4; q[i] = s/4; q[j] = (R[j, i]+R[i, j])/s; q[k] = (R[k, i]+R[i, k])/s; q[3] = (R[k, j]-R[j, k])/s
    return np.array(q)
def ik(a, t, l1, l2, pole):
    d = t-a; L = np.linalg.norm(d); n = d/(L+1e-9); L2 = min(L, (l1+l2)*.9985); k = (l1*l1-l2*l2+L2*L2)/(2*L2); h = math.sqrt(max(0, l1*l1-k*k)); p = unit(pole-n*(pole@n)); return a+n*k+p*h, a+n*L2, n, p
def solve(J, p, kind, string=None):
    """p = ท่า -> เมทริกซ์ (R, ตำแหน่ง) ต่อกระดูก เทียบท่าตั้งต้น"""
    R, T = {}, {}; at = lambda b, x: R[b]@(x-J[b])+T[b]
    R['hips'] = eul(p['hR']); T['hips'] = J['hips']+p['h']
    for b, a, r in (('spine', 'hips', p['sR']), ('chest', 'spine', p['cR']), ('neck', 'chest', p['nR']*.4), ('head', 'neck', p['nR']*.6)): R[b] = R[a]@eul(r); T[b] = at(a, J[b])
    for S, sg in (('R', -1), ('L', 1)):   # ขา
        hp = at('hips', J['th'+S]); f = p['f'+S]; fp = V(*f[:3]); pitch, yaw = f[3], f[4]; l1, l2 = np.linalg.norm(J['sh'+S]-J['th'+S]), np.linalg.norm(J['ft'+S]-J['sh'+S]); pole = V(math.sin(yaw)+sg*.10, 0, math.cos(yaw)) if 'kn' not in p else V(sg*p['kn'][0], p['kn'][1], p['kn'][2]); K, A, n, pp = ik(hp, fp, l1, l2, pole)
        for b, o, d, d0 in (('th'+S, hp, K-hp, J['sh'+S]-J['th'+S]), ('sh'+S, K, A-K, J['ft'+S]-J['sh'+S])):
            h = np.cross(pp, n); h0 = np.cross(Z_, unit(J['ft'+S]-J['th'+S])); R[b] = fr2(d, h)@fr2(d0, h0).T; T[b] = o
        R['ft'+S] = axang(Y_, yaw)@axang(X, pitch); T['ft'+S] = A
    for S in 'RL': R['cl'+S] = R['chest']@eul(V(0, 0, 0)); T['cl'+S] = at('chest', J['cl'+S])
    w = p.get('world', 0); pos = lambda x: at('chest', V(*x))*(1-w)+(V(*x)+p['h']*V(1, .6, 1))*w; dr = lambda x: unit((R['chest']@unit(V(*x)))*(1-w)+unit(V(*x))*w)
    def hand(S, G, ac, pole):
        s0 = at('cl'+S, J['ua'+S]); l1, l2 = np.linalg.norm(J['fa'+S]-J['ua'+S]), np.linalg.norm(J['ha'+S]-J['fa'+S]); H0 = fr2(J['across'+S], J['fwd'+S]); fw = unit(G-s0); g0 = J['wpn' if S == 'R' else 'off']-J['ha'+S]
        for _ in range(6):
            if abs(fw@ac) > .96: fw = unit(fw+V(0, -.3, .3))
            Rh = fr2(ac, fw)@H0.T; E, A, n, pp = ik(s0, G-Rh@g0, l1, l2, pole); fw = unit(fw*.5+unit(A-E)*.5)
        h = np.cross(pp, n); h0 = np.cross(J['fa'+S]-J['ua'+S], J['ha'+S]-J['fa'+S]); R['ua'+S] = fr2(E-s0, h)@fr2(J['fa'+S]-J['ua'+S], h0).T; T['ua'+S] = s0
        d = unit(A-E); B = fr2(d, h)@fr2(J['ha'+S]-J['fa'+S], h0).T; q = quat(Rh@B.T); tw = 2*math.atan2(q[:3]@d, q[3]); tw = (tw+math.pi) % (2*math.pi)-math.pi; R['fa'+S] = axang(d, tw*.55)@B; T['fa'+S] = E; R['ha'+S] = Rh; T['ha'+S] = A; return A+Rh@g0, Rh@unit(J['fwd'+S]-J['across'+S]*(J['fwd'+S]@J['across'+S]))
    pl = lambda S, d: R['chest']@unit(V(*p.get('e'+S, d)))
    I = np.eye(3)
    if kind == 'bow':
        Zb, Yb = dr(p['Z']), dr(p['U']); B = fr2(Zb, Yb); B = np.stack([np.cross(B[:, 1], B[:, 0]), B[:, 1], B[:, 0]], 1); g, _ = hand('L', pos(p['L']), B[:, 1], pl('L', (.8, -.5, -.2))); R['off'] = B; T['off'] = g; nk = g+B@V(0, 0, string); q = p['dr']; G = nk*(1-q)+pos(p['G'])*q; rl = p['rl']; G2 = nk*rl+G*(1-rl); R['wpn'] = B; T['wpn'] = G2; hand('R', G, unit(B[:, 1]+B[:, 2]*.2), pl('R', (-.9, -.25, -.4))); R['aux'] = B; T['aux'] = G2
    else:
        D = dr(p['D']); G = pos(p['G']); ac = D if kind != 'gun' else unit(D*.80+dr(p['U'])*.60); g, fw = hand('R', G, ac, pl('R', (-.7, -.7, -.3))); u = dr(p['U']) if kind == 'gun' or 'U' in p else fw; B = fr2(D, u); B = np.stack([np.cross(B[:, 1], B[:, 0]), B[:, 1], B[:, 0]], 1); R['wpn'] = B; T['wpn'] = g-D*p.get('s', 0)
        k = p.get('two', 0)
        if kind == 'sword': N, U = dr(p['N']), dr(p['LU']) if 'LU' in p else R['chest']@Y_; S_ = fr2(N, U); S_ = np.stack([np.cross(S_[:, 1], S_[:, 0]), S_[:, 1], S_[:, 0]], 1); g, _ = hand('L', pos(p['L']), S_[:, 1], pl('L', (.75, -.65, -.1))); R['off'] = S_; T['off'] = g
        else:
            a = T['wpn']+B@V(0, -.030 if kind == 'gun' else 0, p['l']); b = pos(p['L']); ac = unit(D*k+dr(p.get('LD', (.1, -.25, .95)))*(1-k)); hand('L', a*k+b*(1-k), ac, pl('L', (.7, -.7, -.2))); R['off'] = I; T['off'] = V(0, 0, 0)
        R['aux'] = I; T['aux'] = V(0, 0, 0)
    if 'rod' in p: R['aux'], T['aux'] = R['wpn'], T['wpn']
    sc = dict(aux=p.get('av', 1), wpn=p.get('wv', 1), off=p.get('ov', 1)); o = []
    for b in BN: o.append(np.r_[quat(R[b]), T[b]-(R[b]@J[b] if b not in ('wpn', 'off', 'aux') else 0), sc.get(b, 1)])
    return np.array(o)
d2 = math.radians
BASE = dict(h=V(0, -.025, 0), hR=V(0, 0, 0), sR=V(.02, 0, 0), cR=V(.02, 0, 0), nR=V(0, 0, 0), fR=V(-.155, .069, -.10, 0, -.45), fL=V(.145, .069, .13, 0, .22))
def P_(b, **k): o = {a: (np.array(v, float) if not np.isscalar(v) else v) for a, v in b.items()}; o.update({a: (np.array(v, float) if not np.isscalar(v) else float(v)) for a, v in k.items()}); return o
def lerp(a, b, k): return {n: a[n]*(1-k)+b[n]*k if n in b else a[n] for n in a}
def keys(K, t):
    for (t0, a), (t1, b) in zip(K, K[1:]):
        if t <= t1: k = (t-t0)/(t1-t0); return lerp(a, b, k*k*(3-2*k))
    return K[-1][1]
def breathe(p, t, k=1): s = math.sin(t*2*math.pi); q = P_(p); q['h'] = q['h']+V(.006*math.sin(t*2*math.pi+1), .004*s-.004, 0)*k; q['cR'] = q['cR']+V(-.022*s, 0, 0)*k; q['nR'] = q['nR']+V(.015*s, .16*math.sin(t*2*math.pi+.7), 0)*k; return q
CYC = 3.1/1.5   # ระยะต่อรอบก้าวของเกม หารขนาดตัว
def jog(p, t, lean=.16):
    q = P_(p); st = .40
    for S, o in (('R', 0), ('L', .5)):
        u = (t+o) % 1; z0 = CYC*st*.46; z1 = z0-CYC*st; sx = -1 if S == 'R' else 1
        if u < st: k = u/st; z = z0-CYC*u; pt = -.22*(1-sm(0, .25, k))+.75*sm(.55, 1, k); y = .069+.085*sm(.55, 1, k)
        else: k = (u-st)/(1-st); z = z1+(z0-z1)*(k*k*(3-2*k))-.16*math.sin(k*math.pi*2)*(1-k); pt = .75*(1-sm(.25, .8, k))-.22*sm(.7, 1, k)+.35*math.sin(k*math.pi); y = .154*(1-k)+.069*k+.30*math.sin(k*math.pi)**1.3*(1-.35*k)
        q['f'+S] = V(sx*.085, y, z, pt, sx*.06)
    a = t*2*math.pi; q['h'] = V(.018*math.sin(a+.6), -.052+.030*math.cos(2*a-2*math.pi*.9+math.pi*.2), .02); q['hR'] = V(lean*.55, -.13*math.cos(a), .035*math.sin(a+.6)); q['sR'] = V(lean*.3, .10*math.cos(a), 0); q['cR'] = V(lean*.3, .16*math.cos(a), 0); q['nR'] = V(-lean*.8, -.13*math.cos(a), 0)
    for h, s in (('G', 1), ('L', -1)):
        if h in q: q[h] = q[h]+V(0, .018*math.cos(2*a+.5), .045*s*math.cos(a))
    return q
def fall(p, L, t):
    """ล้มหงาย เข่าทรุดก่อน แล้วแผ่นหลังถึงพื้น"""
    a = P_(p, h=V(0, -.10, -.06), hR=V(-.12, .15, 0), sR=V(-.16, 0, 0), cR=V(-.20, .1, 0), nR=V(.25, .2, .1), fR=V(-.16, .069, -.18, 0, -.5), fL=V(.15, .10, .12, -.2, .3), **L[0]); b = P_(p, h=V(-.02, -.52, -.30), hR=V(-.70, .22, .05), sR=V(.10, 0, 0), cR=V(.12, 0, 0), nR=V(.45, .1, .1), fR=V(-.20, .075, .10, -.1, -.6), fL=V(.16, .09, .34, -.35, .4), **L[1]); c = P_(p, h=V(-.04, -.79, -.42), hR=V(-1.50, .26, .0), sR=V(-.03, 0, 0), cR=V(-.05, 0, 0), nR=V(-.05, .55, .1), fR=V(-.26, .075, .18, -.35, -.75), fL=V(.22, .085, .40, -.95, .65), **L[2]); d = P_(c, h=c['h']+V(0, .035, -.01), nR=V(.10, .5, .1)); K = [(0, p), (.20, a), (.48, b), (.70, c), (.78, d), (.88, c), (1, c)]; return keys(K, t)
EXTRA, SOLVE = {}, {}   # ท่าเพิ่มของชุดอื่น: ชื่อท่า -> ฟังก์ชัน และแบบการจับอาวุธที่ใช้ (sword spear bow gun)
def clips(kind):
    if kind in EXTRA: return EXTRA[kind]()
    if kind == 'sword':
        i = P_(BASE, hR=V(0, -.22, 0), cR=V(.05, .05, 0), nR=V(0, .15, 0), G=(-.33, 1.00, .22), D=(.10, .62, .78), L=(.20, 1.13, .30), N=(.22, .04, .97)); i2 = P_(BASE, h=V(.03, -.02, 0), hR=V(0, .10, .04), sR=V(0, 0, -.03), nR=V(.02, -.2, 0), fR=V(-.18, .069, .05, 0, -.5), fL=V(.12, .069, -.05, 0, .2), G=(-.255, 1.13, .17), D=(-.16, .66, -.73), L=(.37, .92, .10), N=(.86, -.05, .5)); w = P_(i, G=(-.34, 1.02, .16), D=(.02, .80, .60), L=(.22, 1.14, .29), N=(.25, .03, .97))
        up = P_(i, h=V(0, -.03, -.05), hR=V(-.04, -.50, 0), sR=V(-.05, -.15, 0), cR=V(-.08, -.20, 0), nR=V(.05, .70, 0), G=(-.30, 1.62, .02), D=(.25, .70, -.66), L=(.20, 1.16, .33), fL=V(.14, .12, .22, -.2, .1), eR=(-.9, .1, -.1)); md = P_(i, h=V(0, -.08, .12), hR=V(.10, -.05, 0), sR=V(.08, .05, 0), cR=V(.10, .15, 0), nR=V(.0, .0, 0), G=(-.14, 1.47, .47), D=(.15, .45, .88), L=(.28, 1.10, .20), fL=V(.14, .069, .42, 0, .1), eR=(-.9, -.3, -.1)); dn = P_(md, h=V(0, -.13, .17), hR=V(.16, .35, 0), sR=V(.14, .18, 0), cR=V(.16, .25, 0), nR=V(-.15, -.45, 0), G=(.16, 1.00, .42), D=(.80, -.42, .42), L=(.34, 1.02, .05), N=(.7, 0, .7), eR=(-.7, -.6, 0)); i = P_(i, eR=(-.7, -.7, -.3))
        for q in (i2, w): q['eR'] = V(-.7, -.7, -.3)
        L = [dict(G=(-.50, 1.45, .15), D=(-.3, .8, .2), L=(.45, 1.35, .25), N=(.5, .3, .8)), dict(G=(-.60, 1.35, .05), D=(-.7, .6, .1), L=(.55, 1.25, .1), N=(.5, .1, .85)), dict(G=(-.62, 1.24, -.10), D=(-.72, .69, .0), L=(.52, 1.02, -.02), N=(.18, -.1, .97))]
        return dict(idle=lambda t: breathe(i, t), walk=lambda t: jog(w, t), attack=lambda t: keys([(0, i), (.32, up), (.42, md), (.52, dn), (.66, dn), (1, i)], t), die=lambda t: fall(i, L, t), idle2=lambda t: breathe(i2, t, 1.3))
    if kind == 'spear':
        i = P_(BASE, hR=V(0, .05, 0), nR=V(0, -.05, 0), fR=V(-.15, .069, -.02, 0, -.35), fL=V(.14, .069, .06, 0, .3), G=(-.38, 1.20, .20), D=(.0, 1, .03), s=.235, L=(.345, .875, .09), l=.45, two=0); i2 = P_(i, h=V(-.02, -.03, .0), hR=V(.04, -.18, 0), cR=V(.08, 0, 0), nR=V(.05, .3, 0), G=(-.15, 1.14, .30), D=(-.03, 1, -.05), s=.20, l=.42, two=1, fR=V(-.16, .069, -.10, 0, -.5), fL=V(.14, .069, .08, 0, .3)); w = P_(i, G=(-.24, .98, .13), D=(.26, .66, .70), s=0, l=.47, two=1)
        rd = P_(i, h=V(0, -.10, -.06), hR=V(.03, -.45, 0), sR=V(.06, -.1, 0), cR=V(.06, -.15, 0), nR=V(0, .60, 0), fR=V(-.16, .069, -.34, 0, -.9), fL=V(.12, .069, .24, 0, .1), G=(-.27, 1.02, -.08), D=(.16, .21, .98), s=-.25, l=.35, two=1); th = P_(rd, h=V(0, -.15, .17), hR=V(.16, .05, 0), sR=V(.12, .1, 0), cR=V(.10, .15, 0), nR=V(-.15, -.20, 0), fR=V(-.16, .11, -.34, .35, -.7), fL=V(.12, .069, .50, 0, .05), G=(-.10, 1.14, .36), D=(.03, .40, 1), s=-.25, l=.05)
        L = [dict(G=(-.42, 1.35, .25), D=(-.3, .9, .2), L=(.45, 1.35, .25), s=0), dict(G=(-.60, 1.30, .05), D=(-.6, .75, .1), L=(.55, 1.30, .1), s=0), dict(G=(-.62, 1.15, -.10), D=(-.35, .93, .0), L=(.56, 1.20, -.09), s=0)]
        return dict(idle=lambda t: breathe(i, t), walk=lambda t: jog(w, t), attack=lambda t: keys([(0, rd), (.30, P_(rd, h=V(0, -.12, -.12), G=(-.30, 1.03, -.18))), (.46, th), (.58, th), (1, rd)], t), die=lambda t: fall(i, L, t), idle2=lambda t: breathe(i2, t))
    if kind == 'bow':
        E = dict(dr=0, rl=0, av=1, world=0); i = P_(BASE, hR=V(0, -.25, 0), nR=V(0, .2, 0), L=(.27, .98, .30), Z=(-.30, -.42, .85), U=(.42, .85, .30), G=(-.02, 1.38, -.05), **E); i2 = P_(i, h=V(.02, -.02, 0), hR=V(0, .05, .03), nR=V(-.04, -.25, 0), L=(.30, .97, .24), Z=(-.45, -.62, .64), U=(.35, .62, .70)); w = P_(i, L=(.26, 1.00, .27), Z=(-.50, -.35, .79), U=(.45, .70, .55))
        S_ = dict(hR=V(0, -.75, 0), sR=V(0, -.25, 0), cR=V(0, -.30, 0), nR=V(0, 1.22, .0), fR=V(-.10, .069, -.24, 0, -1.4), fL=V(.05, .069, .24, 0, -.35), world=1, L=(.045, 1.385, .60), Z=(.02, .09, 1), U=(.10, 1, -.09), G=(-.025, 1.435, -.03), eR=(-.5, .15, -.85)); ns = P_(i, **S_); dw = P_(ns, dr=1); rl = P_(dw, rl=1, av=0, G=(-.06, 1.42, -.14)); i = P_(i, eR=(-.9, -.25, -.4)); i2 = P_(i2, eR=(-.9, -.25, -.4)); w = P_(w, eR=(-.9, -.25, -.4)); lo = P_(ns, av=0); bk = P_(lo, av=1)
        L = [dict(L=(.40, 1.30, .30), G=(-.45, 1.35, .25), dr=1, rl=1, av=0), dict(L=(.55, 1.25, .1), G=(-.6, 1.3, .05), dr=1, rl=1, av=0), dict(L=(.55, 1.15, -.09), Z=(.5, .1, .6), U=(-.3, .95, 0), G=(-.60, 1.22, -.09), dr=1, rl=1, av=0)]
        return dict(idle=lambda t: breathe(i, t), walk=lambda t: jog(w, t), attack=lambda t: keys([(0, ns), (.12, ns), (.50, dw), (.57, dw), (.60, rl), (.72, P_(rl, G=(-.10, 1.40, -.16))), (.90, lo), (.96, bk), (1, ns)], t), die=lambda t: fall(i, L, t), idle2=lambda t: breathe(i2, t))
    if kind == 'gun':
        i = P_(BASE, hR=V(0, -.1, 0), G=(-.20, 1.00, .17), D=(.50, .76, .42), U=(.35, -.62, .70), l=.42, two=1, L=(.3, .9, .1), world=0); i2 = P_(i, h=V(-.02, -.02, 0), hR=V(0, .1, -.02), nR=V(0, -.25, 0), fR=V(-.16, .069, .03, 0, -.4), fL=V(.13, .069, -.02, 0, .25), G=(-.17, 1.04, .15), D=(-.18, .86, -.46), U=(-.10, .47, .87), two=0, L=(.345, .875, .09)); w = P_(i, G=(-.22, 1.00, .16), D=(.48, .74, .47))
        am = P_(i, world=1, h=V(0, -.05, .0), hR=V(.03, -.45, 0), sR=V(.04, -.08, 0), cR=V(.05, -.08, 0), nR=V(.10, .55, .16), fR=V(-.13, .069, -.24, 0, -1.0), fL=V(.10, .069, .24, 0, -.05), G=(-.115, 1.425, .17), D=(.03, .01, 1), U=(0, 1, 0), l=.44, eR=(-.95, -.15, -.2), eL=(.3, -.95, 0)); kk = P_(am, h=V(0, -.05, -.05), sR=V(-.06, -.12, 0), G=(-.12, 1.455, .11), D=(.03, .13, 1)); q = P_(am, world=0, nR=V(.28, .35, .05), hR=V(.02, -.25, 0), G=(-.16, 1.02, .24), D=(.38, .62, .68), U=(.2, -.5, .6), eR=(-.7, -.7, -.3), eL=(.7, -.7, -.2)); i, i2, w = [P_(x, eR=(-.7, -.7, -.3), eL=(.7, -.7, -.2)) for x in (i, i2, w)]
        L = [dict(G=(-.40, 1.30, .28), D=(.2, .9, .3), two=0, L=(.45, 1.35, .25)), dict(G=(-.55, 1.28, .08), D=(-.4, .9, .1), two=0, L=(.55, 1.30, .1)), dict(G=(-.58, 1.10, -.08), D=(-.25, .96, .02), U=(.9, .2, .1), two=0, L=(.56, 1.20, -.09))]
        return dict(idle=lambda t: breathe(i, t), walk=lambda t: jog(w, t), attack=lambda t: keys([(0, am), (.40, am), (.43, kk), (.56, am), (.70, q), (.84, q), (1, am)], t), die=lambda t: fall(i, L, t), idle2=lambda t: breathe(i2, t))
    if kind == 'katana':
        i = P_(BASE, h=V(0, -.06, 0), hR=V(0, -.20, 0), nR=V(0, .2, 0), fR=V(-.15, .069, -.16, 0, -.5), fL=V(.13, .069, .18, 0, .1), G=(-.06, 1.06, .33), D=(.06, .50, .86), l=-.095, two=1, L=(.3, .9, .1), eR=(-.8, -.6, 0), eL=(.8, -.6, 0)); i2 = P_(i, h=V(0, -.03, 0), G=(-.24, 1.20, .17), D=(-.34, .92, -.18)); w = P_(i2, G=(-.25, 1.17, .16), D=(-.40, .90, -.17))
        up = P_(i, h=V(0, -.04, -.04), hR=V(-.05, -.25, 0), sR=V(-.10, 0, 0), cR=V(-.10, 0, 0), nR=V(.12, .25, 0), G=(-.05, 1.74, .22), D=(-.05, .52, -.85), fL=V(.13, .11, .26, -.2, .1), eR=(-.9, .0, .3), eL=(.9, .0, .3)); md = P_(up, h=V(0, -.09, .12), hR=V(.08, -.05, 0), sR=V(.06, 0, 0), cR=V(.06, 0, 0), nR=V(.02, .05, 0), G=(-.03, 1.50, .46), D=(0, .55, .84), fL=V(.13, .069, .44, 0, .05), eR=(-.9, -.3, 0), eL=(.9, -.3, 0)); dn = P_(md, h=V(0, -.16, .18), hR=V(.18, .05, 0), sR=V(.14, 0, 0), cR=V(.12, 0, 0), nR=V(-.18, 0, 0), G=(-.02, 1.00, .42), D=(.04, -.20, .98), eR=(-.8, -.6, 0), eL=(.8, -.6, 0))
        L = [dict(G=(-.40, 1.40, .22), D=(-.2, .9, .2), two=0, L=(.45, 1.35, .25)), dict(G=(-.58, 1.32, .05), D=(-.6, .75, .1), two=0, L=(.55, 1.28, .1)), dict(G=(-.60, 1.20, -.08), D=(-.55, .83, .02), two=0, L=(.56, 1.15, -.09))]
        return dict(idle=lambda t: breathe(i, t), walk=lambda t: jog(w, t), attack=lambda t: keys([(0, i), (.32, up), (.42, md), (.52, dn), (.66, dn), (1, i)], t), die=lambda t: fall(i, L, t), idle2=lambda t: breathe(i2, t))
def flipq(o):
    q = o[..., :4]
    for c in range(len(o)):
        for f in range(1, FR): s = (q[c, f]*q[c, f-1]).sum(-1) < 0; q[c, f][s] *= -1
    return o
def ride(J, kind):
    '''คนบนหลังช้าง สะโพกอยู่กับที่ ช้างพาไปเอง ท่าโจมตีตรงจังหวะช้างเงื้อ (.32) และลง (.5)'''
    hy = J['hips'][1]; st = dict(neck=(.40, -.60, .06, .30, .35), rump=(.40, -.50, .20, .1, .45)); who, seat = kind
    if seat in st: a, b, c, pt, yw = st[seat]; base = dict(h=V(0, 0, 0), hR=V(0, 0, 0), sR=V(.06, 0, 0), cR=V(.04, 0, 0), nR=V(-.06, 0, 0), fR=V(-a, hy+b, c, pt, -yw), fL=V(a, hy+b, c, pt, yw), kn=(.75, .35, 1.))
    else: base = dict(h=V(0, 0, 0), hR=V(-.08, 0, 0), sR=V(.10, 0, 0), cR=V(.06, 0, 0), nR=V(-.06, 0, 0), fR=V(-.05, hy-.06, .30, .3, -.5), fL=V(.06, hy-.06, .40, .3, .5), kn=(.55, 1., .25))
    sw = lambda p, t, k=1.: (lambda q, a: (q.update(hR=q['hR']+V(.035*math.sin(2*a), 0, -.04*math.sin(a))*k, sR=q['sR']+V(-.03*math.sin(2*a), 0, .05*math.sin(a))*k, nR=q['nR']+V(0, 0, .02*math.sin(a))*k), q)[1])(P_(p), t*2*math.pi)
    if who == 'war':
        i = P_(base, G=(-.27, 1.06, .24), D=(.16, .90, .36), s=0, l=.40, two=1, L=(.3, .95, .2), eR=(-.9, -.4, -.2), eL=(.8, -.5, .1)); up = P_(i, sR=V(-.08, -.15, 0), cR=V(-.10, -.20, 0), nR=V(.05, .30, 0), G=(-.24, 1.48, .06), D=(-.10, .90, -.42), eR=(-.9, .1, 0)); md = P_(up, sR=V(.08, .05, 0), cR=V(.08, .05, 0), nR=V(-.05, -.05, 0), G=(-.16, 1.36, .40), D=(-.08, .55, .83)); dn = P_(md, sR=V(.12, -.15, .08), cR=V(.10, -.10, .06), nR=V(-.10, -.05, 0), G=(-.36, 1.24, .36), D=(-.62, -.10, .78))
    elif who == 'mahout':
        i = P_(base, G=(-.28, 1.05, .26), D=(.10, .75, .55), L=(.23, .96, .25), N=(.1, .0, 1), eR=(-.9, -.5, -.2)); up = P_(i, G=(-.30, 1.45, .12), D=(0, .9, -.1), sR=V(-.04, 0, 0)); md = P_(i, G=(-.22, 1.28, .36), D=(.05, .4, .9)); dn = P_(i, G=(-.18, 1.08, .42), D=(.08, -.25, .95), sR=V(.16, 0, 0), cR=V(.10, 0, 0))
    elif who == 'feather':
        f = dict(eR=(-.9, -.6, -.2), eL=(.9, -.6, -.2), av=0); i = P_(base, G=(-.33, 1.20, .22), D=(-.42, .90, .05), L=(.33, 1.20, .22), N=(0, 0, 1), LU=(.42, .90, .05), **f); up = P_(i, G=(-.30, 1.62, .08), D=(-.15, .98, -.05), L=(.30, 1.62, .08), LU=(.15, .98, -.05)); md = P_(i, G=(-.34, 1.42, .34), D=(-.5, .6, .6), L=(.34, 1.42, .34), LU=(.5, .6, .6)); dn = P_(i, G=(-.38, 1.22, .36), D=(-.75, .30, .55), L=(.38, 1.22, .36), LU=(.75, .30, .55))
    else:
        i = P_(base, G=(-.20, 1.14, .32), D=(.35, .80, .45), L=(.22, .98, .28), N=(.1, 0, 1), eR=(-.9, -.5, -.2), rod=1, wv=0, ov=0, nR=V(0, .25, 0)); up = P_(i, cR=V(.06, .15, 0), G=(-.06, 1.22, .40), D=(.80, .40, .25)); md = P_(up, G=(-.02, 1.20, .40), D=(.86, .18, .25)); dn = P_(i, sR=V(-.06, 0, 0), nR=V(.1, -.1, 0), G=(-.20, 1.25, .25), D=(.15, .95, .1))
    def idle(t): a = t*2*math.pi; q = sw(breathe(i, t, .8), t, .25); q['h'] = V(0, 0, 0); (who == 'feather') and q.update(D=q['D']+V(.16*math.sin(a), 0, .10*math.sin(a+1)), LU=q['LU']+V(.16*math.sin(a), 0, .10*math.sin(a+1))); return q
    def die(t): q = lerp(i, P_(i, sR=V(.32, 0, .2), cR=V(.30, 0, .1), nR=V(.35, .2, .2)), float(sm(0, .7, t))); return q
    return dict(idle=idle, walk=lambda t: sw(i, t), attack=lambda t: keys([(0, i), (.32, up), (.42, md), (.50, dn), (.66, dn), (1, i)], t), die=die)
def bake_ride(J, kind): C_ = ride(J, kind); return flipq(np.array([[solve(J, C_[c](f/FR if c != 'die' else f/(FR-1)), 'spear' if kind[0] == 'war' else 'sword') for f in range(FR)] for c in ('idle', 'walk', 'attack', 'die')]))
def bake(J, kind, string=None):
    C_ = clips(kind); o = np.array([[solve(J, C_[c](f/FR if c != 'die' else f/(FR-1)), SOLVE.get(kind, kind), string) for f in range(FR)] for c in ('idle', 'walk', 'attack', 'die', 'idle2')])
    return flipq(o)
