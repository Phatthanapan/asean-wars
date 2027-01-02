"""กษัตริย์ของโหมดพิชิตโลกอีก 19 อาณาจักร และองครักษ์ของแต่ละองค์ (ตัวละครที่ผู้เล่นตั้งชื่อเอง)
ชุดส่วนใหญ่แต่งขึ้นใหม่ตามแบบแผนของแต่ละราชสำนัก ที่มีแหล่งอ่านได้ตรงๆ คือวิชัยนคร: ฉลองพระองค์ขาวปักดอกกุหลาบทอง
สร้อยเพชร หมวกผ้ายกทรงสูง และไม่สวมรองเท้า (โดมิงโก ไปช์ ผ่าน notesonindianhistory.com/2018/03/krishnadeva-raya-personal-appearance.html)"""
from guards import *; import heroes, guards
import kit7, kit_east, kit_sea
TAU = 2*math.pi; dir_ = lambda x: V(math.sin(x), 0, math.cos(x)); M7 = kit7.Man7
AS, CA, AF = ('asian', 'caucasian', 'african'); TO = dict(ind=(.66, .50, .41), turk=(.88, .76, .67), egy=(.80, .66, .56), eur=(.96, .86, .79), songhai=(1.0, .95, .90), java=(.86, .75, .66))
class King(Hero):
    """เพิ่มเสื้อคลุม หมวก ผ้าโพก สร้อย และผ้าคลุมไหล่ ต่อจาก Hero"""
    beard, shoes7 = M7.beard, M7.shoes
    def piece(s, name, lo, hi, off, keep, mat, **k):
        """ชิ้นที่มีสองข้างต้องปั้นทีละข้าง เพราะเครื่องมือเก็บเฉพาะก้อนใหญ่ที่สุด"""
        if name not in ('paul', 'vamb', 'greave'): return M7.piece(s, name, lo, hi, off, keep, mat, **k)
        for sg in (-1, 1): M7.piece(s, name, lo, hi, off, lambda p: keep(p) & (p[:, 0]*sg > 0), mat, **k)
        a, b = s.parts[-2:]; s.parts = s.parts[:-2]+[{**a, **dict(v=np.concatenate([a['v'], b['v']]), f=np.concatenate([a['f'], b['f']+len(a['v'])]), uv=np.concatenate([a['uv'], b['uv']]), W=np.concatenate([a['W'], b['W']]), lod=tuple(int(x*1.5) for x in a['lod']))}]
    def __init__(s, pal=None, skin=None, tone=None, **k):
        super().__init__(**{**dict(muscle=.72, weight=.49, age=.32, ideal=.95, H=1.75), **k}); s.pal = pal or {}; e = s.b['eyes']['helper-l-eye'][0]; s.ey, s.ez = e[1], e[2]; s.hc = (0, e[1]+.045, e[2]-.095)
        if skin: s.skin = skin
        if tone: s.tone = TO[tone]
    def clothes(s, hy=None, sl=1.62, pat=None, medal=0, flare=.085, legs=False, neck=.084, ky=None, bag=.045, hem=None):
        """เสื้อสั้น หรือเสื้อคลุมยาวถึง hy พร้อมกางเกง"""
        s.jong(mat='hjong', bag=bag, **({'ky': s.J['ftR'][1]+.05, 'hem': .014} if legs else {'ky': ky} if ky else {}))
        if hy is None: s.shirt(sleeve=sl, mat='tunic', neck=neck, hy=hem)
        else: M7.robe(s, hy, sleeve=sl, mat='tunic', flare=flare, neck=neck)
        s.parts[-1].update(cuff=np.linalg.norm(s.J['faL']-s.J['uaL'])*sl, pat=pat, medal=medal, my=s.J['uaL'][1]-.155)
    def goatee(s, L=.085, hc=(.06, .05, .045), k=1., n=12):
        """เคราแพะเส้นบางกับหนวดปลายตก"""
        v = s.b['v']; c = v[(np.abs(v[:, 0]) < .010) & (v[:, 1] < s.ey-.098) & (v[:, 1] > s.ey-.128)]; c = c[c[:, 2].argmax()]; l = v[(np.abs(v[:, 0]) < .006) & (v[:, 1] < s.ey-.058) & (v[:, 1] > s.ey-.072)]; l = l[l[:, 2].argmax()]; rn = np.random.default_rng(3); K = []
        for i in range(34 if L else 0): x = rn.uniform(-.015, .015); q = V(x, c[1]+.006+rn.uniform(-.006, .008), c[2]-.003-abs(x)*.35); h = L*(1-abs(x)*28)*rn.uniform(.8, 1.1); K.append(tube([q, q+V(x*.1, -h*.5, .010), q+V(-x*.55, -h, .004)], [.0022, .0024, .0004], 4, sub=2))
        for sg in (-1, 1):
            for i in range(n): a = i/(n-1); q = V(sg*(.003+.015*a), l[1]-.002+rn.uniform(-.0018, .0018)*k, l[2]+.001-.010*a); K.append(tube([q, q+V(sg*.012, -.004-.004*a, -.004), q+V(sg*(.019-.004*a+.006*(k-1)), (-.018-.016*a)*(1.7-.7*k), -.011)], [.0013*k, .0017*k, .0003], 4, sub=2))
        s.put('beard', join(*K), 'beard', bone='head', lod=(900, 260, 60), imp=1., hc=hc)
    def regal(s, barefoot=False, arm=True, ank=True, w=.026):
        s.belt(w=w); s.ring('fa', 'ha', .86, .020, 'fa'); arm and s.ring('ua', 'fa', .62, .020, 'ua'); ank and s.ring('sh', 'ft', .80, .018, 'sh', lift=.004); barefoot or s.shoes()
    def face(s, top=.010, hair=True): hair and s.hair(top=top); s.eyes()
    def epau2(s, k=1.30):
        s.epaulet(); n = len(s.parts); s.epaulet()
        for p in s.parts[n:]: c = V(0, s.J['uaL'][1]+.05, 0); q = p['v']-c; p['v'] = c+q*V(1.03, 1.05, k)+V(0, -.032, 0)+np.sign(q[:, :1])*V(.022, 0, 0)
    def front(s):
        src = np.concatenate([p['v'] for p in s.parts if p['name'] in ('dou', 'collar', 'shirt')]); t = cKDTree(src[:, :2])
        def f(x, y): i = t.query_ball_point((x, y), .018); return src[i, 2].max() if i else .1
        return f
    def necklace(s, W=.085, D=.16, r=.0075, mat='pearls', gem=None, y0=.030, pend=True):
        """สร้อยเม็ดกลมห้อยเป็นวง"""
        f = s.front(); sy = s.J['uaL'][1]+y0; L = np.linspace(-1, 1, max(9, int((W*2+D*2)/(r*1.95)))); P = np.array([(W*math.sin(q*math.pi/2), sy-D*math.cos(q*math.pi/2)**1.1) for q in L]); z = np.array([f(x, y) for x, y in P]); z = np.convolve(np.pad(z, 2, mode='edge'), np.ones(5)/5, 'valid')+r*.7
        b = lambda c, r: lathe([(1e-4, -r), (r*.75, -r*.66), (r, 0), (r*.75, r*.66), (1e-4, r)], 8, c); s.put('beads', join(*[b((x, y, q), r) for (x, y), q in zip(P, z)]), mat, bone='chest', lod=(44*len(L), 16*len(L), 0), imp=.7)
        if pend: c = (0, sy-D-.020, f(0, sy-D-.020)+.010); R = axang((1, 0, 0), math.pi/2-.10); s.put('pend', disc([(.026, 0), (.025, .005), (.018, .008), (.015, .010)], 20, c, R), 'gold', bone='chest', lod=(120, 40, 14), imp=1.1); s.put('pendg', disc([(.016, .008), (.012, .016), (1e-4, .019)], 16, c, R), gem or 'ruby', bone='chest', lod=(60, 24, 10), imp=1.)
    def cape(s, L=.80, w=.215, flare=.15, mat='cape', edge=True, fur=None):
        """ผ้าคลุมไหล่ ทิ้งชายด้านหลัง"""
        sy = s.J['uaL'][1]; n, m = 31, 30; P = np.zeros((m, n, 3)); uv = np.zeros((m, n, 2)); src = np.concatenate([p['v'] for p in s.parts if p['name'] in ('dou', 'collar', 'shirt', 'epau')]); K = cKDTree(src)
        for i in range(m):
            t = i/(m-1); ww = w+flare*t**.9
            for j in range(n): u = (j/(n-1)-.5)*2; P[i, j] = (ww*math.sin(u*1.32)/math.sin(1.32), sy+.052-.050*abs(u)**2.2-L*t, .010+.050*abs(u)**3-.150*math.cos(u*1.32)-.085*t*(1-.35*u*u)+.016*math.sin(u*11+t*1.2)*min(1, t*2.2)); uv[i, j] = (u*ww, L*t)
        for _ in range(6):   # ดันออกนอกเสื้อและเกราะ
            q = P.reshape(-1, 3); d = s.B.sd(q); N = s.B.N[s.B.t.query(q)[1]]; P = (q+N*np.clip(.050-d, 0, .03)[:, None]).reshape(P.shape); P[1:-1, 1:-1] = .6*P[1:-1, 1:-1]+.1*(P[2:, 1:-1]+P[:-2, 1:-1]+P[1:-1, 2:]+P[1:-1, :-2])
        g = grid(P, uv); q = nrm(g[0], g[1]); g = g if q[:, 2].mean() < 0 else (g[0], g[1][:, ::-1], g[2][:, ::-1]); g = bl.subdiv(*g); k = sm(sy-.10, s.wy-.05, g[0][:, 1]); W = np.zeros((len(k), len(BN))); W[:, BI['chest']] = 1-k; W[:, BI['hips']] = k; s.put('cape', g, mat, W=W, lod=(1100, 340, 110), two=1, imp=1.15, w=w+flare, h=L)
        E = np.concatenate([P[:, 0], P[-1, 1:], P[::-1, -1][1:]]); r = .016 if fur else .0055; g = tube(E, r, 7); k = sm(sy-.10, s.wy-.05, g[0][:, 1]); W = np.zeros((len(k), len(BN))); W[:, BI['chest']] = 1-k; W[:, BI['hips']] = k; s.put('caper', g, fur or 'gold', W=W, lod=(700, 200, 50), imp=.6)
        s.put('clasp', join(*[disc([(.024, 0), (.022, .007), (.012, .012), (1e-4, .015)], 16, tuple(P[0, j]+V(0, .004, .012)), axang((1, 0, 0), math.pi/2-.3)) for j in (0, n-1)]), 'goldflower', bone='chest', lod=(140, 50, 18), imp=1.2, R=.05)
    def skirt(s, y0, mat='hjong', flare=.075): M7.skirt(s, y0, mat=mat, flare=flare)
    def pauld(s, mat='scale', a1=.62, off=.032):
        """เกราะไหล่เข้ารูป ขลิบทอง"""
        sy = s.J['uaL'][1]; s.piece('paul', (-.55, sy-.40, -.18), (.55, sy+.14, .18), lambda P: off+.006*np.abs(((s.arm(P)/.16) % 1)-.2), lambda p: (s.isarm(p) > .30) & (s.arm(p) < a1) & (s.arm(p) > -.25) & (p[:, 1] > sy-.34), mat, res=.009, lod=(460, 160, 60), sm_=8, imp=1.1, y0=sy-.30); s.parts[-1]['two'] = 1; s.rims('paul', .0052)
    # ---------- เครื่องสวมศีรษะ ----------
    def spire(s, prof, rings=(), gems=(), flares=(), mat='gold', drops=True, base=True, gm='goldflower', stones=None, dy=.010):
        """มงกุฎหลายแบบ: prof คือรูปยอด rings แถวกลีบ gems แถวพลอย flares ปีกข้าง"""
        e, o, R = s.crown(hair=False) if base else (*s.head_o(.062, -.100), axang((1, 0, 0), -.20))
        if flares or not base: s.parts = [p for p in s.parts if p['name'] not in ('flare', 'flarer')]
        c = o+R@V(0, dy, -.006); s.put('mong', lathe(prof, 48, c, R), mat, bone='head', lod=(1300, 420, 140), imp=1.5); G_ = []
        for r, y, h, n, *q in rings: G_ += s.petals(c, R, r, y, h, n, w=min(.014, r*3.0/n), out=(q or [.008])[0], tip=(q+[0, -.006])[1] if len(q) > 1 else -.006)
        if G_: s.put('mongp', join(*G_), 'gold', bone='head', lod=(110*len(G_), 30*len(G_), 7*len(G_)), imp=.7)
        for r, y, q, n in gems: s.stones(c, R, r, y, q, n, stones)
        if flares: F_ = [s.flare(o, R@axang((0, 1, 0), sg*a), y, L, sg, w=w) for sg in (-1, 1) for a, y, L, w in flares]; s.put('flare', join(*[q[0] for q in F_]), 'gold', bone='head', lod=(300*len(F_), 90*len(F_), 27*len(F_)), two=1, imp=1.2); s.put('flarer', join(*[q[1] for q in F_]), 'gold', bone='head', lod=(240*len(F_), 65*len(F_), 15*len(F_)), imp=.5)
        if drops: s.ears(o)
        return o, R, c
    def stones(s, c, R, r, y, q, n, mat=None):
        G, S = [], []
        for x in np.linspace(0, TAU, n, endpoint=False): d = dir_(x); dn = R@unit(d+V(0, .15, 0)); xx = unit(np.cross(dn, V(0, 1, 0))); Q = np.stack([xx, dn, np.cross(xx, dn)], 1); f = tuple(c+R@(d*(r+.004)+V(0, y, 0))); G.append(disc([(q, 0), (q*.95, .004), (q*.72, .005)], 12, f, Q)); S.append(disc([(q*.70, .004), (q*.5, .009), (1e-4, .011)], 10, f, Q))
        s.put('gemr', join(*G), 'gold', bone='head', lod=(40*n, 14*n, 0), imp=1.); s.put('gem', join(*S), mat or 'ruby', bone='head', lod=(30*n, 12*n, 5*n), imp=1.)
    def ears(s, o, k=1.): s.put('drops', join(*[lathe([(x*k, y*k) for x, y in ((1e-4, -.060), (.008, -.046), (.011, -.032), (.005, -.022), (.009, -.014), (.004, -.004), (1e-4, .004))], 12, o+V(sg*.094, -.104, .010)) for sg in (-1, 1)]), 'gold', bone='head', lod=(220, 70, 16), imp=.7)
    def aigrette(s, q, h=.20, n=11, mat='plume2', back=.10, sp=.016, gem='ruby', k=1.):
        """ขนนกปักเข็มกลัดพลอย"""
        rn = np.random.default_rng(7); K = []
        for i in range(n): l = (i-(n-1)/2)*sp; hh = h*(.80+.25*rn.random()); K.append(tube([q+V(l*.15, 0, 0), q+V(l*.7, hh*.5, -back*.12), q+V(l*1.3, hh*.92, -back*.45), q+V(l*1.9, hh*.98, -back*.95), q+V(l*2.2, hh*.80, -back*1.35)], [.003, .010*k, .014*k, .012*k, .001], 6, flat=.35, up=(1, 0, .3), sub=3))
        s.put('plume', join(*K), mat, bone='head', lod=(100*n, 30*n, 8*n), imp=.9); R = axang((1, 0, 0), math.pi/2-.15); s.put('brooch', join(disc([(.027, 0), (.025, .006), (.017, .009)], 20, tuple(q), R), lathe([(.006, -.005), (.012, .004), (.009, .03), (.004, .05)], 10, tuple(q+V(0, .012, 0)))), 'gold', bone='head', lod=(200, 70, 24), imp=1.1); s.put('broochg', disc([(.018, .007), (.013, .016), (1e-4, .020)], 14, tuple(q), R), gem, bone='head', lod=(60, 24, 10), imp=1.)
    def turban(s, prof, n=10, fat=.018, tilt=.16, top=None, tail=False, dy=.036, topm='velvet', gw=.030, lean=-.10, seed=0):
        """ผ้าโพกทรงใหญ่: prof รูปทรง พันเป็นเกลียวไขว้ top รูปหมวกแข็งที่โผล่กลาง"""
        e, o = s.head_o(dy, -.096); R = axang((1, 0, 0), lean); pr = np.array(prof, float); s.put('tcore', lathe([(r*1.02, y) for r, y in prof], 40, o, R, sq=(.95, 1.06)), 'wrap', bone='head', lod=(400, 130, 50), imp=.8, gw=9.); H = pr[:, 1]; G_ = []
        for i in range(n):
            t = (i+.5)/n; y = H[0]+(H[-1]-H[0])*t; sg = 1 if i % 2 else -1; a = np.linspace(math.pi, 3*math.pi, 41); an = i*2.4+seed; yy = y+tilt*.11*np.cos(a-an)*sg*math.sin(math.pi*min(1, t*1.1+.1)); yy = np.clip(yy, H[0], H[-1]); r = np.interp(yy, H, pr[:, 0]); G_.append(tube([o+R@V(.95*q*math.sin(x), h, 1.06*q*math.cos(x)) for x, q, h in zip(a, r, yy)], fat*(1+.18*math.sin(i*1.9)), 9, cap=False, flat=.62, up=(0, 1, 0)))
        s.put('turban', join(*G_), 'wrap', bone='head', lod=(190*n, 62*n, 20*n), imp=1.05, gw=gw)
        if top: s.put('tcap', lathe(top, 28, o, R), topm, bone='head', lod=(260, 90, 34), imp=1.)
        if tail: q = o+R@V(.02, .01, -.115); g = tube([q, q+V(.01, -.06, -.05), q+V(.02, -.20, -.075), q+V(.02, -.36, -.06)], [.012, .030, .038, .034], 9, flat=.22, up=(0, 0, 1), sub=4); s.put('ttail', g, 'wrap', W=np.stack([one('head') if y > q[1]-.06 else one('chest') for y in g[0][:, 1]]), lod=(160, 54, 20), imp=.8, gw=gw)
        return o, R
    def royalcrown(s, mat='velvet'):
        """มงกุฎยุโรป วงทองประดับพลอย โค้งทองสี่เส้น ลูกโลกและกางเขน"""
        e, o = s.head_o(.040, -.097); R = axang((1, 0, 0), -.07); q = lambda r, y, x: o+R@V(.95*r*math.sin(x), y, 1.06*r*math.cos(x)); s.put('hat', lathe([(.108, .020), (.116, .055), (.110, .090), (.080, .116), (.030, .124), (1e-4, .122)], 40, o, R, sq=(.95, 1.06)), mat, bone='head', lod=(420, 140, 50), imp=1.)
        s.put('tiara', lathe([(.109, -.004), (.118, -.002), (.119, .006), (.115, .009), (.117, .030), (.119, .033), (.118, .040), (.110, .042)], 56, o, R, sq=(.95, 1.06)), 'gold', bone='head', lod=(700, 220, 80), imp=1.4); G_ = []
        for i in range(8):
            x = i*TAU/8; d = R@dir_(x); tx = R@dir_(x+math.pi/2); b = q(.116, .040, x)
            if i % 2: G_ += [tube([b, b+R@V(0, .030, 0)], [.006, .004], 7), lathe([(1e-4, -.011), (.010, 0), (1e-4, .011)], 10, tuple(b+R@V(0, .038, 0)))]
            else:
                G_ += [tube([b, b+R@V(0, .028, 0)+d*.006, b+R@V(0, .056, 0)], [.015, .014, .002], 8, flat=.35, up=tuple(d), sub=3), tube([b+R@V(0, .020, 0)-tx*.026, b+R@V(0, .026, 0), b+R@V(0, .020, 0)+tx*.026], [.003, .010, .003], 7, flat=.5, up=tuple(d), sub=3)]; G_.append(tube([q(.117, .070, x), q(.118, .105, x), q(.092, .142, x), q(.045, .158, x), q(.004, .150, x)], [.0055, .0065, .0065, .006, .005], 7, sub=3)); s.put('beads', join(*[lathe([(1e-4, -.006), (.006, 0), (1e-4, .006)], 7, tuple(q(.117+.012*math.sin(t*3), .080+.085*math.sin(t*1.5), x)*(1-t)+t*q(.040, .172, x))) for t in np.linspace(.05, .95, 6)]), 'pearls', bone='head', lod=(130, 50, 0), imp=.6)
        top = o+R@V(0, .168, 0); G_ += [lathe([(1e-4, -.017), (.013, -.011), (.017, 0), (.013, .011), (1e-4, .017)], 16, tuple(top)), box(top+R@V(0, .042, 0), (.0042, .026, .0042)), box(top+R@V(0, .046, 0), (.017, .0042, .0042))]; s.put('hatgold', join(*G_), 'gold', bone='head', lod=(2300, 640, 150), imp=.9); s.stones(o, R, .116, .020, .010, 12, None); return o, R
    def wingcap(s, wing=.135, gold=1, w=.034):
        """หมวกดำสองชั้นแบบราชสำนักจีน ญวน และโชซอน มีปีกตั้งด้านหลัง"""
        e, o = s.head_o(.032, -.096); R = axang((1, 0, 0), -.05); s.put('hat', lathe([(.110, -.012), (.113, .0), (.111, .035), (.104, .062), (.088, .080), (1e-4, .088)], 44, o, R, sq=(.95, 1.07)), 'black', bone='head', lod=(460, 150, 54), imp=1.2); b = o+R@V(0, .050, -.030); s.put('hat2', lathe([(.090, .0), (.092, .040), (.084, .072), (.062, .092), (1e-4, .100)], 40, b, R, sq=(.95, .92)), 'black', bone='head', lod=(380, 130, 46), imp=1.2)
        G_ = [lathe([(.110, -.016), (.1175, -.012), (.117, .004), (.1115, .008)], 52, o, R, sq=(.95, 1.07)), lathe([(.0905, .018), (.0965, .022), (.0955, .030), (.090, .034)], 44, b, R, sq=(.95, .92))]
        F_, E_ = [], []
        for sg in (-1, 1):
            n, m = 9, 16; P = np.zeros((m, n, 3)); uv = np.zeros((m, n, 2))
            for i in range(m):
                t = i/(m-1); ww = w*max(0, math.sin(math.pi*(.18+.82*t)))**.5+.0008; c = V(sg*(.026+.010*t+.012*t*t), .020+wing*t*1.35, -.122-.022*math.sin(t*2.6))
                for j in range(n): u = (j/(n-1)-.5)*2; P[i, j] = o+R@(c+V(u*ww, 0, .010*u*u)); uv[i, j] = (u*ww, t*wing)
            F_.append(bl.subdiv(*grid(P, uv))); E_.append(tube(np.concatenate([P[:, 0], P[::-1, -1]]), .0036, 6))
            if gold > 1:   # มังกรทองเลื้อยขึ้นสองข้าง
                G_ += [tube([o+R@V(sg*(.030+.060*math.sin(t*3.0)), .006+.150*t, .118*math.cos(t*1.25)+.004) for t in np.linspace(0, 1, 12)], [.009-.0055*t for t in np.linspace(0, 1, 12)], 7, sub=2)]+[tube([o+R@V(sg*(.030+.060*math.sin(t*3.0)), .006+.150*t, .118*math.cos(t*1.25)+.006), o+R@V(sg*(.038+.066*math.sin(t*3.0)), .020+.150*t, .118*math.cos(t*1.25)+.022)], [.005, .001], 5) for t in np.linspace(.1, .9, 8)]
        s.put('flare', join(*F_), 'black' if gold < 2 else 'gold', bone='head', lod=(620, 190, 60), two=1, imp=1.1); s.put('flarer', join(*E_), 'gold', bone='head', lod=(480, 130, 30), imp=.5); f = o+R@V(0, .046, .125); s.put('hatstar', disc([(.026, 0), (.024, .006), (.016, .009)], 22, tuple(f), R@axang((1, 0, 0), math.pi/2-.12)), 'gold', bone='head', lod=(160, 54, 20), imp=1.3); s.put('hatgem', disc([(.017, .007), (.012, .015), (1e-4, .019)], 16, tuple(f), R@axang((1, 0, 0), math.pi/2-.12)), 'ruby', bone='head', lod=(60, 24, 10), imp=1.)
        if gold > 1: G_ += s.petals(o, R, .112, .006, .034, 24, w=.009, out=.004, tip=-.006)
        s.put('hatgold', join(*G_), 'gold', bone='head', lod=(2200, 600, 140), imp=.9); return o, R
    def plate(s, mat='plateg', arms=.55, tass=1):
        """เกราะแผ่นเหล็กสลักทองแบบยุโรป"""
        M7.armor(s, mat, tass=tass, arms=arms); M7.vamb(s, mat); M7.greave(s, mat); m2 = 'etchb' if mat == 'plateb' else 'etch'; [p.update(mat=m2) for p in s.parts if p['mat'] == mat]
        for n in ('dou', 'paul', 'tasset', 'vamb'): s.rims(n, .0055)
    def ruff(s, r):
        M7.ruff(s, r); p = s.parts[-1]; y = s.J['neck'][1]+.026; p['v'] = p['v']*V(1, 1.15, 1)-V(0, y*.15+.026, .004)
