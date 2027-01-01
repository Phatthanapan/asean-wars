"""เครื่องคชาภรณ์: ผ้าปกหลัง ผ้าปกกระพอง พู่หู ปลอกงา สายรัด สัปคับ ธง แพนหางนกยูง"""
from beast import *
def skin(v): d, B = sdf(v, True); W = np.exp(-np.clip(B-B.min(0), 0, 1)/.028).T; return W/W.sum(1, keepdims=True)
class Mount:
    def __init__(s): s.parts = []
    def put(s, name, g, mat, bone=None, W=None, imp=1., lod=(1, 1, 1), **k):
        v, f, uv = g; W = np.tile(one(bone), (len(v), 1)) if bone else skin(v) if W is None else W; s.parts.append(dict(name=name, v=v, f=f, uv=uv, W=W, mat=mat, imp=imp, lod=lod, **k))
    def beast(s, tusk=1.):
        v, f, W, cls = body(); import bl; o = bl.mesh('b', v, f); bl.unwrap(o, cls); g = bl.get(o); bl.bpy.data.objects.remove(o); s.put('body', g, 'hide', W=W, imp=1., lod=(8200, 2900, 1000), keep=np.clip(W[:, EI['head']]+W[:, EI['t1']], 0, 1))
        for sd, n in ((-1, 'earR'), (1, 'earL')): a = ear(sd); s.put(n, a[:3], 'earskin', bone=n, lod=(1000, 280, 80), imp=1., fr=a[3])
        for sd in (-1, 1):   # ตา เล็บ งา
            p, _ = hit((sd*.9, 2.345, 1.765), (-sd, 0, 0), off=-.010); s.put('eye', disc([(.030*math.cos(x)+1e-4, .030*math.sin(x)) for x in np.linspace(-.1, math.pi/2, 7)], 16, tuple(p[0]), axang((0, 0, 1), -sd*math.pi/2)), 'eleye', bone='head', lod=(90, 30, 10), c=p[0], imp=1.6)
            for dy, a0 in ((.026, 1), (-.022, -1)): s.put('lid', tube([p[0]+V(-sd*.004, dy*.2, .045), p[0]+V(sd*.014, dy*1.25, .022), p[0]+V(sd*.016, dy*1.45, -.005), p[0]+V(sd*.004, dy*.6, -.042)], [.007, .012, .012, .006], 7, sub=3), 'hide', bone='head', lod=(70, 20, 0))
            for k, z0 in (('f', .71), ('b', -.97)):
                for a in (-.95, -.48, 0, .48, .95): b = ('fR' if sd < 0 else 'fL') if k == 'f' else ('bR' if sd < 0 else 'bL'); r = .205 if k == 'f' else .195; c = V(sd*.40+math.sin(a)*r*.93, .075, z0+math.cos(a)*r*.93); s.put('nail', disc([(.040, -.006), (.036, .012), (.022, .020), (1e-4, .022)], 12, tuple(c), axang((0, 1, 0), a)@axang((1, 0, 0), math.pi/2-.25)), 'nail', bone=b+'f', lod=(40, 14, 0), imp=.8)
            T = [(sd*.205, 1.98, 1.95), (sd*.235, 1.79, 2.17), (sd*.285, 1.63, 2.44), (sd*.320, 1.56, 2.76), (sd*.315, 1.62, 3.08), (sd*.275, 1.76, 3.34)]; T = [V(*T[0])+(V(*q)-V(*T[0]))*tusk for q in T]; s.put('tusk', tube(T, [.074, .072, .066, .056, .038, .006], 16, sub=4), 'ivory', bone='head', lod=(520, 170, 60), imp=1.)
            q = lambda t: tube_at(T, t); R_ = []
            for t, w, r in ((1.35, .075, .0735), (2.45, .045, .0655), (3.35, .030, .0555)): a, b = q(t), q(t+.08); d = unit(b-a); R_.append(tube([a-d*w*.62, a-d*w*.5, a-d*w*.16, a, a+d*w*.16, a+d*w*.5, a+d*w*.62], [r, r+.011, r+.004, r+.009, r+.004, r+.011, r], 20))
            s.put('tuskring', join(*R_), 'gold', bone='head', lod=(560, 170, 50), imp=.9)
        s.put('tail', tube([(0, 2.14, -1.52), (0, 1.90, -1.72), (0, 1.55, -1.79), (0, 1.22, -1.80), (0, 1.02, -1.80)], [.080, .062, .042, .030, .024], 12, sub=3), 'hide', W=np.array([one('tl1') if y > 1.5 else one('tl2') for y in tube([(0, 2.14, -1.52), (0, 1.90, -1.72), (0, 1.55, -1.79), (0, 1.22, -1.80), (0, 1.02, -1.80)], .01, 12, sub=3)[0][:, 1]]), lod=(200, 70, 24)); rn = np.random.default_rng(2)
        s.put('tailhair', join(*[tube([(.02*math.sin(a), 1.10, -1.80+.02*math.cos(a)), (.045*math.sin(a), .95, -1.80+.05*math.cos(a)), (.03*math.sin(a), .72-.1*rn.random(), -1.80+.03*math.cos(a))], [.006, .017, .002], 5) for a in np.linspace(0, 6.28, 12, endpoint=False)]), 'hairblk', bone='tl2', lod=(200, 70, 24))
    def saddle(s, z0=-1.20, z1=.42, y1=1.34, mat='saddle', fr=True):
        """ผ้าปกหลัง ทิ้งชายตรงลงข้างลำตัว ริมหยักมีพู่"""
        nz, na = 46, 64; Z = np.linspace(z0, z1, nz); P = np.zeros((na*2+1, nz, 3)); hem = lambda z: y1+.055*np.cos((z-z0)/(z1-z0)*2*math.pi*5)-.05*np.sin((z-z0)/(z1-z0)*math.pi)
        for sd in (-1, 1):
            col = []; 
            for j in range(na+1):
                t = j/na; a = min(t/.52, 1)*1.45; dirn = V(sd*math.sin(a), math.cos(a), 0); o = V(0, 1.72, 0)+np.stack([0*Z, 0*Z, Z], 1)+dirn*1.6; q, _ = hit(o, -dirn, off=.030)
                if t > .52: k = (t-.52)/.48; q = np.stack([col[-1][:, 0]*1., 0*Z, Z], 1); q[:, 1] = ytop*(1-k)+hem(Z)*k; h, ok = hit(np.stack([0*Z+sd*1.6, q[:, 1], Z], 1), (-sd, 0, 0), off=.030); q[:, 0] = np.where(sd*h[:, 0] > sd*q[:, 0], h[:, 0], q[:, 0])+sd*.0035*k*np.sin(Z*22+sd)
                else: ytop = q[:, 1].copy()
                col.append(q)
            for j, q in enumerate(col): P[na+sd*j] = q
        for _ in range(2): P[1:-1] = .5*P[1:-1]+.25*(P[2:]+P[:-2])
        s_ = np.concatenate([np.zeros((1, nz)), np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=2), 0)]); s_ -= s_[na:na+1]; uv = np.stack([np.repeat(Z[None], na*2+1, 0), s_], -1); g = grid(P, uv); n = nrm(g[0], g[1]); g = g if n[len(n)//2][1] > 0 else (g[0], g[1][:, ::-1], g[2][:, ::-1]); hL = np.abs(s_).max(0)
        W = np.tile(one('body'), (len(g[0]), 1)); s.put('saddle', g, mat, W=W, lod=(3400, 1000, 320), two=1, imp=1.15, z0=z0, z1=z1, hemf=(Z, hL), lim=(z0, z1)); s.sad = (Z, P, hL); E = []
        for e in (P[0], P[-1]): E.append(tube(e, .011, 6))
        s.put('sadrim', join(*E, *[tube(P[:, i], .010, 6) for i in (0, -1)]), 'gold', bone='body', lod=(1500, 360, 90), imp=.5)
        T = []; C = []
        for e in (P[0], P[-1]):
            for i in range(0, 5):
                j = int((i+.5)/5*(nz-1)); p = e[j]; T.append(tassel(p-V(0, .03, 0), .17, .026)); C.append(tube([p+V(0, .01, 0), p-V(0, .02, 0), p-V(0, .045, 0)], [.014, .026, .018], 10))
        s.put('sadtas', join(*T), 'tassel', bone='body', lod=(900, 260, 80), imp=.35); s.put('sadcap', join(*C), 'gold', bone='body', lod=(400, 90, 0), imp=.6)
    def head(s, mat='headcloth'):
        """ผ้าปกกระพอง ปลายแหลมลงโคนงวง ขอบทองมีพู่"""
        m, n = 54, 33; vv = np.linspace(0, 1, m); yT, yB = 2.965, 1.93; w = lambda t: np.interp(t, [0, .12, .40, .58, .80, .93, 1], [.20, .30, .315, .24, .135, .075, .012]); P = np.zeros((m, n, 3))
        for i, t in enumerate(vv):
            x = np.linspace(-1, 1, n)*w(t)
            if t < .30: a = (1-t/.30)*.95; o = np.stack([x, 0*x+2.50, 0*x+1.50], 1); d = V(0, math.sin(a), math.cos(a)); q, _ = hit(o+d*1.3, -d, off=.017)
            else: y = yr+(yB-yr)*(t-.30)/.70; q, _ = hit(np.stack([x, 0*x+y, 0*x+3.0], 1), (0, 0, -1), off=.017)
            P[i] = q; yr = q[:, 1].mean() if t < .30 else yr
        for _ in range(3): P[1:-1] = .5*P[1:-1]+.25*(P[2:]+P[:-2])
        s_ = np.concatenate([np.zeros((1, n)), np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=2), 0)]); xs = np.array([np.linspace(-1, 1, n)*w(t) for t in vv]); uv = np.stack([xs, s_], -1); g = grid(P, uv); nn = nrm(g[0], g[1]); g = g if nn[len(nn)//2][2] > 0 else (g[0], g[1][:, ::-1], g[2][:, ::-1])
        W = skin(g[0]); s.put('headcloth', g, mat, W=W, lod=(1700, 520, 190), imp=1.5, two=1, wf=(s_[:, n//2], np.array([w(t) for t in vv]))); E = np.concatenate([P[:, 0], P[::-1, -1]]); s.put('headrim', tube(E, .012, 7), 'gold', W=skin(tube(E, .012, 7)[0]), lod=(900, 240, 80), imp=.7)
        # ดาวทองกลางหน้าผาก และพู่ริม
        c, _ = hit((0, 2.58, 3), (0, 0, -1), off=.02); s.parts[[p['name'] for p in s.parts].index('headcloth')]['cy'] = float(np.interp(-c[0][1], -P[:, n//2, 1], s_[:, n//2])); s.put('star', disc([(.085, 0), (.080, .012), (.062, .016), (.056, .026), (.036, .030), (.030, .042), (1e-4, .050)], 24, tuple(c[0]), axang((1, 0, 0), math.pi/2-.22)), 'goldflower', bone='head', lod=(260, 80, 30), imp=1.4, c=c[0], R=.085); T = []; C = []
        for i in range(8, m-6, 6):
            for e, sg in ((P[i, 0], -1), (P[i, -1], 1)): p = e+V(sg*.012, -.01, .006); T.append(tassel(p, .085, .014)); C.append(tube([p+V(0, .012, 0), p, p-V(0, .016, 0)], [.008, .015, .010], 8))
        g = join(*T); s.put('headtas', g, 'tassel', W=skin(g[0]), lod=(700, 180, 0), imp=.35); g = join(*C); s.put('headcap', g, 'gold', W=skin(g[0]), lod=(340, 70, 0), imp=.5)
        for sd in (-1, 1):   # พู่หู จามรีขาวใหญ่ครอบทอง
            p, _ = hit((sd*1.0, 2.50, 1.44), (-sd, 0, 0), off=.055); p = p[0]; s.put('earcap', lathe([(.012, .055), (.030, .050), (.036, .030), (.058, .010), (.062, -.006), (.050, -.014), (.066, -.040), (.060, -.050)][::-1], 22, tuple(p)), 'gold', bone='head', lod=(420, 120, 40), imp=.9); r = np.random.default_rng(5); K = []
            for i in range(80): a = r.random()*6.28; q = r.random()**.5; K.append(tube([p+V(.04*q*math.cos(a), -.045, .04*q*math.sin(a)), p+V(.075*q*math.cos(a), -.20, .085*q*math.sin(a)), p+V(.085*q*math.cos(a)+sd*.01, -.38, .09*q*math.sin(a)), p+V(.075*q*math.cos(a)+sd*.02, -.55-.10*r.random(), .085*q*math.sin(a))], [.009, .013, .012, .001], 5, sub=2))
            s.put('eartuft', join(*K), 'yak', bone='head', lod=(1500, 420, 130), imp=.4)
    def strap(s, pl, w=.040, mat='strap', boss=.0, every=.2, closed=False, name='strap', bells=False):
        """สายรัดทาบผิว pl คือรายการ (จุดนอก, ทิศยิง)"""
        q = []; 
        for o, d in pl: h, _ = hit(o, d, off=.014); q.append(h[0])
        q = np.array(q)
        for _ in range(2): r = q.copy(); q[1:-1] = .5*r[1:-1]+.25*(r[2:]+r[:-2])
        n = unit(np.stack([(sdf(q+V(*e)*.01)-sdf(q-V(*e)*.01)) for e in np.eye(3)], 1)); T = unit(np.gradient(q, axis=0)); S = unit(np.cross(n, T)); G_ = np.stack([q-S*w-n*.008, q-S*w*.92+n*.006, q+n*.010, q+S*w*.92+n*.006, q+S*w-n*.008], 1); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; uv = np.stack([np.repeat(np.array([[-w-.01, -w, 0, w, w+.01]]), len(q), 0), np.repeat(L[:, None], 5, 1)], -1); g = grid(G_, uv); m = nrm(g[0], g[1]).reshape(len(q), 5, 3)[:, 2]
        if (m*n).sum() < 0: g = (g[0], g[1][:, ::-1], g[2][:, ::-1])
        s.put(name, g, mat, W=skin(g[0]), lod=(500, 150, 50), imp=.9, w=w); B = []; K = []
        if boss:
            for l in np.arange(every/2, L[-1], every):
                p = np.array([np.interp(l, L, q[:, i]) for i in range(3)]); nn = unit(np.array([np.interp(l, L, n[:, i]) for i in range(3)])); x = unit(np.cross(nn, V(0, 0, 1) if abs(nn[2]) < .9 else V(0, 1, 0))); Rm = np.stack([x, nn, np.cross(x, nn)], 1); B.append(disc([(boss, 0), (boss*.94, .010), (boss*.70, .012), (boss*.62, .022), (boss*.3, .030), (1e-4, .034)], 18, tuple(p+nn*.008), Rm))
                if bells: K.append(lathe([(.012, .030), (.022, .022), (.030, -.005), (.034, -.040), (.042, -.055), (.038, -.060), (.030, -.045)][::-1], 14, tuple(p+nn*.030-V(0, .085, 0))))
            g = join(*B); s.put(name+'b', g, 'goldflower', W=skin(g[0]), lod=(130*len(B), 40*len(B), 12*len(B)), imp=1.1, R=boss)
            if K: g = join(*K); s.put(name+'k', g, 'gold', W=skin(g[0]), lod=(110*len(K), 30*len(K), 0), imp=.8)
    def harness(s):
        a = np.linspace(-2.5, 2.5, 44); s.strap([((math.sin(x)*1.3, 1.95-1.3*math.cos(x), .98+.30*max(0, math.cos(x))), (-math.sin(x), math.cos(x), -.12)) for x in a], .048, boss=.062, every=.27, name='breast', bells=True)
        b = np.linspace(-1.25, 1.25, 30); s.strap([((math.sin(x)*1.5, 1.98+.16*math.cos(x), -.62-1.5*math.cos(x)), (-math.sin(x), 0, math.cos(x))) for x in b], .040, boss=.046, every=.24, name='rump')
        c = np.linspace(-2.05, 2.05, 40); s.strap([((math.sin(x)*1.4, 1.75-1.4*math.cos(x), .12), (-math.sin(x), math.cos(x), 0)) for x in c], .034, name='girth')
    def seat(s, rail='gilt'):
        """สัปคับเตี้ยลงรักปิดทอง มุมงอน หัวท้ายเชิดเหมือนกลีบบัว"""
        y = 2.80; z0, z1 = -.98, .08; W_ = .40; zc = (z0+z1)/2; hl = (z1-z0)/2
        s.put('seatb', join(box((0, y-.03, zc), (W_, .030, hl)), *[box((sd*.30, y-.13, z), (.045, .10, .05)) for sd in (-1, 1) for z in (z0+.12, zc, z1-.12)]), 'redlac', bone='body', lod=(300, 120, 44), imp=.6); s.put('cush', box((0, y+.035, zc), (W_*.90, .040, hl*.93), bev=.5), 'cushion', bone='body', lod=(80, 44, 12), imp=.7)
        def panel(pts, d, H0, H1):   # แผงข้างโค้งงอน
            n = 25; P = []; t = np.linspace(-1, 1, n); up = H0+(H1-H0)*np.abs(t)**2.6
            for k, (u, off) in enumerate(((0, 0), (.33, .012), (.66, .020), (1, .036))): P.append(pts(t)+np.outer(up*u, V(0, 1, 0))+np.outer(off*np.ones(n), d)*2)
            return grid(np.array(P), np.stack([np.repeat((t*hl)[None], 4, 0), np.outer((0, .33, .66, 1), up)], -1)), P[-1]
        G_ = []; R_ = []; 
        for sd in (-1, 1): g, e = panel(lambda t: np.stack([0*t+sd*W_, 0*t+y-.01, zc+t*hl], 1), V(sd, 0, 0), .13, .30); G_.append(g); R_.append(tube(e, .017, 8))
        for z, sg, H in ((z0, -1, .26), (z1, 1, .17)): g, e = panel(lambda t: np.stack([t*W_, 0*t+y-.01, 0*t+z], 1), V(0, 0, sg), H, .30); G_.append(g); R_.append(tube(e, .017, 8))
        s.put('seatp', join(*G_), rail, bone='body', lod=(800, 260, 90), two=1, imp=1.1); P = []
        for sd in (-1, 1):
            for z, sg in ((z0, -1), (z1, 1)): b = V(sd*(W_+.07), y+.27, z+sg*.07); P += [tube([b-V(0, .32, 0)-V(sd*.06, 0, sg*.06), b, b+V(sd*.015, .05, sg*.015)], [.018, .018, .016], 8), lathe([(1e-4, .17), (.008, .13), (.018, .09), (.012, .075), (.030, .050), (.034, .03), (.018, .012), (.024, .0)][::-1], 12, tuple(b+V(0, .03, 0)))]
        s.put('seatr', join(*R_, *P), 'gold', bone='body', lod=(1600, 440, 130), imp=.8)
    def flags(s, mat='team', y=5.0, h=.95, w=.62):
        """ธงหางนกแซงแซว ปักหลังสัปคับ"""
        for sd in (-1, 1):
            b, e = V(sd*.40, 2.75, -1.00), V(sd*.62, y, -1.25); s.put('pole', tube([b, e], [.016, .012], 8), 'redlac', bone='body', lod=(40, 20, 10), imp=.4); s.put('finial', lathe([(1e-4, .24), (.010, .17), (.030, .11), (.020, .08), (.034, .05), (.014, .02), (.020, 0)][::-1], 12, tuple(e)), 'gold', bone='body', lod=(200, 60, 20), imp=.8)
            n, m = 22, 13; P = np.zeros((m, n, 3)); uv = np.zeros((m, n, 2))
            for j in range(n):
                t = j/(n-1)
                for i in range(m): u = i/(m-1); cut = 1-.42*max(0, 1-abs(u-.5)*2)*1.; L = w*(.62+.38*abs(u-.5)*2)*t; p = e+(b-e)*((.02+h*u*(1-.10*t))/np.linalg.norm(b-e)); P[i, j] = p+V(sd*.05*math.sin(t*5.5+u*1.5)*t, -.10*t*t, -L*1.55); uv[i, j] = (L*1.55, h*u)
            s.put('flag', grid(P, uv), 'flag', bone='body', lod=(460, 150, 50), two=1, imp=.9, w=w*1.55, h=h)
    def parasol(s, tiers=1):
        """พระกลดหรือฉัตร ปักกลางท้ายสัปคับ ใช้ผ้าซับซ้อนชั้น ระบายทองรอบ"""
        b, t = V(0, 2.72, -1.02), V(0, 4.72+.16*tiers, -1.16); d = unit(t-b); R = np.stack([unit(np.cross(d, V(0, 0, 1))), d, np.cross(unit(np.cross(d, V(0, 0, 1))), d)], 1); R[:, 0] *= np.sign(np.linalg.det(R)); s.put('parap', tube([b, t], [.024, .018], 10), 'gold', bone='body', lod=(60, 30, 12), imp=.5); G_ = []
        for k in range(tiers):
            r = (.74, .52, .34)[k]; o = t+d*(-.20*(tiers-1)*1.15+k*.27-.10); n = 64; a = np.linspace(0, 2*math.pi, n, endpoint=False); pr = np.array([(1e-4, .30*r), (r*.18, .27*r), (r*.40, .205*r), (r*.62, .125*r), (r*.82, .050*r), (r, -.035*r)]); pr = np.stack([np.interp(np.linspace(0, 5, 21), range(6), pr[:, i]) for i in (0, 1)], 1); sc = 1-.022*np.abs(np.sin(a*8)); P = np.stack([pr[:, :1]*np.sin(a)*sc, pr[:, 1:]+0*a-.018*r*(pr[:, :1]/r)**2*np.cos(a*16)*0, pr[:, :1]*np.cos(a)*sc], -1)@R.T+o; uv = np.stack([pr[:, :1]*np.sin(a), pr[:, :1]*np.cos(a)], -1); v_, f_, _ = grid(P, uv, True); g = (v_, f_, uv.reshape(-1, 2)[f_]); g = g if nrm(g[0], g[1])[:, 1].mean() > 0 else (g[0], g[1][:, ::-1], g[2][:, ::-1]); s.put('para', g, 'parasol', bone='body', lod=(1300, 420, 140), two=1, imp=.85, c=o, R=r, ribs=16)
            H = .085 if k else .11; Q = np.zeros((5, n+1, 3)); uq = np.zeros((5, n+1, 2)); aa_ = np.linspace(0, 2*math.pi, n+1)
            for i in range(5): h = i/4; Q[i] = np.stack([np.sin(aa_)*(r*(1-.022*np.abs(np.sin(aa_*8)))+.004+.010*np.sin(aa_*32)*h), 0*aa_-.035*r-h*(H-.022*np.abs(np.sin(aa_*8))), np.cos(aa_)*(r*(1-.022*np.abs(np.sin(aa_*8)))+.004+.010*np.sin(aa_*32)*h)], 1)@R.T+o; uq[i] = np.stack([aa_*r, 0*aa_+h*H], 1)
            g = grid(Q, uq); g = g if (nrm(g[0], g[1])*(g[0]-o)).sum() > 0 else (g[0], g[1][:, ::-1], g[2][:, ::-1]); s.put('para', g, 'fringe', bone='body', lod=(700, 220, 70), two=1, imp=.9, H=H); G_.append(tube([o+R@V(math.sin(x)*r*(1-.022*abs(math.sin(x*8))), -.035*r, math.cos(x)*r*(1-.022*abs(math.sin(x*8)))) for x in aa_], .010, 6, cap=False))
            for x in np.linspace(0, 2*math.pi, 16, endpoint=False): p = o+R@V(math.sin(x)*r, -.035*r-H*.95, math.cos(x)*r); G_.append(lathe([(1e-4, -.032), (.011, -.020), (.006, .0), (1e-4, .012)], 7, tuple(p)))
        e = o+d*(.30*r); G_.append(lathe([(.050, -.02), (.044, .01), (.022, .025), (.030, .045), (.018, .065), (.024, .082), (.010, .11), (.006, .18), (1e-4, .26)], 16, tuple(e), R)); s.put('paraf', join(*G_), 'gold', bone='body', lod=(1500*tiers, 380*tiers, 80*tiers), imp=.5)
def tube_at(T, t): i = min(int(t), len(T)-2); return T[i]+(T[i+1]-T[i])*(t-i)
def tassel(p, L, r, n=9):
    return join(*[tube([p, p+V(r*.8*math.cos(a), -L*.35, r*.8*math.sin(a)), p+V(r*math.cos(a), -L*(.95+.06*math.sin(a*3)), r*math.sin(a))], [r*.25, r*.42, r*.20], 5) for a in np.linspace(0, 6.283, n, endpoint=False)])
def royal_elephant(flags=True):
    m = Mount(); m.beast(); m.saddle(); m.head(); m.harness(); m.seat(); flags and m.flags(); return m
