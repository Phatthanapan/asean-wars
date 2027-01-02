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
    def dome(s, prof, o, R, mat='hat', n=64, bone='head', bend=None, name='hat', lod=(900, 300, 110), imp=1.6):
        g = disc(prof, n, o, R); g = (bend(g[0]), g[1], g[2]) if bend else g; s.put(name, g, mat, bone=bone, lod=lod, o=o, imp=imp)
    def petals(s, o, R, r0, y0, h, n, w=.012, out=.010, tip=-.004, flat=.45):
        """กลีบบัวตั้งเรียงรอบ"""
        G_ = []
        for x in np.linspace(0, 2*math.pi, n, endpoint=False): d = V(math.sin(x), 0, math.cos(x)); G_.append(tube([o+R@(d*r0+V(0, y0, 0)), o+R@(d*(r0+out)+V(0, y0+h*.45, 0)), o+R@(d*(r0+tip)+V(0, y0+h, 0))], [w, w*.95, .001], 6, flat=flat, up=tuple(np.cross(d, V(0, 1, 0))), sub=2))
        return G_
    def head_o(s, dy=.030, dz=-.095): e = s.b['eyes']['helper-l-eye'][0]; return e, V(0, e[1]+dy, e[2]+dz)
    def flare(s, o, R, y, L, sg, w=.030, out=.060, back=.045):
        """กรรเจียก แผ่นทองหลังหู ปลายสะบัดขึ้น"""
        n, m = 7, 14; P = np.zeros((m, n, 3)); uv = np.zeros((m, n, 2)); K = np.array([(.096, 0, -.005), (.110, .035, -.020), (.118, .075, -.045), (.128, .110, -.055), (.150, .150, -.045)]); K = K*V(1, L/.15, 1)+V(0, y, 0)
        for i in range(m):
            t = i/(m-1)*(len(K)-1); a = min(int(t), len(K)-2); c = K[a]+(K[a+1]-K[a])*(t-a); ww = w*math.sin(min(1, (i+.6)/(m*.38))*math.pi/2)*(1-(i/(m-1))**2.5)+.0015
            for j in range(n): u = (j/(n-1)-.5)*2; P[i, j] = o+R@(c*V(sg, 1, 1)+V(0, 0, -u*ww)); uv[i, j] = (u*ww, i/(m-1)*L)
        g = grid(P, uv); q = bl.subdiv(*g); E = np.concatenate([P[:, 0], P[::-1, -1]]); return q, tube(E, .0032, 6)
    def crown(s, tall=.0, hair=True):
        """เกี้ยวทองสวมมวยผม กระบังหน้า และกรรเจียก"""
        e, o = s.head_o(.062, -.100); R = axang((1, 0, 0), -.20); a = np.linspace(0, 2*math.pi, 65); prof = lambda x: .018+.050*max(0, math.cos(x))**6+.016*max(0, math.cos(x*1.0))**1
        r = .1065; P = np.zeros((6, 65, 3)); uv = np.zeros((6, 65, 2))
        for i in range(6):
            t = i/5
            for j, x in enumerate(a): h = prof(x); d = V(math.sin(x)*.93, 0, math.cos(x)*1.06); P[i, j] = o+R@(d*(r+.010*t+.004*math.sin(t*math.pi))+V(0, t*h-.004, 0)); uv[i, j] = (x*r, t*h)
        g = bl.subdiv(*grid(P, uv, flip=True)); g = g if (nrm(g[0], g[1])*(g[0]-o)).sum() > 0 else (g[0], g[1][:, ::-1], g[2][:, ::-1]); s.put('tiara', g, 'gold', bone='head', lod=(900, 260, 80), two=1, imp=1.6); G_ = [tube(P[0], .0048, 7, cap=False), tube(P[-1], .0036, 7, cap=False)]
        for x in np.linspace(-math.pi, math.pi, 27): h = prof(x); d = V(math.sin(x)*.93, 0, math.cos(x)*1.06); G_.append(tube([o+R@(d*(r+.011)+V(0, h-.006, 0)), o+R@(d*(r+.016)+V(0, h+.010, 0)), o+R@(d*(r+.011)+V(0, h+.024, 0))], [.0075, .0070, .001], 6, sub=2))
        s.put('tiarab', join(*G_), 'gold', bone='head', lod=(1500, 420, 110), imp=.9); f = o+R@V(0, .036, r*1.06+.014); s.put('hatstar', disc([(.026, 0), (.024, .006), (.016, .009), (.013, .015), (1e-4, .020)], 20, tuple(f), R@axang((1, 0, 0), math.pi/2-.10)), 'goldflower', bone='head', lod=(200, 60, 20), imp=1.6, R=.0605)
        F_ = [s.flare(o, R, -.060, .150, sg) for sg in (-1, 1)]; s.put('flare', join(*[q[0] for q in F_]), 'gold', bone='head', lod=(500, 150, 44), two=1, imp=1.2); s.put('flarer', join(*[q[1] for q in F_]), 'gold', bone='head', lod=(400, 110, 24), imp=.5)
        c = o+R@V(0, .070, -.030); Q = R@axang((1, 0, 0), -.22)
        if hair:
            s.put('hairtop', lathe([(.094, -.030), (.101, -.004), (.099, .018), (.088, .040), (.070, .056), (.046, .068), (1e-4, .076)], 30, o, R), 'hair', bone='head', lod=(260, 90, 30), imp=.9) # ผมเกล้าใต้เกี้ยว ไม่ให้เห็นทะลุ
            s.put('bun', lathe([(.030, -.012), (.050, .006), (.056, .030), (.046, .055), (.026, .070), (1e-4, .075)], 26, c, Q), 'hair', bone='head', lod=(240, 80, 30), imp=1.1); G_ = [lathe([(.046, -.004), (.061, .002), (.063, .012), (.058, .018), (.050, .012)], 30, c, Q)]+s.petals(c, Q, .058, .010, .042, 14, w=.010, out=.008, tip=.004)
            G_ += [lathe([(.030, .060), (.034, .066), (.026, .076), (.018, .084), (.022, .092), (.012, .104), (.015, .113), (.006, .140), (1e-4, .176+tall)], 18, c, Q), tube([c+Q@V(-.095, .030, 0), c+Q@V(.095, .030, 0)], [.0045, .0045], 8), *[lathe([(1e-4, -.010), (.010, 0), (1e-4, .014)], 10, c+Q@V(sg*.098, .030, 0), Q@axang((0, 0, 1), -sg*math.pi/2)) for sg in (-1, 1)]]
            s.put('bungold', join(*G_), 'gold', bone='head', lod=(1500, 420, 110), imp=1.)
        return e, o, R
    def mongkut(s, maha=0):
        """มงกุฎยอดสูงซ้อนชั้น (ชุดทอง)"""
        e, o, R = s.crown(hair=False); c = o+R@V(0, .010, -.006); pr = [(.104, 0), (.108, .014), (.104, .034), (.092, .060), (.078, .078), (.082, .084), (.084, .092), (.076, .102), (.066, .122), (.056, .136), (.060, .142), (.060, .150), (.052, .158), (.044, .176), (.036, .190), (.040, .196), (.038, .204), (.029, .214), (.022, .236), (.018, .252), (.021, .258), (.015, .270), (.010, .310), (.005, .360), (1e-4, .410)]
        if maha: pr = [(r*1.03, y*1.16+(.045*((y-.25)/.16) if y > .25 else 0)) for r, y in pr]   # ยอดสูงกว่าชุดทอง
        ky = 1.16 if maha else 1.; py = lambda y: y*ky
        s.put('mong', lathe(pr, 44, c, R), 'gold', bone='head', lod=(1300, 420, 140), imp=1.5); G_ = s.petals(c, R, .082, py(.088), .030, 20, w=.0085)+s.petals(c, R, .060, py(.146), .026, 16, w=.0075)+s.petals(c, R, .039, py(.200), .022, 12, w=.0062)+s.petals(c, R, .106, .010, .032, 26, w=.0085, out=.006, tip=-.006); s.put('mongp', join(*G_), 'gold', bone='head', lod=(2400, 640, 150), imp=.7)
        for k, (r, y, q) in enumerate(((.084, .066, .016), (.062, .124, .013))):
            for x in np.linspace(0, 2*math.pi, 8, endpoint=False): d = V(math.sin(x), .25, math.cos(x)); rr = r+.006; f = c+R@V(d[0]*rr, py(y), d[2]*rr); dn = R@unit(d); xx = unit(np.cross(dn, V(0, 1, 0))); s.put('gem', disc([(q, 0), (q*.9, .004), (q*.5, .007), (1e-4, .008)], 14, tuple(f), np.stack([xx, dn, np.cross(xx, dn)], 1)), 'goldflower', bone='head', lod=(60, 20, 0), imp=1.4, R=.0605)
        if maha:   # กรรเจียกจรคู่ใหญ่ และกุณฑลห้อยข้างพระกรรณ
            F_ = [s.flare(o, R@axang((0, 1, 0), sg*.34), -.045, .205, sg, w=.040) for sg in (-1, 1)]; s.put('flare', join(*[q[0] for q in F_]), 'gold', bone='head', lod=(600, 180, 54), two=1, imp=1.2); s.put('flarer', join(*[q[1] for q in F_]), 'gold', bone='head', lod=(480, 130, 30), imp=.5)
            s.put('drops', join(*[lathe([(1e-4, -.060), (.008, -.046), (.011, -.032), (.005, -.022), (.009, -.014), (.004, -.004), (1e-4, .004)], 12, o+V(sg*.094, -.104, .010)) for sg in (-1, 1)]), 'gold', bone='head', lod=(220, 70, 16), imp=.7)
    def burhelm(s):
        """หมวกศึกทรงพม่า โดมทองซ้อนชั้น ปีกสะบัดสองข้าง ยอดแหลม และแผ่นคลุมท้ายทอย"""
        e, o = s.head_o(.043, -.098); R = axang((1, 0, 0), -.12)
        s.dome([(.126, -.010), (.128, .0), (.122, .012), (.118, .040), (.110, .072), (.096, .100), (.078, .122), (.060, .136), (1e-4, .150)], o, R, name='hat'); G_ = [lathe([(.121, -.006), (.131, -.004), (.134, .006), (.129, .016), (.121, .018)], 48, o, R), lathe([(.113, .062), (.119, .066), (.117, .076), (.108, .080)], 44, o, R), lathe([(.066, .128), (.074, .134), (.072, .144), (.056, .152), (.046, .158), (.050, .166), (.046, .174), (.034, .182), (.028, .192), (.032, .199), (.026, .207), (.017, .218), (.020, .226), (.012, .238), (.007, .272), (1e-4, .318)], 26, o, R)]
        G_ += s.petals(o, R, .129, .012, .040, 24, w=.0095, out=.006, tip=-.006)+s.petals(o, R, .114, .074, .034, 18, w=.0095, out=.004, tip=-.010)
        for x in np.linspace(0, 2*math.pi, 8, endpoint=False): d = V(math.sin(x), 0, math.cos(x)); G_.append(tube([o+R@(d*q[0]+V(0, q[1], 0)) for q in ((.124, .020), (.120, .044), (.112, .074), (.097, .102), (.074, .128))], .0030, 6))
        s.put('hatgold', join(*G_), 'gold', bone='head', lod=(3400, 900, 200), imp=.95); s.put('hatin', disc([(1e-4, .11), (.09, .07), (.120, .002)], 32, o, R), 'redlac', bone='head', lod=(120, 40, 14), imp=.4)
        F_ = []
        for sg in (-1, 1):
            for k, (an, L) in enumerate(((0, .205), (-.42, .165), (-.84, .125))): F_.append(s.flare(o, R@axang((0, 1, 0), -sg*an*-1), -.030+.008*k, L, sg, w=.036))
        s.put('flare', join(*[q[0] for q in F_]), 'gold', bone='head', lod=(1100, 330, 90), two=1, imp=1.1); s.put('flarer', join(*[q[1] for q in F_]), 'gold', bone='head', lod=(900, 240, 50), imp=.5)
        P = np.zeros((9, 27, 3)); uv = np.zeros((9, 27, 2))   # แผ่นคลุมท้ายทอย
        for i in range(9):
            for j in range(27): t = i/8; x = math.pi+(j/26-.5)*2.9; P[i, j] = o+R@V(math.sin(x)*(.122+.030*t**1.5), -.002-.125*t, math.cos(x)*(.122+.034*t**1.5)); uv[i, j] = ((j/26-.5)*.36, t*.13)
        g = bl.subdiv(*grid(P, uv)); s.put('nape', g, 'scale', bone='head', lod=(500, 150, 50), two=1, imp=1.1); s.rims('nape', .0045); f = o+R@V(0, .040, .121); s.put('hatstar', disc([(.030, 0), (.028, .006), (.019, .009), (.016, .016), (1e-4, .022)], 20, tuple(f), R@axang((1, 0, 0), math.pi/2-.14)), 'goldflower', bone='head', lod=(180, 60, 20), imp=1.6, R=.0605)
    def kabuto(s):
        """หมวกเกราะญี่ปุ่น ซี่ทองบนลงรักดำ กระบังหน้า ชิโคะโระร้อยเชือก และจันทร์เสี้ยวทอง"""
        e, o = s.head_o(.034, -.096); R = axang((1, 0, 0), -.04); s.dome([(.122, -.004), (.123, .006), (.121, .034), (.112, .068), (.094, .098), (.066, .120), (.034, .131), (1e-4, .134)], o, R, mat='black'); G_ = [lathe([(.121, -.008), (.128, -.005), (.129, .006), (.122, .011)], 48, o, R), lathe([(.018, .128), (.026, .133), (.024, .142), (.014, .146), (.017, .152), (.010, .160), (1e-4, .164)], 18, o, R)]
        for x in np.linspace(0, 2*math.pi, 20, endpoint=False): d = V(math.sin(x), 0, math.cos(x)); G_.append(tube([o+R@(d*q[0]+V(0, q[1], 0)) for q in ((.1235, .010), (.1225, .036), (.1135, .069), (.0955, .099), (.0675, .121), (.030, .133))], [.0028, .0028, .0026, .0024, .002, .0016], 5))
        s.put('hatgold', join(*G_), 'gold', bone='head', lod=(1900, 560, 130), imp=.8); s.put('hatin', disc([(1e-4, .10), (.09, .06), (.118, .0)], 32, o, R), 'redlac', bone='head', lod=(120, 40, 14), imp=.4)
        def plate(x0, x1, rows, n, name, mat, f, lod):
            P = np.zeros((rows, n, 3)); uv = np.zeros((rows, n, 2))
            for i in range(rows):
                for j in range(n): t = i/(rows-1); x = x0+(x1-x0)*j/(n-1); q, l = f(t, x); P[i, j] = o+R@q; uv[i, j] = (x*.15, l)
            g = grid(P, uv); m_ = nrm(g[0], g[1]); g = g if (m_*(g[0]-o)).sum() > 0 else (g[0], g[1][:, ::-1], g[2][:, ::-1]); s.put(name, g, mat, bone='head', lod=lod, two=1, imp=1.2, row=.036)
        plate(math.pi-2.05, math.pi+2.05, 13, 41, 'shik', 'lace', lambda t, x: (V(math.sin(x)*(.125+.066*t+.006*((t*4) % 1)), -.002-.115*t, math.cos(x)*(.125+.060*t+.006*((t*4) % 1))), t*.144), (900, 280, 80)); s.rims('shik', .0042)
        plate(-1.05, 1.05, 6, 27, 'brim', 'black', lambda t, x: (V(math.sin(x)*(.122+.040*t*math.cos(x*.9)), .004-.020*t, math.cos(x)*(.122+.046*t*math.cos(x*.9))), t*.05), (200, 70, 24)); s.rims('brim', .0040)
        C_ = []   # จันทร์เสี้ยว
        for sg in (-1, 1): C_.append([o+R@V(sg*.155*math.sin(a)*1.0, .095-.155*math.cos(a)+.060, .138+.012*math.cos(a)) for a in np.linspace(0, 2.35, 15)])
        L = C_[0][::-1]+C_[1][1:]; rr = [.0008+.0052*math.sin(math.pi*i/(len(L)-1))**.7 for i in range(len(L))]; s.put('crest', tube(L, rr, 8, flat=3.6, up=(0, 0, 1)), 'gold', bone='head', lod=(420, 140, 50), imp=1.2); s.put('crestb', disc([(.022, 0), (.021, .008), (.012, .012), (1e-4, .014)], 18, tuple(o+R@V(0, .030, .134)), R@axang((1, 0, 0), math.pi/2)), 'goldflower', bone='head', lod=(120, 40, 16), imp=1.3, R=.05)
        cx = e[2]; y = o[1]; s.put('strap', tube([(-.095, y-.02, cx-.085), (-.074, y-.085, cx-.045), (-.03, y-.152, cx-.028), (.03, y-.152, cx-.028), (.074, y-.085, cx-.045), (.095, y-.02, cx-.085)], .0055, 7, sub=5), 'redcord', bone='head', lod=(110, 36, 0), imp=.5)
    def sode(s):
        """โซเดะ แผ่นเกราะไหล่ร้อยเชือก และแผ่นทองหัวแผ่น"""
        for S, sg in (('R', -1), ('L', 1)):
            a = s.J['ua'+S]; d = unit(s.J['fa'+S]-a); m, n = 15, 13; P = np.zeros((m, n, 3)); uv = np.zeros((m, n, 2)); o_ = unit(V(sg, .35, 0)-d*(V(sg, .35, 0)@d))
            for i in range(m):
                t = i/(m-1)
                for j in range(n): u = (j/(n-1)-.5)*2; P[i, j] = a+d*(-.030+.265*t)+o_*(.078+.014*t+.005*((t*5) % 1)-.030*u*u)+V(0, 0, 1)*u*(.088+.012*t); uv[i, j] = (u*.10, t*.25)
            g = grid(P, uv); g = g if (nrm(g[0], g[1])@o_).mean() > 0 else (g[0], g[1][:, ::-1], g[2][:, ::-1]); W = np.tile(one('chest')*.15+one('ua'+S)*.85, (len(g[0]), 1)); s.put('sode'+S, g, 'lace', W=W, lod=(560, 190, 60), two=1, imp=1.3, row=.050); s.rims('sode'+S, .0045); q = tube(P[0], .0085, 7); s.put('sodet', q, 'gold', W=np.tile(W[0], (len(q[0]), 1)), lod=(90, 40, 14), imp=.6)
    def kusazuri(s):
        """กระโปรงเกราะเจ็ดแผ่น"""
        G = []; W = []
        for i in range(7):
            a0 = (i-3)*2*math.pi/7; n, k = 9, 17; P = np.zeros((k, n, 3)); uv = np.zeros((k, n, 2))
            for r in range(k):
                t = r/(k-1); rad = 1+.26*t; lam = .006*((t*5) % 1)
                for j in range(n): a = a0+(j/(n-1)-.5)*.78; P[r, j] = (math.sin(a)*(.192*rad+lam), s.wy+.010-t*.25, math.cos(a)*(.158*rad+lam)+.005); uv[r, j] = ((j/(n-1)-.5)*.16, t*.25)
            q = grid(P, uv, flip=True); q = q if (nrm(q[0], q[1])*(q[0]-V(0, s.wy, 0))).sum() > 0 else (q[0], q[1][:, ::-1], q[2][:, ::-1]); G.append(q); t = np.clip((s.wy-q[0][:, 1])/.25, 0, 1)*.80; w = np.zeros((len(q[0]), len(BN))); s_ = sm(-.05, .05, q[0][:, 0]); w[:, 0] = 1-t; w[:, BI['thL']] = t*s_; w[:, BI['thR']] = t*(1-s_); W.append(w)
        s.put('kusa', join(*G), 'lace', W=np.concatenate(W), lod=(900, 300, 100), two=1, imp=1.1, row=.050); s.rims('kusa', .0038, lod=(900, 220, 50))
    def banner(s):
        """ธงหลังสีทีม"""
        b, e = V(0, s.wy+.05, -.165), V(0, s.wy+1.62, -.30); s.put('pole', join(tube([b, e], [.011, .009], 8), tube([e-V(0, .01, .0), e+V(.36, -.01, 0)], [.007, .006], 7)), 'redlac', bone='chest', lod=(70, 30, 12), imp=.4); s.put('finial', join(lathe([(1e-4, .09), (.014, .05), (.018, .02), (.010, 0)][::-1], 12, tuple(e)), lathe([(1e-4, .012), (.010, 0), (1e-4, -.012)][::-1], 10, tuple(e+V(.365, -.01, 0)))), 'gold', bone='chest', lod=(90, 30, 12), imp=.7); n, m = 27, 11; P = np.zeros((n, m, 3)); uv = np.zeros((n, m, 2)); L, w = .92, .34
        for i in range(n):
            for j in range(m): t, u = i/(n-1), j/(m-1); P[i, j] = e+(b-e)*(t*L/np.linalg.norm(b-e))+V(.006+u*w, -.01-.02*u*t, .030*math.sin(t*5+u*2.5)*u); uv[i, j] = (t*L, u*w)
        s.put('flag', grid(P, uv), 'flag', bone='chest', lod=(420, 140, 46), two=1, imp=1.1, w=L, h=w)
