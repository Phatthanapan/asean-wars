"""เครื่องแต่งกายและอาวุธ ทุกชิ้นคืน dict ของพาร์ต: v f uv W(น้ำหนักกระดูก) mat(ชื่อวัสดุ) imp(ความสำคัญของเท็กซ์เจอร์) lod(สัดส่วนสามเหลี่ยม)"""
from core import *
from scipy.spatial import cKDTree; from garment import *; from prim import *; import bl
def one(b): w = np.zeros(len(BN)); w[BI[b]] = 1; return w
class Man:
    def __init__(s, **k): s.b = body(**k); s.B = Body(s.b); s.J = s.b['J']; s.parts = []; s.ob = bl.mesh('body', s.b['v'], s.b['f']); s.wy = s.J['hips'][1]+.075
    def put(s, name, g, mat, W=None, bone=None, imp=1., lod=(1, 1, 1), smooth=0, **k):
        v, f, uv = g; W = np.tile(one(bone), (len(v), 1)) if bone else s.B.wt(v) if W is None else W
        if smooth: W = smw(W, f, smooth)
        s.parts.append(dict(name=name, v=v, f=f, uv=uv, W=W, mat=mat, imp=imp, lod=lod, **k))
    def arm(s, P): a, c = s.J['uaL'], s.J['faL']; Q = P.copy(); Q[:, 0] = abs(Q[:, 0]); return (Q-a)@(c-a)/((c-a)@(c-a))
    def isarm(s, P): W = s.B.wt(P); return W[:, [BI[k] for k in ('uaR', 'faR', 'haR', 'uaL', 'faL', 'haL')]].sum(1)
    def jong(s, ky=None, mat='jong', bag=.040, hem=.015, grow=.16, lod=(1500, 460, 170)):
        wy = s.wy; ky = s.J['shR'][1]+.05 if ky is None else ky; cr = s.J['hips'][1]-.115; off = lambda P: np.minimum(.010+bag*sm(wy, wy-.14, P[:, 1])-(bag+.010-hem)*sm(ky+.10, ky-.01, P[:, 1]), np.where(P[:, 1] < cr, .004+np.abs(P[:, 0])*.42, 1))   # ขาแยกเป็นสองข้าง
        v, f = shell(s.B, (-.36, ky-.05, -.28), (.36, wy+.05, .28), off, lambda p: (p[:, 1] < wy) & (p[:, 1] > ky)); pin = np.maximum(sm(wy-.035, wy-.01, v[:, 1]), .5*sm(ky+.03, ky, v[:, 1]))
        g = sew(s.B, s.ob, v, f, pin, frontback(v, f), grow=.05 if mat == 'slops' else grow, frames=32, self_col=mat != 'slops'); s.jg = g; s.ky = ky
        s.put('jong', g, mat, smooth=14, imp=.95, lod=lod, hem=ky)
    def shirt(s, sleeve=.72, hy=None, mat='shirt', neck=.088, grow=.09, off=(.010, .016), lod=(1700, 520, 200), opening=0, **k):
        hy = s.J['hips'][1]-.07 if hy is None else hy; J = s.J; sy = J['uaL'][1]
        def o(P): return off[0]+off[1]*sm(sy+.08, sy-.09, P[:, 1])+.010*sm(.1, .8, s.arm(P))*(P[:, 1] > sy-.29)+.052*sm(s.wy+.03, s.wy-.12, P[:, 1])*(np.abs(P[:, 0]) < .27)
        def keep(p): r = np.hypot(p[:, 0]*.9, p[:, 2]-.010); A = s.isarm(p); cut = np.where(A > .5, s.arm(p) < sleeve, p[:, 1] > hy); return cut & ~((p[:, 1] > sy+.045) & (r < neck)) & (p[:, 1] < sy+.13) & ~((p[:, 2] > 0) & (np.abs(p[:, 0]) < opening*sm(hy-.1, sy+.1, p[:, 1])))
        v, f = shell(s.B, (-max(.52, .33*sleeve), hy-.05, -.28), (max(.52, .33*sleeve), sy+.16, .28 if sleeve < 1.2 else .34), o, keep); pin = sm(sy+.02, sy+.06, v[:, 1])*.9; g = sew(s.B, s.ob, v, f, pin, frontback(v, f), grow=grow, frames=32, over=(s.jg[0], s.jg[1]))
        # รัดเอวด้วยผ้าคาด
        sd = s.B.sd(g[0]); d = np.clip(sd-.019, 0, None)*np.exp(-((g[0][:, 1]-s.wy-.005)/.042)**2); g = (g[0]-s.B.N[s.B.t.query(g[0])[1]]*d[:, None], g[1], g[2])
        s.sg = g; s.put('shirt', g, mat, smooth=6, lod=lod, hem=hy, **k)
    def band(s, name, y0, y1, off, mat, tilt=0, fold=.005, nf=3, lod=(420, 150, 60), imp=.9, bones=None, res=.008, xz=.3):
        lo, hi = V(-xz, min(y0, y1)-.05-abs(tilt)*.2, -xz), V(xz, max(y0, y1)+.05+abs(tilt)*.2, xz); yy = lambda p: (p[:, 1]-tilt*p[:, 2]-y0)/(y1-y0)
        def o(P): t = np.clip(yy(P), 0, 1); a = np.arctan2(P[:, 0], P[:, 2]); return off*(.55+.45*np.sin(np.pi*t)**.5)+fold*np.sin(t*nf*2*np.pi+1.3*np.sin(a*2)+a)
        v, f = shell(s.B, lo, hi, o, lambda p: (yy(p) > 0) & (yy(p) < 1) & (s.isarm(p) < .5), res=res, smooth=2); ob = bl.mesh('b', v, f); a = np.arctan2(v[f][:, :, 0].mean(1), v[f][:, :, 2].mean(1)); bl.unwrap(ob, (a > 0).astype(int)); g = bl.get(ob); import bpy; bpy.data.objects.remove(ob); s.put(name, g, mat, bone=bones, imp=imp, lod=lod)
    def strip(s, name, x, y0, L, w, mat, back=False, over=.010, lod=(90, 40, 16), swing=.3):
        """ชายผ้าห้อยทาบไปกับผ้านุ่ง"""
        src = np.concatenate([s.jg[0]]+([s.sg[0]] if hasattr(s, 'sg') else [])); sg = -1 if back else 1; P = []; m, n = 14, 9
        for i in range(m):
            t = i/(m-1); y = y0-t*L; r = []
            for j in range(n):
                u = j/(n-1)-.5; xx = x+u*w*(1+.35*t)+.01*math.sin(t*3); q = (np.abs(src[:, 0]-xx) < .025) & (np.abs(src[:, 1]-y) < .025); z = (sg*src[q, 2]).max() if q.any() else (r[-1][2]*sg-over if r else P[-1][j][2]*sg-over); r.append((xx, y+.02*abs(u)*t, sg*(z+over+.007*math.cos(u*16+t*2)*(.4+t))))
            P.append(r)
        P = np.array(P); P[..., 2] = np.apply_along_axis(lambda a: np.convolve(np.pad(a, 1, mode='edge'), [.25, .5, .25], 'valid'), 0, P[..., 2])
        if not back: P[..., 2] = np.maximum.accumulate(P[..., 2], 0)+.006   # ผ้าห้อยตรงลงจากจุดที่นูนสุด ไม่มุดเข้าใต้ชายเสื้อ
        uv = np.stack(np.meshgrid(np.linspace(0, w, n), np.linspace(0, L, m)), -1); g = grid(P, uv, flip=not back); W = np.tile(one('hips'), (len(g[0]), 1)); t = np.repeat(np.linspace(0, 1, m), n)*swing; W = W*(1-t[:, None])+(one('thL')+one('thR'))*.5*t[:, None]; s.put(name, bl.subdiv(*g), mat, W=None, lod=lod, two=1); q = s.parts[-1]; W = np.zeros((len(q['v']), len(BN))); t = np.clip((y0-q['v'][:, 1])/L, 0, 1)*swing; W[:, 0] = 1-t; k = sm(-.06, .06, q['v'][:, 0]); W[:, BI['thL']] = t*k; W[:, BI['thR']] = t*(1-k)
        for o in s.parts[:-1]:
            if o['name'] in ('shirt', 'skirt') and not back: dd, j = cKDTree(o['v']).query(q['v']); u = sm(.34, .22, dd)[:, None]; W = W*(1-u)+o['W'][j]*u   # ขยับตามชายเสื้อที่ทาบอยู่
        q['W'] = W
    def sash(s, mat='team', tail=True): s.band('sash', s.wy-.045, s.wy+.045, .036, mat, tilt=-.10, lod=(520, 180, 70), res=.008); tail and s.strip('sashtail', .055, s.wy-.03, .34, .085, mat); tail and s.strip('sashtail2', .10, s.wy-.03, .25, .06, mat, over=.018)
    def kraben(s, mat='jong'): s.strip('kraben', 0, s.wy-.05, .24, .055, mat, back=True, over=.014, swing=0)
    def hair(s, top=.010, mat='hair', lod=(420, 170, 70)):
        e = s.b['eyes']['helper-l-eye'][0]; ey, ez = e[1], e[2]
        line = lambda p: ey-.055+.125*sm(ez-.125, ez-.01, p[:, 2])-.01*np.cos(p[:, 0]*30)*(p[:, 2] > ez-.05)
        ear = lambda p: np.hypot((p[:, 2]-(ez-.085))/1.0, (p[:, 1]-(ey-.020))/1.25) < .034
        o = lambda P: top*sm(0, .035, P[:, 1]-line(P))+.0015+.004*(noise(P, 55, 4, 2)-.5)
        v, f = shell(s.B, (-.13, ey-.10, ez-.27), (.13, ey+.18, ez+.05), o, lambda p: (p[:, 1] > line(p)) & ~ear(p), res=.006, smooth=2); ob = bl.mesh('h', v, f); a = v[f].mean(1); bl.unwrap(ob, (a[:, 0] > 0).astype(int)); g = bl.get(ob); import bpy; bpy.data.objects.remove(ob); s.put('hair', g, mat, bone='head', lod=lod, imp=1.1)
    def headband(s, mat='team'):
        e = s.b['eyes']['helper-l-eye'][0]; y = e[1]+.052; s.band('headband', y-.004, y+.042, .017, mat, tilt=.10, fold=.0025, nf=2, bones='head', imp=1.3, lod=(300, 120, 50), xz=.215, res=.006); z = e[2]-.205
        s.put('knot', join(tube([(-.012, y-.008, z-.010), (.012, y-.004, z-.012)], [.016, .016], 8), tube([(.0, y-.005, z-.012), (.03, y-.035, z-.03), (.036, y-.10, z-.035)], [.008, .019, .016], 8, flat=.35, up=(0, 0, 1), sub=4), tube([(.0, y-.005, z-.012), (-.022, y-.04, z-.03), (-.040, y-.085, z-.028)], [.008, .018, .014], 8, flat=.35, up=(0, 0, 1), sub=4)), mat, bone='head', lod=(140, 50, 12))
    def eyes(s):
        for k, (c, r) in s.b['eyes'].items(): a = np.linspace(-.5*math.pi, .5*math.pi, 9); s.put('eye', disc([(r*math.cos(x)*.985+1e-4, r*math.sin(x)*.985) for x in np.linspace(-.1, math.pi/2, 7)], 14, tuple(c-V(0, 0, .0006)), axang((1, 0, 0), math.pi/2)), 'eye', bone='head', lod=(40, 12, 0), c=c, r=r, imp=1.6)
    def kub(s, mat='straw'):
        e = s.b['eyes']['helper-l-eye'][0]; y = e[1]+.045; o = (0, y, e[2]-.095); R = axang((1, 0, 0), .06)
        s.put('hat', disc([(.215, 0), (.212, .008), (.17, .040), (.125, .074), (.085, .108), (.05, .136), (.022, .152), (1e-4, .158)], 48, o, R), mat, bone='head', lod=(300, 110, 48), imp=.9, o=V(*o)); g = disc([(1e-4, .135), (.08, .088), (.16, .034), (.213, -.001)], 32, o, R); s.put('hatin', (g[0], g[1], g[2]), 'strawin', bone='head', lod=(90, 40, 16), imp=.3)
        s.put('hatband', lathe([(.130, .071), (.131, .078), (.100, .101), (.097, .100)], 40, o, R), 'team', bone='head', lod=(110, 48, 20), imp=.7)
        cx = .070; s.put('strap', tube([(-.085, y-.01, e[2]-.085), (-.072, y-.09, e[2]-.05), (-.03, y-.158, e[2]-.03), (.03, y-.158, e[2]-.03), (.072, y-.09, e[2]-.05), (.085, y-.01, e[2]-.085)], .0035, 6, sub=5), 'cord', bone='head', lod=(70, 0, 0))
    def armcloth(s, mat='team'):
        for S, sg in (('R', -1), ('L', 1)):
            a, c = s.J['ua'+S], s.J['fa'+S]; d = unit(c-a); m = a+(c-a)*.52; r = .049; R = np.stack([unit(np.cross(V(0, 0, 1), d)), d, np.cross(unit(np.cross(V(0, 0, 1), d)), d)], 1); R[:, 0] *= np.sign(np.linalg.det(R)); q = s.B.P[np.abs((s.B.P-m)@d) < .02]; q = q[np.linalg.norm(q-m, axis=1) < .09]; c0 = m+((q-m)-((q-m)@d)[:, None]*d).mean(0); rr = np.linalg.norm((q-c0)-((q-c0)@d)[:, None]*d, axis=1).max()
            s.put('ring'+S, lathe([(rr+.000, -.020), (rr+.007, -.014), (rr+.005, -.004), (rr+.009, .004), (rr+.006, .012), (rr+.000, .020)], 20, c0, R), mat, bone='ua'+S, lod=(150, 60, 24)); mat != 'brass' and s.put('rk'+S, tube([c0+V(sg*rr*.9, 0, rr*.4), c0+V(sg*(rr+.02), -.03, rr*.5), c0+V(sg*(rr+.018), -.075, rr*.5)], [.008, .014, .010], 7, flat=.35, sub=3), mat, bone='ua'+S, lod=(40, 14, 0))
