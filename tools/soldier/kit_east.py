"""ชุดและอาวุธเพิ่มของล้านนา ไดเวียด อาเจะฮ์ หมิง ญี่ปุ่น โชซอน โมกุล มาตารัม โปรตุเกส"""
from kit_sea import *
T_ = (0, 1, 0); IDN = np.eye(3)
def skw(m, v, hy):
    w0 = m.B.wt(v); t = sm(m.wy-.03, m.wy-.16, v[:, 1])*.97; k = sm(-.055, .055, v[:, 0]); w = np.zeros((len(v), len(BN))); w[:, 0] = 1-t; w[:, BI['thL']] = t*k; w[:, BI['thR']] = t*(1-k); b = (sm(m.wy+.03, m.wy-.06, v[:, 1])*sm(.5, .2, w0[:, [BI[q] for q in ('uaR', 'faR', 'haR', 'uaL', 'faL', 'haL')]].sum(1)))[:, None]; return w0*(1-b)+w*b
def robe(m, c, att=T_, hy=.56, sleeve=1.56, flare=.095, neck=.084, grow=.07, trim=None, lap=1, lod=(2300, 720, 270), **k):
    """เสื้อคลุมยาวป้ายข้าง ชายบานถึงเข่า"""
    s = m; sy = s.J['uaL'][1]; wy = s.wy
    def o(P): x = np.abs(P[:, 0]); return .011+.014*sm(sy+.08, sy-.09, P[:, 1])+.014*sm(.1, .9, s.arm(P))*(P[:, 1] > sy-.55)*(x > .2)+flare*sm(wy+.01, wy-.22, P[:, 1])*sm(.37, .31, x)
    def keep(p): r = np.hypot(p[:, 0]*.9, p[:, 2]-.010); A = s.isarm(p); return np.where(A > .5, s.arm(p) < sleeve, p[:, 1] > hy) & ~((p[:, 1] > sy+.045) & (r < neck)) & (p[:, 1] < sy+.13)
    v, f = shell(s.B, (-.56, hy-.05, -.36), (.56, sy+.16, .36), o, keep); pin = sm(sy+.02, sy+.06, v[:, 1])*.9; g = sew(s.B, s.ob, v, f, pin, frontback(v, f), grow=grow, frames=30, over=(s.jg[0], s.jg[1])); d = np.clip(s.B.sd(g[0])-.019, 0, None)*np.exp(-((g[0][:, 1]-wy-.005)/.042)**2); g = (g[0]-s.B.N[s.B.t.query(g[0])[1]]*d[:, None], g[1], g[2]); s.sg = g; s.put('shirt', g, 'cloth', W=skw(s, g[0], hy), smooth=6, lod=lod, hem=hy, c=c, att=att, trim=trim, lap=(sy, wy) if lap else None, **k)
def skirt(m, c, mat='cloth', hy=.50, flare=.075, att=(0, 0, 0), lod=(900, 300, 110), **k):
    """ผ้านุ่งทับ แบบโสร่งหรือกระโปรงเกราะ"""
    s = m; wy = s.wy; v, f = shell(s.B, (-.38, hy-.05, -.36), (.38, wy+.08, .36), lambda P: .014+flare*sm(wy+.01, wy-.20, P[:, 1]), lambda p: (p[:, 1] > hy) & (p[:, 1] < wy+.02) & (s.isarm(p) < .5)); over = (s.sg if hasattr(s, 'sg') else s.jg); g = sew(s.B, s.ob, v, f, sm(wy-.04, wy-.01, v[:, 1]), frontback(v, f), grow=.06, frames=26, over=(over[0], over[1])); s.jg = g; s.put('skirt', g, mat, W=skw(s, g[0], hy), smooth=6, lod=lod, hem=hy, c=c, att=att, **k)
