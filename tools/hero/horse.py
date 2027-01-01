"""ม้าศึกแบบละเอียด: ปั้นด้วยระยะผิวแบบเดียวกับช้าง แล้วใส่อานญี่ปุ่น บังเหียน และพู่แดง"""
import beast; from beast import *
HB = [('body', -1, (0, 1.16, -.05)), ('neck', 0, (0, 1.36, .46)), ('head', 1, (0, 1.84, .90)), ('earR', 2, (-.055, 1.96, .88)), ('earL', 2, (.055, 1.96, .88)),
      ('fRu', 0, (-.15, 1.06, .42)), ('fRl', 5, (-.15, .60, .45)), ('fRf', 6, (-.15, .21, .43)), ('fLu', 0, (.15, 1.06, .42)), ('fLl', 8, (.15, .60, .45)), ('fLf', 9, (.15, .21, .43)),
      ('bRu', 0, (-.15, 1.14, -.56)), ('bRl', 11, (-.155, .57, -.80)), ('bRf', 12, (-.155, .21, -.74)), ('bLu', 0, (.15, 1.14, -.56)), ('bLl', 14, (.155, .57, -.80)), ('bLf', 15, (.155, .21, -.74)), ('tl1', 0, (0, 1.36, -.86)), ('tl2', 17, (0, 1.06, -1.04))]
HN = [b[0] for b in HB]; HI = {n: i for i, n in enumerate(HN)}
def prims():
    L = []; e = lambda b, c, r, k: L.append((b, lambda p: sell(p, c, r), k)); c = lambda b, a, d, ra, rb, k: L.append((b, lambda p: scone(p, a, d, ra, rb), k))
    e('body', (0, 1.17, .34), (.235, .315, .33), .1); e('body', (0, 1.145, -.08), (.270, .290, .46), .20); e('body', (0, 1.205, -.54), (.262, .292, .33), .20); c('body', (0, 1.36, .26), (0, 1.33, -.30), .085, .10, .16); c('body', (0, 1.36, -.52), (0, 1.33, -.80), .12, .065, .14)
    for s, S in ((-1, 'R'), (1, 'L')):
        e('body', (s*.135, 1.10, .46), (.110, .235, .165), .09); e('body', (s*.135, 1.10, -.58), (.155, .275, .235), .11)
        c('f'+S+'u', (s*.155, 1.02, .42), (s*.15, .66, .45), .100, .061, .07); e('f'+S+'l', (s*.15, .605, .455), (.050, .066, .054), .04); c('f'+S+'l', (s*.15, .57, .445), (s*.15, .27, .43), .043, .034, .04); e('f'+S+'f', (s*.15, .215, .425), (.043, .050, .048), .03); c('f'+S+'f', (s*.15, .19, .435), (s*.15, .105, .485), .035, .041, .03); c('f'+S+'f', (s*.15, .080, .497), (s*.15, .016, .522), .050, .064, .018)
        c('b'+S+'u', (s*.15, 1.04, -.50), (s*.160, .84, -.50), .165, .112, .10); c('b'+S+'u', (s*.160, .84, -.50), (s*.155, .60, -.765), .110, .055, .08); e('b'+S+'l', (s*.155, .595, -.795), (.045, .068, .058), .04); c('b'+S+'l', (s*.155, .55, -.79), (s*.155, .27, -.745), .045, .036, .04); e('b'+S+'f', (s*.155, .215, -.745), (.043, .050, .048), .03); c('b'+S+'f', (s*.155, .19, -.735), (s*.155, .105, -.685), .036, .041, .03); c('b'+S+'f', (s*.155, .080, -.672), (s*.155, .016, -.648), .049, .062, .018)
        e('head', (s*.050, 1.715, .965), (.048, .115, .095), .05); c('head', (s*.058, 1.795, 1.055), (s*.064, 1.785, 1.030), .030, .030, .03); e('head', (s*.034, 1.475, 1.285), (.030, .034, .036), .03); c('ear'+S, (s*.050, 1.91, .895), (s*.062, 2.035, .905), .034, .006, .02)
    for s in (-1, 1): e('body', (s*.215, 1.16, .40), (.040, .19, .10), .05); e('body', (s*.235, 1.16, -.60), (.055, .20, .15), .06); e('body', (s*.10, .985, .60), (.075, .115, .07), .05)
    c('neck', (0, 1.30, .42), (0, 1.52, .64), .205, .150, .14); c('neck', (0, 1.52, .64), (0, 1.77, .83), .150, .098, .10); c('neck', (0, 1.46, .46), (0, 1.82, .76), .075, .055, .12)
    c('head', (0, 1.845, .925), (0, 1.70, 1.07), .088, .078, .05); c('head', (0, 1.72, 1.06), (0, 1.53, 1.235), .074, .054, .05); e('head', (0, 1.50, 1.262), (.050, .052, .060), .04); e('head', (0, 1.445, 1.245), (.036, .028, .042), .03)
    return L
