"""ช้างทรงแบบละเอียด: ปั้นด้วยระยะผิว (SDF) ผูกกระดูก แล้วแต่งเครื่องคชาภรณ์ทับผิวจริง"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'soldier'))
from core import *; from prim import *; import garment as G
from skimage.measure import marching_cubes
EB = [('body', -1, (0, 1.85, -.2)), ('head', 0, (0, 2.25, 1.10)), ('t1', 1, (0, 2.02, 1.98)), ('t2', 2, (0, 1.52, 2.17)), ('t3', 3, (0, 1.06, 2.17)), ('t4', 4, (0, .66, 2.12)), ('earR', 1, (-.40, 2.42, 1.36)), ('earL', 1, (.40, 2.42, 1.36)),
      ('fRu', 0, (-.38, 1.62, .66)), ('fRl', 8, (-.40, .95, .70)), ('fRf', 9, (-.40, .22, .66)), ('fLu', 0, (.38, 1.62, .66)), ('fLl', 11, (.40, .95, .70)), ('fLf', 12, (.40, .22, .66)),
      ('bRu', 0, (-.36, 1.62, -1.02)), ('bRl', 14, (-.40, .92, -.84)), ('bRf', 15, (-.40, .22, -1.00)), ('bLu', 0, (.36, 1.62, -1.02)), ('bLl', 17, (.40, .92, -.84)), ('bLf', 18, (.40, .22, -1.00)), ('tl1', 0, (0, 2.10, -1.58)), ('tl2', 20, (0, 1.50, -1.76)), ('fanR', 0, (-.60, 3.3, -.45)), ('fanL', 0, (.60, 3.3, -.45))]
EN = [b[0] for b in EB]; EI = {n: i for i, n in enumerate(EN)}
TR = [(0, 2.32, 1.86), (0, 2.02, 2.06), (0, 1.74, 2.17), (0, 1.46, 2.20), (0, 1.18, 2.18), (0, .92, 2.13), (0, .69, 2.11), (0, .50, 2.17), (0, .40, 2.31)]; RR = [.245, .202, .168, .143, .122, .104, .089, .076, .060]
def sell(p, c, r): r = V(*r); q = p-V(*c); k0 = np.linalg.norm(q/r, axis=1); k1 = np.linalg.norm(q/(r*r), axis=1); return k0*(k0-1)/np.maximum(k1, 1e-6)
def scone(p, a, b, ra, rb): a, b = V(*a), V(*b); d = b-a; t = np.clip((p-a)@d/(d@d), 0, 1); return np.linalg.norm(p-a-t[:, None]*d, axis=1)-(ra+(rb-ra)*t)
def prims():
    L = []; e = lambda b, c, r, k: L.append((b, lambda p: sell(p, c, r), k)); c = lambda b, a, d, ra, rb, k: L.append((b, lambda p: scone(p, a, d, ra, rb), k))
    e('body', (0, 1.84, .52), (.60, .78, .76), .1); e('body', (0, 1.74, -.28), (.77, .80, 1.02), .30); e('body', (0, 1.84, -.98), (.64, .72, .60), .30)
    c('body', (0, 2.42, .62), (0, 2.47, -.20), .17, .19, .30); c('body', (0, 2.47, -.20), (0, 2.20, -1.32), .19, .15, .30)
    for s, S in ((-1, 'R'), (1, 'L')):
        e('body', (s*.40, 1.72, .62), (.23, .62, .36), .16); e('body', (s*.38, 1.74, -1.00), (.27, .58, .44), .18)
        c('f'+S+'u', (s*.39, 1.55, .66), (s*.40, .95, .70), .270, .200, .16); c('f'+S+'l', (s*.40, .95, .70), (s*.40, .34, .66), .192, .168, .07); c('f'+S+'f', (s*.40, .24, .67), (s*.40, .09, .71), .180, .205, .06)
        c('b'+S+'u', (s*.38, 1.52, -1.00), (s*.40, .94, -.82), .335, .215, .18); c('b'+S+'l', (s*.40, .92, -.83), (s*.40, .42, -1.01), .195, .158, .08); c('b'+S+'f', (s*.40, .26, -1.01), (s*.40, .09, -.97), .165, .195, .06)
        e('head', (s*.145, 2.77, 1.47), (.190, .200, .235), .07); e('head', (s*.27, 2.16, 1.56), (.155, .27, .24), .12); c('head', (s*.19, 2.16, 1.82), (s*.215, 1.88, 2.05), .145, .098, .07)
        c('head', (s*.20, 2.52, 1.76), (s*.33, 2.40, 1.70), .07, .055, .07); e('head', (s*.34, 2.34, 1.72), (.045, .060, .075), .05)
    c('body', (0, 2.08, .80), (0, 2.28, 1.25), .52, .43, .25); e('head', (0, 2.40, 1.52), (.355, .47, .40), .14); e('head', (0, 2.50, 1.78), (.20, .28, .16), .12); c('head', (0, 2.04, 1.62), (0, 1.80, 1.93), .165, .060, .08)
    for i in range(8): c(['head', 't1', 't1', 't2', 't2', 't3', 't3', 't4'][i], TR[i], TR[i+1], RR[i], RR[i+1], .05)
    return L
PR = prims()
def sdf(p, full=False):
    d = None; B = np.full((len(EB), len(p)), 9.) if full else None
    for b, fn, k in PR:
        x = fn(p)
        if full: B[EI[b]] = np.minimum(B[EI[b]], x)
        if d is None: d = x; continue
        h = np.maximum(k-np.abs(d-x), 0)/k; d = np.minimum(d, x)-h*h*k*.25
    # ขมับบุ๋ม
    for s in (-1, 1): x = sell(p, (s*.43, 2.56, 1.62), (.10, .15, .15)); h = np.maximum(.10-np.abs(d+x), 0)/.10; d = np.maximum(d, -x)+h*h*.025
    return (d, B) if full else d
def rings(p):   # รอยย่นงวงและข้อเข่าเป็นรูปทรงจริง
    o = np.zeros(len(p)); T = np.array(TR); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(T, axis=0), axis=1))]; best = np.full(len(p), 9.); S = np.zeros(len(p))
    for i in range(8): a, b = T[i], T[i+1]; d = b-a; t = np.clip((p-a)@d/(d@d), 0, 1); r = np.linalg.norm(p-a-t[:, None]*d, axis=1); m = r < best; best = np.where(m, r, best); S = np.where(m, s[i]+t*(s[i+1]-s[i]), S)
    k = sm(.18, .5, S)*(best < .3); return S, k
def body(res=.024):
    lo, hi = V(-.95, -.02, -1.75), V(.95, 3.05, 2.5); ax = [np.arange(lo[i], hi[i], res) for i in range(3)]; P = np.stack(np.meshgrid(*ax, indexing='ij'), -1); sh = P.shape[:3]; d = np.concatenate([sdf(c) for c in np.array_split(P.reshape(-1, 3), 24)]).reshape(sh); d = np.maximum(d, .012-P[..., 1])
    v, f, _, _ = marching_cubes(d, 0, spacing=(res,)*3); v = v+lo
    if np.einsum('ij,ij->i', np.cross(v[f[:, 1]]-v[f[:, 0]], v[f[:, 2]]-v[f[:, 0]]), v[f[:, 0]]-v.mean(0)).sum() < 0: f = f[:, ::-1]
    v = G.lap(v, f, 4); S, k = rings(v); n = nrm(v, f); v = v-n*(.0048*k*(np.abs(np.sin(S*math.pi/.072))**6))[:, None]
    _, B = sdf(v, True); W = np.exp(-np.clip(B-B.min(0), 0, 1)/.028).T; W /= W.sum(1, keepdims=True); W = G.smw(W, f, 16)
    c = W[f].mean(1).argmax(1); g = {n: i for i, n in enumerate(EN)}; cls = np.zeros(len(f), int); m = v[f].mean(1); side = (m[:, 0] > 0).astype(int)
    grp = lambda *n: np.isin(c, [EI[x] for x in n]); cls = np.where(grp('body'), 2+side, cls); cls = np.where(grp('head', 't1'), 4+side, cls); cls = np.where(grp('t2', 't3', 't4'), 6+side, cls)
    for i, L in enumerate(('fR', 'fL', 'bR', 'bL')): cls = np.where(grp(L+'u', L+'l', L+'f'), 8+i*2+(m[:, 2] > {'f': .69, 'b': -.95}[L[0]]), cls)
    return v, f, W, cls
def hit(o, d, t0=0., t1=2.5, off=0.):
    """ยิงเส้นจากนอกเข้าหาตัวช้าง คืนจุดบนผิวที่ห่าง off"""
    o = np.asarray(o, float).reshape(-1, 3); d = np.broadcast_to(np.asarray(d, float), o.shape); t = np.full(len(o), t0)
    for _ in range(70): t = np.minimum(t+(sdf(o+d*t[:, None])-off)*.8, t1)
    return o+d*t[:, None], t < t1-.01
def one(b): w = np.zeros(len(EB)); w[EI[b]] = 1; return w
def ear(s):
    """ใบหูช้างเอเชีย ขอบบนพับมาหน้า ขอบล่างแหลม"""
    O = np.array([(-.02, .30), (.16, .38), (.34, .34), (.48, .20), (.53, .02), (.48, -.18), (.38, -.36), (.27, -.52), (.17, -.60), (.08, -.50), (.0, -.30), (-.05, 0)]); n = 56; t = np.linspace(0, len(O), n, endpoint=False); i = t.astype(int); k = (t-i)[:, None]; q = lambda j: O[(i+j) % len(O)]; E_ = .5*(2*q(0)+(-q(-1)+q(1))*k+(2*q(-1)-5*q(0)+4*q(1)-q(2))*k*k+(-q(-1)+3*q(0)-3*q(1)+q(2))*k**3)
    m = 15; r = np.linspace(.02, 1, m); c = V(.10, -.02); U = c+(E_-c)*r[:, None, None]; u, w = U[..., 0], U[..., 1]; u, w = u, w; rip = .020*np.sin(w*19+u*5)*sm(.20, .5, u)+.012*np.sin(w*31)*sm(.3, .5, u); fold = -.11*sm(.20, .40, w)*sm(.0, .2, u); cup = .10*np.sin(np.clip(u/.53, 0, 1)*2.6)+fold+rip+.05*sm(-.25, -.6, w)
    X = np.array([.70, 0, -.714]); N = np.array([.714, 0, .70]); th = .011*(1-.55*r[:, None])+.002; P0 = V(.345, 2.42, 1.42); base = P0+1.22*u[..., None]*X+1.20*w[..., None]*V(-.10, 1, .10)+cup[..., None]*N; A = base+N*th[..., None]; Bk = base-N*th[..., None]; uv = np.stack([u, w], -1); a = grid(A, uv, True); b = grid(Bk, uv, True, flip=True); rim = grid(np.stack([A[-1], (A[-1]+Bk[-1])/2+(E_-c)[:, :1]*X*.008, Bk[-1]], 0), np.stack([np.stack([np.arange(n)*.04, np.full(n, j*.012)], -1) for j in range(3)], 0), True); g = join(a, b, rim); v, f, x = g
    if s < 0: v = v*V(-1, 1, 1); f = f[:, ::-1]; x = x[:, ::-1]
    return v, f, x, np.r_[np.ones(len(a[0])), np.zeros(len(b[0])), np.ones(len(rim[0]))]
def ease(a, b, t): return sm(a, b, t)
def pose(c, t):
    """ท่าช้าง -> การหมุนต่อกระดูก + เป้าเท้า"""
    S, C = math.sin, math.cos; a = t*2*math.pi; R = {}; h = V(0, 0, 0); F = {k: V(0, 0, 0, 0) for k in ('fR', 'fL', 'bR', 'bL')}; root = np.eye(3); ry = 0.
    if c in (0, 4): R = dict(body=(.006*S(a), 0, .008*S(a)), head=(.03*S(a), .06*S(a), 0), t1=(.05*S(a), 0, .09*S(a)), t2=(.07*S(a+.7), 0, .13*S(a+.5)), t3=(.10*S(a+1.4), 0, .14*S(a+1)), t4=(.16*S(a+2), 0, .1*S(a+1.4)), earR=(0, .30*S(2*a)+.1, 0), earL=(0, -.30*S(2*a)-.1, 0), tl1=(0, 0, .18*S(2*a)), tl2=(0, 0, .22*S(2*a-.8))); h = V(.012*S(a), -.012+.006*C(a), 0)
    if c == 1:
        R = dict(body=(.014*S(2*a), .02*S(a), .030*S(a)), head=(.06*S(2*a), 0, .02*S(a)), t1=(.10*S(2*a+1), 0, .07*S(a)), t2=(.12*S(2*a), 0, .1*S(a+.5)), t3=(.14*S(2*a-.8), 0, .12*S(a+1)), t4=(.2*S(2*a-1.5), 0, .1*S(a+1.4)), earR=(0, .24*S(2*a)+.08, 0), earL=(0, -.24*S(2*a)-.08, 0), tl1=(.08*S(2*a), 0, .2*S(a)), tl2=(.1*S(2*a), 0, .25*S(a-.8))); h = V(.03*S(a), -.05+.022*C(2*a), 0); D = 2.5; st = .62
        for k, o in (('bR', 0), ('fR', .22), ('bL', .5), ('fL', .72)):
            u = (t+o) % 1; z0 = D*st/2
            if u < st: F[k] = V(0, 0, z0-D*u, .28*sm(.72, 1, u/st)-.10*(1-sm(0, .2, u/st)))
            else: q = (u-st)/(1-st); F[k] = V(0, .20*S(q*math.pi)**1.2, -z0+2*z0*(q*q*(3-2*q)), .55*S(min(1, q*1.5)*math.pi)*(q < .67)+.28*(1-sm(0, .2, q))-.10*sm(.7, 1, q))
    if c == 2:
        u = ease(0, .32, t)-ease(.36, .50, t); d = ease(.36, .50, t)-ease(.65, 1, t); R = dict(body=(-.10*u+.06*d, 0, 0), head=(-.26*u+.30*d, .12*u-.16*d, 0), t1=(-.7*u-.2*d, 0, 0), t2=(-.9*u-.1*d, 0, 0), t3=(-.9*u, 0, 0), t4=(-.6*u, 0, 0), earR=(0, .7*u+.1, 0), earL=(0, -.7*u-.1, 0), tl1=(-.3*u, 0, 0)); h = V(0, -.02-.03*d, .32*d-.06*u); F['fR'] = V(0, .42*u+.02*d, .30*u+.42*d, .4*u); F['fL'] = V(0, 0, .22*d, 0)
    if c == 3:
        f = ease(0, .75, t); root = axang((0, 0, 1), 1.40*f); ry = .58*f; h = V(-.35*f, -1.12*f, 0); R = dict(head=(.18*f, .15*f, 0), t1=(-.3*f, 0, 0), t2=(-.4*f, 0, 0), t3=(-.3*f, 0, 0), earL=(0, -.3*f, 0), tl1=(0, 0, .3*f)); F['fR'] = V(0, .15*f, .35*f, .3*f); F['fL'] = V(0, .05*f, -.25*f, .2*f); F['bR'] = V(0, .12*f, .3*f, .3*f); F['bL'] = V(0, 0, -.2*f, 0)
    return R, h, F, root, ry
def ik2(a, b0, c0, tgt, fwd):
    l1, l2 = np.linalg.norm(b0), np.linalg.norm(c0); d = tgt-a; L = min(np.linalg.norm(d), (l1+l2)*.9995); n = unit(d); k = (l1*l1-l2*l2+L*L)/(2*L); h = math.sqrt(max(0, l1*l1-k*k)); p = unit(V(0, 0, fwd)-n*(n[2]*fwd)); return a+n*k+p*h, a+n*L
def solve(c, t):
    """คืน [(R, T)] ต่อกระดูก เป็นเมทริกซ์ skinning"""
    r, h, F, root, ry = pose(c, t); H = [V(*b[2]) for b in EB]; R, P = [None]*len(EB), [None]*len(EB)
    for i, (n, pa, _) in enumerate(EB):
        e = r.get(n, (0, 0, 0)); q = axang((0, 1, 0), e[1])@axang((1, 0, 0), e[0])@axang((0, 0, 1), e[2])
        if n[:2] in F and n not in EN[:8]: continue
        if pa < 0: R[i] = q; P[i] = H[i]+h
        else: R[i] = R[pa]@q; P[i] = R[pa]@(H[i]-H[pa])+P[pa]
    for k, o in F.items():
        u, l, f = EI[k+'u'], EI[k+'l'], EI[k+'f']; a = R[0]@(H[u]-H[0])+P[0]; piv = H[f]+o[:3]; lift = .22*(1-math.cos(o[3])); piv = piv+V(0, lift*.6, 0); fw = -1 if k[0] == 'f' and 0 else 1
        K, A = ik2(a, H[l]-H[u], H[f]-H[l], piv, 1 if k[0] == 'b' else -.35 if c != 1 else 1)
        rot = lambda d0, d1: (lambda ax, s, co: axang(ax/s, math.atan2(s, co)) if s > 1e-6 else np.eye(3))(np.cross(unit(d0), unit(d1)), np.linalg.norm(np.cross(unit(d0), unit(d1))), unit(d0)@unit(d1))
        R[u] = rot(H[l]-H[u], K-a); P[u] = a; R[l] = rot(H[f]-H[l], A-K); P[l] = K; R[f] = axang((1, 0, 0), o[3]); P[f] = A
    return [(root@R[i], root@(P[i]-V(0, 0, 0))-root@R[i]@H[i]+V(0, ry, 0)) for i in range(len(EB))]