def glv(m, L=2.50, back=.90, sheath='gold'): kit.ngao(m, L=L, back=back); m.swap(shaft='shaft', socket='gold', blade='hsteel'); scabbard(m, L=.68); m.swap(saya=sheath, sayafit='goldflower')
def sword(m, L=.80, curve=.13, w=.024, sheath='redlac', straight=False):
    kit7.sabre(m, L=L, curve=0 if straight else curve, w=w*.9 if straight else w); m.swap(blade='hsteel', guard='gold', hilt='gold', pommel='gold'); scabbard(m, L=L*.90, r=.016); m.swap(saya=sheath, sayafit='gold')
ELE = dict(age=.34)
# ---------- กลุ่มช้าง ----------
def k_hongsa():
    """หงสาวดี: ชฎาทรงระฆังซ้อนวงแบบเจดีย์ ปีกทองสามชั้น ฉลองพระองค์ขาวทอง"""
    m = King(dict(tunic='white', hjong='dgreen', scale='gold', collar='green', cape='dgreen'), 'middleage_asian_male', age=.36, H=1.76, face={'head/head-square': .4}); m.clothes(); m.sash(tail=False); m.armour(); m.collar(R1=.195); m.jewel(); m.regal(); m.ring('ua', 'fa', .34, .012, 'ua'); m.epau2(1.45); m.face()
    m.spire([(.108, 0), (.113, .016), (.108, .046), (.098, .080), (.086, .104), (.090, .112), (.084, .122), (.070, .138), (.074, .146), (.066, .158), (.052, .172), (.056, .180), (.048, .192), (.036, .206), (.040, .214), (.032, .228), (.024, .250), (.030, .270), (.034, .290), (.024, .318), (.010, .350), (.014, .362), (.006, .390), (1e-4, .440)], [(.108, .010, .036, 24), (.089, .110, .030, 20), (.073, .144, .026, 16), (.055, .178, .022, 14), (.032, .290, .026, 10)], [(.104, .060, .014, 8)], [(0, -.045, .230, .044), (-.42, -.040, .185, .038), (-.82, -.034, .140, .034)], stones='jade'); glv(m); return m