def naresuan():
    m = Hero(muscle=.72, weight=.47, age=.16, ideal=.9, H=1.74, face={'head/head-square': .25, 'chin/chin-jaw-drop-decr': 0}); m.pal = dict(tunic='red', hjong='maroon', scale='black', collar='red', plume=(.80, .50, .12))
    m.jong(mat='hjong', bag=.045); m.shirt(sleeve=1.62, mat='tunic', neck=.082); m.parts[-1]['cuff'] = np.linalg.norm(m.J['faL']-m.J['uaL'])*1.62; m.sash(tail=False); m.armour(); m.collar(); m.belt(); m.jewel(); m.epaulet(); m.ring('fa', 'ha', .86, .020, 'fa'); m.ring('ua', 'fa', .62, .020, 'ua'); m.ring('sh', 'ft', .80, .018, 'sh', lift=.004); m.shoes(); m.hair(); m.eyes(); m.mala(); kit.ngao(m, L=2.45, back=.90); m.swap(shaft='shaft', socket='gold', blade='hsteel'); scabbard(m, L=.66); m.swap(saya='redlac', sayafit='gold'); return m
def cloth(m, sl=1.62): m.jong(mat='hjong', bag=.045); m.shirt(sleeve=sl, mat='tunic', neck=.082); m.parts[-1]['cuff'] = np.linalg.norm(m.J['faL']-m.J['uaL'])*sl
def jewels(m, hair=.010): m.belt(); m.jewel(); m.ring('fa', 'ha', .86, .020, 'fa'); m.ring('ua', 'fa', .62, .020, 'ua'); m.ring('sh', 'ft', .80, .018, 'sh', lift=.004); m.shoes(); m.hair(top=hair); m.eyes()
def suriyothai():
    """พระสุริโยทัย แต่งอย่างชายออกศึก เสื้องาช้าง เกราะเงินมุก มวยผมสวมเกี้ยวทอง"""
    m = Hero(sex='female', muscle=.42, weight=.42, age=.06, ideal=1., H=1.64, face={'head/head-oval': .5, 'eyes/l-eye-scale-incr': .35, 'eyes/r-eye-scale-incr': .35, 'chin/chin-width-decr': .55, 'chin/chin-height-decr': .2, 'nose/nose-scale-horiz-decr': .45, 'nose/nose-volume-decr': .3, 'mouth/mouth-upperlip-volume-incr': .35, 'mouth/mouth-lowerlip-volume-incr': .35, 'mouth/mouth-scale-horiz-decr': .2, 'forehead/forehead-scale-vert-incr': .25}); m.skin = 'young_asian_female'; m.pal = dict(tunic='ivory', hjong='blue', scale='pearl', collar='blue', browk=.60, rouge=1); cloth(m); m.sash(tail=False); m.armour(); m.collar(); jewels(m, .007); m.epaulet(); m.crown(); kit.ngao(m, L=2.35, back=.86); m.swap(shaft='shaft', socket='gold', blade='hsteel'); scabbard(m, L=.62); m.swap(saya='redlac', sayafit='gold'); return m