def tunic(m, c, att=(0, 0, 0), **k): m.shirt(**{**dict(sleeve=1.62, mat='cloth'), **k}); q = m.parts[-1]; q.update(c=c, att=att)
def pauldrons(m, mat='cloth', c=(.84, .80, .77), att=T_, n=3, L=.19, w=.085):
    """แผ่นคลุมไหล่"""
    for S, sg in (('R', -1), ('L', 1)):
        a, b = m.J['ua'+S], m.J['fa'+S]; d = unit(b-a); u = unit(np.cross(d, V(0, 0, sg))); u = u if u[1] > 0 else -u; z = V(0, 0, 1); P = []
        for i in range(n*4+1): t = i/(n*4); lam = .006*((t*n) % 1); P.append([a-d*.035+d*L*t+(u*math.cos(q)+z*math.sin(q))*(.070+.010*t+lam) for q in np.linspace(-1.25, 1.25, 9)])
        P = np.array(P); uv = np.stack(np.meshgrid(np.linspace(0, w*2, 9), np.linspace(0, L, len(P))), -1); g = grid(P, uv, flip=sg < 0); nn = nrm(g[0], g[1]).mean(0); g = g if nn@u > 0 else (g[0], g[1][:, ::-1], g[2][:, ::-1]); m.put('pauld'+S, g, mat, bone='ua'+S, lod=(190, 80, 30), two=1, c=c, att=att, stud=1, y0=0, imp=.8)
def hatdisc(m, prof, mat, dy=.040, tilt=.05, name='hat', lod=(300, 110, 48), **k): y, z = eye(m); o = V(0, y+dy, z-.095); R = axang((1, 0, 0), tilt); m.put(name, disc(prof, 48, o, R), mat, bone='head', lod=lod, **{**dict(o=o), **k}); return o, R
def inner(m, r, h, o, R): m.put('hatin', disc([(1e-4, h), (r*.5, h*.55), (r-.002, -.002)], 32, o, R), 'strawin', bone='head', lod=(80, 32, 16), imp=.3)
def strap(m, mat='cord'): y, z = eye(m); y += .045; m.put('strap', tube([(-.085, y-.01, z-.085), (-.072, y-.09, z-.05), (-.03, y-.158, z-.03), (.03, y-.158, z-.03), (.072, y-.09, z-.05), (.085, y-.01, z-.085)], .004, 6, sub=5), mat, bone='head', lod=(70, 0, 0))
def non(m):
    """หมวกกรวยหวายลงรัก มียอดโลหะ"""
    o, R = hatdisc(m, [(.205, 0), (.203, .008), (.150, .055), (.090, .105), (.036, .150), (1e-4, .176)], 'cloth', c=(.42, .13, .07), ring=1); inner(m, .205, .13, o, R); m.put('hattip', lathe([(.036, .146), (.040, .152), (.014, .178), (.010, .215), (1e-4, .235)], 14, o, R), 'brass', bone='head', lod=(70, 28, 10)); strap(m, 'team')
def felt(m, brim=.205, c=(.085, .08, .085), crown=.105, tassel='red', band='team'):
    """หมวกสักหลาดปีกกว้าง ยอดพู่"""
    o, R = hatdisc(m, [(brim, -.004), (brim, .003), (.118, .010), (.110, .020), (.104, crown*.7), (.080, crown), (.04, crown+.012), (1e-4, crown+.014)], 'cloth', c=c); inner(m, brim, .07, o, R); m.put('hatband', lathe([(.114, .012), (.116, .018), (.110, .040), (.106, .041)], 40, o, R), band, bone='head', lod=(110, 48, 20)); q = o+R@V(0, crown+.012, 0); strap(m, 'team')
    if tassel: m.put('tassel', join(*[tube([q, q+V(.03*math.sin(a), .010, .03*math.cos(a)), q+V(.055*math.sin(a), -.035, .055*math.cos(a)-.03)], [.005, .010, .002], 5) for a in np.linspace(0, 6.283, 9, endpoint=False)]), 'cloth', bone='head', lod=(110, 40, 12), c=(.55, .06, .04), imp=.5)