def k_lovek():
    """ละแวก: กระบังหน้ากับยอดกรวยซ้อนกลีบบัวแบบเขมร สีน้ำเงินทอง"""
    m = King(dict(tunic='blue', hjong='navy', scale='gold', collar='blue'), age=.28, H=1.74, tone='java', face={'head/head-square': .3, 'mouth/mouth-lowerlip-volume-incr': .3}); m.clothes(); m.sash(tail=False); m.armour(); m.collar(R1=.200); m.jewel(); m.regal(); m.ring('ua', 'fa', .40, .014, 'ua'); m.ring('fa', 'ha', .60, .010, 'fa'); m.epaulet(); m.face()
    m.spire([(.106, 0), (.112, .012), (.106, .030), (.096, .058), (.098, .066), (.086, .094), (.088, .102), (.074, .130), (.076, .138), (.061, .166), (.063, .174), (.047, .202), (.048, .208), (.031, .236), (.032, .242), (.016, .268), (.018, .276), (.008, .296), (1e-4, .318)], [(.107, .008, .038, 20), (.096, .062, .036, 18), (.086, .098, .036, 16), (.074, .134, .034, 14), (.061, .170, .032, 12), (.046, .206, .028, 10), (.030, .240, .024, 8)], [(.106, .040, .012, 8)], [(.20, -.050, .165, .038)]); glv(m); return m