# ---------- อาวุธ (แกน +z คือปลาย จุดจับอยู่ 0) ----------
RZ = lambda a: axang((0, 0, 1), a)
YZ = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float)   # หมุนแกน y ไปเป็นแกน z
def daab(m, bone='wpn'):
    """ดาบไทย ด้ามยาวพันหวาย ใบโค้งเล็กน้อย"""
    m.put('blade', blade(L=.62, w=.026, curve=.055, th=.007, z0=.145), 'steel', bone=bone, lod=(130, 52, 24), imp=1.0); m.put('hilt', tube([(0, 0, -.16), (0, 0, -.05), (0, 0, .06), (0, 0, .125)], [.0165, .0145, .0145, .0155], 10), 'rattan', bone=bone, lod=(80, 30, 12)); m.put('collar', join(tube([(0, 0, .118), (0, 0, .128), (0, 0, .150)], [.019, .024, .015], 10), tube([(0, 0, -.175), (0, 0, -.165), (0, 0, -.150)], [.012, .021, .017], 10)), 'brass', bone=bone, lod=(90, 24, 0))
def shield(m):
    """โล่กลม สานหวายลงรักแดง หน้าโล่หัน +z"""
    F = YZ; R = .285
    fr = [(R*math.sin(a), .075*(math.cos(a*1.0)-math.cos(1.57))) for a in np.linspace(1.57, 0.001, 14)]; g = disc(fr, 48); g = (g[0]@F, g[1], g[2]); m.put('shield', g, 'shield', bone='off', lod=(260, 110, 56), imp=1.0, R=R)
    bk = [(1e-4, .060)]+[(R*math.sin(a), .075*(math.cos(a)-math.cos(1.57))-.012) for a in np.linspace(.3, 1.57, 8)]; g = disc(bk, 32); m.put('shieldback', (g[0]@F, g[1], g[2]), 'rattanback', bone='off', lod=(70, 32, 16), imp=.4)
    g = lathe([(R-.012, .010), (R+.006, .006), (R+.010, -.004), (R+.004, -.014), (R-.012, -.014)], 48); m.put('rim', (g[0]@F, g[1], g[2]), 'brass', bone='off', lod=(190, 80, 36), imp=.5)
    g = disc([(.074, .066), (.078, .074), (.066, .084), (.052, .104), (.030, .122), (.012, .130), (1e-4, .136)], 24); m.put('boss', (g[0]@F, g[1], g[2]), 'brass', bone='off', lod=(150, 48, 16)); m.put('grip', tube([(0, -.10, .035), (0, -.05, .0), (0, .05, .0), (0, .10, .035)], .011, 7, sub=3), 'wood', bone='off', lod=(50, 0, 0), imp=.4)
