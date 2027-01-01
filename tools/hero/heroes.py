"""วีรบุรุษ: เครื่องทรงของแต่ละคน (ชุดแต่งขึ้นใหม่ตามภาพจำ ไม่มีหลักฐานร่วมสมัยยืนยัน)"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'soldier'))
from kit import *; import kit, hpaint
class Hero(Man):
    def put(s, name, g, mat, *a, **k): super().put(name, g, mat, *a, **k); s.parts[-1]['J'] = s.J
    def last(s): return s.parts[-1]
    def ring(s, A, Bn, t, w, bone, lift=.010, mat='gold', prof=None):
        """ปลอกแขน กำไล: รัดรอบท่อนแขนที่สัดส่วน t"""
        for S in 'RL':
            a, c = s.J[A+S], s.J[Bn+S]; d = unit(c-a); m = a+(c-a)*t; x = unit(np.cross(V(0, 0, 1), d)); R = np.stack([x, d, np.cross(x, d)], 1); src = s.sg[0] if hasattr(s, 'sg') and len(s.sg[0][np.linalg.norm(s.sg[0]-m, axis=1) < .05]) > 6 else s.B.P; q = src[np.abs((src-m)@d) < max(w, .012)]; q = q[np.linalg.norm(q-m, axis=1) < .11]; h = (q-m)-((q-m)@d)[:, None]*d; c0 = m+.5*(h@x).max()*x+.5*(h@x).min()*x+.5*((h@R[:, 2]).max()+(h@R[:, 2]).min())*R[:, 2]; b_ = s.B.P[np.abs((s.B.P-m)@d) < .02]; b_ = b_[np.linalg.norm(b_-m, axis=1) < .09]; c0 = m+((b_-m)-((b_-m)@d)[:, None]*d).mean(0); rr = np.percentile(np.linalg.norm((b_-c0)-((b_-c0)@d)[:, None]*d, axis=1), 96)+lift
            for p in s.parts:   # รัดแขนเสื้อให้แนบใต้ปลอก
                if p['name'] == 'shirt': h = p['v']-c0; l = h@d; rad = h-l[:, None]*d; r_ = np.linalg.norm(rad, axis=1); k = np.exp(-(l/(w*1.5))**2)*(r_ < .14)*(np.linalg.norm(h, axis=1) < .2); p['v'] = p['v']-rad/np.maximum(r_, 1e-6)[:, None]*(np.clip(r_-(rr-.003), 0, None)*k)[:, None]
            P = prof or [(0, -1), (.006, -.92), (.007, -.70), (.003, -.60), (.005, -.2), (.009, 0), (.005, .2), (.003, .60), (.007, .70), (.006, .92), (0, 1)]; s.put(bone+S+'r', lathe([(rr+p, q_*w) for p, q_ in P], 24, c0, R), mat, bone=bone+S, lod=(300, 90, 30), imp=.9)
    def collar(s, R0=.086, R1=.172, mat='collar', off=.030):
        """กรองคอ แผ่นทองลงยารอบคอ"""
        sy = s.J['uaL'][1]; rr = lambda p: np.hypot(p[:, 0]*.92, p[:, 2]+.01)
        v, f = shell(s.B, (-.27, sy-.20, -.26), (.27, sy+.14, .26), lambda P: off+0*P[:, 0], lambda p: (rr(p) > R0) & (rr(p) < R1) & (p[:, 1] > sy-.17) & (s.arm(p) < .32), res=.009, smooth=6); ob = bl.mesh('c', v, f); bl.unwrap(ob, frontback(v, f)); g = bl.get(ob); bl.bpy.data.objects.remove(ob); g = bl.subdiv(*g); s.put('collar', g, mat, smooth=30, lod=(900, 280, 100), two=1, r=(R0, R1), imp=1.5); s.rims('collar', .0055)
    def armour(s, mat='scale', lo=None, hi=None):
        sy = s.J['uaL'][1]; lo = s.wy+.02 if lo is None else lo; hi = sy-.060 if hi is None else hi; a = lambda p: (p[:, 1] > lo) & (p[:, 1] < hi) & (s.isarm(p) < .42) & (np.abs(p[:, 0]) < .205-.05*sm(sy-.14, sy-.04, p[:, 1]))
        v, f = shell(s.B, (-.30, lo-.04, -.28), (.30, sy+.1, .28), lambda P: .027+.016*np.exp(-((P[:, 1]-s.wy-.02)/.05)**2)*0, a, res=.009, smooth=5); th = np.arctan2(v[:, 0], v[:, 2]); ob = bl.mesh('c', v, f); bl.unwrap(ob, frontback(v, f)); g = bl.get(ob); bl.bpy.data.objects.remove(ob); g = bl.subdiv(*g); w = g[0][g[1]]; A = np.arctan2(w[..., 0], w[..., 2]); A = np.where((A-A[:, :1]) > math.pi, A-2*math.pi, A); A = np.where((A-A[:, :1]) < -math.pi, A+2*math.pi, A); g = (g[0], g[1], g[2]); s.put('dou', g, mat, smooth=30, lod=(1100, 340, 120), y0=lo); s.parts[-1]['suv'] = 1
        sh = [p for p in s.parts if p['name'] == 'shirt'][0]; sd = s.B.sd(sh['v']); d = np.clip(sd-.015, 0, None)*sm(lo-.05, lo, sh['v'][:, 1])*(s.isarm(sh['v']) < .5); sh['v'] = sh['v']-s.B.N[s.B.t.query(sh['v'])[1]]*d[:, None]
        s.rims('dou')
    def loop(s, y, off, n=40):
        """วงรอบเอวที่ความสูง y"""
        o = []
        for a in np.linspace(0, 2*math.pi, n+1):
            d = V(math.sin(a), 0, math.cos(a)); t = .35
            for _ in range(40): t -= (s.B.sd((V(0, y, 0)+d*t)[None])[0]-off)*.7
            o.append(V(0, y, 0)+d*t)
        return o
    def belt(s, y=None, off=.040, w=.026):
        y = s.wy+.012 if y is None else y; L = np.array(s.loop(y, off)); n = len(L); c = V(0, y, 0); N = unit(L-c); G_ = np.stack([L-N*.006-V(0, w, 0), L+N*.002-V(0, w*.9, 0), L+N*.006-V(0, w*.55, 0), L+N*.003, L+N*.006+V(0, w*.55, 0), L+N*.002+V(0, w*.9, 0), L-N*.006+V(0, w, 0)], 1); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))]; uv = np.stack([np.repeat(l[:, None], 7, 1), np.repeat(np.linspace(-w, w, 7)[None], n, 0)], -1); g = grid(G_, uv); m = nrm(g[0], g[1]); g = g if (m[3*1]@N[0]) > 0 else (g[0], g[1][:, ::-1], g[2][:, ::-1]); s.put('belt', g, 'gold', bone='hips', lod=(480, 150, 50), imp=1.); f = L[0]
        s.put('buckle', disc([(.052, 0), (.050, .009), (.040, .011), (.034, .020), (.018, .022), (.014, .030), (1e-4, .034)], 26, tuple(f+V(0, 0, .004)), axang((1, 0, 0), math.pi/2)), 'goldflower', bone='hips', lod=(260, 90, 30), imp=1.5, R=.052)
    def jewel(s):
        """สังวาลไขว้และทับทรวงกลางอก"""
        src = np.concatenate([p['v'] for p in s.parts if p['name'] in ('dou', 'collar', 'shirt')]); t = cKDTree(src[:, :2]); sy = s.J['uaL'][1]
        def front(x, y): i = t.query_ball_point((x, y), .016); return src[i, 2].max() if i else .1
        for sg in (-1, 1):
            P = np.array([(sg*(.135-.235*k), sy-.005-(sy-.02-s.wy)*k, front(sg*(.135-.235*k), sy-.005-(sy-.02-s.wy)*k)+.007) for k in np.linspace(0, 1, 26)]); P[:, 2] = np.convolve(np.pad(P[:, 2], 2, mode='edge'), np.ones(5)/5, 'valid'); G_ = [tube(P, .0062, 6)]
            for i in range(1, 26, 3): G_.append(disc([(.0135, 0), (.012, .005), (.006, .009), (1e-4, .011)], 10, tuple(P[i]+V(0, 0, .003)), axang((1, 0, 0), math.pi/2)))
            s.put('chain', join(*G_), 'gold', lod=(700, 180, 40), imp=.7, smooth=0)
        y = (sy+s.wy)/2+.055; s.put('pendant', disc([(.046, 0), (.044, .007), (.033, .010), (.029, .018), (.014, .020), (.010, .027), (1e-4, .030)], 26, (0, y, front(0, y)+.010), axang((1, 0, 0), math.pi/2-.10)), 'goldflower', bone='chest', lod=(260, 90, 30), imp=1.5, R=.064)
    def epaulet(s):
        """อินทรธนู ปลายงอนขึ้น"""
        for S, sg in (('R', -1), ('L', 1)):
            a = s.J['ua'+S]; n, m = 9, 12; P = np.zeros((m, n, 3)); uv = np.zeros((m, n, 2))
            for i in range(m):
                t = i/(m-1); w = .066*(1-t**2.2)+.004; c = V(a[0]-sg*.045+sg*.155*t, a[1]+.064-.018*math.sin(t*2.2)+.085*t**3, a[2]+.0)
                for j in range(n): u = (j/(n-1)-.5)*2; P[i, j] = c+V(0, -.030*u*u*(1-t*.6), u*w); uv[i, j] = (u*w, t*.17)
            g = grid(P, uv); g = g if nrm(g[0], g[1])[:, 1].mean() > 0 else (g[0], g[1][:, ::-1], g[2][:, ::-1]); g = bl.subdiv(*g); W = np.tile(one('chest')*.35+one('cl'+S)*.25+one('ua'+S)*.4, (len(g[0]), 1)); s.put('epau', g, 'gilt', W=W, lod=(360, 110, 36), two=1, imp=1.4); E = np.concatenate([P[:, 0], P[::-1, -1]]); q = tube(E, .0055, 6); s.put('epaur', q, 'gold', W=np.tile(W[0], (len(q[0]), 1)), lod=(300, 70, 20), imp=.5)
    def shoes(s):
        """ฉลองพระบาทเชิงงอน"""
        top = .105; v, f = shell(s.B, (-.34, -.03, -.20), (.34, top+.03, .30), lambda P: .007+.0*P[:, 0], lambda p: p[:, 1] < top, res=.009, smooth=4) if 0 else (None, None)
        for S, sg in (('R', -1), ('L', 1)):
            lo = V(-.02 if sg > 0 else -.34, -.03, -.22); hi = V(.34 if sg > 0 else .02, top+.03, .32); v, f = shell(s.B, lo, hi, lambda P: .008+0*P[:, 0], lambda p: p[:, 1] < top, res=.008, smooth=4); ob = bl.mesh('s', v, f); bl.unwrap(ob, np.zeros(len(f), int)+(nrm(v, f)[f][:, :, 1].mean(1) < -.6)); g = bl.get(ob); bl.bpy.data.objects.remove(ob); s.put('shoe'+S, g, 'shoe', bone='ft'+S, lod=(360, 110, 40), imp=.9, top=top); z = v[:, 2].max(); x = v[v[:, 2] > z-.03, 0].mean(); s.put('toe'+S, tube([(x, .030, z-.045), (x, .040, z+.005), (x, .075, z+.030), (x, .105, z+.018)], [.030, .020, .011, .002], 8, sub=3), 'gold', bone='ft'+S, lod=(90, 30, 10), imp=.6)
    def mala(s, tilt=.10, plume=True):
        """พระมาลา ปีกกว้างเชิดข้าง ยอดคาดทองกลีบบัว ปักขนนกการเวก"""
        e = s.b['eyes']['helper-l-eye'][0]; y = e[1]+.062; o = V(0, y, e[2]-.100); R = axang((0, 0, 1), tilt)@axang((1, 0, 0), -.10)
        def bend(v): q = (v-o)@R; r = np.hypot(q[:, 0], q[:, 2]); a = np.arctan2(q[:, 0], q[:, 2]); k = np.clip((r-.112)/.085, 0, 1)**1.6; q = q.copy(); q[:, 1] += k*(.058*np.maximum(0, np.cos(a-1.45))**2+.030*np.maximum(0, np.cos(a+1.75))**2-.010); return q@R.T+o
        B = lambda g: (bend(g[0]), g[1], g[2]); s.put('hat', B(disc([(.196, .0), (.198, .006), (.180, .010), (.150, .012), (.120, .018), (.113, .040), (.108, .075), (.096, .108), (.072, .134), (.044, .150), (1e-4, .158)], 64, o, R)), 'hat', bone='head', lod=(900, 300, 110), o=o, imp=1.6); s.put('hatin', B(disc([(1e-4, .09), (.09, .05), (.118, .008), (.195, -.001)], 40, o, R)), 'redlac', bone='head', lod=(200, 70, 24), imp=.5)
        a = np.linspace(0, 2*math.pi, 49); rim = np.array([o+R@V(.198*math.sin(x), .003, .198*math.cos(x)) for x in a]); G_ = [tube(bend(rim), .0050, 7, cap=False), lathe([(.117, .018), (.124, .021), (.122, .032), (.117, .036), (.121, .041), (.118, .050), (.112, .052)], 40, o, R)]
        for x in np.linspace(0, 2*math.pi, 20, endpoint=False):   # กลีบบัวรอบมาลา
            d = V(math.sin(x), 0, math.cos(x)); G_.append(tube([o+R@(d*.117+V(0, .046, 0)), o+R@(d*.122+V(0, .066, 0)), o+R@(d*.112+V(0, .088, 0))], [.013, .012, .001], 6, flat=1., up=tuple(d)))
        G_.append(lathe([(.046, .149), (.050, .154), (.040, .164), (.022, .170), (.026, .178), (.014, .190), (.018, .200), (.007, .222), (1e-4, .252)], 18, o, R)); s.put('hatgold', join(*G_), 'gold', bone='head', lod=(2100, 600, 150), imp=1.1)
        f, _ = o+R@V(0, .062, .119), 0; s.put('hatstar', disc([(.030, 0), (.028, .006), (.019, .009), (.016, .016), (1e-4, .022)], 20, tuple(f), R@axang((1, 0, 0), math.pi/2-.12)), 'goldflower', bone='head', lod=(180, 60, 20), imp=1.6, R=.036)
        if plume:
            q = o+R@V(.098, .060, -.045); K = []; rn = np.random.default_rng(4)
            for i in range(11): h = .20+.14*rn.random(); b = .10+.16*rn.random(); l = (i-5)*.018; K.append(tube([q+V(0, 0, l*.2), q+V(.035, h*.55, l-b*.15), q+V(.055, h, l-b*.55), q+V(.050, h*.98, l*1.5-b*1.05), q+V(.035, h*.72, l*1.8-b*1.45)], [.0035, .012, .016, .013, .001], 6, flat=.28, up=(0, .3, 1), sub=3))
            s.put('plume', join(*K), 'plume', bone='head', lod=(1100, 330, 90), imp=.9); s.put('plumeb', lathe([(.008, -.01), (.016, -.004), (.020, .008), (.012, .026), (.004, .030)], 12, q), 'gold', bone='head', lod=(90, 30, 10), imp=.6)
        cx = e[2]; s.put('strap', tube([(-.085, y-.01, cx-.085), (-.072, y-.09, cx-.05), (-.03, y-.158, cx-.03), (.03, y-.158, cx-.03), (.072, y-.09, cx-.05), (.085, y-.01, cx-.085)], .0042, 6, sub=5), 'gold', bone='head', lod=(90, 30, 0), imp=.4)
    def eyes(s):
        for k, (c, r) in s.b['eyes'].items():
            a = np.linspace(1.35, 1e-3, 9); s.put('eye', disc([(r*math.sin(x)*.985+1e-5, r*math.cos(x)*.985) for x in a], 20, tuple(c), axang((1, 0, 0), math.pi/2)), 'heye', bone='head', lod=(200, 60, 16), c=c, r=r, imp=3.)
    def rims(s, name, r=.006, mat='gold', lod=(700, 180, 50), only=None):
        """ขลิบทองตามริมชิ้นที่ชื่อ name"""
        p = [q for q in s.parts if q['name'] == name][-1]; k = np.round(p['v']*2e4).astype(int); _, a, inv = np.unique(k, axis=0, return_index=True, return_inverse=True); v = p['v'][a]; f = inv.ravel()[p['f']]; f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]; e = border(f); nb = {}
        for i, j in e: nb.setdefault(i, []).append(j); nb.setdefault(j, []).append(i)
        seen = set(); G_ = []; W = []
        for st in list(nb):
            if st in seen: continue
            L = [st]; seen.add(st)
            while True:
                n = [q for q in nb[L[-1]] if q not in seen]
                if not n: break
                L.append(n[0]); seen.add(n[0])
            if len(L) < 16: continue
            q = v[L]; q = np.stack([np.convolve(np.r_[q[-4:, c], q[:, c], q[:4, c]], np.ones(9)/9, 'valid') for c in range(3)], 1); q = q[::2]; q = np.concatenate([q, q[:1]]); G_.append(tube(q, r, 6, cap=False))
        g = join(*G_); i = cKDTree(p['v']).query(g[0])[1]; s.put(name+'rim', g, mat, W=p['W'][i], lod=lod, imp=.6)
    def swap(s, **k):
        for p in s.parts:
            if p['name'] in k: p['mat'] = k[p['name']]
def naresuan():
    m = Hero(muscle=.72, weight=.47, age=.16, ideal=.9, H=1.74, face={'head/head-square': .25, 'chin/chin-jaw-drop-decr': 0}); m.pal = dict(tunic='red', hjong='maroon', scale='black', collar='red', plume=(.80, .50, .12))
    m.jong(mat='hjong', bag=.045); m.shirt(sleeve=1.62, mat='tunic', neck=.082); m.parts[-1]['cuff'] = np.linalg.norm(m.J['faL']-m.J['uaL'])*1.62; m.sash(tail=False); m.armour(); m.collar(); m.belt(); m.jewel(); m.epaulet(); m.ring('fa', 'ha', .86, .020, 'fa'); m.ring('ua', 'fa', .62, .020, 'ua'); m.ring('sh', 'ft', .80, .018, 'sh', lift=.004); m.shoes(); m.hair(); m.eyes(); m.mala(); kit.ngao(m, L=2.45, back=.90); m.swap(shaft='shaft', socket='gold', blade='hsteel'); scabbard(m, L=.66); m.swap(saya='redlac', sayafit='gold'); return m
HERO = dict(nare=naresuan)