def k_lanxang():
    """ล้านช้าง: ยอดเรียวสูงปลายงอน สีเขียวทอง"""
    m = King(dict(tunic='green', hjong='maroon', scale='gold', collar='red'), age=.26, H=1.73, face={'head/head-oval': .5}); m.clothes(); m.sash(tail=False); m.armour(); m.collar(R1=.185); m.jewel(); m.regal(); m.epau2(); m.face()
    m.spire([(.104, 0), (.109, .014), (.102, .036), (.084, .066), (.066, .086), (.070, .094), (.062, .106), (.048, .122), (.052, .130), (.044, .144), (.034, .166), (.037, .174), (.028, .194), (.021, .226), (.024, .234), (.017, .262), (.012, .310), (.014, .318), (.008, .360), (.004, .430), (1e-4, .500)], [(.104, .010, .030, 26), (.067, .090, .034, 16), (.050, .126, .028, 14), (.035, .170, .024, 10), (.022, .230, .020, 8)], [(.096, .052, .013, 10)], [(.10, -.050, .210, .034), (-.38, -.045, .150, .030)], stones='jade'); glv(m); return m
def k_lanna():
    """ล้านนา: มงกุฎดอกบัวตูมคลุมกลีบใหญ่ เสื้อน้ำเงินเขียว"""
    m = King(dict(tunic='teal', hjong='honey', scale='gold', collar='teal', cape='teal'), age=.30, H=1.73, face={'head/head-oval': .4, 'chin/chin-width-decr': .2}); m.clothes(); m.sash(tail=False); m.armour(mat='lace'); m.pal['lace'] = 'teal'; m.collar(R1=.190); m.jewel(); m.regal(); m.epaulet(); m.cape(L=.74); m.face()
    m.spire([(.104, 0), (.110, .014), (.106, .032), (.094, .050), (.096, .072), (.100, .096), (.096, .124), (.082, .154), (.060, .182), (.038, .204), (.024, .222), (.028, .230), (.018, .244), (.010, .276), (1e-4, .330)], [(.105, .010, .034, 22), (.092, .050, .070, 10, .016, -.002), (.098, .092, .076, 10, .006, -.030), (.074, .158, .056, 8, .002, -.036)], [(.106, .030, .011, 12)], [(.15, -.050, .150, .040)]); glv(m); return m
def k_viet():
    """ไดเวียด: หมวกมังกรทองปีกตั้ง ฉลองพระองค์เหลืองลายเมฆ มังกรกลางอก"""
    m = King(dict(tunic='imperial', hjong='red', collar='red'), 'middleage_asian_male', age=.40, H=1.72, muscle=.60, face={'head/head-oval': .4}); m.clothes(hy=.40, sl=1.66, pat='cloud', medal=.088, legs=True); m.sash(tail=False); m.collar(R1=.150); m.belt(w=.030); m.ring('fa', 'ha', .80, .034, 'fa', lift=.012); m.shoes(); m.face(); m.goatee(); m.wingcap(wing=.155, gold=2, w=.025); m.necklace(.075, .20, .0070, 'jade', y0=.020); glv(m, L=2.45); return m
def k_aceh():
    """อาเจะฮ์: หมวกทองซ้อนชั้นมีดาวบนยอด ผ้ายกพันโคน โสร่งยกทอง"""
    m = King(dict(tunic='black', hjong='maroon', scale='gold', collar='red', wrap='red', velvet='red'), 'middleage_asian_male', 'java', age=.34, H=1.74); m.clothes(pat='rose', legs=True, bag=.035); m.skirt(.62); m.sash(mat='brocade', tail=False); m.collar(R1=.185); m.jewel(); m.regal(); m.epaulet(); m.face(); m.beard(1, L=.012)
    o, R = m.turban([(.110, -.006), (.122, .014), (.120, .040), (.108, .056)], n=5, fat=.017, tilt=.10); pr = [(.102, .046), (.100, .078), (.103, .082), (.101, .092), (.094, .096), (.090, .128), (.093, .132), (.090, .142), (.080, .146), (.066, .170), (.044, .184), (1e-4, .190)]; m.put('hat', lathe(pr, 44, o, R), 'velvet', bone='head', lod=(620, 200, 70), imp=1.2); G_ = [lathe([(r-.002, y-h), (r+.006, y-h*.7), (r+.006, y+h*.7), (r-.002, y+h)], 44, o, R) for r, y, h in ((.102, .062, .007), (.102, .087, .006), (.093, .112, .007), (.091, .137, .006), (.074, .160, .005))]+m.petals(o, R, .100, .092, .026, 20, w=.0085)+m.petals(o, R, .089, .142, .024, 16, w=.008)
    for k, r, z in ((8, .040, 0), ): G_ += [tube([o+R@V(0, .192, 0), o+R@(dir_(x)*r*.6+V(0, .204, 0)), o+R@(dir_(x)*r*1.3+V(0, .206, 0))], [.010, .010, .001], 6, flat=.6, sub=2) for x in np.linspace(0, TAU, k, endpoint=False)]
    G_.append(lathe([(.026, .186), (.032, .194), (.020, .206), (.024, .214), (.012, .228), (.005, .250), (1e-4, .285)], 18, o, R)); m.put('hatgold', join(*G_), 'gold', bone='head', lod=(3000, 820, 180), imp=.9); m.aigrette(o+R@V(0, .050, .130), h=.12, n=7, back=.06); glv(m, sheath='redlac'); return m