def spear(m, L=2.45, back=.95):
    e = L-back; m.put('shaft', tube([(0, 0, -back), (0, 0, -back*.5), (0, 0, 0), (0, 0, e*.5), (0, 0, e)], [.0135, .0155, .016, .0145, .012], 9), 'wood', bone='wpn', lod=(70, 30, 12), imp=.45)
    H = np.array([[(w*1.0, 0, z), (0, t, z), (-w, 0, z), (0, -t, z)] for z, w, t in ((e+.03, .009, .009), (e+.06, .012, .009), (e+.10, .026, .008), (e+.14, .0275, .0075), (e+.20, .021, .006), (e+.27, .011, .004), (e+.33, .0004, .0004))]); uv = np.zeros(H.shape[:2]+(2,)); uv[..., 1] = H[..., 2]; uv[..., 0] = np.arange(4)*.02; m.put('tip', grid(H, uv, True), 'steel', bone='wpn', lod=(48, 30, 12), imp=1.2); m.put('socket', tube([(0, 0, e-.08), (0, 0, e-.02), (0, 0, e+.04)], [.0165, .0175, .010], 10), 'brass', bone='wpn', lod=(50, 20, 8))
    r = np.random.default_rng(3); T = []
    for i in range(16): a = i/16*6.283; q = .016+.02*r.random(); T.append(tube([(.012*math.cos(a), .012*math.sin(a), e-.045), (q*1.5*math.cos(a), q*1.5*math.sin(a), e-.085), (q*1.7*math.cos(a), q*1.7*math.sin(a), e-.15-.05*r.random())], [.003, .008, .003], 5))
    m.put('tassel', join(*T), 'team', bone='wpn', lod=(200, 64, 20), imp=.6)