def bayinnaung():
    """บุเรงนอง หมวกศึกทรงพม่า เกราะเขียวทอง ไหล่ซ้อนสองชั้น"""
    m = Hero(muscle=.84, weight=.47, age=.34, ideal=.9, H=1.76, face={'head/head-square': .4}); m.skin = 'middleage_asian_male'; m.pal = dict(tunic='dgreen', hjong='umber', scale='umber', collar='dgreen', mous=.95, hat=(.030, .070, .045)); cloth(m); m.sash(tail=False); m.armour(); m.collar(R1=.185); jewels(m); m.epaulet(); k = len(m.parts); m.epaulet()
    for p in m.parts[k:]: c = V(0, m.J['uaL'][1]+.05, 0); q = p['v']-c; p['v'] = c+q*V(1.02, 1.0, 1.28)+V(0, -.030, 0)+np.sign(q[:, :1])*V(.020, 0, 0)
    m.burhelm(); kit.ngao(m, L=2.45, back=.90); m.swap(shaft='shaft', socket='gold', blade='hsteel'); scabbard(m, L=.66); m.swap(saya='redlac', sayafit='gold'); return m
def golden():
    """ชุดทองจักรพรรดิราช ผ้ายกทองทั้งองค์ มงกุฎยอดสูง"""
    m = Hero(muscle=.70, weight=.48, age=.22, ideal=.9, H=1.74, face={'head/head-oval': .3}); m.pal = dict(tunic='honey', hjong='maroon', scale='gold', collar='red', brow=.9); cloth(m); m.sash(tail=False); m.armour(); m.collar(R1=.185); jewels(m); m.epaulet(); m.mongkut(); kit.ngao(m, L=2.45, back=.90); m.swap(shaft='shaft', socket='gold', blade='hsteel'); scabbard(m, L=.66); m.swap(saya='gold', sayafit='goldflower'); return m