def k_mughal():
    """โมกุล: ผ้าโพกปักขนนกกับพลอย เสื้อคลุมชมพูชายบาน สร้อยไข่มุกหลายเส้น"""
    m = King(dict(tunic='rose', hjong='cream', scale='gold', collar='green', wrap='silk', plume2=(.06, .055, .06)), 'middleage_caucasian_male', 'ind', race={'caucasian': .7, 'asian': .3}, age=.36, H=1.75, face={'nose/nose-scale-horiz-decr': .2}); m.clothes(hy=.46, pat='rose', flare=.135, legs=True, bag=.022); m.sash(mat='brocade', tail=True); m.collar(R1=.145); m.belt(w=.018); m.ring('fa', 'ha', .84, .022, 'fa'); m.ring('ua', 'fa', .55, .018, 'ua'); m.shoes(); m.face(); m.goatee(0, k=1.35, n=18)
    for w_, d, r in ((.062, .10, .0062), (.078, .17, .0066), (.094, .25, .0070)): m.necklace(w_, d, r, 'pearls', pend=d > .2, gem='jade')
    o, R = m.turban([(.108, -.008), (.124, .012), (.130, .040), (.122, .068), (.100, .088), (.060, .098)], n=8, fat=.020, tilt=.34, gw=.022); m.put('tband', tube([o+R@V(.95*.136*math.sin(x), .034+.034*math.cos(x-.7), 1.07*.136*math.cos(x)) for x in np.linspace(0, TAU, 41)], .0105, 8, cap=False, flat=1.6), 'gold', bone='head', lod=(480, 150, 50), imp=.9); m.aigrette(o+R@V(0, .052, .152), h=.20, n=9, back=.11, gem='jade'); m.ears(o+V(0, .03, 0)); m.necklace(.0, .0) if 0 else None; glv(m, L=2.45, sheath='gold'); return m
def k_mataram():
    """มาตารัม: กุลุกทองทรงสูง เสื้อกำมะหยี่ดำปักทอง ผ้าโดดตลายทางเฉียง กริชหลังเอว"""
    m = King(dict(tunic='umber', hjong='cream', scale='gold', collar='umber', hat=(.05, .03, .02)), 'middleage_asian_male', 'java', age=.32, H=1.71, face={'head/head-oval': .5}); m.clothes(pat='parang', legs=True, bag=.030); m.skirt(.56, 'batik', .085); m.sash(mat='brocade', tail=True); m.collar(R1=.200); m.jewel(); m.regal(); m.epaulet(); m.face(); m.goatee(0, k=1.35, n=18)
    o, R, c = m.spire([(.106, -.014), (.112, -.008), (.112, .012), (.107, .018), (.104, .060), (.106, .064), (.104, .074), (.100, .078), (.096, .128), (.099, .132), (.097, .142), (.090, .148), (.050, .156), (.026, .160), (.030, .170), (.016, .182), (1e-4, .205)], [(.106, .016, .030, 24), (.098, .076, .028, 20), (.090, .144, .026, 18, .014, .012)], [(.104, .046, .012, 10), (.097, .108, .010, 10)], [(.05, -.050, .130, .034)], mat='gilt', dy=-.012); m.parts = [p for p in m.parts if p['name'] not in ('tiara', 'tiarab')]; kit_east.kris(m); glv(m, sheath='redlac'); return m
def k_arakan():
    """ยะไข่: โดมทองบนผ้าโพกน้ำเงิน ยอดฉัตรเล็ก เสื้อคลุมน้ำเงินม่วง"""
    m = King(dict(tunic='navy', hjong='white', scale='gold', collar='blue', wrap='blue', cape='navy'), 'middleage_asian_male', 'java', age=.38, H=1.74, race={'asian': .85, 'caucasian': .15}); m.clothes(hy=.52, pat='rose', legs=True, bag=.030); m.sash(tail=False); m.armour(); m.collar(R1=.190); m.jewel(); m.regal(); m.epau2(1.2); m.face(); m.goatee(0, k=1.35, n=18)
    o, R = m.turban([(.110, -.006), (.124, .014), (.122, .038), (.110, .052)], n=5, fat=.017, tilt=.12); pr = [(.104, .046), (.110, .070), (.106, .100), (.088, .128), (.062, .146), (.036, .156), (.030, .170), (.034, .176), (.020, .190), (1e-4, .195)]; m.put('mong', lathe(pr, 48, o, R), 'gold', bone='head', lod=(900, 300, 100), imp=1.4); G_ = m.petals(o, R, .105, .046, .046, 18, w=.012, out=.012)+m.petals(o, R, .088, .122, .030, 14, w=.010)
    for y, r in ((.200, .046), (.232, .036), (.260, .026), (.284, .017)): G_ += [lathe([(r, y-.006), (r+.003, y-.003), (r*.5, y+.012), (.005, y+.018)], 20, o, R)]
    G_ += [tube([o+R@V(0, .18, 0), o+R@V(0, .345, 0)], [.006, .001], 8)]; m.put('hatgold', join(*G_), 'gold', bone='head', lod=(2600, 700, 160), imp=.9); m.stones(o, R, .110, .082, .012, 8, 'ruby'); F_ = [m.flare(o+V(0, .03, 0), R@axang((0, 1, 0), sg*.1), -.045, .170, sg, w=.038) for sg in (-1, 1)]; m.put('flare', join(*[q[0] for q in F_]), 'gold', bone='head', lod=(600, 180, 54), two=1, imp=1.2); m.put('flarer', join(*[q[1] for q in F_]), 'gold', bone='head', lod=(480, 130, 30), imp=.5); m.aigrette(o+R@V(0, .046, .134), h=.14, n=7, back=.07); glv(m); return m
def k_vijaya():
    """วิชัยนคร: หมวกผ้ายกทรงกรวยสูง ฉลองพระองค์ขาวปักดอกทอง สร้อยเพชร เท้าเปล่า ตามบันทึกของไปช์"""
    m = King(dict(tunic='silk', hjong='purple', collar='purple', velvet='purple'), 'middleage_caucasian_male', 'ind', race={'caucasian': .5, 'asian': .25, 'african': .25}, age=.30, H=1.73, muscle=.74); m.clothes(hy=.58, pat='rose', flare=.09, legs=True, bag=.035); m.sash(mat='brocade', tail=True); m.collar(R1=.165); m.regal(barefoot=True); m.ring('ua', 'fa', .36, .012, 'ua'); m.face(); [m.necklace(w_, d, r, 'pearls', pend=d > .2) for w_, d, r in ((.070, .13, .0068), (.090, .24, .0080))]
    e, o = m.head_o(.040, -.097); R = axang((1, 0, 0), -.16); pr = [(.110, -.010), (.113, .004), (.110, .040), (.104, .090), (.096, .140), (.084, .185), (.064, .222), (.036, .246), (1e-4, .256)]; m.put('hat', lathe(pr, 48, o, R, sq=(.95, 1.06)), 'gilt', bone='head', lod=(760, 250, 90), imp=1.5); G_ = [lathe([(.112, -.014), (.121, -.010), (.121, .016), (.113, .020)], 52, o, R, sq=(.95, 1.06)), lathe([(.018, .248), (.026, .256), (.016, .268), (.020, .276), (.008, .292), (1e-4, .320)], 16, o, R)]+m.petals(o, R, .114, .018, .040, 20, w=.011, out=.004)
    for x in np.linspace(0, TAU, 8, endpoint=False): G_.append(tube([o+R@(dir_(x)*r*1.02+V(0, y, 0)) for r, y in pr[2:-1]], .0034, 6))
    m.put('hatgold', join(*G_), 'gold', bone='head', lod=(2200, 600, 140), imp=.9); m.stones(o, R, .114, .004, .010, 12, 'ruby'); m.aigrette(o+R@V(0, .060, .122), h=.13, n=7, back=.05); m.ears(o+V(0, .03, 0), 1.3); glv(m, sheath='goldflower'); return m