def flap(m, c=(.84, .80, .77), att=T_):
    """ม่านคอใต้หมวกเหล็ก"""
    y, z = eye(m); A = np.linspace(1.05, 2*math.pi-1.05, 21); P = np.array([[(r*math.sin(a), y+.035-h, z-.095+r*math.cos(a)) for a in A] for h, r in ((0, .112), (.05, .124), (.11, .135), (.165, .150))]); uv = np.stack(np.meshgrid(A*.12, [0, .05, .11, .165]), -1); g = grid(P, uv, flip=True); m.put('flap', g, 'cloth', bone='head', lod=(150, 64, 28), two=1, c=c, att=att, stud=1)
def turban2(m, c=(.84, .80, .77), att=T_, tall=0, jewel=False):
    """ผ้าโพกทรงใหญ่แบบอินเดียและอาเจะฮ์"""
    y, z = eye(m); o = V(0, y+.030, z-.095); R = axang((1, 0, 0), -.14); G = []
    for i, (r, h, q) in enumerate(((.112, .0, .030), (.120, .030, .034), (.112, .062, .034), (.088, .090, .034))): a = np.linspace(math.pi, 3*math.pi, 25); G.append(tube([R@V(r*math.sin(t), h+.018*math.sin(t+i*1.7), r*1.08*math.cos(t))+o for t in a], q, 9, cap=False))
    m.put('turban', join(*G), 'cloth', bone='head', lod=(900, 300, 100), c=c, att=att, imp=.9); m.put('turbancap', disc([(.095, .085), (.075, .118+tall), (.040, .130+tall), (1e-4, .134+tall)], 20, o, R), 'cloth', bone='head', lod=(70, 30, 12), c=(.42, .07, .05) if tall else c, att=(0, 0, 0) if tall else att)
    if jewel: q = o+R@V(0, .045, .155); m.put('jewel', join(tube([q, q+V(0, .05, .005), q+V(0, .12, -.01), q+V(0, .15, -.05)], [.010, .012, .020, .003], 8, flat=.35, up=(0, 0, 1), sub=3), tube([q+V(0, -.014, .0), q+V(0, .014, .006)], [.014, .014], 10)), 'brass', bone='head', lod=(120, 44, 16))
def kuluk(m, c=(.10, .09, .10), h=.115):
    """หมวกทรงกระบอกตัด แบบราชสำนักชวา"""
    o, R = hatdisc(m, [(.108, -.010), (.110, .0), (.104, h*.5), (.094, h), (.088, h+.004), (1e-4, h+.006)], 'cloth', dy=.045, c=c); m.put('hatgold', join(lathe([(.110, -.010), (.116, -.004), (.115, .014), (.108, .017)], 36, o, R), lathe([(.094, h-.012), (.099, h-.006), (.096, h+.002)], 36, o, R)), 'brass', bone='head', lod=(150, 60, 26))
def kabuto(m, horns=True):
    """คาบูโตะ มีแผ่นกันคอและเขาประดับ"""
    o, R = hatdisc(m, [(.126, -.004), (.126, .006), (.120, .030), (.106, .070), (.076, .102), (.035, .120), (1e-4, .124)], 'lacq', lod=(300, 110, 46)); A = np.linspace(.95, 2*math.pi-.95, 23); P = []
    for i in range(13): t = i/12; r = .126+.085*t+.006*((t*4) % 1); P.append([o+V(r*math.sin(a), .004-.105*t, r*math.cos(a)) for a in A])
    uv = np.stack(np.meshgrid(A*.15, np.linspace(0, .12, 13)), -1); m.put('shikoro', grid(np.array(P), uv, flip=True), 'dou2', bone='head', lod=(300, 110, 44), two=1, y0=o[1]-.110); m.put('visor', tube([o+V(.118*math.sin(a), .002+.0*a, .118*math.cos(a)+.030*math.cos(a)) for a in np.linspace(-1.1, 1.1, 11)], .016, 7, flat=.35, up=(0, 1, 0)), 'lacq', bone='head', lod=(90, 36, 14)); strap(m, 'team')
    if horns: q = o+V(0, .030, .128); m.put('horns', join(*[tube([q, q+V(s*.035, .035, .010), q+V(s*.085, .105, .005), q+V(s*.090, .185, -.015)], [.010, .016, .013, .001], 7, flat=.3, up=(0, 0, 1), sub=3) for s in (-1, 1)], disc([(.022, .0), (.016, .008), (1e-4, .010)], 16, q, np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]], float))), 'brass', bone='head', lod=(200, 70, 24))
