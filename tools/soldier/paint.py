"""ระบายสีและผิวสัมผัสต่อพิกเซลของแผนที่เท็กซ์เจอร์"""
import numpy as np, math
from core import *
from PIL import Image
def raster(uv, f_attr, size):
    """uv (F,3,2) -> แผนที่เลขหน้า (-1 ว่าง) และพิกัดในสามเหลี่ยม"""
    F = np.full((size, size), -1, np.int32); B = np.zeros((size, size, 2), np.float32); p = uv*size-.5; lo = np.floor(p.min(1)).astype(int); hi = np.ceil(p.max(1)).astype(int); s = (hi-lo).max(1)+1; done = np.zeros(len(uv), bool)
    for k in (2, 3, 4, 6, 8, 12, 16, 24, 32, 48, 64, 96, 128, 256, 512, 1024):
        q = np.where((s <= k) & ~done)[0]; done[q] = True
        for c in range(0, len(q), max(1, 2000000//(k*k))):
            i = q[c:c+max(1, 2000000//(k*k))]; gy, gx = np.mgrid[0:k, 0:k]; X = lo[i, 0][:, None]+gx.ravel(); Yy = lo[i, 1][:, None]+gy.ravel(); a, b, d = p[i, 0], p[i, 1], p[i, 2]; e1, e2 = b-a, d-a; D = e1[:, 0]*e2[:, 1]-e1[:, 1]*e2[:, 0]; D = np.where(np.abs(D) < 1e-12, 1e-12, D)[:, None]; x, y = X-a[:, :1], Yy-a[:, 1:]; u = (x*e2[:, 1:]-y*e2[:, :1])/D; w = (y*e1[:, :1]-x*e1[:, 1:])/D; t = .02; m = (u >= -t) & (w >= -t) & (u+w <= 1+t) & (X >= 0) & (Yy >= 0) & (X < size) & (Yy < size); r, j = np.where(m); F[Yy[r, j], X[r, j]] = i[r]; B[Yy[r, j], X[r, j], 0] = u[r, j]; B[Yy[r, j], X[r, j], 1] = w[r, j]
    return F, B
def pack(uv, isl, G=256, pad=1):
    '''วางชิ้น UV ลงแผ่นด้วยรูปทรงจริงของชิ้น: ไล่จากใหญ่ไปเล็ก หาช่องว่างแรกด้วย FFT แล้วค้นมาตราส่วนที่ใหญ่สุดที่ลงครบ'''
    from scipy.ndimage import binary_dilation; ids = np.unique(isl); L = []
    for i in ids:
        q = isl == i; u = uv[q]; c = u.reshape(-1, 2)-u.reshape(-1, 2).mean(0); th = 0
        if len(c) > 3: w, vv = np.linalg.eigh(c.T@c); th = math.atan2(vv[1, 1], vv[0, 1]) if np.ptp(c, axis=0).max() < .8 else 0
        R = np.array([[math.cos(th), -math.sin(th)], [math.sin(th), math.cos(th)]]); u = (u@R); u = u-u.min((0, 1)); L.append((q, u, u.max((0, 1))))
    L.sort(key=lambda a: -a[2].max()*a[2].sum())
    def go(s):
        occ = np.zeros((G, G), bool); out = []
        for q, u, sz in L:
            best = None
            for rot in (0, 1):
                w = u*s if not rot else np.stack([(sz[1]-u[..., 1])*s, u[..., 0]*s], -1); h = (sz if not rot else sz[::-1])*s; n = np.ceil(h*G).astype(int)+2*pad+1
                if n.max() > G: continue
                m = np.zeros((max(n),)*2, bool); mm = raster((w*G+pad)/max(n), None, max(n))[0] >= 0; e = np.clip(np.floor(w*G+pad).astype(int).reshape(-1, 2), 0, max(n)-1); mm[e[:, 1], e[:, 0]] = 1; mm = binary_dilation(mm, np.ones((3, 3)), pad)[:n[1], :n[0]]
                F = np.fft.irfft2(np.fft.rfft2(occ, (2*G, 2*G))*np.conj(np.fft.rfft2(mm, (2*G, 2*G))), (2*G, 2*G))[:G-n[1]+1, :G-n[0]+1]; y, x = np.where(F < .5)
                if len(y): j = np.argmin(np.maximum(y+n[1], x+n[0])*4+y+x); k = max(y[j]+n[1], x[j]+n[0]); best = min([b for b in (best, (k, rot, y[j], x[j], mm, w)) if b], key=lambda b: b[0])
            if not best: return None
            k, rot, y, x, mm, w = best; occ[y:y+mm.shape[0], x:x+mm.shape[1]] |= mm; out.append((q, w+(np.array([x, y])+pad)/G))
        return out
    a = sum(.5*np.abs((u[:, 1, 0]-u[:, 0, 0])*(u[:, 2, 1]-u[:, 0, 1])-(u[:, 1, 1]-u[:, 0, 1])*(u[:, 2, 0]-u[:, 0, 0])).sum() for _, u, _ in L); hi = math.sqrt(.95/a); lo = hi*.45; res = None
    for _ in range(7):
        m = (lo+hi)/2; r = go(m)
        if r: res, lo = r, m
        else: hi = m
    res = res or go(lo*.8); o = np.zeros_like(uv)
    for q, w in res: o[q] = w
    return o
def dilate(im, mask, n=8):
    im = im.copy(); m = mask.copy()
    for _ in range(n):
        s = np.zeros_like(im); c = np.zeros(m.shape)
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)): mm = np.roll(m, (dy, dx), (0, 1)); s += np.roll(im, (dy, dx), (0, 1))*mm[..., None]; c += mm
        g = (c > 0) & ~m; im[g] = s[g]/c[g][:, None]; m |= g
    return im
mix = lambda a, b, k: a*(1-np.asarray(k)[..., None])+b*np.asarray(k)[..., None]
C = lambda *a: np.array(a, float)
# ความสูงผิว (เมตร) สำหรับทำรอยนูนเพิ่ม
def height(mat, P, p):
    x, y, z = P.T; a = np.arctan2(x, z)
    if mat in ('quilt',): return .0022*(np.abs(np.sin(a*.17/.030*math.pi))**.6)+.0006*noise(P, 60, 2)
    if mat in ('straw', 'strawin'): r = np.hypot(x, z-p.get('o', V(0, 0, .03))[2]); return .0013*np.abs(np.sin(r*math.pi/.011))**.7+.0006*np.abs(np.sin(a*60))
    if mat in ('rattan', 'rattanq', 'bowwood'): return .0010*np.abs(np.sin((z if mat == 'rattan' else y)*math.pi/.007))**.7*(mat != 'bowwood')
    if mat == 'tsuka': return .0018*np.abs(np.sin(z*math.pi/.026)*np.cos(a*1.0))
    if mat == 'dou': return .0035*((y-p['y0'])/.047 % 1)**2+.0008*(np.abs(np.sin(a*26)) > .8)
    if mat == 'dou2': return .004*((y-p['y0'])/.0625 % 1)**2
    if mat == 'shield': r = np.hypot(x, y); return .0012*np.abs(np.sin(r*math.pi/.016))
    if mat == 'rattanback': r = np.hypot(x, y); return .003*np.abs(np.sin(r*math.pi/.018))
    if mat in ('wood', 'woodsaya', 'gunwood'): return .0007*noise(np.stack([x*90, y*90, z*9], 1), 1, 5, 3)
    if mat == 'hair': return .0016*noise(np.stack([a*26, y*14, z*14], 1), 1, 6, 3)
    if mat == 'skin': return .0005*noise(P, 130, 8, 3)
    if mat == 'brass': return .0006*noise(P, 90, 3, 2)
    if mat in ('shirt', 'kimono', 'jong', 'jonggold', 'hakama', 'team', 'vest', 'brocade', 'indigo', 'moss', 'cotton', 'krama', 'puff', 'doublet', 'linen', 'cloth', 'batik'): return .0005*noise(P, 70, 9, 3)
    return np.zeros(len(P))
SK = None
def color(mat, P, N, ao, uv0, p, man):
    """คืน (rgb sRGB 0..1, ความหยาบ 0..1)"""
    global SK
    x, y, z = P.T; n1, n2, n3 = noise(P, 7, 11), noise(P, 30, 12), noise(P, 110, 13, 3); cav = sm(.35, .95, ao); up = N[:, 1]; a = np.arctan2(x, z); o = np.ones((len(P), 3)); wear = np.clip(n2*1.3-.25, 0, 1)
    def cloth(c, fade=.20, dirt=.45, hem=None):
        c = C(*c)*np.ones((len(P), 1)); c = c*(.84+.30*n2+.12*(n3-.5))[:, None]; c = mix(c, c*.85+.15*c.mean(1, keepdims=True)+.09, fade*sm(.45, .75, n1)*cav); c = mix(c, C(.36, .28, .19)*np.ones_like(c)*.8, dirt*sm(.95, .45, y)*sm(.35, .7, n1*.5+n2*.5)); return c*(.58+.42*cav)[:, None]
    if mat == 'skin':
        if SK is None: SK = {}
        k = man.get('skin', 'young_asian_male')
        if k not in SK: SK[k] = np.asarray(Image.open(f'{SKINS}/skin_{k}.jpg').convert('RGB'), float)/255
        T = SK[k]; s = T.shape[0]; q = np.stack([(1-uv0[:, 1])*s-.5, uv0[:, 0]*s-.5], 1); i = np.clip(np.floor(q).astype(int), 0, s-2); t = np.clip(q-i, 0, 1); c = sum(T[i[:, 0]+d, i[:, 1]+e]*((t[:, 0] if d else 1-t[:, 0])*(t[:, 1] if e else 1-t[:, 1]))[:, None] for d in (0, 1) for e in (0, 1))
        m = c.mean(0); c = np.clip(m+(c-m)*1.18, 0, 1)*C(*(man.get('tone') or ((.78, .655, .565) if 'caucasian' not in k else (.86, .74, .66)))); c = c*(.90+.14*n2+.08*(n3-.5))[:, None]; c = mix(c, c*C(1.07, .90, .86), .5*sm(.5, .8, n1)); c = c*(.74+.26*sm(.25, .9, ao))[:, None]*man.get('dark', 1); foot = sm(.34, .03, y); c = mix(c, C(.33, .25, .18)*(.7+.5*n2)[:, None], foot*.55*sm(.3, .6, n2)); r = .58+.10*n2+.15*foot
        ln = 0*x; br = 0*x   # คิ้วและขอบตา (สูตรเดียวกับวีรบุรุษ)
        for e, R in man.get('eyes', []):
            s = np.sign(e[0]); dx, dy = (x-e[0])*s, y-e[1]; d = np.sqrt((P-e)**2@np.ones(3)); f = z > e[2]-.01; by = .0235+.0065*np.sin(np.clip((dx+.020)/.046, 0, 1)*2.3)-.004*sm(.016, .030, dx); w = .0058*sm(.009, .0155, np.abs(x))*sm(-.026, -.016, dx)*(1-.75*sm(.008, .032, dx))+.0004; br = np.maximum(br, sm(w, w*.35, np.abs(dy-by))*f*(np.abs(dx) < .034)); up = dy > -.001+.05*np.abs(dx); ln = np.maximum(ln, sm(R*1.22, R*1.06, d)*np.where(up, .9, .35)*f)
        c = mix(c, C(.075, .052, .040)*np.ones_like(c), np.clip(br*.85+ln, 0, 1))
        if man.get('tat'): # สักหมึกเอวถึงเข่า (2 = สักอกกับแขนด้วย)
            ht = .5*(sm(.47, .49, y)*sm(1.02, 1.0, y)*(np.abs(x) < .30)); a2 = np.arctan2(z, np.abs(x)-.095); pt = np.maximum(sm(.10, .04, np.abs(((y/.062) % 1)-.5)), sm(.30, .18, np.abs(np.sin(a2*4))*.6+np.abs(np.cos(y*math.pi/.062))*.5)); k2 = ht*2*(.42+.58*pt)
            if man['tat'] == 2: k2 = np.maximum(k2, sm(.34, .24, np.abs(np.sin(y*math.pi/.055))*.5+np.abs(np.sin(x*math.pi/.050))*.5)*sm(1.14, 1.17, y)*sm(1.42, 1.38, y)*(np.abs(x) < .46)*.85)
            c = mix(c, C(.075, .095, .12)*np.ones_like(c), k2*.80)
        if 'african' in k: L = c.max(1); c = c*np.minimum(1, 1.45*np.median(L)/np.maximum(L, 1e-4))[:, None]   # ฝ่ามือไม่ให้สว่างโดด
        if man.get('hose'): l_ = sm(.085, .10, y)*sm(.62, .60, y)*(np.abs(x) < .32); c = mix(c, cloth(man['hose']), l_); r = np.where(l_ > .5, .85, r)   # ถุงน่อง
        if man.get('arm'): # อาสาญี่ปุ่น: สนับแข้ง รองเท้าสาน ปลอกแขน
            leg = sm(.105, .112, y)*sm(.47, .46, y)*(np.abs(x) < .32); sp = cloth((.13, .15, .21)); tie = np.abs(((y-.15)/.075) % 1-.5) < .07; sp = mix(sp, C(.40, .33, .22)*np.ones_like(sp), tie*.8); c = mix(c, sp, leg); ft = sm(.108, .10, y)*(np.abs(x) < .35); st = C(.44, .36, .23)*(.6+.6*n3)[:, None]; c = mix(c, st, ft*(np.abs(np.sin((z+y*.8)*math.pi/.034)) > .55)); W = sm(.34, .35, np.abs(x))*sm(1.25, 1.2, y)*sm(.497, .487, np.abs(x)); kt = cloth((.12, .14, .20)); pl = np.abs(np.sin(np.abs(x)*math.pi/.022)) > .5; c = mix(c, mix(kt, C(.17, .16, .16)*np.ones_like(kt), pl*.9), W); r = np.where((leg+W) > .5, .8, r)
        return c, r
    if mat == 'eye': c0 = p['c']; d = np.hypot(x-c0[0], y-c0[1]); c = np.ones((len(P), 3))*C(.70, .65, .58); c = mix(c, C(.13, .075, .045)*np.ones_like(c), sm(.0066, .0058, d)); c = mix(c, C(.02, .015, .012)*np.ones_like(c), sm(.0030, .0024, d)); return c*(.45+.5*cav)[:, None], np.full(len(P), .22)
    if mat == 'hair': c = C(.085, .070, .060)*(.55+.9*n3)[:, None]; return c*(.5+.5*cav)[:, None], .62+.2*n3
    if mat == 'team': c = cloth((.86, .84, .82), .15, .15); return c, np.full(len(P), .88)
    if mat == 'jonggold': s1 = np.abs(y-p.get('hem', -9)-.040); c = cloth((.60, .585, .56), .10, .2); g = (np.abs(np.sin(a*.15/.060*math.pi))+np.abs(np.sin(y/.060*math.pi)) < .42)*1.; return mix(c, C(.80, .58, .22)*(.75+.4*n2)[:, None], np.maximum(g, sm(.024, .020, s1))*.95), np.full(len(P), .8)
    if mat in ('jong', 'hakama'):
        c = cloth((.60, .585, .56) if mat == 'jong' else (.31, .325, .365), .25, .55); h = p.get('hem', -9)
        if mat == 'jong': s1 = sm(.005, .003, np.abs(y-h-.045)); s2 = sm(.011, .009, np.abs(y-h-.022)); c = mix(c, c*C(1.45, 1.2, .72), np.maximum(s1, s2*.8)); c = c*(1-.16*(np.abs(np.sin(a*.15/.021*math.pi)) > .90))[:, None]
        else: c = c*(1-.22*(np.abs(np.sin(a*.16/.016*math.pi)) > .93))[:, None]
        return c, np.full(len(P), .9)
    if mat == 'brocade': # ผ้ายกทอง ลายข้าวหลามตัดดอกกลาง
        c = cloth((.84, .80, .77), .10, .1); u, w = a*.17/.052, y/.052; d = np.abs((u+w) % 1-.5); d2 = np.abs((u-w) % 1-.5); g = np.maximum(sm(.055, .035, np.minimum(d, d2)), sm(.17, .13, np.hypot((u+w) % 1-.0-np.round((u+w) % 1), (u-w) % 1-np.round((u-w) % 1)))*0+((d > .40) & (d2 > .40))*1.); g = np.maximum(g, sm(.022, .018, np.abs(y-p.get('hem', -9)-.022))); return mix(c, C(.80, .58, .22)*(.72+.45*n2)[:, None], g*.95), .8-.25*g
    if mat == 'mala': r = np.hypot(x, z-p['o'][2]); c = C(.16, .045, .04)*(.8+.5*n2)[:, None]; ln = (np.abs(np.sin(a*6)) > .94)*(r < .108)*(r > .03); return mix(c, C(.78, .56, .22)*(.8+.3*n2)[:, None], ln*.9), .32+.2*n2
    if mat == 'peacock':
        L = z if p['ax'] == 2 else y; X = x; l = np.hypot(L, X); c = mix(C(.05, .24, .13)*np.ones_like(P), C(.16, .22, .07)*np.ones_like(P), sm(.1, .45, l)*.6)*(.7+.6*n3)[:, None]; k = np.abs(np.arctan2(X, L)/.105); k = np.abs(k-np.round(k)); e = np.hypot(k*.105*l, (l-.545)*.8); c = mix(c, C(.62, .46, .12)*np.ones_like(c), sm(.030, .024, e)); c = mix(c, C(.05, .38, .45)*np.ones_like(c), sm(.020, .016, e)); c = mix(c, C(.04, .05, .22)*np.ones_like(c), sm(.011, .008, e)); return c, np.full(len(P), .45)
    if mat == 'cloth': # ผ้าทั่วไป กำหนดสีและรายละเอียดต่อชิ้น
        c0 = p['c']; c = cloth(c0, .15, .25); ro = np.full(len(P), .88); GD = C(.80, .58, .22)*(.72+.45*n2)[:, None]; h = p.get('hem'); arm = np.abs(x) > .215 if p.get('lap') else np.zeros(len(P), bool)
        if p.get('sleevec') is not None: c = mix(c, cloth(p['sleevec'], .1, .1), (arm & (y > .95))*1.)
        if p.get('plaid'): k = (np.abs((a*.17/.045) % 1-.5) < .07)*1.+(np.abs((y/.045) % 1-.5) < .07)*1.; c = mix(c, C(.62, .46, .24)*np.ones_like(c), np.minimum(k, 1)*.55)
        if p.get('lattice'): u, w = a*.17/.060, y/.060; d = np.abs((u+w) % 1-.5); d2 = np.abs((u-w) % 1-.5); g = np.maximum(sm(.055, .035, np.minimum(d, d2)), ((d > .40) & (d2 > .40))*1.); c = mix(c, GD, g*.9)
        if p.get('stud'): u, w = (a*.17 if p.get('lap') else a*.12)/.046, y/.046; g = sm(.17, .12, np.hypot((u+.5*(np.floor(w) % 2)) % 1-.5, w % 1-.5))*(1-.8*arm*(1 if p.get('lap') else 0)); c = c*(1-.16*sm(.06, .02, np.abs(w % 1)))[:, None]; c = mix(c, GD, g); ro = ro-.3*g
        if p.get('mail'): k = np.abs(np.sin(a*.17*math.pi/.009)*np.sin(y*math.pi/.009)); c = c*(.45+.75*k)[:, None]; ro = ro-.35
        if p.get('ring'): r = np.hypot(x, z-p['o'][2]); c = c*(.80+.25*np.abs(np.sin(r*math.pi/.012)))[:, None]; c = mix(c, GD, sm(.004, .0025, np.abs(r-.192))); ro = ro-.4
        if p.get('mon'): mx_, my_ = p['mon']; r = np.hypot(x-mx_, y-my_); c = mix(c, C(.80, .62, .30)*np.ones_like(c), sm(.062, .058, r)*sm(.030, .034, r)); c = mix(c, C(.80, .62, .30)*np.ones_like(c), sm(.016, .012, r))
        t = p.get('trim')
        if t is not None:
            T_ = C(*t)*(.75+.4*n2)[:, None]; c = mix(c, T_, sm(.012, .010, np.abs(y-h-.022))*.9)
            if p.get('lap'): sy, wy = p['lap']; u = (sy+.07-y)/(sy+.07-wy-.05); lx = -.075+.165*u; c = mix(c, T_*.95, sm(.017, .014, np.abs(x-lx))*(z > 0)*(u > 0)*(u < 1)); r = np.hypot(x*.9, z-.01); c = mix(c, T_*.95, sm(.108, .103, r)*(y > sy+.02)*(~arm))
        return c, ro
    if mat == 'batik': # ลายบาติกชวา สีน้ำตาลบนครีม
        u, w = a*.17/.050, y/.050; d = np.abs((u+w) % 1-.5); d2 = np.abs((u-w) % 1-.5); g = np.maximum(sm(.10, .06, np.abs(d-.25)), sm(.10, .06, np.hypot(d, d2)-.10)); g2 = sm(.35, .6, noise(P, 95, 21, 2)); c = mix(cloth((.66, .55, .38), .1, .2), C(.20, .105, .05)*(.8+.4*n2)[:, None], np.clip(g+.35*g2, 0, 1)*.9); return c, np.full(len(P), .9)
    if mat == 'lacq': c = C(.085, .075, .080)*(.8+.6*n2)[:, None]; ln = np.abs(np.sin(a*8)) > .97; return mix(c, C(.22, .20, .20)*np.ones_like(c), ln*.8), .28+.25*n2
    if mat == 'cotton': return cloth((.80, .76, .67), .1, .1), np.full(len(P), .9)
    if mat == 'linen': return cloth((.84, .82, .77), .1, .1), np.full(len(P), .85)
    if mat == 'krama': ck = (np.sin(a*9.) > 0)*1.+(np.sin(y*math.pi/.014) > 0)*1.; c = cloth((.80, .77, .72), .1, .1); return mix(c, c*C(.20, .30, .62), ck*.5), np.full(len(P), .9)
    if mat == 'leaf': return C(.20, .29, .09)*(.6+.9*n2)[:, None], np.full(len(P), .75)
    if mat == 'plate': c = C(.60, .605, .62)*(.80+.3*n3)[:, None]; e = np.minimum(y-p['y0'], 9); c = mix(c, C(.36, .24, .16)*np.ones_like(c), .30*sm(.62, .85, n2)); c = mix(c, c*.55, sm(.004, .002, np.abs(e-.028))); return mix(c, C(.60, .45, .22)*np.ones_like(c), (e < .012)*.8), .34+.25*n2
    if mat == 'steelhat': c = C(.60, .605, .62)*(.78+.34*n3)[:, None]; return mix(c, C(.36, .24, .16)*np.ones_like(c), .35*sm(.6, .85, n2)), .36+.25*n2
    if mat == 'puff': st = sm(-.25, .25, np.sin(a*.17/.016*math.pi)); c = mix(cloth((.84, .82, .78), .1, .2), cloth((.56, .40, .20), .1, .2), st); return c, np.full(len(P), .8)
    if mat == 'doublet': c = cloth((.30, .17, .11), .15, .2); return mix(c, C(.62, .46, .22)*np.ones_like(c), sm(.0035, .002, np.abs(((a*.17/.055) % 1-.5)*.055))*.7), np.full(len(P), .8)
    if mat == 'tallshield':
        W, H = p['w'], p['h']; c = C(.80, .78, .76)*(.72+.40*n2)[:, None]; d = np.minimum(W-np.abs(x), H-np.abs(y)); g = np.maximum.reduce([sm(.005, .003, np.abs(d-.035)), sm(.004, .002, np.abs(d-.050)), np.max([sm(.0045, .003, np.abs(np.hypot(x, y-k)-r)) for k in (-.27, 0, .27) for r in (.075+.022*np.abs(np.cos(np.arctan2(y-k, x)*4)), .045)], 0)]); c = mix(c, C(.25, .2, .18)*np.ones_like(c), .5*sm(.68, .8, n2)); return mix(c, C(.80, .58, .22)*(.75+.4*n2)[:, None], g*(1-.6*sm(.55, .7, n3))), .42+.25*n2
    if mat in ('indigo', 'moss'):
        c = cloth((.155, .185, .285) if mat == 'indigo' else (.27, .29, .17), .35, .4); h = p.get('hem', -9); return mix(c, C(.60, .55, .44)*(.8+.3*n2)[:, None], sm(.0045, .003, np.abs(y-h-.020))*.7*(mat == 'indigo')), np.full(len(P), .9)
    if mat in ('shirt', 'quilt', 'vest', 'kimono'):
        b = dict(shirt=(.74, .70, .62), quilt=(.84, .80, .77), vest=(.70, .66, .62), kimono=(.20, .215, .265))[mat]; c = cloth(b, .30, .4)
        if mat == 'quilt': s = np.abs(np.sin(a*.17/.030*math.pi)); c = c*(.72+.28*sm(.0, .35, s))[:, None]
        h = p.get('hem', -9); c = mix(c, c*.62, sm(.004, .0025, np.abs(y-h-.016)))
        if mat == 'vest': c = mix(c, C(.62, .44, .20)*(.7+.5*n2)[:, None], sm(.012, .010, np.abs(y-h-.03))*.8)
        sweat = sm(.45, .8, n1)*sm(1.1, 1.3, y)*(z < 0); return c*(1-.18*sweat)[:, None], np.full(len(P), .9)
    if mat in ('steel', 'iron'): c = (C(.66, .665, .67) if mat == 'steel' else C(.30, .295, .29))*(.78+.35*n3)[:, None]; c = mix(c, C(.36, .24, .16)*np.ones_like(c), .35*sm(.6, .85, n2)); edge = sm(.010, .020, y+.055*((z-.145)/.62)**2) if mat == 'steel' else 0; return mix(c, np.minimum(c*1.25, .92), edge), .36+.25*n2-.06*edge
    if mat == 'brass': c = C(.74, .55, .26)*(.70+.45*n2)[:, None]; c = mix(c, C(.25, .19, .10)*np.ones_like(c), .6*sm(.8, .3, ao)+.25*sm(.6, .8, n1)); return c, .38+.22*n2
    if mat in ('wood', 'woodsaya', 'gunwood', 'bowwood', 'arrow', 'horn'):
        g = noise(np.stack([x*70, y*70, z*5], 1), 1, 5, 3); b = dict(wood=(.36, .23, .14), woodsaya=(.34, .19, .11), gunwood=(.33, .185, .10), bowwood=(.44, .28, .15), arrow=(.60, .50, .33), horn=(.20, .15, .11))[mat]; c = C(*b)*(.55+.85*g)[:, None]; c = c*(.9+.2*n2)[:, None]; return c*(.5+.5*cav)[:, None], .55+.2*g
    if mat in ('rattan', 'rattanq', 'rattanback'):
        s = np.abs(np.sin((z if mat == 'rattan' else y if mat == 'rattanq' else np.hypot(x, y)*.39)*math.pi/.007)); c = (C(.20, .09, .06) if mat == 'rattan' else C(.52, .38, .21))*(.55+.5*s)[:, None]*(.75+.5*n2)[:, None]; return c*(.45+.55*cav)[:, None], np.full(len(P), .6)
    if mat == 'straw' or mat == 'strawin':
        r = np.hypot(x, z-.03); s = np.abs(np.sin(r*math.pi/.011)); w = np.abs(np.sin(a*60)); c = C(.74, .60, .37)*(.62+.28*s+.14*w)[:, None]*(.74+.42*n2)[:, None]; c = mix(c, C(.42, .31, .18)*np.ones_like(c), .5*sm(.5, .8, n1)); return c*(.4+.6*cav)[:, None]*(1 if mat == 'straw' else .62), np.full(len(P), .85)
    if mat == 'jingasa':
        r = np.hypot(x, z-.032); c = C(.085, .075, .075)*(.8+.6*n2)[:, None]; ring = sm(.0035, .002, np.abs(r-.172)); mon = (np.hypot(np.abs(x)-0, y*0+z-.115) < .026) & (np.hypot(x, z-.115) > .012); c = mix(c, C(.70, .52, .22)*(.8+.3*n2)[:, None], np.maximum(ring, mon*1.)); c = mix(c, C(.30, .17, .10)*np.ones_like(c), .7*sm(.66, .8, n2)); return c, .34+.3*n2
    if mat == 'shield': # กนกดอกบัวลงรักปิดทอง
        r = np.hypot(x, y); th = np.arctan2(y, x); R = p['R']; pet = .105+.040*np.abs(np.cos(th*6)); c = C(.80, .78, .76)*(.72+.40*n2)[:, None]; g = np.maximum.reduce([sm(.0045, .003, np.abs(r-pet)), sm(.004, .0025, np.abs(r-R*.90)), sm(.0035, .002, np.abs(r-R*.60)), (np.abs(((th*12/math.pi) % 2)-1) < .22)*(np.abs(r-R*.76) < .018)*1., sm(.006, .004, np.abs(r-.085))]); gd = g*(1-.75*sm(.55, .7, n3*.5+n2*.5)); sc = sm(.0016, .0006, np.abs(np.sin(th*3.0+r*9)*.05+r*.3-.045))*sm(.4, .6, n1); c = mix(c, C(.25, .2, .18)*np.ones_like(c), (.6*sc+.5*sm(.68, .8, n2))*.8); c = mix(c, C(.80, .58, .22)*(.75+.4*n2)[:, None], gd); return c, .42+.25*n2
    if mat in ('dou', 'dou2'):
        t = ((y-p['y0'])/(.047 if mat == 'dou' else .0625)) % 1; c = C(.095, .080, .080)*(.75+.6*n2)[:, None]; lace = (np.abs(np.sin(a*(26 if mat == 'dou' else 34))) > .72)*(np.abs(t-.35) < .30); c = mix(c, C(.52, .10, .075)*(.7+.5*n2)[:, None], lace*.95); c = mix(c, C(.30, .20, .13)*np.ones_like(c), .5*sm(.68, .8, n2)*(t > .7)); return c*(.55+.45*cav)[:, None], .36+.25*n2+.4*lace
    if mat == 'tsuka': d = np.abs(np.sin(z*math.pi/.026)*np.cos(a)); return mix(C(.72, .68, .58)*np.ones((len(P), 3)), C(.13, .12, .14)*(.7+.5*n2)[:, None], sm(.15, .3, d)), np.full(len(P), .75)
    if mat == 'lacquer': return C(.10, .07, .07)*(.8+.5*n2)[:, None], .25+.25*n2
    if mat == 'leather': return C(.33, .20, .12)*(.6+.7*n2)[:, None]*(.5+.5*cav)[:, None], .6+.2*n2
    if mat == 'feather': return C(.70, .64, .55)*(.5+.6*n3)[:, None], np.full(len(P), .9)
    if mat == 'cord': return C(.55, .46, .32)*(.7+.5*n2)[:, None], np.full(len(P), .9)
    return o*.5, np.full(len(P), .8)
# ค่าต่อวัสดุที่เกมใช้: (โลหะ, สีฝ่าย, ชนิด) ชนิด 0 ปกติ 1 ผิวคน 2 ผ้าย้อมต่างสีรายคน
ATT = dict(skin=(0, 0, 1), jong=(0, 0, 2), shirt=(0, .0, 1.5), quilt=(0, .80, 2), team=(0, 1, 0), steel=(.9, 0, 0), iron=(.8, 0, 0), brass=(.85, 0, 0), shield=(.1, 1, 0), vest=(0, .80, 0), jonggold=(0, 0, 0), brocade=(0, .95, 0), plate=(.9, 0, 0), steelhat=(.9, 0, 0), tallshield=(.1, 1, 0))