def bow(m):
    """ธนูไม้ ถือด้วยมือซ้าย: คันตามแกน y สายอยู่ -z ลูกธนูชี้ +z"""
    a = np.linspace(-1, 1, 15); P = [(0, .68*x, .02-.20*x*x+.05*max(0, abs(x)-.82)/.18) for x in a]; m.put('bow', tube(P, [.006+.010*(1-abs(x))**.5 for x in a], 9, up=(1, 0, 0), sub=2), 'bowwood', bone='off', lod=(220, 84, 30), imp=.7); m.put('bowgrip', tube([(0, -.05, .018), (0, .05, .018)], [.018, .018], 9, up=(1, 0, 0)), 'rattan', bone='off', lod=(40, 16, 0))
    zs = P[0][2]; Y = .67; v, f, u = tube([(0, -Y, zs), (0, -.01, zs), (0, .01, zs), (0, Y, zs)], .0022, 4, up=(1, 0, 0), cap=False); W = np.tile(one('off'), (len(v), 1)); mid = np.abs(v[:, 1]) < .1; W[mid] = one('wpn'); v = v.copy(); v[mid] -= V(0, 0, zs); m.put('string', (v, f, u), 'cord', W=W, lod=(24, 12, 6), imp=.3); m.string = zs
    m.put('arrow', join(tube([(0, 0, 0), (0, 0, .78)], .0045, 5), tube([(0, 0, .77), (0, 0, .80), (0, 0, .85)], [.005, .012, .0005], 4, flat=.3)), 'arrow', bone='aux', lod=(40, 16, 8), imp=.4); m.put('fletch', join(*[tube([(0, 0, .03), (.010*math.cos(q), .010*math.sin(q), .05), (.009*math.cos(q), .009*math.sin(q), .15), (0, 0, .17)], [.002, .009, .008, .002], 4, flat=.15, up=(-math.sin(q), math.cos(q), 0)) for q in (0, 2.09, 4.19)]), 'feather', bone='aux', lod=(50, 18, 0), imp=.5)