def sode(m): pauldrons(m, 'dou2', n=4, L=.20, att=None); [p.update(y0=m.J['uaL'][1]-.25) for p in m.parts if p['name'].startswith('pauld')]
def sashimono(m, h=1.0, w=.15):
    """ธงหลังทหารราบญี่ปุ่น"""
    o = V(0, 1.10, -.170); m.put('fpole', join(tube([o, o+V(0, h+.35, -.06)], .008, 6), tube([o+V(0, h+.33, -.058), o+V(w*2, h+.33, -.058)], .005, 5)), 'wood', bone='chest', lod=(40, 20, 12), imp=.3); P = np.array([[(x*w*2, o[1]+h+.325-y*h, o[2]-.058+.012*math.sin(x*3+y*5)+.02*y) for x in np.linspace(0, 1, 5)] for y in np.linspace(0, 1, 12)]); uv = np.stack(np.meshgrid(np.linspace(0, w*2, 5), np.linspace(0, h, 12)), -1); m.put('flag', grid(P, uv, flip=True), 'cloth', bone='chest', lod=(88, 50, 24), two=1, c=(.86, .84, .80), att=T_, mon=(w, o[1]+h*.5+.33), imp=.6)
# ---------- อาวุธ ----------
def sabre(m, L=.72, w=.022, curve=.06, hilt='brass', belly=.1, hl=.125, tipk=.14, guard=.040, bone='wpn'):
    m.put('blade', blade(L=L, w=w, curve=curve, th=.0065, z0=.095, belly=belly, tipk=tipk), 'steel', bone=bone, lod=(130, 52, 24)); m.put('hilt', tube([(0, 0, -hl*.6), (0, 0, 0), (0, 0, .080)], [.0145, .0135, .0145], 10), 'leather', bone=bone, lod=(60, 24, 10)); m.put('guard', join(lathe([(.008, .080), (guard, .084), (guard, .090), (.008, .094)], 18, (0, 0, 0), YZ.T), tube([(0, 0, -hl*.6-.030), (0, 0, -hl*.6-.014), (0, 0, -hl*.6+.005)], [.006, .020, .014], 9)), hilt, bone=bone, lod=(120, 40, 14))
def rapier(m, L=.92, bone='wpn'): sabre(m, L=L, w=.011, curve=0, belly=0, tipk=.10, guard=.0, hilt='iron', bone=bone); m.put('cross', join(tube([(-.11, 0, .088), (0, 0, .094), (.11, 0, .088)], [.006, .008, .006], 7, sub=2), tube([(0, .0, .09), (0, .050, .05), (0, .045, -.03), (0, .01, -.08)], .0045, 6, sub=4), tube([(-.04, 0, .09), (-.035, .035, .12), (0, .045, .13), (.035, .035, .12), (.04, 0, .09)], .004, 6, sub=3)), 'iron', bone=bone, lod=(190, 64, 18))
def montante(m): m.put('blade', blade(L=1.12, w=.020, curve=0, th=.008, z0=.24, belly=0, tipk=.08), 'steel', bone='wpn', lod=(120, 48, 22)); m.put('hilt', tube([(0, 0, -.20), (0, 0, 0), (0, 0, .23)], [.014, .016, .014], 10), 'leather', bone='wpn', lod=(70, 26, 12)); m.put('cross', join(tube([(-.19, 0, .25), (0, 0, .235), (.19, 0, .25)], [.007, .011, .007], 8, sub=3), tube([(0, 0, -.24), (0, 0, -.215), (0, 0, -.19)], [.008, .026, .016], 10)), 'iron', bone='wpn', lod=(130, 46, 16))
def pike(m, L=3.3, back=1.1, head='leaf', tass=True):
    spear(m, L=L, back=back)
    if not tass: m.parts = [p for p in m.parts if p['name'] != 'tassel']