PR = prims()
def sdf(p, full=False):
    d = None; B = np.full((len(HB), len(p)), 9.) if full else None
    q = p.copy(); nk = sm(1.25, 1.5, p[:, 1])*sm(.25, .5, p[:, 2])*sm(1.05, .85, p[:, 2]); q[:, 0] = p[:, 0]*(1+.50*nk)   # คอแบนข้าง
    for b, fn, k in PR:
        x = fn(q)
        if full: B[HI[b]] = np.minimum(B[HI[b]], x)
        if d is None: d = x; continue
        h = np.maximum(k-np.abs(d-x), 0)/k; d = np.minimum(d, x)-h*h*k*.25
    for s in (-1, 1):   # รูจมูก ร่องแก้ม
        x = sell(p, (s*.046, 1.492, 1.318), (.014, .019, .016)); h = np.maximum(.016-np.abs(d+x), 0)/.016; d = np.maximum(d, -x)+h*h*.004
        x = sell(p, (s*.092, 1.665, 1.085), (.026, .11, .035)); h = np.maximum(.04-np.abs(d+x), 0)/.04; d = np.maximum(d, -x)+h*h*.01
    return (d*.86, B) if full else d*.86
def hit(o, d, t0=0., t1=2.5, off=0.):
    o = np.asarray(o, float).reshape(-1, 3); d = np.broadcast_to(np.asarray(d, float), o.shape); t = np.full(len(o), t0)
    for _ in range(90): t = np.minimum(t+(sdf(o+d*t[:, None])-off)*.8, t1)
    return o+d*t[:, None], t < t1-.01
def one(b): w = np.zeros(len(HB)); w[HI[b]] = 1; return w
def body(res=.0135):
    lo, hi = V(-.36, -.02, -1.05), V(.36, 2.10, 1.42); ax = [np.arange(lo[i], hi[i], res) for i in range(3)]; P = np.stack(np.meshgrid(*ax, indexing='ij'), -1); sh = P.shape[:3]; d = np.concatenate([sdf(c) for c in np.array_split(P.reshape(-1, 3), 24)]).reshape(sh); d = np.maximum(d, .006-P[..., 1])
    v, f, _, _ = marching_cubes(d, 0, spacing=(res,)*3); v = v+lo
    if np.einsum('ij,ij->i', np.cross(v[f[:, 1]]-v[f[:, 0]], v[f[:, 2]]-v[f[:, 0]]), v[f[:, 0]]-v.mean(0)).sum() < 0: f = f[:, ::-1]
    v = G.lap(v, f, 3); _, B = sdf(v, True); W = np.exp(-np.clip(B-B.min(0), 0, 1)/.018).T; W /= W.sum(1, keepdims=True); W = G.smw(W, f, 12)
    c = W[f].mean(1).argmax(1); m = v[f].mean(1); side = (m[:, 0] > 0).astype(int); grp = lambda *n: np.isin(c, [HI[x] for x in n]); cls = np.where(grp('body'), 2+side, 0); cls = np.where(grp('neck'), 4+side, cls); cls = np.where(grp('head', 'earR', 'earL'), 6+side, cls)
    for i, L in enumerate(('fR', 'fL', 'bR', 'bL')): cls = np.where(grp(L+'u', L+'l', L+'f'), 8+i*2+(m[:, 0] > {'f': .15, 'b': .155}[L[0]]*(1 if L[1] == 'L' else -1)), cls)
    return v, f, W, cls