def quiver(m):
    c = V(-.07, 1.13, -.185); d = unit(V(-.28, .95, -.04)); up = [c-d*.24, c, c+d*.24]; m.put('quiver', tube(up, [.042, .050, .056], 14, sub=2), 'rattanq', bone='chest', lod=(150, 56, 24)); m.put('quiverrim', join(tube([c+d*.225, c+d*.245], [.060, .060], 14), tube([c-d*.05, c-d*.02], [.053, .054], 14)), 'team', bone='chest', lod=(90, 28, 0)); r = np.random.default_rng(1); S = []; F = []
    for i in range(9): q = c+d*.2+V(.030*math.cos(i*2.4)*(i/9)**.5, 0, .030*math.sin(i*2.4)*(i/9)**.5); e = q+d*(.20+.04*r.random())+V(r.normal()*.01, 0, r.normal()*.01); S.append(tube([q, e], .0035, 4)); F.append(tube([e-d*.10, e-d*.085, e-d*.02, e-d*.005], [.002, .012, .011, .002], 5, flat=.35, up=(r.random(), 0, r.random())))
    m.put('qarrows', join(*S), 'arrow', bone='chest', lod=(70, 24, 0), imp=.3); m.put('qfeather', join(*F), 'feather', bone='chest', lod=(160, 50, 18), imp=.5)
def musket(m):
    """ปืนคาบชุด ลำกล้องยาว จุดจับคือคอปืน"""
    m.put('barrel', tube([(0, .030, .04), (0, .030, .30), (0, .030, .80), (0, .030, 1.14), (0, .030, 1.15), (0, .030, 1.19)], [.0165, .0150, .0125, .0115, .0150, .0145], 12), 'iron', bone='wpn', lod=(110, 40, 16), imp=.7)
    m.put('stock', tube([(0, -.110, -.36), (0, -.095, -.30), (0, -.045, -.14), (0, -.004, 0), (0, .004, .12), (0, .008, .50), (0, .012, 1.02)], [.050, .046, .030, .024, .024, .020, .014], 12, flat=.68, up=(0, 1, 0), sub=3), 'gunwood', bone='wpn', lod=(240, 90, 36), imp=.7)
    m.put('lock', join(box((-.022, .012, .09), (.004, .018, .065)), tube([(-.028, .010, .12), (-.032, .055, .10), (-.028, .066, .065)], [.005, .006, .006], 6, sub=3), box((-.022, .032, .055), (.009, .008, .014)), tube([(0, .030, .30), (0, .026, .33)], [.0225, .0225], 12), tube([(0, .030, .66), (0, .026, .69)], [.0195, .0195], 12), tube([(0, .030, .96), (0, .026, .985)], [.017, .017], 12), tube([(0, -.018, .07), (0, -.046, .055), (0, -.042, .015), (0, -.022, .0)], .0035, 5, sub=3)), 'brass', bone='wpn', lod=(260, 60, 0), imp=.8); m.put('match', tube([(-.028, .066, .065), (-.045, .03, .0), (-.030, -.03, -.06), (.02, -.05, -.10), (.030, -.02, -.05)], .0035, 5, sub=5), 'cord', bone='wpn', lod=(50, 0, 0), imp=.4); m.put('rod', tube([(0, -.008, .25), (0, -.004, 1.12)], .004, 5), 'wood', bone='wpn', lod=(16, 8, 0), imp=.3)