def glaive(m, L=2.3, back=.9): ngao(m, L=L, back=back); m.parts = [p for p in m.parts if p['name'] not in ('socket',)]; e = L-back; m.put('socket', tube([(0, 0, e-.10), (0, 0, e-.03), (0, 0, e+.05)], [.017, .024, .014], 10), 'brass', bone='wpn', lod=(50, 20, 8))
def langxian(m, L=2.9, back=1.0):
    """หลาวไผ่มีกิ่งของทหารฉีจี้กวง"""
    spear(m, L=L, back=back); m.parts = [p for p in m.parts if p['name'] != 'tassel']; e = L-back; r = np.random.default_rng(4); B, F = [], []
    for i in range(22):
        z = e-.10-i*.052; a = i*2.4; l = .16+.16*r.random(); d = V(math.cos(a), math.sin(a), .75); q = V(0, 0, z); t = q+d*l; B.append(tube([q, t], [.008, .003], 4)); 
        for k in range(3): u = q+d*l*(.5+.22*k); w = unit(V(r.normal(), r.normal(), 1.2)); F.append(tube([u, u+w*.045, u+w*.11], [.003, .017, .001], 4, flat=.25, up=(r.normal(), r.normal(), 0)))
    m.put('twigs', join(*B), 'bowwood', bone='wpn', lod=(150, 60, 24), imp=.4); m.put('bleaf', join(*F), 'leaf', bone='wpn', lod=(520, 180, 60), imp=.5)
def recurve(m, h=.56, mat='horn'):
    a = np.linspace(-1, 1, 21); P = [(0, h*x*(1-.06*x*x), .02-.17*abs(x)**1.6+.26*max(0, abs(x)-.68)**1.15) for x in a]; m.put('bow', tube(P, [.007+.009*(1-abs(x))**.4 for x in a], 9, up=(1, 0, 0), flat=1.5, sub=2), 'cloth', bone='off', lod=(240, 90, 32), c=(.36, .10, .06), imp=.7); m.put('bowgrip', tube([(0, -.05, .018), (0, .05, .018)], [.018, .018], 9, up=(1, 0, 0)), 'leather', bone='off', lod=(40, 16, 0)); i = 2; zs = P[i][2]; Y = abs(P[i][1]); v, f, u = tube([(0, -Y, zs), (0, -.01, zs), (0, .01, zs), (0, Y, zs)], .0022, 4, up=(1, 0, 0), cap=False); W = np.tile(one('off'), (len(v), 1)); mid = np.abs(v[:, 1]) < .1; W[mid] = one('wpn'); v = v.copy(); v[mid] -= V(0, 0, zs); m.put('string', (v, f, u), 'cord', W=W, lod=(24, 12, 6), imp=.3); m.string = zs
    m.put('arrow', join(tube([(0, 0, 0), (0, 0, .74)], .0045, 5), tube([(0, 0, .73), (0, 0, .76), (0, 0, .81)], [.005, .011, .0005], 4, flat=.3)), 'arrow', bone='aux', lod=(40, 16, 8), imp=.4); m.put('fletch', join(*[tube([(0, 0, .03), (.010*math.cos(q), .010*math.sin(q), .05), (.009*math.cos(q), .009*math.sin(q), .15), (0, 0, .17)], [.002, .009, .008, .002], 4, flat=.15, up=(-math.sin(q), math.cos(q), 0)) for q in (0, 2.09, 4.19)]), 'feather', bone='aux', lod=(50, 18, 0), imp=.5)