# ---------- ท่า ----------
def pose(c, t):
    S, C = math.sin, math.cos; a = t*2*math.pi; h = V(0, 0, 0); F = {k: V(0, 0, 0, 0) for k in ('fR', 'fL', 'bR', 'bL')}; root = np.eye(3); ry = 0.; R = {}
    if c == 0: R = dict(neck=(.04*S(a), .05*S(a), 0), head=(.05*S(a+.6)+.06, 0, 0), earR=(0, 0, .15*max(0, S(3*a))), earL=(0, 0, -.12*max(0, S(3*a+2))), tl1=(0, 0, .14*S(2*a)), tl2=(0, 0, .22*S(2*a-.8))); h = V(0, -.006+.004*C(a), 0); F['bL'] = V(0, .035, .07, .55)
    if c == 1:   # ควบ
        R = dict(body=(.085*S(a), 0, 0), neck=(.16*S(a+2.4)+.10, 0, 0), head=(-.10*S(a+2.2)-.04, 0, 0), earR=(-.25, 0, 0), earL=(-.25, 0, 0), tl1=(.62+.12*S(a), 0, .08*S(a)), tl2=(.12+.22*S(a-.9), 0, .10*S(a-1))); h = V(0, .015+.060*S(a+.4), 0); D = 2.35; st = .30
        for k, o in (('bR', .0), ('bL', .13), ('fR', .46), ('fL', .62)):
            u = (t-o) % 1; z0 = D*st/2; z1 = .06 if k[0] == 'f' else .10
            if u < st: q = u/st; F[k] = V(0, -.0, z1+z0-D*u, .55*sm(.65, 1, q)-.15*(1-sm(0, .25, q)))
            else: q = (u-st)/(1-st); e_ = q*q*(3-2*q); F[k] = V(0, (.34 if k[0] == 'f' else .27)*S(q*math.pi)**1.1, z1-z0-.12*S(q*math.pi*2)*(q < .5)+2*z0*e_+.10*S(q*math.pi)*(q > .5), 1.5*S(min(1, q*1.25)*math.pi)+.55*(1-sm(0, .2, q))-.15*sm(.8, 1, q))
    if c == 2:   # ยกหน้าขึ้นแล้วลง
        u = ease(0, .30, t)-ease(.36, .54, t); d = ease(.38, .52, t)-ease(.66, 1, t); R = dict(body=(-.34*u+.05*d, 0, 0), neck=(.05*u+.14*d, .10*u, 0), head=(.28*u-.05*d, 0, 0), earR=(-.3, 0, 0), earL=(-.3, 0, 0), tl1=(.45*u, 0, .1*S(a)), tl2=(.1*u, 0, .1*S(a))); h = V(0, .10*u-.03*d, -.06*u+.12*d); F['fR'] = V(0, .58*u, .06*u+.20*d, 1.3*u); F['fL'] = V(0, .42*u, .16*u+.10*d, 1.0*u)
    if c == 3:
        f = ease(0, .75, t); root = axang((0, 0, 1), 1.48*f); ry = .235*f; h = V(-.06*f, -.95*f, 0); R = dict(neck=(.45*f, .1*f, 0), head=(-.1*f, 0, .1*f), tl1=(.2*f, 0, 0)); F['fR'] = V(.0, .18*f, .18*f, .8*f); F['fL'] = V(0, .1*f, -.12*f, .5*f); F['bR'] = V(0, .14*f, -.1*f, .5*f); F['bL'] = V(0, .05*f, .12*f, .3*f); h = V(0, -.02*f, 0)
    return R, h, F, root, ry