def bandolier(m):
    """สายสะพายกระบอกดินปืน กับเขาดินปืน"""
    B = m.B; src = np.concatenate([m.sg[0]]) if hasattr(m, 'sg') else B.P; t = cKDTree(src); P = []; c = V(0, 1.17, -.005); sy = m.J['uaL'][1]
    for a in np.linspace(0, 2*math.pi, 40, endpoint=False):
        d = V(math.cos(a)*.80, math.sin(a)*.0, math.sin(a)); ax = unit(V(.72, .69, 0)); u = ax; w = V(0, 0, 1); dirn = u*math.cos(a)*1.0+w*math.sin(a); s_ = np.linspace(.04, .42, 60); q = c+dirn*s_[:, None]; dd, ii = t.query(q); k = np.where(dd < .016)[0]; P.append(q[k.max()]+dirn*.008 if len(k) else c+dirn*.2)
    P = np.array(P)
    for _ in range(3): P = .5*P+.25*(np.roll(P, 1, 0)+np.roll(P, -1, 0))
    P += unit(P-c)*.011; P2 = np.concatenate([P, P[:1]]); N = unit(P2-c); T = unit(np.gradient(P2, axis=0)); S = np.cross(N, T); w = .019; G = np.stack([P2-S*w, P2-S*w*.9+N*.005, P2+S*w*.9+N*.005, P2+S*w], 1); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P2, axis=0), axis=1))]; uv = np.stack([np.repeat(np.array([[0, .006, .034, .04]]), len(P2), 0), np.repeat(L[:, None], 4, 1)], -1); g = grid(G, uv)
    n = np.cross(g[0][g[1][0, 1]]-g[0][g[1][0, 0]], g[0][g[1][0, 2]]-g[0][g[1][0, 0]]); 
    if n@N[0] < 0: g = (g[0], g[1][:, ::-1], g[2][:, ::-1])
    m.put('belt', g, 'leather', smooth=3, lod=(170, 70, 30), imp=.8); K = []
    for i in range(3, 20, 3):
        if P[i][2] < .02: continue
        q = P[i]+N[i]*.018; K.append(tube([q+V(0, .012, 0), q, q-V(0, .060, 0), q-V(0, .066, 0)], [.009, .0125, .0125, .008], 9))
    m.put('charges', join(*K), 'gunwood', lod=(200, 60, 24), smooth=0, W=np.tile(one('chest')*.6+one('spine')*.4, (sum(len(k[0]) for k in K), 1))); h = V(-.20, .93, .03); m.put('horn', tube([h, h+V(-.01, -.05, .02), h+V(.0, -.11, .05), h+V(.03, -.15, .09)], [.026, .024, .015, .005], 10, sub=3), 'horn', bone='hips', lod=(80, 30, 12)); m.put('pouch', box((.19, .93, .01), (.022, .042, .050), axang((0, 1, 0), .25), .3), 'leather', bone='hips', lod=(44, 26, 12))
def scabbard(m, L=.68, r=.019, mat='lacquer', c=(.185, .985, .06), d=(.10, -.50, -.86), fit='brass'):
    c, d = V(*c), unit(V(*d)); m.put('saya', tube([c, c+d*L*.33+V(0, -.006, 0), c+d*L*.66+V(0, -.004, 0), c+d*L+V(0, .012, 0)], [r, r*.97, r*.9, r*.62], 10, flat=1.5, up=(1, 0, 0), sub=3), mat, bone='hips', lod=(90, 36, 16)); m.put('sayafit', join(tube([c-d*.004, c+d*.02], [r*1.12, r*1.12], 10, flat=1.5, up=(1, 0, 0)), tube([c+d*L*.97+V(0, .011, 0), c+d*L*1.02+V(0, .013, 0)], [r*.72, r*.55], 8, flat=1.5, up=(1, 0, 0))), fit, bone='hips', lod=(50, 16, 0))
# ---------- อาสาญี่ปุ่น ----------
def katana(m):
    m.put('blade', blade(L=.68, w=.0155, curve=.040, th=.0065, z0=.17, belly=0, tipk=.07), 'steel', bone='wpn', lod=(120, 48, 22)); m.put('hilt', tube([(0, 0, -.13), (0, 0, 0), (0, 0, .15)], [.0155, .0140, .0155], 10, flat=.75, up=(1, 0, 0)), 'tsuka', bone='wpn', lod=(70, 26, 12)); g = lathe([(.008, .004), (.036, .004), (.038, 0), (.036, -.004), (.008, -.004)], 20); F = YZ; m.put('tsuba', ((g[0]@F)+V(0, 0, .158), g[1], g[2]), 'iron', bone='wpn', lod=(80, 30, 12))