def longbow(m): bow(m); [p.update(v=p['v']*V(1, 1.34, 1)) for p in m.parts if p['name'] in ('bow', 'string')]
def disk(m, R=.30, mat=None, c=None, boss='brass', rim='brass', dome=.075, knobs=0):
    """โล่กลมวัสดุต่างๆ"""
    F = YZ; mat = mat or ('cloth' if c else 'rattanback'); fr = [(R*math.sin(a), dome*math.cos(a)) for a in np.linspace(1.57, .001, 12)]; g = disc(fr, 44); m.put('shield', (g[0]@F, g[1], g[2]), mat, bone='off', lod=(240, 100, 50), R=R, c=c or (.3, .2, .12), att=(.0, 0, 0) if c else None); g = disc([(1e-4, dome-.014)]+[(R*math.sin(a), dome*math.cos(a)-.012) for a in np.linspace(.3, 1.57, 7)], 32); m.put('shieldback', (g[0]@F, g[1], g[2]), 'leather', bone='off', lod=(70, 32, 16), imp=.4); g = lathe([(R-.010, .008), (R+.005, .005), (R+.008, -.004), (R-.010, -.012)], 44); m.put('rim', (g[0]@F, g[1], g[2]), rim, bone='off', lod=(170, 76, 34), imp=.5); bs = [lathe([(.050, dome-.006), (.044, dome+.010), (.020, dome+.024), (1e-4, dome+.028)], 20)] if not knobs else [lathe([(.022, 0), (.018, .010), (1e-4, .016)], 10, (.42*R*math.sin(a), dome*math.cos(math.asin(.42))-.002, .42*R*math.cos(a))) for a in np.linspace(.78, 7.06, knobs, endpoint=False)]; g = join(*bs); m.put('boss', (g[0]@F, g[1], g[2]), boss, bone='off', lod=(120, 40, 14)); m.put('grip', tube([(0, -.10, .035), (0, -.05, .0), (0, .05, .0), (0, .10, .035)], .011, 7, sub=3), 'wood', bone='off', lod=(40, 0, 0), imp=.4)
def kris(m, c=(.03, .985, -.165)):
    """กริชเหน็บหลัง"""
    c = V(*c); d = unit(V(.80, -.58, -.05)); m.put('kris', join(tube([c-d*.06, c+d*.02], [.028, .034], 9, flat=.5, up=(0, 0, 1)), tube([c, c+d*.30], [.020, .010], 9, flat=.55, up=(0, 0, 1))), 'woodsaya', bone='hips', lod=(80, 30, 12)); m.put('krishilt', tube([c-d*.06, c-d*.10, c-d*.13+V(.0, .02, 0), c-d*.155+V(0, .035, 0)], [.010, .015, .013, .004], 8, sub=3), 'brass', bone='hips', lod=(60, 20, 0))
def handcannon(m):
    """ปืนโอซุตสึ ลำกล้องสั้นปากใหญ่"""
    m.put('barrel', tube([(0, .030, .02), (0, .030, .20), (0, .030, .60), (0, .030, .66), (0, .030, .67), (0, .030, .665)], [.040, .038, .033, .040, .040, .026], 16), 'iron', bone='wpn', lod=(160, 60, 24)); m.put('stock', tube([(0, -.060, -.18), (0, -.030, -.08), (0, -.006, 0), (0, -.006, .15), (0, -.004, .46)], [.040, .032, .027, .030, .022], 12, flat=.75, up=(0, 1, 0), sub=3), 'gunwood', bone='wpn', lod=(200, 76, 30)); m.put('lock', join(box((-.034, .020, .05), (.005, .018, .05)), tube([(0, .030, .18), (0, .030, .21)], [.043, .043], 14), tube([(0, .030, .42), (0, .030, .45)], [.040, .040], 14)), 'brass', bone='wpn', lod=(140, 46, 0))