def solve(c, t):
    r, h, F, root, ry = pose(c, t); H = [V(*b[2]) for b in HB]; R, P = [None]*len(HB), [None]*len(HB)
    for i, (n, pa, _) in enumerate(HB):
        if n[:2] in F: continue
        e = r.get(n, (0, 0, 0)); q = axang((0, 1, 0), e[1])@axang((1, 0, 0), e[0])@axang((0, 0, 1), e[2])
        if pa < 0: piv = V(0, .0, -.50) if c == 2 else V(0, 0, 0); R[i] = q; P[i] = H[i]+h+piv-q@piv
        else: R[i] = R[pa]@q; P[i] = R[pa]@(H[i]-H[pa])+P[pa]
    rot = lambda d0, d1: (lambda ax, s, co: axang(ax/s, math.atan2(s, co)) if s > 1e-6 else np.eye(3))(np.cross(unit(d0), unit(d1)), np.linalg.norm(np.cross(unit(d0), unit(d1))), unit(d0)@unit(d1))
    for k, o in F.items():
        u, l, f = HI[k+'u'], HI[k+'l'], HI[k+'f']; a = R[0]@(H[u]-H[0])+P[0]; an = o[3]; toe = V(H[f][0], .0, H[f][2]+.10); ank = toe+axang((1, 0, 0), an)@(H[f]-toe) if an > 0 else H[f]; piv = ank+o[:3]
        K, A = ik2(a, H[l]-H[u], H[f]-H[l], piv, 1 if k[0] == 'f' else -1); R[u] = rot(H[l]-H[u], K-a); P[u] = a; R[l] = rot(H[f]-H[l], A-K); P[l] = K; R[f] = axang((1, 0, 0), an); P[f] = A
    return [(root@R[i], root@P[i]-root@R[i]@H[i]+V(0, ry, 0)) for i in range(len(HB))]