def yamada():
    """ยามาดะ นางามาซะ เกราะลงรักดำร้อยเชือกแดง หมวกจันทร์เสี้ยว ธงหลังสีทีม"""
    m = Hero(muscle=.74, weight=.50, age=.30, ideal=.8, H=1.70, face={'head/head-square': .3}); m.pal = dict(tunic='navy', hjong='maroon', lace='red', collar='red', mous=.9, legs=(.020, .022, .034)); m.jong(mat='hjong', bag=.050, hem=.020); m.shirt(sleeve=1.62, mat='tunic', neck=.082); m.parts[-1]['cuff'] = np.linalg.norm(m.J['faL']-m.J['uaL'])*1.62; m.sash(tail=False); m.armour(mat='lace'); m.parts[[p['name'] for p in m.parts].index('dou')]['row'] = .050; m.collar(R1=.150); m.belt(w=.020); m.kusazuri(); m.sode(); m.ring('fa', 'ha', .72, .060, 'fa', lift=.007, mat='black'); m.ring('fa', 'ha', .96, .012, 'fa', lift=.008); m.ring('fa', 'ha', .40, .012, 'fa', lift=.008); m.ring('sh', 'ft', .50, .100, 'sh', lift=.010, mat='black'); m.ring('sh', 'ft', .82, .012, 'sh', lift=.012); m.ring('sh', 'ft', .22, .012, 'sh', lift=.012); m.shoes(); m.hair(); m.eyes(); m.kabuto(); m.banner(); katana(m); m.swap(blade='hsteel', tsuba='gold', hilt='tsuka'); scabbard(m, L=.72, r=.0165, c=(.215, .965, .07), d=(.06, -.30, -.95)); m.swap(saya='redlac', sayafit='gold'); return m