def cuirass(m):
    """โด แผ่นเกราะลงรักร้อยเชือก กับกระโปรงเกราะ 7 ชิ้น"""
    sy = m.J['uaL'][1]; lo, hi = m.wy+.025, sy-.055; sh = m.parts[[p['name'] for p in m.parts].index('shirt')]; sd = m.B.sd(sh['v']); d = np.clip(sd-.016, 0, None)*sm(lo-.05, lo, sh['v'][:, 1])*(m.isarm(sh['v']) < .5); sh['v'] = sh['v']-m.B.N[m.B.t.query(sh['v'])[1]]*d[:, None]
    def keep(p): ax = np.abs(p[:, 0]); body = (p[:, 1] > lo) & (p[:, 1] < hi+.045*sm(.13, .08, ax)) & (m.isarm(p) < .45) & (ax < .215); st = (p[:, 1] >= hi) & (ax > .078) & (ax < .128) & (p[:, 1] < sy+.062) & (m.isarm(p) < .6); return body | st
    off = lambda P: .033+.004*np.abs(((P[:, 1]-lo)/.047) % 1-.5)
    v, f = shell(m.B, (-.30, lo-.04, -.28), (.30, sy+.14, .28), off, keep, res=.009, smooth=5); import bpy; o = bl.mesh('c', v, f); bl.unwrap(o, frontback(v, f)); g = bl.get(o); bpy.data.objects.remove(o); m.put('dou', bl.subdiv(*g), 'dou', lod=(1000, 320, 120), smooth=30, y0=lo)
    G = []; W = []
    for i in range(7):
        a0 = (i-3)*2*math.pi/7; n, k = 9, 15; P = np.zeros((k, n, 3)); 
        for r in range(k):
            t = r/(k-1); rad = 1+.24*t; lam = .006*((t*4) % 1)
            for j in range(n): a = a0+(j/(n-1)-.5)*.80; P[r, j] = (math.sin(a)*(.185*rad+lam), m.wy+.015-t*.25, math.cos(a)*(.150*rad+lam)+.005)
        uv = np.stack(np.meshgrid(np.linspace(0, .15, n), np.linspace(0, .25, k)), -1); q = grid(P, uv, flip=True); G.append(q); t = np.clip((m.wy-q[0][:, 1])/.25, 0, 1)*.55; w = np.zeros((len(q[0]), len(BN))); s_ = sm(-.05, .05, q[0][:, 0]); w[:, 0] = 1-t; w[:, BI['thL']] = t*s_; w[:, BI['thR']] = t*(1-s_); W.append(w)
    m.put('tasset', join(*G), 'dou2', W=np.concatenate(W), lod=(560, 196, 84), two=1, y0=m.wy-.235)
def jingasa(m):
    e = m.b['eyes']['helper-l-eye'][0]; y = e[1]+.040; o = (0, y, e[2]-.095); R = axang((1, 0, 0), .05); m.put('hat', disc([(.190, -.004), (.190, .004), (.150, .038), (.10, .078), (.055, .108), (.02, .122), (1e-4, .125)], 48, o, R), 'jingasa', bone='head', lod=(300, 110, 48), o=V(*o)); m.put('hatin', disc([(1e-4, .105), (.10, .066), (.188, -.002)], 32, o, R), 'strawin', bone='head', lod=(80, 32, 16), imp=.3); m.put('strap', tube([(-.085, y-.01, e[2]-.085), (-.072, y-.09, e[2]-.05), (-.03, y-.158, e[2]-.03), (.03, y-.158, e[2]-.03), (.072, y-.09, e[2]-.05), (.085, y-.01, e[2]-.085)], .005, 6, sub=5), 'team', bone='head', lod=(90, 30, 0))
# ---------- คนบนหลังช้าง ----------
def ngao(m, L=2.25, back=.85):
    """ของ้าว ใบโค้งปลายด้าม มีขอสับช้างที่โคนใบ"""
    e = L-back; m.put('shaft', tube([(0, 0, -back), (0, 0, 0), (0, 0, e*.5), (0, 0, e)], [.0135, .016, .0155, .0135], 9), 'wood', bone='wpn', lod=(70, 30, 12), imp=.45); m.put('blade', blade(L=.50, w=.030, curve=.085, th=.008, z0=e+.02, belly=.45, tipk=.22), 'steel', bone='wpn', lod=(130, 52, 24), imp=1.1)
    m.put('socket', join(tube([(0, 0, e-.10), (0, 0, e-.03), (0, 0, e+.05)], [.017, .019, .014], 10), tube([(0, 0, e-.06), (0, -.05, e-.03), (0, -.095, e+.02), (0, -.10, e+.075), (0, -.07, e+.10)], [.009, .009, .008, .006, .001], 7, sub=3), tube([(0, 0, -back-.02), (0, 0, -back+.05)], [.018, .018], 8)), 'brass', bone='wpn', lod=(150, 50, 16))
    r = np.random.default_rng(5); T = [tube([(.012*math.cos(a), .012*math.sin(a), e-.10), (.04*math.cos(a), .04*math.sin(a), e-.15), (.045*math.cos(a), .045*math.sin(a), e-.24-.05*r.random())], [.003, .008, .003], 5) for a in np.linspace(0, 6.283, 14, endpoint=False)]; m.put('tassel', join(*T), 'team', bone='wpn', lod=(160, 56, 18), imp=.6)