# ---------- เครื่องม้า ----------
def horse():
    import gear, bl
    gear.sdf, gear.hit, gear.one, gear.EB, gear.skin = sdf, hit, one, HB, skin; m = gear.Mount(); put = m.put; tube, lathe, disc, join = gear.tube, gear.lathe, gear.disc, gear.join; tassel = gear.tassel
    v, f, W, cls = body(); o = bl.mesh('b', v, f); bl.unwrap(o, cls); g = bl.get(o); bl.bpy.data.objects.remove(o); put('body', g, 'coat', W=W, lod=(9000, 2900, 950), keep=np.clip(W[:, HI['head']], 0, 1))
    for sd in (-1, 1):
        p, _ = hit((sd*.5, 1.795, 1.052), (-sd, 0, 0), off=-.006); put('eye', disc([(.0190*math.cos(x)+1e-4, .0190*math.sin(x)) for x in np.linspace(-.1, math.pi/2, 7)], 16, tuple(p[0]), axang((0, 0, 1), -sd*math.pi/2)), 'eleye', bone='head', lod=(90, 30, 8), c=p[0], imp=1.6)
        for dy, a0 in ((.017, 1), (-.014, -1)): put('lid', tube([p[0]+V(-sd*.003, dy*.2-.006, .027), p[0]+V(sd*.009, dy*1.25, .012), p[0]+V(sd*.010, dy*1.35, -.004), p[0]+V(sd*.002, dy*.5+.004, -.026)], [.003, .006, .006, .003], 7, sub=3), 'mane', bone='head', lod=(60, 20, 0))
    for S, x, k in (('R', -.15, 'f'), ('L', .15, 'f'), ('R', -.155, 'b'), ('L', .155, 'b')):   # กีบ
        z = .522 if k == 'f' else -.648; put('hoof', lathe([(.050, .088), (.056, .070), (.067, .020), (.068, .004), (1e-4, .004)][::-1], 20, (x, 0, z-.006), sq=(1, 1.08)), 'hoof', bone=k+S+'f', lod=(160, 50, 20), imp=.8)
    rn = np.random.default_rng(3); K = []; crest = [V(0, 2.00, .865), V(0, 1.97, .80), V(0, 1.90, .735), V(0, 1.80, .665), V(0, 1.68, .59), V(0, 1.56, .50), V(0, 1.47, .40)]; q = lambda t: gear.tube_at(crest, t)
    for i in range(150):   # แผงคอ
        t = rn.random()*5.95; a = q(t); sd = 1 if rn.random() < .80 else -1; h, _ = hit((a[0], a[1]+.3, a[2]), (0, -1, -.0), off=-.008); L = .16+.13*rn.random(); b = h[0]; d = V(sd*.055, -.3*L, -.03); K.append(tube([b, b+V(sd*.030, .018, -.012), b+V(sd*(.066+.02*rn.random()), -L*.45, -.02), b+V(sd*(.092+.02*rn.random()), -L, .015*rn.normal())], [.006, .012, .0115, .001], 5, flat=.55, sub=2))
    for i in range(16): x = rn.normal()*.018; K.append(tube([V(x, 1.97, .90), V(x*1.4, 1.985, .955), V(x*2, 1.90-.02*rn.random(), 1.035), V(x*2.4, 1.80-.05*rn.random(), 1.085)], [.006, .010, .009, .001], 5, flat=.5, sub=2))
    g = join(*K); w = np.zeros((len(g[0]), len(HB))); k = sm(1.78, 1.92, g[0][:, 1]); w[:, HI['head']] = k; w[:, HI['neck']] = 1-k; put('mane', g, 'mane', W=w, lod=(3000, 800, 220), imp=.30)
    K = []
    for i in range(70): a = rn.random()*6.28; r = rn.random()**.5; K.append(tube([V(.022*r*math.cos(a), 1.385, -.845), V(.030*r*math.cos(a), 1.37+.02*r*math.sin(a), -.945), V(.055*r*math.cos(a), 1.10, -1.06+.045*r*math.sin(a)), V(.075*r*math.cos(a), .78, -1.08+.06*r*math.sin(a)), V(.045*r*math.cos(a), .42+.14*rn.random(), -1.05+.05*r*math.sin(a))], [.007, .012, .015, .012, .001], 5, sub=2))
    g = join(*K); w = np.zeros((len(g[0]), len(HB))); k = sm(1.20, .95, g[0][:, 1]); w[:, HI['tl1']] = 1-k; w[:, HI['tl2']] = k; put('tail', g, 'mane', W=w, lod=(1700, 480, 130), imp=.35)
    saddle_cloth(m); red = []; cap = []
    def strap(pl, w, name, n=0, L=.0):   # สายรัดกับพู่แดงห้อยถี่
        m.strap(pl, w, boss=.022 if n else 0, every=.11, name=name)
        if n:
            for o_, d_ in [pl[int(i)] for i in np.linspace(1, len(pl)-2, n)]: p, _ = hit(o_, d_, off=.020); red.append(tassel(p[0]-V(0, .012, 0), L, .020)); cap.append(tube([p[0]+V(0, .006, 0), p[0]-V(0, .010, 0), p[0]-V(0, .026, 0)], [.008, .015, .011], 9))
    a = np.linspace(-1.95, 1.95, 44); strap([((math.sin(x)*.7, 1.20+.02*math.cos(x), .22+.7*math.cos(x)), (-math.sin(x), 0, -math.cos(x))) for x in a], .020, 'breast', 17, .17); b = np.linspace(-1.75, 1.75, 40); strap([((math.sin(x)*.8, 1.22+.05*math.cos(x), -.30-.8*math.cos(x)), (-math.sin(x), 0, math.cos(x))) for x in b], .020, 'rump', 17, .17)
    c = np.linspace(-2.2, 2.2, 40); strap([((math.sin(x)*.7, 1.12-.7*math.cos(x), .12), (-math.sin(x), math.cos(x), 0)) for x in c], .022, 'girth')
    ax = V(0, -.74, .67); up = V(0, .67, .74); U = V(1, 0, 0)   # บังเหียน
    for at, nm in ((.315, 'nose'), (.060, 'brow')): o_ = V(0, 1.895, .905)+ax*at; r = np.linspace(-math.pi, math.pi, 34); strap([(o_+(U*math.sin(x)+up*math.cos(x))*.3, -(U*math.sin(x)+up*math.cos(x))) for x in r], .0105, nm)
    for sd in (-1, 1): strap([((sd*.35, 1.86-.74*t, .935+.67*t), (-sd, 0, 0)) for t in np.linspace(0, .42, 18)], .0100, 'cheek')
    for sd in (-1, 1): R_ = [V(sd*.052, 1.575, 1.215), V(sd*.13, 1.50, 1.02), V(sd*.17, 1.49, .78), V(sd*.13, 1.60, .52), V(sd*.05, 1.655, .26)]; t_ = tube(R_, .0075, 7, sub=5); w = np.zeros((len(t_[0]), len(HB))); k = sm(.62, 1.15, t_[0][:, 2]); b_ = sm(.45, .25, t_[0][:, 2]); w[:, HI['head']] = k; w[:, 0] = b_; w[:, HI['neck']] = 1-k-b_; put('rein', t_, 'redcord', W=w, lod=(260, 90, 24), imp=.5); put('bit', disc([(.024, 0), (.022, .006), (.014, .009), (1e-4, .010)], 18, (sd*.056, 1.575, 1.215), axang((0, 0, 1), -sd*math.pi/2)), 'goldflower', bone='head', lod=(90, 30, 10), imp=1., R=.05)
    p, _ = hit((0, 1.86, 1.5), (0, -.3, -1), off=.008); put('star', disc([(.032, 0), (.030, .006), (.020, .010), (.015, .017), (1e-4, .022)], 20, tuple(p[0]), axang((1, 0, 0), math.pi/2-.55)), 'goldflower', bone='head', lod=(180, 60, 20), imp=1.4, R=.0605)
    for k_, L, r in ((V(0, 1.545, 1.03), .30, .034), ): red.append(tassel(k_, L, r, 16)); cap.append(tube([k_+V(0, .03, 0), k_, k_-V(0, .03, 0)], [.010, .026, .020], 10))
    g = join(*red); put('tas', g, 'tassel', W=skin(g[0]), lod=(2600, 700, 180), imp=.35); g = join(*cap); put('tascap', g, 'gold', W=skin(g[0]), lod=(1100, 260, 0), imp=.5)
    # อานไม้ลงรักทอง หัวอานท้ายอานโค้งสูง โกลนลงรัก
    G_ = []; E = []
    for z, H, sg in ((.215, .165, 1), (-.255, .185, -1)):
        n, k = 23, 7; P = np.zeros((k, n, 3)); uv = np.zeros((k, n, 2))
        for i in range(k):
            for j in range(n): x = (j/(n-1)-.5)*math.pi*1.10; t = i/(k-1); ri = .225; P[i, j] = V(math.sin(x)*(ri+.012*t), 1.245+math.cos(x)*(.175+(H-.06)*t*max(0, math.cos(x))**.45), z+sg*(.035*t+.012*math.sin(t*math.pi))); uv[i, j] = (x*.25, t*.09)
        g = bl.subdiv(*grid(P, uv)); G_.append(g); E += [tube(P[-1], .0115, 8), tube(P[0], .008, 7)]
    put('arch', join(*G_), 'gilt', bone='body', lod=(1000, 320, 100), two=1, imp=1.4); put('archr', join(*E), 'gold', bone='body', lod=(900, 260, 70), imp=.7); n, k = 15, 17; P = np.zeros((k, n, 3)); uv = np.zeros((k, n, 2))
    for i in range(k):
        for j in range(n): x = (j/(n-1)-.5)*1.9; z = -.25+.46*i/(k-1); s_ = (i/(k-1)-.5)*2; P[i, j] = V(math.sin(x)*.222, 1.262+math.cos(x)*.170+.035*s_*s_, z); uv[i, j] = (x*.2, z)
    g = bl.subdiv(*grid(P, uv, flip=False)); g = g if nrm(g[0], g[1])[:, 1].mean() > 0 else (g[0], g[1][:, ::-1], g[2][:, ::-1]); put('pad', g, 'cushion', bone='body', lod=(500, 160, 50), two=1, imp=.9)
    for sd in (-1, 1): a = V(sd*.250, 1.27, .06); b = V(sd*.318, .835, .13); O_ = V(-sd*.017, .090, .012); put('leather', tube([a, a+(b-a)*.5+V(sd*.01, 0, 0), b], [.016, .015, .012], 7, flat=.4, up=(0, 0, 1), sub=3), 'redlac', bone='body', lod=(60, 24, 8), imp=.5); S_ = [V(sd*.335, .745, .20)+O_, V(sd*.335, .655, .225)+O_, V(sd*.335, .612, .12)+O_, V(sd*.335, .620, -.02)+O_]; put('stirrup', tube(S_, [.011, .016, .018, .014], 10, flat=2.6, sub=4), 'black', bone='body', lod=(140, 50, 18), imp=.8); put('stirg', join(*[tube([p+V(k*w, .010, 0) for p, w in zip(S_, (.028, .041, .046, .036))], [.0045]*4, 6, sub=4) for k in (-1, 1)]), 'gold', bone='body', lod=(120, 30, 0), imp=.5)
    return m.parts