def king_ayut():
    """กษัตริย์อยุธยาของโหมดพิชิตโลก (ตัวละครที่ผู้เล่นตั้งชื่อ) พระมหามงกุฎยอดสูงประดับพลอย ฉลองพระองค์งาช้างยกทอง เกราะทอง อินทรธนูสองชั้น"""
    m = Hero(muscle=.72, weight=.48, age=.30, ideal=1., H=1.76, face={'head/head-oval': .35, 'chin/chin-jaw-drop-decr': 0}); m.pal = dict(tunic='ivory', hjong='red', scale='gold', collar='red', brow=.95); cloth(m); m.sash(tail=False); m.armour(); m.collar(R1=.195); jewels(m); m.ring('ua', 'fa', .34, .012, 'ua'); m.ring('fa', 'ha', .60, .010, 'fa'); m.epaulet(); k = len(m.parts); m.epaulet()
    for p in m.parts[k:]: c = V(0, m.J['uaL'][1]+.05, 0); q = p['v']-c; p['v'] = c+q*V(1.03, 1.05, 1.30)+V(0, -.032, 0)+np.sign(q[:, :1])*V(.022, 0, 0)
    m.mongkut(maha=1); kit.ngao(m, L=2.50, back=.90); m.swap(shaft='shaft', socket='gold', blade='hsteel'); scabbard(m, L=.68); m.swap(saya='gold', sayafit='goldflower'); return m
HERO = dict(nare=naresuan, suri=suriyothai, bayi=bayinnaung, gold=golden, yama=yamada, kayut=king_ayut)