# ---------- กลุ่มม้า ----------
def k_ming():
    """หมิง: เกราะเกล็ดทอง หมวกทองปีกหงส์ พู่แดงบนยอด เสื้อคลุมเหลืองลายเมฆ"""
    m = King(dict(tunic='imperial', hjong='red', scale='gold', collar='red', lace='red', hat=(.45, .28, .07), plume=(.55, .04, .03), cape='red'), 'middleage_asian_male', age=.38, H=1.74, face={'head/head-oval': .3}); m.clothes(hy=.44, pat='cloud', flare=.10, legs=True); m.sash(tail=False); m.armour(); m.collar(R1=.165); m.belt(w=.030); m.pauld('scale', .80); m.ring('fa', 'ha', .72, .062, 'fa', lift=.010); m.shoes(); m.cape(L=.78); m.face(); m.goatee(); helm(m, mat='gold', spike=.20, nape='scale', tier=2, pet=24); e, o = m.head_o(.040, -.097); R = axang((1, 0, 0), -.08)
    F_ = [m.flare(o, R@axang((0, 1, 0), sg*a), y, L, sg, w=w_) for sg in (-1, 1) for a, y, L, w_ in ((.50, .010, .170, .036), (.10, .000, .130, .030))]; m.put('flare', join(*[q[0] for q in F_]), 'gold', bone='head', lod=(900, 280, 80), two=1, imp=1.2); m.put('flarer', join(*[q[1] for q in F_]), 'gold', bone='head', lod=(700, 190, 44), imp=.5); q = o+R@V(0, .30, 0); m.put('plume', join(*[tube([q, q+V(.05*math.sin(a), .050, .05*math.cos(a)), q+V(.085*math.sin(a), .0, .085*math.cos(a)), q+V(.090*math.sin(a), -.085, .090*math.cos(a))], [.005, .014, .016, .001], 6, flat=.5, sub=3) for a in np.linspace(0, TAU, 16, endpoint=False)]), 'plume', bone='head', lod=(1300, 400, 100), imp=.8); m.aigrette(o+R@V(0, .050, .126), h=.05, n=3, mat='gold', back=.0); sword(m, L=.84, curve=.07); return m
def k_japan():
    """ญี่ปุ่น: คาบูโตะเขาทองกวางคู่กับดวงอาทิตย์ เกราะทองร้อยเชือกม่วง เสื้อคลุมจินบะโอริ"""
    m = King(dict(tunic='black', hjong='purple', lace='purple', collar='purple', legs=(.020, .022, .034), cape='red'), age=.34, H=1.71, face={'head/head-square': .3}); m.jong(mat='hjong', bag=.050, hem=.020); m.shirt(sleeve=1.62, mat='tunic', neck=.082); m.parts[-1].update(cuff=np.linalg.norm(m.J['faL']-m.J['uaL'])*1.62, pat='rose'); m.sash(tail=False); m.armour(mat='lace'); m.parts[[p['name'] for p in m.parts].index('dou')]['row'] = .040; m.collar(R1=.150); m.belt(w=.022); m.kusazuri(); m.sode(); m.ring('fa', 'ha', .72, .060, 'fa', lift=.007, mat='gold'); m.ring('sh', 'ft', .50, .100, 'sh', lift=.010, mat='gilt'); m.ring('sh', 'ft', .82, .012, 'sh', lift=.012); m.ring('sh', 'ft', .22, .012, 'sh', lift=.012); m.shoes(); m.cape(L=.72, w=.20, flare=.12); m.face(); m.kabuto(); m.parts = [p for p in m.parts if p['name'] not in ('crest', 'crestb')]; e, o = m.head_o(.034, -.096); R = axang((1, 0, 0), -.04); H_ = []
    for sg in (-1, 1): H_.append(tube([o+R@V(sg*x, y, z) for x, y, z in ((.018, .030, .132), (.060, .085, .142), (.120, .165, .135), (.165, .260, .110), (.170, .330, .080))], [.010, .018, .021, .016, .002], 8, flat=.30, up=(0, 0, 1), sub=4))
    m.put('crest', join(*H_), 'gold', bone='head', lod=(520, 170, 60), imp=1.2); c = tuple(o+R@V(0, .085, .142)); Q = R@axang((1, 0, 0), math.pi/2-.05); m.put('crestb', join(disc([(.046, 0), (.046, .005), (.041, .008), (1e-4, .010)], 30, c, Q), *[tube([V(*c)+Q@(dir_(x)*.044), V(*c)+Q@(dir_(x)*.072)], [.007, .001], 5) for x in np.linspace(0, TAU, 16, endpoint=False)]), 'gold', bone='head', lod=(700, 220, 60), imp=1.3); m.put('crestg', disc([(.022, .008), (.016, .016), (1e-4, .020)], 18, c, Q), 'ruby', bone='head', lod=(80, 30, 12)); katana(m); m.swap(blade='hsteel', tsuba='gold', hilt='tsuka'); scabbard(m, L=.74, r=.0165, c=(.215, .965, .07), d=(.06, -.30, -.95)); m.swap(saya='gilt', sayafit='gold'); return m
def k_joseon():
    """โชซอน: หมวกดำปีกตั้ง ฉลองพระองค์แดง วงกลมมังกรทองที่อก หลัง และไหล่"""
    m = King(dict(tunic='red', hjong='white', collar='blue'), 'middleage_asian_male', age=.34, H=1.74, muscle=.62, face={'head/head-oval': .3}); m.clothes(hy=.40, sl=1.70, pat='plain', medal=.098, flare=.11, legs=True); m.parts[-1]['pat'] = 'plain'; m.belt(w=.030); m.ring('fa', 'ha', .78, .040, 'fa', lift=.012, mat='black'); m.shoes(); m.collar(R1=.118); m.face(); m.goatee(.07); m.wingcap(wing=.120, gold=1, w=.021); m.cape(L=.72, w=.19, flare=.13); m.pal['cape'] = 'navy'; sword(m, L=.82, curve=.05); return m
def k_portu():
    """โปรตุเกส: มงกุฎทองประดับพลอย เกราะเหล็กสลักทอง ผ้าคลุมแดงขนเออร์มิน"""
    m = King(dict(tunic='red', hjong='red', collar='red', cape='red', velvet='red', legs=(.50, .47, .42)), 'middleage_caucasian_male', 'eur', race={'caucasian': 1}, age=.30, H=1.76); m.jong(ky=m.J['shR'][1]+.06, mat='hjong', bag=.080, hem=.014, grow=.20); m.shirt(sleeve=1.70, mat='tunic'); m.parts[-1].update(cuff=np.linalg.norm(m.J['faL']-m.J['uaL'])*1.7); m.shoes7(.13, 'boot'); m.sash(mat='brocade', tail=False); m.plate(); m.ruff(.120); m.cape(L=.84, fur='ermine'); m.parts.append({}) if 0 else None; m.face(); m.beard(1, hc=(.15, .10, .07), L=.014); m.royalcrown(); m.necklace(.105, .17, .0085, 'gold', y0=.0); kit7.straight(m, L=.94); m.swap(blade='hsteel'); scabbard(m, L=.80, r=.012); m.swap(saya='redlac', sayafit='gold'); return m
def k_spain():
    """สเปน: เกราะดำสลักทอง หมวกเหล็กทองมีมงกุฎรัด ขนนกแดงขาว ผ้าคลุมเหลืองแดง"""
    m = King(dict(tunic='honey', hjong='maroon', collar='honey', cape='maroon', velvet='maroon', legs=(.45, .42, .37), plume2=(.62, .05, .04)), 'middleage_caucasian_male', 'eur', race={'caucasian': 1}, age=.40, H=1.75, face={'chin/chin-prominent-incr': .0}); m.jong(ky=m.J['shR'][1]+.06, mat='hjong', bag=.085, hem=.014, grow=.20); m.shirt(sleeve=1.70, mat='tunic'); m.parts[-1].update(cuff=np.linalg.norm(m.J['faL']-m.J['uaL'])*1.7); m.shoes7(.13, 'boot'); m.sash(mat='red', tail=False); m.plate('plateb'); m.ruff(.126); m.cape(L=.80); m.necklace(.115, .20, .0085, 'gold', y0=.0); m.face(); m.beard(1, hc=(.20, .17, .15), L=.018); M7.morion(m, plume=0, gold=1); [p.update(mat='gilt') for p in m.parts if p['name'] in ('comb',)]; o = V(*m.hc); R = axang((1, 0, 0), .04); m.put('tiara', lathe([(.113, .018), (.122, .020), (.122, .034), (.113, .038)], 52, o, R, sq=(.92, 1.10)), 'gold', bone='head', lod=(420, 140, 50), imp=1.2); m.put('mongp', join(*m.petals(o, R@np.diag([.93, 1, 1.09]), .120, .034, .046, 12, w=.014, out=.008, tip=.004, flat=.4)), 'gold', bone='head', lod=(900, 300, 90), imp=.9); m.stones(o, R@np.diag([.93, 1, 1.09]), .118, .027, .009, 12, 'ruby'); q = o+V(.050, .060, -.110); m.aigrette(q, h=.20, n=7, back=.20, sp=.012, k=1.7); m.aigrette(q+V(-.060, 0, 0), h=.17, n=6, mat='plumew', back=.20, sp=.012, k=1.7); kit7.straight(m, L=.94); m.swap(blade='hsteel'); scabbard(m, L=.80, r=.012); m.swap(saya='black', sayafit='gold'); return m