def skin(v): d, B = sdf(v, True); W = np.exp(-np.clip(B-B.min(0), 0, 1)/.020).T; return W/W.sum(1, keepdims=True)
def saddle_cloth(m):
    """ผ้าใต้อาน ขอบทอง"""
    import gear; nz, na = 30, 40; Z = np.linspace(-.42, .30, nz); P = np.zeros((na*2+1, nz, 3))
    for sd in (-1, 1):
        for j in range(na+1): a = j/na*1.62; d = V(sd*math.sin(a), math.cos(a), 0); q, _ = hit(np.stack([0*Z, 0*Z+1.14, Z], 1)+d*.8, -d, off=.014); q[:, 0] += sd*.0; P[na+sd*j] = q
    for _ in range(3): P[1:-1] = .5*P[1:-1]+.25*(P[2:]+P[:-2])
    s_ = np.concatenate([np.zeros((1, nz)), np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=2), 0)]); s_ -= s_[na:na+1]; uv = np.stack([np.repeat(Z[None], na*2+1, 0), s_], -1); g = grid(P, uv); n = nrm(g[0], g[1]); g = g if n[len(n)//2][1] > 0 else (g[0], g[1][:, ::-1], g[2][:, ::-1]); m.put('saddle', g, 'cloth2', bone='body', lod=(1500, 460, 150), two=1, imp=1.3, hemf=(Z, np.abs(s_).max(0)), lim=(Z[0], Z[-1])); E = np.concatenate([P[0], P[1:, -1], P[-1, ::-1][1:], P[::-1, 0][1:]]); m.put('sadrim', tube(E, .0075, 7, cap=False), 'gold', bone='body', lod=(700, 200, 50), imp=.6)