def hook(m):
    """ขอช้าง ด้ามไม้สั้น ปลายขอโลหะ"""
    m.put('shaft', tube([(0, 0, -.14), (0, 0, .2), (0, 0, .50)], [.013, .0125, .0115], 8), 'wood', bone='wpn', lod=(50, 24, 10), imp=.6); m.put('hookhead', join(tube([(0, 0, .47), (0, 0, .53), (0, 0, .60), (0, 0, .66)], [.016, .014, .010, .001], 9), tube([(0, 0, .52), (0, .045, .545), (0, .085, .52), (0, .088, .47), (0, .070, .445)], [.009, .009, .008, .006, .001], 7, sub=3)), 'brass', bone='wpn', lod=(120, 44, 16), imp=.9)
def fan(ax, n=9, L=.62):
    """หางนกยูงหนึ่งกำ บานออกด้านข้าง ก้านอยู่แกน ax (1 = y, 2 = z)"""
    o = []
    for i in range(n):
        a = (i-(n-1)/2)*.105; l = L*(1-.10*abs(a)*3); d = V(math.sin(a), math.cos(a), 0); q = [V(0, -.10, 0)+d*0, d*.12, d*l*.6+V(0, 0, .02*(i % 2)), d*l*.86+V(0, 0, .03*(i % 2)), d*l+V(0, 0, .03*(i % 2))]; q = [V(x[0], x[1], x[2]) if ax == 1 else V(x[0], -x[2], x[1]) for x in q]; o.append(tube(q, [.004, .006, .016, .036, .006], 6, flat=.16, up=(0, 0, 1) if False else (1, 0, 0) if False else ((0, 0, 1) if ax == 1 else (0, 1, 0)), sub=2))
    return join(*o)
def feathers(m):
    """พลสัญญาณ ถือหางนกยูงสองมือ และมีไม้จุดชนวนสำหรับพลปืน (สลับซ่อนด้วยท่าทาง)"""
    m.put('fanR', fan(2), 'peacock', bone='wpn', lod=(420, 150, 54), imp=.5, ax=2); m.put('fanL', fan(1), 'peacock', bone='off', lod=(420, 150, 54), imp=.5, ax=1)
    m.put('rod', tube([(0, 0, -.16), (0, 0, .25), (0, 0, .62)], [.012, .011, .010], 7), 'wood', bone='aux', lod=(40, 20, 8), imp=.5); m.put('match', tube([(0, 0, .52), (.020, .006, .56), (-.018, .010, .60), (.012, 0, .64), (0, 0, .69)], [.006, .007, .007, .006, .003], 6, sub=3), 'cord', bone='aux', lod=(60, 24, 8), imp=.5)
def mala(m):
    """มาลาแม่ทัพ หมวกปีกลงรัก ยอดสูงคาดทอง เหน็บขนนก (รูปทรงแต่งตามภาพจำพระมาลา)"""
    e = m.b['eyes']['helper-l-eye'][0]; y = e[1]+.040; o = (0, y, e[2]-.095); R = axang((1, 0, 0), .06)
    m.put('hat', disc([(.172, .000), (.174, .008), (.150, .016), (.118, .026), (.112, .060), (.102, .098), (.078, .128), (.045, .146), (.020, .160), (1e-4, .164)], 48, o, R), 'mala', bone='head', lod=(340, 130, 54), o=V(*o), imp=1.2); m.put('hatin', disc([(1e-4, .09), (.09, .05), (.171, .001)], 32, o, R), 'strawin', bone='head', lod=(80, 32, 16), imp=.3)
    m.put('hatgold', join(lathe([(.172, -.003), (.178, .001), (.177, .010), (.170, .011)], 40, o, R), lathe([(.119, .026), (.1215, .032), (.1185, .046), (.115, .047)], 40, o, R), lathe([(.022, .158), (.030, .166), (.014, .180), (.018, .190), (.006, .212), (1e-4, .236)], 14, o, R)), 'brass', bone='head', lod=(300, 110, 40), imp=.9)
    q = V(*o)+V(.10, .05, .02); m.put('plume', join(tube([q, q+V(.03, .10, -.02), q+V(.05, .20, -.07), q+V(.055, .25, -.14)], [.004, .018, .020, .003], 6, flat=.25, up=(0, 0, 1), sub=3)), 'feather', bone='head', lod=(70, 26, 8), imp=.6)
    m.put('strap', tube([(-.085, y-.01, e[2]-.085), (-.072, y-.09, e[2]-.05), (-.03, y-.158, e[2]-.03), (.03, y-.158, e[2]-.03), (.072, y-.09, e[2]-.05), (.085, y-.01, e[2]-.085)], .004, 6, sub=5), 'team', bone='head', lod=(80, 24, 0))