def k_otto():
    """ออตโตมัน: ผ้าโพกขาวทรงกลมใหญ่ ปักขนนกสองช่อ คาฟตานแดงลายมะนาวใหญ่ ขนสัตว์ริมเสื้อคลุม"""
    m = King(dict(tunic='red', hjong='cream', scale='gold', collar='red', wrap='white', wrapg=.25, velvet='red', cape='honey'), 'middleage_caucasian_male', 'turk', race={'caucasian': .9, 'asian': .1}, age=.44, H=1.75); m.clothes(hy=.30, pat='ogee', flare=.10, legs=True); m.sash(mat='brocade', tail=False); m.belt(w=.024); m.collar(R1=.130); m.ring('fa', 'ha', .84, .024, 'fa'); m.shoes(); m.cape(L=.86, w=.225, flare=.17, fur='beard'); m.face(); m.beard(1, hc=(.16, .11, .08), L=.034); o, R = m.turban([(.108, -.008), (.140, .020), (.168, .068), (.172, .110), (.150, .152), (.105, .180), (.050, .190)], n=14, fat=.021, tilt=.42, top=[(.060, .150), (.058, .215), (.048, .232), (.020, .240), (1e-4, .242)], gw=.05); m.aigrette(o+R@V(0, .100, .186), h=.22, n=9, back=.12); m.aigrette(o+R@V(.110, .100, .150), h=.17, n=7, back=.12, gem='jade'); m.necklace(.085, .17, .007, 'gold'); sword(m, L=.82, curve=.16); return m
def k_mamluk():
    """มัมลูก: ผ้าโพกใหญ่ปักขนนก เสื้อคลุมดำขลิบทองทับชุดเหลือง"""
    m = King(dict(tunic='imperial', hjong='white', scale='gold', collar='black', wrap='silk', velvet='maroon', cape='black'), 'middleage_caucasian_male', 'egy', race={'caucasian': .8, 'african': .2}, age=.42, H=1.74); m.clothes(hy=.32, pat='ogee', flare=.10, legs=True); m.sash(mat='brocade', tail=False); m.belt(w=.026); m.collar(R1=.170); m.ring('fa', 'ha', .84, .024, 'fa'); m.ring('ua', 'fa', .55, .026, 'ua'); m.shoes(); m.cape(L=.88, w=.225, flare=.18); m.face(); m.beard(1, hc=(.10, .075, .06), L=.030); o, R = m.turban([(.108, -.008), (.136, .016), (.152, .052), (.150, .090), (.128, .124), (.090, .142), (.050, .148)], n=12, fat=.021, tilt=.50, gw=.026, top=[(.050, .130), (.046, .170), (.030, .184), (1e-4, .190)]); m.aigrette(o+R@V(0, .076, .168), h=.17, n=7, back=.09); m.necklace(.080, .15, .007, 'gold'); sword(m, L=.82, curve=.12, sheath='black'); return m
def tube_line(L, n): L = np.array(L, float); t = np.linspace(0, len(L)-1, n); i = np.minimum(t.astype(int), len(L)-2); k = (t-i)[:, None]; P = L[i]*(1-k)+L[i+1]*k; return np.stack([np.convolve(np.pad(P[:, c], 4, mode='reflect', reflect_type='odd'), np.ones(9)/9, 'valid') for c in range(3)], 1)
def k_songhai():
    """ซองไฮ: ผ้าโพกขาวพันคางทิ้งชาย เสื้อคลุมกว้างเขียวทอง เครื่องทองหนา"""
    m = King(dict(tunic='green', hjong='white', scale='gold', collar='honey', wrap='white', wrapg=.9, velvet='red', cape='silk'), 'middleage_african_male', 'songhai', race={'african': 1}, age=.36, H=1.78, muscle=.74); m.clothes(hy=.34, pat='ogee', flare=.125, legs=True, bag=.055); m.sash(mat='brocade', tail=False); m.belt(w=.030); m.collar(R1=.190); m.ring('fa', 'ha', .84, .034, 'fa', lift=.014); m.ring('ua', 'fa', .58, .026, 'ua'); m.shoes(); m.cape(L=.84, w=.22, flare=.17); m.face(.006); m.beard(1, L=.014); o, R = m.turban([(.108, -.010), (.130, .012), (.140, .044), (.134, .078), (.110, .102), (.060, .114)], n=10, fat=.022, tilt=.40, gw=.024, tail=True, top=[(.064, .100), (.056, .130), (.030, .144), (1e-4, .148)])
    G_ = [o+R@V(.100*math.sin(a)*1.02, -.010-.150*max(0, math.cos(a))**.8, .012+.060*math.cos(a)) for a in np.linspace(-math.pi/2, math.pi/2, 21)]; m.put('chin', tube(G_, [.020]*21, 9, flat=.45, up=(0, 0, 1)), 'wrap', bone='head', lod=(300, 100, 36), imp=.9, gw=.024); m.aigrette(o+R@V(0, .050, .158), h=.03, n=1, mat='gold', back=0); [m.necklace(w_, d, r, 'gold', pend=d > .2) for w_, d, r in ((.080, .16, .0090), (.100, .25, .0105))]; sword(m, L=.86, w=.028, straight=True); return m
def k_makas():
    """มากัสซาร์: มงกุฎดอกบัวบานแบบซาโลโกอา เสื้อเขียวน้ำทะเล โสร่งยกทอง กริชหน้าเอว"""
    m = King(dict(tunic='teal', hjong='maroon', scale='gold', collar='teal', cape='maroon'), 'young_asian_male', 'java', age=.26, H=1.71, face={'head/head-square': .2}); m.clothes(pat='rose', legs=True, bag=.030); m.skirt(.60, 'hjong', .065); m.sash(mat='brocade', tail=False); m.armour(mat='scale', hi=m.J['uaL'][1]-.14); m.collar(R1=.195); m.jewel(); m.regal(); m.ring('fa', 'ha', .58, .016, 'fa'); m.epaulet(); m.face(); m.goatee(0, k=1.35, n=18)
    m.spire([(.106, -.004), (.113, .004), (.112, .026), (.100, .038), (.088, .060), (.082, .090), (.066, .116), (.044, .134), (.030, .148), (.034, .156), (.022, .168), (.014, .196), (.018, .204), (.008, .226), (1e-4, .262)], [(.108, .026, .060, 14, .034, .046), (.092, .050, .070, 12, .024, .030), (.078, .084, .060, 10, .014, .012), (.050, .124, .044, 8, .008, .004)], [(.110, .014, .011, 14)], [(.1, -.052, .120, .032)], stones='jade'); kit_east.kris(m); sword(m, L=.76, curve=.06, sheath='gold'); return m
