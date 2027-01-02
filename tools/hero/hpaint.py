"""ลวดลายและผิวของเครื่องทรง: ผ้ายกทอง ทองสลัก ลงรักปิดทอง เกล็ดเกราะ หนังช้าง"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'soldier'))
from core import *; import paint
from paint import mix, C
GOLD_, DEEP = C(.86, .63, .25), C(.34, .20, .07)
wrap = lambda x, w: x-np.round(x/w)*w
aa = lambda d, e=.0009: np.clip(.5-d/e, 0, 1)          # ระยะติดลบ = อยู่ในลาย
def flower(x, y, R):
    """ดอกประจำยามสี่กลีบ มีไส้กลม"""
    ax, ay = np.abs(x), np.abs(y); q = (ax**.62+ay**.62)**(1/.62)-R; d = (np.abs(x+y)**.7+np.abs(x-y)**.7)**(1/.7)*.74-R*.72; r = np.hypot(x, y); o = np.minimum(q*.55, d*.6); o = np.maximum(o, -(np.abs(r-R*.33)-R*.055)); return o
def diaper(u, v, w=.085, h=.125):
    """ลายพุ่มข้าวบิณฑ์: โครงตาข่ายโค้งกับดอกในช่อง"""
    a, b = u/w*2*math.pi, v/h*2*math.pi; F = np.cos(a)+np.cos(b)+.35*np.cos(a)*np.cos(2*b); gx = np.hypot(np.sin(a)*2*math.pi/w, np.sin(b)*2*math.pi/h)+14; net = np.minimum(np.abs(np.abs(F)*1./gx-.0022)-.0011, 9)
    c1 = flower(wrap(u, w), wrap(v, h), w*.30); c2 = flower(wrap(u+w/2, w), wrap(v+h/2, h), w*.30); x3, y3 = wrap(u+w/2, w), wrap(v, h); dot = np.minimum(np.hypot(x3, y3), np.hypot(wrap(u, w), wrap(v+h/2, h)))-w*.045
    return np.minimum.reduce([net, c1, c2, dot])
def lotus(u, t, w, H):
    """กรุยเชิง กลีบบัวเรียงแถว u ตามแนว t สูงจากฐาน"""
    x = np.abs(wrap(u, w))/w; y = np.clip(t/H, 0, 1.2); e = lambda k: (x-.47*k*np.clip(1-y/k, 0, 1)**.62*(1+.10*np.sin(y*6)))*w; o = np.minimum(np.abs(e(1)+.0016)-.0015, np.maximum(e(.62), -(e(.34)+.001))); return np.where((t < 0) | (t > H*1.05), 9, o)
def band(t, a, b): return np.abs(t-(a+b)/2)-(b-a)/2
def border(u, t, W=.085):
    """ขอบผ้า: เส้นทองคู่ ดอกไล่ แล้วกลีบบัวชี้เข้าใน t = ระยะจากริม"""
    return np.minimum.reduce([band(t, .0, W*.10), band(t, W*.48, W*.56), flower(wrap(u, W*.42), t-W*.29, W*.155), lotus(u, t-W*.62, W*.36, W*.72)])
def kanok(u, v, s=.05):
    """ลายกระหนกก้านขดแบบซ้ำ ใช้กับไม้แกะและทองสลัก"""
    x, y = wrap(u, s*2), v; sg = np.where(np.round(u/(s*2)) % 2 == 0, 1, -1); y = y*sg; r = np.hypot(x, y)+1e-6; th = np.arctan2(y, x); k = s*.145; sp = np.abs((r/k-th/(2*math.pi)*1.) % 1-.5)*k-k*.19; sp = np.where(r < s*.60, sp, 9); pet = np.abs((th*7/(2*math.pi)+r/s*1.3) % 1-.5)*(r*.9)-np.clip(s*.98-r, 0, 1)*.36; pet = np.where(r > s*.56, pet, 9); return np.minimum(sp, pet)
def rosette(u, v, w, h):
    """ดอกใหญ่เว้นห่าง สลับแถว"""
    q = lambda x, y: np.minimum(flower(x, y, w*.30), np.maximum(np.abs(np.hypot(x, y)-w*.31)-.0013, -9)); return np.minimum(q(wrap(u, w), wrap(v, h)), q(wrap(u+w/2, w), wrap(v+h/2, h)))
def pat(p, u, v, w, h):
    """ลายผืนเสื้อ: พุ่มข้าวบิณฑ์ ดอกห่าง ช่องมะนาวใหญ่แบบตุรกี เมฆขด ทางเฉียงแบบชวา หรือเรียบ"""
    k = p.get('pat')
    if k == 'rose': return rosette(u, v, w*1.25, h*1.15)
    if k == 'ogee': return np.minimum(diaper(u, v, w*1.75, h*1.9), flower(wrap(u, w*1.75), wrap(v, h*1.9), w*.20))
    if k == 'cloud': a, b = wrap(u+(np.round(v/h) % 2)*w*.6, w*1.2), wrap(v, h); return np.minimum.reduce([np.abs(np.hypot(a-w*o, (b-h*q)*1.2)-w*r)-.0014 for o, q, r in ((0, 0, .17), (.20, -.06, .11), (-.20, -.06, .11))]+[np.maximum(np.abs(b+h*.16)-.0014, np.abs(a)-w*.38)])
    if k == 'parang': a, b = (u+v)*.7071, (u-v)*.7071; return np.minimum(np.abs(wrap(a, w*.62))-.0022, flower(wrap(a+w*.31, w*.62), wrap(b, w*.5), w*.17))
    if k == 'plain': return 9.+0*u
    return diaper(u, v, w, h)
def medal(p, P):
    """วงกลมลายมังกรกลางอก กลางหลัง และสองไหล่ แบบราชสำนักเอเชียตะวันออก"""
    if not p.get('medal'): return 9.
    x, y, z = P.T; J = p['J']; o = 9.+0*x; R = p['medal']
    for cx, cy, a, b, k in ((0, p['my'], x, y, np.ones(len(x), bool)), (J['uaL'][0]+.035, J['uaL'][1]-.02, z, y, x > .13), (-J['uaL'][0]-.035, J['uaL'][1]-.02, -z, y, x < -.13)):
        r_ = R if cx == 0 else R*.72; u, v = a if cx else a-cx, b-cy; r = np.hypot(u, v); th = np.arctan2(v, u); body = np.abs(r-r_*(.50+.14*np.sin(th*2.5+.6)))-r_*(.085+.02*np.cos(th*9)); claw = np.maximum(np.abs(wrap(th, math.pi/3.5))*r-.004, np.abs(r-r_*.72)-r_*.10); d = np.minimum.reduce([np.abs(r-r_)-.004, np.abs(r-r_*.90)-.0018, body, claw, flower(u, v, r_*.20)]); o = np.where(k & (r < r_*1.03), d, o)
    return o
def emblem(k, a, b, wheel):
    """ตรากลางธง: กางเขน จันทร์เสี้ยวกับดาว ดวงอาทิตย์ ดอกไม้ หรือวงล้อเดิม"""
    r = np.hypot(a, b); ring = np.abs(r-.205)-.006
    if k == 'cross': q = lambda x, y: np.maximum(np.abs(x)-(.020+.16*np.abs(y)**1.15), np.abs(y)-.150); return np.minimum.reduce([ring, q(a, b), q(b, a)])
    if k == 'moon': c = np.maximum(np.hypot(a+.015, b)-.145, -(np.hypot(a-.040, b)-.118)); t = np.arctan2(b, a-.065); s = np.hypot(a-.065, b)-.032*(1+.55*np.cos(t*5)); return np.minimum.reduce([ring, c, s])
    if k == 'sun': return np.minimum(r-.125, ring)
    if k == 'flower': t = np.arctan2(b, a); return np.minimum.reduce([ring, np.maximum(r-.155*np.abs(np.cos(t*2.5))**.45, .040-r), r-.030])
    if k == 'cloud': return np.minimum.reduce([ring, np.abs(r-.165)-.004, np.abs(np.hypot(a-.045, b-.020)-.060)-.010, np.abs(np.hypot(a+.050, b+.015)-.055)-.010, np.hypot(a, b)-.022])
    return wheel
def um(p):
    """แปลง uv ต้นฉบับของชิ้นเป็นเมตร"""
    if 'us' not in p:
        a = p['v'][p['f']]; A = .5*np.linalg.norm(np.cross(a[:, 1]-a[:, 0], a[:, 2]-a[:, 0]), axis=1).sum(); q = p['uv0']; e1, e2 = q[:, 1]-q[:, 0], q[:, 2]-q[:, 0]; B = .5*np.abs(e1[:, 0]*e2[:, 1]-e1[:, 1]*e2[:, 0]).sum(); p['us'] = math.sqrt(A/max(B, 1e-12))
    return p['us']
def limb(p, P):
    """พิกัดบนเสื้อ: แขนใช้แกนแขน ลำตัวใช้รอบตัวกับความสูง คืน (u, v, ระยะจากปลายแขนหรือชาย)"""
    J = p['J']; x, y, z = P.T; s = np.sign(x); Q = np.stack([np.abs(x), y, z], 1); a, e, h = J['uaL'], J['faL'], J['haL']; d1, d2 = e-a, h-e; L1, L2 = np.linalg.norm(d1), np.linalg.norm(d2); t1 = (Q-a)@d1/L1; t2 = (Q-e)@d2/L2; T = np.where(t1 < L1, t1, L1+np.clip(t2, 0, 1)); d = unit(d1+d2); f = V(0, 0, 1); g = np.cross(d, f); c = a+np.outer(np.clip(t1, 0, L1), d1/L1)+np.outer(np.clip(t2, 0, L2), d2/L2); ang = np.arctan2((Q-c)@g, (Q-c)@f); arm = sm(.02, .05, t1)*(Q[:, 0] > a[0]+.005)
    return arm > .5, ang*.056, T, L1+L2, np.arctan2(x, z)*.155, y
def motif(p, P, uv):
    """ระยะลาย (เมตร ติดลบ = ทอง) ของวัสดุลายต่างๆ"""
    m = p['mat']; x, y, z = P.T; u, v = (uv*um(p)).T
    if m == 'tunic': arm, au, at, L, bu, bv = limb(p, P); cu = p['cuff']-at; o = np.where(arm, pat(p, au*1.0, at, .066, .098), pat(p, bu, bv, .068, .100)); o = np.minimum(o, medal(p, P)); bd = np.where(arm, border(au, cu, .070), border(bu, bv-p['hem'], .085)); k = np.where(arm, cu, bv-p['hem']); w = np.where(arm, .070, .085)*1.32; return np.where(k < w, bd, o)
    if m == 'cape':
        w, h = p['w'], p['h']; e = np.minimum(np.minimum(u+w, w-u), h-v); return np.where(e < .115, border(np.where(h-v < np.minimum(u+w, w-u), u, v), e, .085), rosette(u, v, .15, .19))
    if m == 'hjong': a = np.arctan2(x-np.sign(x)*.10, z)*.10; k = y-p['hem']; f = sm(.075, .045, np.abs(x))*sm(p['hem']+.16, p['hem']+.20, y)*1.; return 9.*(f > .5)+np.where(k < .11, border(a, k, .083), diaper(a, y, .072, .105))
    if m == 'saddle':
        Z, hL = p['hemf']; h = np.interp(u, Z, hL); e = h-np.abs(v); z0, z1 = p['lim']; e2 = np.minimum(u-z0, z1-u); E = np.minimum(e, e2); al = np.where(e < e2, u, v); W = .17; return np.where(E < W*1.34, border(al, E, W), np.where(E < W*1.44, band(E, W*1.37, W*1.42), diaper(u+.5, v, .19, .27)))
    if m == 'cloth2': Z, hL = p['hemf']; e = np.interp(u, Z, hL)-np.abs(v); z0, z1 = p['lim']; e2 = np.minimum(u-z0, z1-u); E = np.minimum(e, e2); W = .075; return np.where(E < W*1.34, border(np.where(e < e2, u, v), E, W), diaper(u+.5, v, .095, .135))
    if m == 'headcloth':
        S, w = p['wf']; ww = np.interp(v, S, w); e = (ww-np.abs(u))*.86; e = np.minimum(e, np.minimum(v, S[-1]-v+.02)); W = .060; c = np.hypot(u, v-p.get('cy', .56)); ro = np.minimum.reduce([np.abs(c-.118)-.004, np.abs(c-.150)-.0025, lotus(np.arctan2(u, v-p.get('cy', .56))*.118, c-.122, .0371, .030)]); return np.where(e < W*1.35, border(v, e, W), np.where(c < .158, ro, diaper(u, v, .082, .115)))
    if m == 'flag': w, h = p['w'], p['h']; e = np.minimum(np.minimum(v, h-v), u+.03); c = np.hypot(u-w*.30, v-h*.5); th = np.arctan2(v-h*.5, u-w*.30); ch = np.minimum.reduce([np.abs(c-.20)-.010, np.abs(c-.165)-.004, np.maximum(c-.155, np.abs(wrap(th, math.pi/6))*c-.012), c-.045, np.where(c > .2, lotus(th*.21, c-.21, .0550*2, .055), 9)]); ch = emblem(p.get('em'), u-w*(.5 if w < .6 else .30), v-h*.5, ch); return np.where(e < .085, border(u if 0 else np.where(np.minimum(v, h-v) < u, u, v), e, .062), ch)
    if m == 'gilt': t = v; return np.where(t < .03, band(t, .006, .020), np.minimum(kanok(u, t-.095, .052), band(t, .172, .180)))
    if m in ('goldflower',): c = p.get('R', .05); return np.full(len(P), 9.)
    return np.full(len(P), 9.)
PAL = dict(red=(.42, .030, .035), maroon=(.25, .018, .030), green=(.030, .20, .115), blue=(.040, .085, .27), purple=(.25, .050, .25), white=(.82, .76, .66), black=(.045, .040, .045), navy=(.030, .050, .12), pink=(.70, .28, .36), gold=(.62, .40, .11), teal=(.03, .24, .25), ivory=(.74, .66, .52), sky=(.10, .26, .42), umber=(.20, .085, .030), honey=(.58, .34, .075), pearl=(.46, .42, .37), dgreen=(.018, .105, .062), cream=(.86, .80, .68), silk=(.90, .865, .79), imperial=(.80, .54, .085), rose=(.46, .060, .15))
LAI = ('cape', 'cloth2', 'tunic', 'hjong', 'saddle', 'headcloth', 'flag', 'gilt')
def height(p, P, uv):
    """ความสูงผิวที่พึ่งลาย (เมตร)"""
    m = p['mat']; x, y, z = P.T; u, v = (uv*um(p)).T
    if m in LAI: return (.0030 if m == 'gilt' else .0011)*aa(motif(p, P, uv), .0022 if m == 'gilt' else .0016)*(1+.25*np.sin((u+v)*2*math.pi/.0035)*(m != 'gilt'))
    if m == 'gold': return .0012*np.abs(np.sin(v*math.pi/.018))**.5+.0009*(np.abs(np.sin(u*math.pi/.011)) > .55)*(np.abs(np.sin(v*math.pi/.018)) > .35)
    if m == 'goldflower': r = np.hypot(u, v); th = np.arctan2(u, v); return p.get('R', .05)*.10*np.abs(np.cos(th*4+(r > p.get('R', .05)*.55)*.4))**.6*sm(.15, .5, r/p.get('R', .05))
    if m == 'scale': t = .026; r = v/t; i = np.floor(r); w = .030; X = wrap(u+(i % 2)*w/2, w)/w*2; f = r-i; return .0040*f*(1-.55*X*X)
    if m == 'lace': t = p.get('row', .050); r = v/t; f = r-np.floor(r); w = .0165; X = np.abs(wrap(u, w))/w; return .0055*f*(f < .97)+.0016*sm(.38, .28, X)*(f < .80)
    if m == 'coat': return .00025*noise(np.stack([x*60, y*30, z*60], 1), 1, 5, 2)
    if m == 'mane': return .0006*noise(np.stack([x*150, y*12, z*150], 1), 1, 5, 2)
    if m == 'ivory': return .0005*noise(np.stack([x*30, y*6, z*6], 1), 1, 5, 3)
    if m == 'yak': return .0005*noise(np.stack([x*130, y*8, z*130], 1), 1, 5, 2)
    if m == 'tassel': return .0005*noise(np.stack([x*260, y*14, z*260], 1), 1, 5, 2)
    if m == 'strap': return .0015*(np.abs(np.abs(u)-p['w']*.78) < .003)
    return None
def crack(P, s, seed):  # จุดของแต่ละช่องต้องคิดจากเลขช่อง ไม่อย่างนั้นความชันที่วัดจากจุดข้างเคียงจะกลายเป็นจุดรบกวน
    i = np.unique(np.floor(P/s).astype(np.int64), axis=0); i = np.unique(np.concatenate([i+np.array([a, b, c]) for a in (-1, 0, 1) for b in (-1, 0, 1) for c in (-1, 0, 1)]), axis=0)
    h = lambda k: (np.sin(i[:, 0]*127.1+i[:, 1]*311.7+i[:, 2]*74.7+seed*53.3+k*191.9)*43758.5453) % 1
    d, _ = cKDTree((i+np.stack([h(0), h(1), h(2)], 1))*s).query(P, k=2); return (d[:, 1]-d[:, 0])/s
def hide_h(P, p):
    x, y, z = P.T; W = P+.03*np.stack([noise(P, 9, 21, 2), noise(P, 9, 22, 2), noise(P, 9, 23, 2)], 1); st = np.where(y < 1.0, 1, .75); c1 = crack(W*np.stack([0*x+1, 1.0+.9*(y < 1.3), 0*x+1], 1), .062, 1); c2 = crack(W, .024, 2); return .0020*sm(0, .30, c1)*st+.0014*sm(0, .25, c2)+.0004*noise(P, 90, 4, 2)
def color(p, P, N, ao, uv, man):
    m = p['mat']; x, y, z = P.T; n1, n2, n3 = noise(P, 3, 11), noise(P, 22, 12), noise(P, 110, 13, 3); cav = sm(.35, .95, ao); u, v = (uv*um(p)).T; O = np.ones((len(P), 1)); dk = (.52+.48*cav)[:, None]; T = man.get('pal', {})
    def gold(k=1.): c = mix(GOLD_*O, C(.95, .76, .38)*O, .5*sm(.5, .8, n2)); c = mix(c, DEEP*O, np.clip(.85*sm(.78, .30, ao)+.18*sm(.55, .8, n1), 0, 1)); return c*(.90+.16*n3)[:, None]*k
    if m in LAI:
        base = (C(.88, .86, .84) if m == 'flag' else C(*PAL[T.get('saddle' if m == 'cloth2' else m, 'red')]))*O; base = base*(.80+.30*n2+.14*(n3-.5))[:, None]; tw = .93+.07*np.sin((u-v)*2*math.pi/.0040); base = base*tw[:, None]
        if m == 'gilt': base = C(.30, .035, .025)*O*(.8+.4*n2)[:, None]
        d = motif(p, P, uv); e = .0022 if m in ('gilt', 'saddle', 'flag') else .0013; g = aa(d, e); th = .88+.12*np.sin(v*2*math.pi/.0028); c = mix(base, gold(1. if m == 'gilt' else .94)*(th if m != 'gilt' else 1+0*th)[:, None], g); rim = aa(d-.0016, .0016)*(1-g); c = c*(1-.35*rim)[:, None]; return c*dk, (.40 if m == 'gilt' else .74)-.16*g+.1*n3
    if m in ('gold', 'goldflower'):
        c = gold(); 
        if m == 'goldflower': r = np.hypot(u, v); gm = sm(p.get('R', .05)*.34, p.get('R', .05)*.28, r)*(p.get('R', .05) > .06); c = mix(c, C(.48, .02, .03)*O*(.7+.6*n2)[:, None], gm)
        return c, .30+.16*n2
    if m == 'scale':
        t = .026; r = v/t; i = np.floor(r); w = .030; X = wrap(u+(i % 2)*w/2, w)/w*2; f = r-i; E = f-(.10+.40*X*X); c = C(*PAL[T.get('scale', 'black')])*O*(1.1+.8*n2)[:, None]; c = mix(c, gold(), sm(.30, .18, E)*sm(-.02, .03, E)+(E < 0)*0); c = c*(.45+.55*sm(-.05, .12, E))[:, None]; return c*dk, .34+.18*n2
    if m == 'collar':
        a = np.arctan2(x, z+.01); r = np.hypot(x*.92, z+.01); R0, R1 = p['r']; t = (R1-r); g = np.minimum.reduce([band(t, 0, .007), band(t, (R1-R0)*.55, (R1-R0)*.55+.005), lotus(a*.17, t-.009, .034, .036), flower(wrap(a*.13, .034), t-(R1-R0)*.78, .013)]); gg = aa(g, .0016); c = mix(C(*PAL[T.get('collar', 'maroon')])*O*(.9+.4*n2)[:, None], gold(), gg); return c*dk, .42-.1*gg
    if m == 'hide' or m == 'earskin':
        b = C(*T.get('hide', (.345, .310, .285)))*O; b = b*(.90+.14*n2+.14*(n1-.4)+.06*(n3-.5))[:, None]; c1 = crack(P+.03*np.stack([noise(P, 9, 21, 2), noise(P, 9, 22, 2), noise(P, 9, 23, 2)], 1), .062, 1); b = b*(.91+.09*sm(0, .25, c1))[:, None]; dust = sm(1.1, .1, y)*.35+.25*sm(.3, .9, N[:, 1])*sm(.35, .7, n1); b = mix(b, C(.47, .37, .26)*O*(.75+.4*n2)[:, None], dust*T.get('dust', 1.))
        pk = C(.66, .44, .36)*O; fr = sm(1.75, 2.15, z)*sm(.9, 1.9, y)*.55 if m == 'hide' else np.clip(sm(.40, .62, np.abs(x)*.6+(2.5-y)*.45), 0, 1)*.8; sp = .35+.65*sm(.40, .68, noise(P, 30, 31, 4)); b = mix(b, pk*(.85+.2*n2)[:, None], np.clip(fr, 0, 1)*sp*.62*T.get('fleck', .45)); return b*(.45+.55*cav)[:, None], .70+.12*n2
    if m == 'skin' and 'eyes' in p:
        c, r = paint.color('skin', P, N, ao, uv, p, {k: q for k, q in man.items() if k != 'tone'}); c = c*C(*man.get('tone', (1.0, .94, .90))); ln = 0*x; br = 0*x
        for e, R in p['eyes']:
            s = np.sign(e[0]); dx, dy = (x-e[0])*s, y-e[1]; d = np.sqrt((P-e)**2@np.ones(3)); f = z > e[2]-.01
            by = .0235+.0065*np.sin(np.clip((dx+.020)/.046, 0, 1)*2.3)-.004*sm(.016, .030, dx); w = .0052*man['pal'].get('browk', 1.)*sm(.009, .0155, np.abs(x))*sm(-.026, -.016, dx)*(1-.75*sm(.008, .032, dx))+.0004; hair = .78+.22*np.sin((dx*2+dy*1.2)*2600); br = np.maximum(br, sm(w, w*.35, np.abs(dy-by))*hair*f*(np.abs(dx) < .034)*sm(.007, .012, np.abs(x)))
            up = dy > -.001+.05*np.abs(dx); ln = np.maximum(ln, sm(R*1.22, R*1.06, d)*up*.9*f); ln = np.maximum(ln, sm(R*1.16, R*1.05, d)*(~up)*.35*f); ln = np.maximum(ln, .30*sm(.0016, .0004, np.abs(dy-.0135+dx*dx*9))*(np.abs(dx) < .018)*f)
        k = man.get('brow', .92); c = mix(c, C(.055, .038, .030)*O, np.clip(br*k+ln, 0, 1)); lp = p.get('lip'); lq = p.get('lips', lp); 
        if lp is not None: q = np.maximum(np.abs(x)/.025, np.abs(y-lq[1]+.10*x*x/.03)/(.0125*(1-.55*np.clip(np.abs(x)/.025, 0, 1)**2))); c = mix(c, c*C(1.02, .70, .66), .75*sm(1.05, .7, q)*(z > lq[2]-.020)*man.get('lips', .6))
        if man['pal'].get('rouge'):
            for e, R in p['eyes']: q = np.hypot((x-e[0]*1.28)/.026, (y-e[1]+.034)/.019); c = mix(c, c*C(1.06, .80, .78), .55*sm(1.15, .2, q)*(z > e[2]-.05))
            q = np.maximum(np.abs(x)/.025, np.abs(y-lq[1]+.10*x*x/.03)/(.0125*(1-.55*np.clip(np.abs(x)/.025, 0, 1)**2))); c = mix(c, C(.42, .085, .080)*O, .44*sm(1.05, .7, q)*(z > lq[2]-.020)); e = p['eyes'][0][0]; hl = y-(e[1]-.055+.114*sm(e[2]-.080, e[2]+.005, z)); er = np.hypot(z-(e[2]-.085), (y-(e[1]-.020))/1.25); c = mix(c, C(.020, .016, .015)*O*(.8+.5*np.sin(z*900+y*300)**2)[:, None], sm(-.004, .006, hl)*sm(.032, .040, er))
        if man['pal'].get('legs'): c = mix(c, C(*man['pal']['legs'])*O*(.75+.5*n2)[:, None], ((y < .80) & (np.abs(x) < .30)).astype(float)) # สนับแข้งกับกางเกงต่อกัน ไม่เห็นผิวเข่า
        ms = man['pal'].get('mous')
        if ms and lp is not None:
            dx, dy = np.abs(x-lp[0]), y-lp[1]; f = z > lp[2]-.045; st = .72+.28*np.sin((dx*1.4+dy*.5)*2300); q = sm(.0060, .0025, np.abs(dy-.0050+dx*.24-.0035*np.sin(dx*90)))*sm(.040, .028, dx)*(.35+.65*sm(.001, .006, dx)); c = mix(c, C(.050, .036, .030)*O, np.clip(q*st*f*ms, 0, 1)); sh = f*sm(-.008, -.022, dy)*sm(-.075, -.05, dy)*sm(.075, .05, dx); c = c*(1-.14*sh*ms)[:, None]
        return c, r
    if m == 'heye':
        e, R = p['c'], p['r']; d = np.hypot(x-e[0], y-e[1]+.0004)/R; a = np.arctan2(y-e[1], x-e[0]); c = mix(C(.80, .76, .71)*O, C(.62, .50, .46)*O, .5*sm(.75, 1., d)); ir = mix(C(.20, .11, .055)*O, C(.10, .05, .025)*O, sm(.34, .46, d))*(.8+.35*np.abs(np.sin(a*19)))[:, None]; c = mix(c, ir, sm(.50, .465, d)); c = mix(c, C(.010, .008, .008)*O, sm(.235, .20, d)); gl = sm(.10, .05, np.hypot((x-e[0])/R+.13, (y-e[1])/R-.16)); return mix(c, C(.9, .9, .88)*O, gl)*(.72+.28*sm(.002, -.004, y-e[1]-R*.45))[:, None], np.full(len(P), .20)
    if m == 'wrap':   # ผ้าโพก เนื้อบาง มีริ้วทอง
        c = C(*PAL[T.get('wrap', 'silk')])*O*(.84+.26*n2+.10*(n3-.5))[:, None]; g = aa(np.abs(wrap(v, p.get('gw', .030)))-.0016, .0014)*T.get('wrapg', .8); return mix(c, gold(), g)*(.74+.26*sm(.05, .75, ao))[:, None], .84-.2*g
    if m in ('etch', 'etchb'):   # เหล็กขัด หรือเหล็กรมดำ กัดลายทองเป็นแถบ
        a = np.arctan2(x, z)*.155 if p['name'] in ('dou', 'tasset') else wrap(z+.02, .085); d = np.full(len(P), 9.); w = .016
        for c_ in ((0, -.085, .085, -.17, .17) if p['name'] in ('dou', 'tasset') else (0,)): q = a-c_; d = np.minimum.reduce([d, np.maximum(kanok(y, q, .024), np.abs(q)-w), np.abs(np.abs(q)-w-.003)-.0014])
        if p['name'] == 'dou': k = np.hypot(x, y-p['v'][:, 1].max()+.16); d = np.where((k < .062) & (z > 0), np.minimum(np.abs(k-.056)-.0018, flower(x, y-p['v'][:, 1].max()+.16, .045)), d)
        b = (C(.060, .058, .066) if m == 'etchb' else C(.66, .665, .68))*O*(.88+.12*n3+.10*(n2-.5))[:, None]; return mix(b, gold(), aa(d, .0016))*dk, .28+.14*n2
    if m == 'velvet': return C(*PAL[T.get('velvet', 'red')])*O*(.72+.5*n2)[:, None]*dk, .9+0*x
    if m == 'ermine': w = .030; i = np.round(v/(w*1.3)); a_, b_ = wrap(u+(i % 2)*w/2, w), wrap(v, w*1.3); t_ = aa(np.maximum(np.abs(a_)-.0028, np.abs(b_)-.008), .002); return mix(C(.90, .87, .80)*O*(.82+.3*n3)[:, None], C(.03, .025, .025)*O, t_)*dk, np.full(len(P), .9)
    if m == 'pearls': return C(.90, .86, .78)*O*(.9+.1*n2)[:, None]*dk, .22+.06*n2
    if m in ('ruby', 'jade'): return (C(.50, .012, .030) if m == 'ruby' else C(.02, .30, .17))*O*(.8+.5*n2)[:, None], .12+.05*n2
    if m == 'plume2': k = C(*T.get('plume2', (.90, .87, .80))); g = noise(np.stack([x*240, y*12, z*240], 1), 1, 6, 3); return k*O*(.78+.34*g)[:, None]*(.62+.38*cav)[:, None], np.full(len(P), .85)
    if m == 'hsteel': c = C(.70, .705, .71)*O*(.92+.12*n3)[:, None]; e = sm(.006, .022, N[:, 1]*.0+np.abs(N[:, 0])*.02); return mix(c, C(.86, .87, .88)*O, e), .26+.1*n2
    if m == 'eleye': d = np.hypot(y-p['c'][1], z-p['c'][2]); c = mix(C(.18, .09, .04)*O, C(.012, .010, .010)*O, sm(.012, .010, d)); return mix(c, C(.05, .035, .03)*O, sm(.019, .023, d)), np.full(len(P), .18)
    if m == 'nail': return C(.56, .48, .38)*O*(.75+.4*n2)[:, None]*dk, .5+.1*n2
    if m == 'ivory': g = noise(np.stack([x*40, y*8, z*5], 1), 1, 5, 3); c = C(.86, .79, .64)*O*(.84+.22*g)[:, None]; c = mix(c, C(.60, .44, .26)*O, .55*sm(.35, .8, n2)*sm(2.7, 2.1, z)); return c*(.55+.45*cav)[:, None], .34+.1*n2
    if m in ('yak', 'tassel', 'hairblk', 'plume'):
        k = dict(yak=(.93, .89, .80), tassel=PAL[T.get('tassel', 'red')], hairblk=(.05, .042, .04), plume=T.get('plume', (.80, .52, .14)))[m]; g = noise(np.stack([x*240, y*12, z*240], 1), 1, 6, 3); return C(*k)*O*(.78+.34*g)[:, None]*(.62+.38*cav)[:, None], np.full(len(P), .85)
    if m == 'strap': c = C(*PAL[T.get('strap', 'maroon')])*O*(.8+.45*n2)[:, None]; w = p['w']; g = aa(np.minimum(np.abs(np.abs(u)-w*.78)-.0038, flower(u, wrap(v+.1, .1), w*.36)), .0016); return mix(c, gold(), g)*dk, .55-.15*g
    if m == 'lace':   # แผ่นเกราะลงรัก ร้อยเชือกไหมเป็นแถว
        t = p.get('row', .050); r = v/t; f = r-np.floor(r); w = .0165; X = np.abs(wrap(u, w))/w; la = sm(.36, .30, X)*(f < .80); c = C(.030, .026, .028)*O*(.9+.7*n2)[:, None]; c = mix(c, C(*PAL[T.get('lace', 'red')])*O*(.86+.22*np.sin(v*2*math.pi/.0052))[:, None], la); gd = aa(np.abs(f-.90)*t-.0032, .0012); c = mix(c, gold(), gd); return c*dk*(.62+.38*sm(.0, .14, f))[:, None], np.where(la > .5, .78, .28)
    if m == 'coat':   # ขนม้า
        b = C(*T.get('coat', (.115, .050, .026)))*O; dp = crack(P+.02*np.stack([n2, n1, n2], 1), .085, 7); b = b*(.84+.16*n2+.22*n1+.05*(n3-.5)+.16*sm(.05, .5, dp)*(y > .9))[:, None]; b = mix(b, b*.55, .6*sm(1.30, 1.42, y)*(z < .5)+.5*sm(.98, .84, y)); leg = sm(.78, .50, y); b = mix(b, C(.020, .016, .016)*O, np.clip(leg*.92+.55*sm(.13, .30, z-1.06)*sm(1.80, 1.50, y)*(z > 1.05), 0, 1)); sk = sm(.19, .15, y)*(np.abs(z+.6) < .35)*(x > 0); b = mix(b, C(.70, .66, .60)*O*(.9+.2*n2)[:, None], sk); bl_ = sm(.030, .022, np.hypot(x*1.1, (y-1.80)*.42))*(z > 1.0); b = mix(b, C(.78, .74, .68)*O, bl_); return b*(.50+.50*cav)[:, None], .62+.14*n2
    if m == 'black': return C(.028, .025, .028)*O*(.8+.7*n2)[:, None]*dk, .24+.18*n2
    if m == 'fringe' and p.get('gilt'): H = p['H']; g = aa(np.minimum.reduce([H-.013-v, lotus(u, H-.014-v, .0240, H*.52), np.abs(v-.010)-.003]), .0014); return mix(C(*PAL[T.get('parasol', 'cream')])*O*(.90+.12*n2)[:, None], gold(), g)*dk, .7-.25*g
    if m == 'fringe': k = p['H']/.11; g = aa(np.minimum.reduce([lotus(u, p['H']-.006*k-v, .0289*k, .045*k), np.abs(v-.016*k)-.004*k, np.abs(v-.030*k)-.0018*k]), .0016); return mix(C(*PAL[T.get('parasol', 'cream')])*O*(.84+.2*n2)[:, None], gold(), g)*dk, .7-.2*g
    if m == 'redcord': return C(.45, .035, .03)*O*(.75+.35*np.sin((u+v)*2*math.pi/.008)**2)[:, None]*dk, .8+0*x
    if m == 'hoof': return C(.10, .085, .075)*O*(.8+.5*n2)[:, None]*dk, .45+.1*n2
    if m == 'mane': g = noise(np.stack([x*200, y*16, z*200], 1), 1, 6, 3); return C(.018, .015, .016)*O*(.8+.9*g)[:, None]*(.6+.4*cav)[:, None], .50+.1*n2
    if m == 'parasol':
        a = np.arctan2(x-p['c'][0], z-p['c'][2]); r = np.hypot(x-p['c'][0], z-p['c'][2]); R_ = p['R']; w_ = 2*math.pi/p.get('ribs', 16); q = min(1, R_/.60); d = np.minimum.reduce([np.abs(R_-.012*q-r)-.008*q, lotus(a*R_, R_-.030*q-r, R_*w_/2, .060*q), np.abs(r-R_*.60)-.0035*q, np.abs(wrap(a, w_))*r-.0024*q-.0012*p.get('gilt', 0), flower(wrap(a+w_/2, w_)*R_*.78, r-R_*.72, .030*q)]); g = aa(d, .0020); return mix(C(*PAL[T.get('parasol', 'cream')])*O*(.90+.16*n2)[:, None], gold(), g)*dk, .70-.2*g
    if m == 'redlac': return C(.30, .030, .022)*O*(.8+.5*n2)[:, None]*dk, .26+.2*n2
    if m == 'shaft': r = np.abs(wrap(z, .22)); g = aa(np.minimum(np.abs(r-.0)-.010, np.abs(r-.020)-.003), .0015); return mix(C(.26, .025, .02)*O*(.8+.5*n2)[:, None], gold(), g), .30+.15*n2
    if m == 'cushion': d = diaper(x, z, .11, .11); return mix(C(*PAL[T.get('saddle', 'red')])*O*(.9+.3*n2)[:, None], gold(), aa(d, .002))*dk, .8+0*x
    if m == 'hat':
        o = p['o']; r = np.hypot(x-o[0], z-o[2]); c = C(*T.get('hat', (.040, .032, .034)))*O*(.8+.5*n2)[:, None]; a = np.arctan2(x-o[0], z-o[2]); t = y-o[1]; g = np.where(r > .125, np.minimum(np.abs(r-.196)-.0016, lotus(a*.19, .205-r, .0332, .030)), np.minimum(np.abs(wrap(a, math.pi/4))*r-.0022, np.abs(t-.095)-.0025)); return mix(c, gold(), aa(g, .0013))*dk, .30+.2*n2
    if m == 'shoe': c = C(.36, .035, .03)*O*(.8+.5*n2)[:, None]; a = np.arctan2(x-np.sign(x)*.11, z); g = np.minimum(np.abs(y-p['top']+.010)-.004, flower(wrap(z, .045), wrap(y, .045), .015)); return mix(c, gold(), aa(g, .0012))*dk, .5+.1*n2
    return None
paint.ATT.update(cape=(.10, 0, 0), wrap=(.06, 0, 0), velvet=(0, 0, 0), etch=(.88, 0, 0), etchb=(.80, 0, 0), ermine=(0, 0, 0), pearls=(.15, 0, 0), ruby=(.35, 0, 0), jade=(.35, 0, 0), plume2=(0, 0, 0), tunic=(.12, 0, 0), hjong=(.12, 0, 0), saddle=(.14, 0, 0), cloth2=(.14, 0, 0), headcloth=(.14, 0, 0), flag=(.06, 1, 0), gilt=(.62, 0, 0), gold=(.88, 0, 0), goldflower=(.85, 0, 0), scale=(.50, 0, 0), collar=(.55, 0, 0), hide=(0, 0, 0), strap=(.2, 0, 0), hat=(.25, 0, 0), shaft=(.35, 0, 0), hsteel=(.92, 0, 0), lace=(.10, 0, 0), black=(.25, 0, 0), redcord=(0, 0, 0), fringe=(.1, 0, 0), coat=(0, 0, 0), hoof=(0, 0, 0), mane=(0, 0, 0), parasol=(.10, 0, 0), eleye=(0, 0, 0))