# ---------- องครักษ์ ----------
T1 = [(.108, -.008), (.126, .014), (.130, .042), (.118, .070), (.092, .088), (.050, .096)]
def gd(pal, hat, wp, robe=None, pat=None, arm='scale', R1=.155, tone=None, race=None, skin=None, shoes=False, beard=None, legs=False, H=1.73, age=.20, plate=None, spike=.14, tier=1, nape='scale', hm='hat', skirt=None, feather=0, red=False, medal=0, **k):
    """องครักษ์ชุดเข้ากับนาย: hat แบบหมวก wp อาวุธ"""
    m = King(dict(dict(hjong='maroon', collar=pal.get('tunic', 'red')), **pal), skin, tone, muscle=.78, weight=.46, age=age, ideal=.75, H=H, **({'race': race} if race else {}), **k); m.clothes(hy=robe, pat=pat, legs=legs, flare=.085, bag=.035 if legs else .045, hem=m.wy-.030 if skirt else None); skirt and m.skirt(skirt, 'hjong', .06); m.sash(tail=not skirt)
    if plate: m.shoes7(.13, 'boot'); m.plate(plate, arms=.45)
    else: arm and m.armour(mat=arm); m.collar(R1=R1); m.belt(w=.018); m.ring('fa', 'ha', .84, .030, 'fa', lift=.008); legs or m.ring('sh', 'ft', .78, .020, 'sh', lift=.006); shoes and m.shoes()
    m.face(); beard == (0, BR) and m.goatee(0, hc=BR, k=1.25, n=16); beard is not None and beard[0] and m.beard(*beard[:1], **(dict(hc=beard[1]) if len(beard) > 1 else {}))
    if hat == 'helm': helm(m, mat=hm, spike=spike, nape=nape, tier=tier)
    elif hat == 'turban': o, R = m.turban(T1, n=8, fat=.019, tilt=.34, top=[(.060, .080), (.050, .110), (.024, .124), (1e-4, .128)] if red else None); feather and m.aigrette(o+R@V(0, .046, .148), h=.12, n=6, back=.07)
    elif hat == 'morion': M7.morion(m, plume=0, gold=plate == 'plateb'); m.aigrette(V(*m.hc)+V(.045, .050, -.110), h=.16, n=6, back=.18, sp=.012, k=1.5)
    elif hat == 'bork': M7.bork(m); m.swap(plate='gold', borkband='gold')
    elif hat == 'kuluk': e, o = m.head_o(.036, -.096); R = axang((1, 0, 0), -.10); m.put('hat', lathe([(.108, -.012), (.110, .0), (.104, .050), (.096, .092), (.088, .098), (1e-4, .102)], 44, o, R, sq=(.95, 1.06)), 'black', bone='head', lod=(420, 140, 50), imp=1.2); m.put('hatgold', join(*[lathe([(r-.002, y-h), (r+.005, y-h*.6), (r+.005, y+h*.6), (r-.002, y+h)], 44, o, R, sq=(.95, 1.06)) for r, y, h in ((.110, .004, .012), (.1005, .072, .006), (.095, .093, .006))]), 'gold', bone='head', lod=(700, 200, 50), imp=.9)
    elif hat == 'cone':
        e, o = m.head_o(.030, -.096); R = axang((1, 0, 0), -.06); m.put('hat', disc([(.212, -.030), (.211, -.022), (.150, .030), (.092, .080), (.038, .122), (1e-4, .146)], 52, o, R), 'hat', bone='head', lod=(700, 230, 84), o=o, imp=1.4); m.put('hatin', disc([(1e-4, .100), (.10, .050), (.208, -.030)], 40, o, R), 'redlac', bone='head', lod=(160, 54, 20), imp=.4); m.put('hatgold', join(tube([o+R@(dir_(x)*.212+V(0, -.026, 0)) for x in np.linspace(0, TAU, 49)], .0055, 6, cap=False), lathe([(.040, .118), (.046, .126), (.022, .144), (.026, .152), (.010, .172), (1e-4, .215)], 18, o, R), *m.petals(o, R, .060, .092, .030, 14, w=.010)), 'gold', bone='head', lod=(1000, 280, 70), imp=.8)
    if wp == 'shield': daab(m); shield(m); m.swap(rim='gold', boss='gold'); scabbard(m, L=.62, mat='redlac')
    elif wp == 'sabre': kit7.sabre(m, L=.76, w=.023, curve=.12); m.swap(blade='hsteel', guard='gold', hilt='gold'); kit7.rnd(m, 'dhal', R=.27, bosses=4, boss=0); scabbard(m, L=.66, mat='redlac')
    elif wp == 'glaive': kit.ngao(m, L=2.30, back=.90); m.swap(shaft='shaft', socket='gold'); scabbard(m, L=.60, mat='redlac')
    else: spear(m, L=2.45); m.swap(shaft='shaft', socket='gold'); scabbard(m, L=.58, mat='redlac')
    return m
IND, MED, AFR = {'caucasian': .5, 'asian': .25, 'african': .25}, {'caucasian': .85, 'african': .15}, {'african': 1}; CAU = 'young_caucasian_male'; BR = (.12, .09, .07)
def g_japan():
    m = guards.g_yama(); m.pal.update(tunic='black', hjong='black', lace='purple', collar='purple'); return m
GK = dict(hongsa=(lambda: gd(dict(tunic='white', hjong='dgreen', scale='gold', collar='dgreen', hat=(.022, .085, .055)), 'helm', 'shield', spike=.22, tier=2), 'sword'),
    lovek=(lambda: gd(dict(tunic='blue', hjong='navy', scale='gold', hat=(.03, .05, .15)), 'helm', 'spear', tone='java', spike=.18), 'spear'),
    lanxang=(lambda: gd(dict(tunic='green', hjong='maroon', scale='gold', collar='red', hat=(.02, .12, .07)), 'helm', 'shield', spike=.20), 'sword'),
    lanna=(lambda: gd(dict(tunic='teal', hjong='honey', lace='teal', collar='teal', hat=(.02, .14, .15)), 'helm', 'spear', arm='lace', spike=.14, nape=None), 'spear'),
    viet=(lambda: gd(dict(tunic='red', hjong='black', scale='gold', collar='honey', hat=(.30, .03, .02)), 'cone', 'glaive', robe=.56, pat='cloud', legs=True), 'spear'),
    aceh=(lambda: gd(dict(tunic='black', hjong='maroon', scale='gold', collar='red', wrap='red'), 'turban', 'sabre', tone='java', legs=True, skirt=.64, beard=(1, BR)), 'sword'),
    mughal=(lambda: gd(dict(tunic='green', hjong='cream', scale='gold', collar='rose', wrap='rose'), 'turban', 'sabre', robe=.52, pat='rose', legs=True, tone='ind', race={'caucasian': .7, 'asian': .3}, skin=CAU, shoes=True, beard=(0, BR), feather=1), 'sword'),
    mataram=(lambda: gd(dict(tunic='umber', hjong='cream', scale='gold', collar='umber'), 'kuluk', 'spear', pat='parang', tone='java', legs=True, skirt=.60), 'spear'),
    arakan=(lambda: gd(dict(tunic='navy', hjong='white', scale='gold', collar='blue', wrap='white', velvet='navy'), 'turban', 'shield', tone='java', red=True, beard=(0, BR)), 'sword'),
    vijaya=(lambda: gd(dict(tunic='purple', hjong='white', scale='gold', collar='honey', wrap='white', velvet='purple'), 'turban', 'spear', tone='ind', race=IND, skin=CAU, beard=(0, BR), red=True), 'spear'),
    ming=(lambda: gd(dict(tunic='red', hjong='black', scale='gold', collar='red', hat=(.45, .28, .07)), 'helm', 'glaive', hm='gold', robe=.50, pat='cloud', legs=True, shoes=True, spike=.20), 'spear'),
    japan=(g_japan, 'katana'),
    joseon=(lambda: gd(dict(tunic='blue', hjong='white', scale='gold', collar='red', hat=(.03, .03, .035)), 'helm', 'spear', robe=.52, pat='plain', legs=True, shoes=True, spike=.22), 'spear'),
    portu=(lambda: gd(dict(tunic='red', hjong='red', plume2=(.62, .05, .04)), 'morion', 'spear', plate='plateg', tone='eur', race={'caucasian': 1}, skin=CAU, legs=False, beard=(1, (.20, .13, .08))), 'spear'),
    spain=(lambda: gd(dict(tunic='honey', hjong='maroon', plume2=(.62, .05, .04)), 'morion', 'spear', plate='plateb', tone='eur', race={'caucasian': 1}, skin=CAU, beard=(1, BR)), 'spear'),
    otto=(lambda: gd(dict(tunic='red', hjong='blue', scale='gold', collar='green'), 'bork', 'sabre', robe=.46, pat='ogee', legs=True, arm=None, tone='turk', race={'caucasian': .9, 'asian': .1}, skin=CAU, shoes=True, beard=(0, BR)), 'sword'),
    mamluk=(lambda: gd(dict(tunic='imperial', hjong='white', scale='gold', collar='black', wrap='silk', velvet='red'), 'turban', 'spear', robe=.48, pat='ogee', legs=True, tone='egy', race=MED, skin=CAU, shoes=True, beard=(1, BR), red=True), 'spear'),
    songhai=(lambda: gd(dict(tunic='green', hjong='white', scale='gold', collar='honey', wrap='white', velvet='red'), 'turban', 'spear', robe=.50, pat='ogee', legs=True, tone='songhai', race=AFR, skin='young_african_male', red=True), 'spear'),
    makas=(lambda: gd(dict(tunic='teal', hjong='maroon', scale='gold', collar='teal', wrap='red'), 'turban', 'shield', tone='java', legs=True, skirt=.64), 'sword'))
GUARD.update({'g_k'+k: v[0] for k, v in GK.items()}); KIND.update({'g_k'+k: v[1] for k, v in GK.items()}); heroes.HERO.update(GUARD)
KING = dict(khongsa=k_hongsa, klovek=k_lovek, klanxang=k_lanxang, klanna=k_lanna, kviet=k_viet, kaceh=k_aceh, kmughal=k_mughal, kmataram=k_mataram, karakan=k_arakan, kvijaya=k_vijaya, kming=k_ming, kjapan=k_japan, kjoseon=k_joseon, kportu=k_portu, kspain=k_spain, kotto=k_otto, kmamluk=k_mamluk, ksonghai=k_songhai, kmakas=k_makas)
heroes.HERO.update(KING)
if __name__ == '__main__':   # ตรวจว่าปั้นได้ครบโดยไม่ลงสี: python kings.py kming ...
    import sys, time, traceback
    for n in sys.argv[1:] or [*KING, *GUARD]:
        t = time.time(); bl.reset()
        try: m = heroes.HERO[n](); print(n, 'ok', len(m.parts), round(time.time()-t), flush=True)
        except Exception: print(n, 'FAIL', traceback.format_exc()[-700:], flush=True)
