"""พาหนะของกษัตริย์ 19 อาณาจักร: ช้างกับม้าทรง ร่มยศตามแต่ละที่ และธงหรือพู่หางม้าของที่ไม่ใช้ร่ม
ที่มีแหล่ง: ร่มขาวของกษัตริย์พม่าและยะไข่เป็นร่มชั้นเดียวหลายคัน (en.wikipedia.org/wiki/Hti) ที่เหลือแต่งขึ้นใหม่"""
from mounts import *; import mounts, math, numpy as np
from gear import *
def multi(m, big=.66, small=.44, n=2, H=.13, rows=2, y=5.30, pole='gold', back=False):
    """ร่มชั้นเดียวคันใหญ่กลาง และคันเล็กขนาบ"""
    chat.single(m, V(0, 2.72, -1.02), V(0, y, -1.20), big, H=H, rows=rows, pole=pole)
    for sd in (-1, 1)[:n]: chat.single(m, V(sd*.26, 2.72, -.98), V(sd*.68, y-.55, -1.02), small, H=.085, lod=(700, 220, 80), k=.8, drops=12, pole=pole)
    if back:
        for sd in (-1, 1): chat.single(m, V(sd*.30, 2.72, -1.05), V(sd*1.16, y-1.02, -1.42), small*.86, H=.080, lod=(560, 180, 64), k=.7, drops=10, pole=pole)
    return tag(m)
def e_white(): return multi(base(y=4.1, h=.60), .70, .46, back=True)
def e_big(): return multi(base(y=4.30, h=.66), .78, .46)
def e_seven(): m = base(y=4.60, h=.78); chat.chat(m, 7, r0=.60, r1=.15, gap=(.100, .250)); return tag(m)
def e_five(): m = base(y=4.50, h=.74); chat.chat(m, 5, r0=.64, r1=.22, gap=(.115, .270)); return tag(m)
def e_three():
    m = base(y=4.30, h=.70); chat.chat(m, 3, r0=.68, r1=.36, gap=(.14, .30))
    for sd in (-1, 1): chat.single(m, V(sd*.26, 2.72, -.98), V(sd*.74, 4.55, -1.02), .40, H=.10, lod=(700, 220, 80), k=.8, drops=12)
    return tag(m)
def steed():
    """ม้าทรง หน้ากากทอง พู่ขนนกบนหัว"""
    P = horse.horse(); m = gear.Mount(); m.parts = P; ax, up, U = V(0, -.74, .67), V(0, .67, .74), V(1, 0, 0); n, k = 13, 19; Q = np.zeros((k, n, 3)); uv = np.zeros((k, n, 2))
    for i in range(k):
        t = i/(k-1); at = .03+.27*t; w = .070*(1-.50*t)*(1+.10*math.sin(t*9))
        for j in range(n): u = (j/(n-1)-.5)*2; h, _ = horse.hit(tuple(V(0, 1.895, .905)+ax*(at+.018*(1-u*u)*(i == k-1))+up*.35+U*u*w), tuple(-up), off=.013); Q[i, j] = h[0]; uv[i, j] = (u*w, t*.27)
    for _ in range(3): Q[1:-1, 1:-1] = .4*Q[1:-1, 1:-1]+.15*(Q[2:, 1:-1]+Q[:-2, 1:-1]+Q[1:-1, 2:]+Q[1:-1, :-2])
    g = bl_sub(grid(Q, uv), up); m.put('chanf', g, 'gilt', bone='head', lod=(420, 140, 50), two=1, imp=1.5); E = np.concatenate([Q[:, 0], Q[-1, 1:], Q[::-1, -1][1:], Q[0, ::-1][1:]]); m.put('chanfr', tube(E, .0065, 6), 'gold', bone='head', lod=(420, 120, 30), imp=.7)
    b = V(0, 2.015, .900); rn = np.random.default_rng(5); K = []
    for i in range(15): a = (i-7)*.045; L = .20*(1-.35*abs(i-7)/7); K.append(tube([b, b+V(math.sin(a)*L*.5, L*.55, -.02), b+V(math.sin(a)*L*1.0, L*.98, -.07), b+V(math.sin(a)*L*1.25, L*.86, -.15)], [.004, .012, .012, .001], 6, flat=.5, up=(1, 0, .2), sub=3))
    m.put('hplume', join(*K), 'plume', bone='head', lod=(1300, 400, 100), imp=.7); m.put('hplumeb', lathe([(.012, -.030), (.030, -.022), (.034, -.006), (.022, .010), (.026, .020), (.012, .034)], 16, tuple(b)), 'gold', bone='head', lod=(160, 54, 20), imp=.9); return m
def bl_sub(g, up): import bl; n = nrm(g[0], g[1]); g = g if (n@up).mean() > 0 else (g[0], g[1][:, ::-1], g[2][:, ::-1]); return bl.subdiv(*g)
PB, PT = V(-.13, 1.30, -.36), V(-.34, 3.72, -.56)
def shade(m, r=.66, rows=2, bird=False, H=.13):
    chat.single(m, PB, PT, r, H=H, pole='gold', rows=rows, k=.9)
    if bird:   # นกทองบนยอดร่ม
        R = chat.frame(PT-PB); o = PT+R[:, 1]*(.30*r+.19); B = lambda x, y, z: o+R@V(x, y, z); G = [tube([B(0, .05, -.13), B(0, .035, -.05), B(0, .05, .03), B(0, .10, .085), B(0, .13, .12), B(0, .118, .155)], [.006, .040, .046, .024, .019, .002], 10, sub=3), tube([B(0, .05, -.10), B(0, .055, -.17), B(0, .075, -.23)], [.016, .034, .030], 8, flat=.25, up=(0, 1, 0), sub=2)]
        for sg in (-1, 1): G.append(tube([B(sg*.03, .055, .01), B(sg*.10, .12, -.01), B(sg*.18, .20, -.05), B(sg*.22, .26, -.11)], [.030, .042, .030, .002], 8, flat=.18, up=(0, 1, .3), sub=3))
        m.put('bird', join(*G), 'gold', bone='body', lod=(620, 200, 70), imp=.9)
    return m
def pole(m, b, e, r=.016, mat='redlac'): m.put('pole', tube([b, e], [r, r*.8], 9), mat, bone='body', lod=(60, 26, 12), imp=.5)
def flagcloth(m, b, e, w, h, swallow=.30):
    """ผืนธงใหญ่ปลิวไปด้านหลัง"""
    n, k = 31, 15; d = unit(e-b); P = np.zeros((k, n, 3)); uv = np.zeros((k, n, 2))
    for j in range(n):
        t = j/(n-1)
        for i in range(k): u = i/(k-1); L = w*(1-swallow*(1-abs(u-.5)*2))*t; p = e-d*(.06+h*u); P[i, j] = p+V(.05*math.sin(t*6+u*1.6)*t-.10*t, -.10*t*t, -L); uv[i, j] = (L, h*u)
    m.put('flag', grid(P, uv), 'flag', bone='body', lod=(620, 200, 64), two=1, imp=1., w=w, h=h); E = np.concatenate([P[0], P[1:, -1], P[-1, ::-1][1:]]); m.put('flagr', tube(E, .007, 6), 'gold', bone='body', lod=(460, 130, 30), imp=.5)
def h_shade(): return tag(shade(steed()))
def h_bird(): return tag(shade(steed(), .68, bird=True))
def h_royal():
    """ธงหลวงผืนใหญ่ ยอดกางเขนทอง แบบยุโรป"""
    m = steed(); b, e = PB, V(-.34, 4.05, -.55); pole(m, b, e, .018, 'gold'); flagcloth(m, b, e, 1.25, 1.00); R = chat.frame(e-b); o = e; G = [lathe([(.016, -.02), (.030, .0), (.020, .02), (.034, .05), (.014, .075)], 14, tuple(o), R), box(o+R@V(0, .17, 0), (.011, .10, .008), R), box(o+R@V(0, .195, 0), (.060, .011, .008), R)]; m.put('finial', join(*G), 'gold', bone='body', lod=(240, 90, 36), imp=.9); return tag(m)
def h_tugh():
    """ทุก พู่หางม้ายศสุลต่าน สองต้น กับธงหลวง"""
    m = steed(); rn = np.random.default_rng(8); G, K = [], []
    for b, e in ((PB, V(-.40, 3.75, -.50)), (V(.13, 1.30, -.36), V(.36, 3.55, -.62))):
        pole(m, b, e, .016, 'gold'); R = chat.frame(e-b); G.append(lathe([(.014, -.06), (.044, -.045), (.050, -.02), (.030, .0), (.052, .03), (.062, .070), (.050, .110), (.022, .135), (.012, .165), (1e-4, .175)], 18, tuple(e), R)); G.append(tube([e+R@V(.060*math.sin(a), .235-.060*math.cos(a), 0) for a in np.linspace(-2.45, 2.45, 19)], [.002+.010*math.sin(math.pi*i/18) for i in range(19)], 7))
        for y, n, L in ((-.05, 46, .62), (-.34, 34, .42)):
            for i in range(n): a = rn.random()*TAU_; r = .030+.035*rn.random(); q = e+R@V(0, y, 0); K.append(tube([q, q+V(r*math.sin(a), -L*.25, r*math.cos(a)), q+V(r*1.5*math.sin(a), -L*.65, r*1.5*math.cos(a)-.02), q+V(r*1.3*math.sin(a), -L*(.9+.12*rn.random()), r*1.3*math.cos(a)-.05)], [.006, .012, .011, .001], 5, sub=2))
            G.append(lathe([(.016, y-.02), (.034, y-.010), (.034, y+.012), (.016, y+.02)], 14, tuple(e), R))
    m.put('tugh', join(*K), 'tassel', bone='body', lod=(3000, 820, 200), imp=.35); m.put('finial', join(*G), 'gold', bone='body', lod=(1300, 380, 100), imp=.9); flagcloth(m, PB, V(-.40, 3.75, -.50)-V(0, 1.0, 0)*.0+V(0, -.95, 0), .95, .62); [p.update(name='pole') for p in m.parts if p['name'] in ('tugh',)]; return tag(m)
TAU_ = 2*math.pi
def h_fan():
    """พัดทองเครื่องหมายแม่ทัพญี่ปุ่น กับธงยาว"""
    m = steed(); b, e = PB, V(-.34, 3.62, -.50); pole(m, b, e, .016, 'black'); R = chat.frame(e-b); n, k = 61, 9; P = np.zeros((k, n, 3)); uv = np.zeros((k, n, 2)); G = []
    for j in range(n):
        a = (j/(n-1)-.5)*2.5
        for i in range(k): r = .07+.55*i/(k-1); P[i, j] = e+R@V(r*math.sin(a), r*math.cos(a), .016*(1 if j % 4 < 2 else -1)*i/(k-1)); uv[i, j] = (a*.45, i/(k-1)*.18)
    m.put('fan', bl_sub(grid(P, uv), V(0, 0, 1)), 'gold', bone='body', lod=(1100, 360, 130), two=1, imp=1.1)
    for a in np.linspace(-1.25, 1.25, 11): G.append(tube([e, e+R@V(.63*math.sin(a), .63*math.cos(a), 0)], [.007, .004], 5))
    G += [tube(P[-1], .007, 6), lathe([(1e-4, -.03), (.026, -.018), (.030, 0), (.026, .018), (1e-4, .03)], 14, tuple(e), R@axang((1, 0, 0), math.pi/2))]; m.put('finial', join(*G), 'gold', bone='body', lod=(1000, 280, 70), imp=.7); m.put('sun', disc([(.13, 0), (.13, .010), (1e-4, .012)], 36, tuple(e+R@V(0, .36, .016)), R@axang((1, 0, 0), math.pi/2)), 'redlac', bone='body', lod=(160, 60, 26), imp=.9); m.put('sun', disc([(.13, 0), (.13, .010), (1e-4, .012)], 36, tuple(e+R@V(0, .36, -.016)), R@axang((1, 0, 0), -math.pi/2)), 'redlac', bone='body', lod=(160, 60, 26), imp=.9)
    b2, e2 = V(.13, 1.30, -.36), V(.34, 3.95, -.60); pole(m, b2, e2, .013, 'black'); flagcloth(m, b2, e2, .46, 1.55, 0); return tag(m)
MOUNT.update(mt_ew=e_white, mt_eb=e_big, mt_e7=e_seven, mt_e5=e_five, mt_e3=e_three, mt_hs=h_shade, mt_hb=h_bird, mt_hr=h_royal, mt_ht=h_tugh, mt_hf=h_fan)
ANIM.update({k: beast.solve if k[3] == 'e' else horse.solve for k in MOUNT}); SEAT.update(dict.fromkeys(MOUNT, 'body'))
K = dict(khongsa='mt_ew', karakan='mt_ew', klovek='mt_e7', klanxang='mt_e7', klanna='mt_e5', kmataram='mt_e3', kviet='mt_eb', kaceh='mt_eb', kmughal='mt_eb', kvijaya='mt_eb', kming='mt_hs', kjoseon='mt_hs', kmakas='mt_hs', ksonghai='mt_hb', kmamluk='mt_hb', kotto='mt_ht', kjapan='mt_hf', kportu='mt_hr', kspain='mt_hr')
MT.update(K); POSE.update({k: ('ngao', 'neck') if v[3] == 'e' else ('katana', 'saddle') for k, v in K.items()})
WH, GR = dict(hide=(.560, .440, .370), fleck=.6, dust=.3), lambda k=1.: dict(hide=(.345*k, .310*k, .285*k), fleck=.5)
PAL.update(khongsa=dict(saddle='dgreen', headcloth='dgreen', strap='umber', tassel='honey', parasol='silk', **WH), karakan=dict(saddle='navy', headcloth='navy', strap='maroon', tassel='honey', parasol='silk', **WH),
    klovek=dict(saddle='blue', headcloth='blue', strap='navy', tassel='honey', parasol='silk', **GR()), klanxang=dict(saddle='green', headcloth='green', strap='maroon', tassel='honey', parasol='honey', **GR(.92)), klanna=dict(saddle='teal', headcloth='teal', strap='maroon', tassel='honey', parasol='silk', **GR(1.12)),
    kmataram=dict(saddle='umber', headcloth='umber', strap='maroon', tassel='honey', parasol='honey', **GR(.85)), kviet=dict(saddle='red', headcloth='red', strap='maroon', tassel='honey', parasol='imperial', **GR(.95)), kaceh=dict(saddle='maroon', headcloth='maroon', strap='black', tassel='honey', parasol='imperial', **GR(.80)),
    kmughal=dict(saddle='rose', headcloth='rose', strap='green', tassel='honey', parasol='red', **GR(.90)), kvijaya=dict(saddle='purple', headcloth='purple', strap='maroon', tassel='honey', parasol='silk', **GR(.88)),
    kming=dict(saddle='imperial', strap='red', tassel='red', parasol='imperial', plume=(.55, .04, .03), coat=(.045, .034, .030)), kjoseon=dict(saddle='blue', strap='navy', tassel='red', parasol='red', plume=(.10, .18, .42), coat=(.42, .38, .34)), kmakas=dict(saddle='teal', strap='maroon', tassel='honey', parasol='honey', plume=(.72, .46, .10), coat=(.16, .070, .030)),
    ksonghai=dict(saddle='green', strap='maroon', tassel='honey', parasol='red', plume=(.85, .80, .70), coat=(.50, .46, .41)), kmamluk=dict(saddle='black', strap='maroon', tassel='honey', parasol='imperial', plume=(.85, .62, .14), coat=(.27, .125, .050)), kotto=dict(saddle='red', strap='maroon', tassel='red', parasol='red', plume=(.90, .86, .78), coat=(.56, .52, .47)),
    kjapan=dict(saddle='purple', strap='maroon', tassel='purple', parasol='red', plume=(.20, .05, .22), coat=(.060, .036, .026)), kportu=dict(saddle='red', strap='maroon', tassel='red', parasol='red', plume=(.90, .86, .78), coat=(.60, .56, .51)), kspain=dict(saddle='maroon', strap='black', tassel='honey', parasol='red', plume=(.62, .05, .04), coat=(.035, .028, .026)))
for _e, _k in dict(cross='kportu kspain', moon='kotto kmamluk kaceh kmughal kmataram ksonghai kmakas', sun='kjapan', flower='kvijaya kjoseon', cloud='kviet kming').items():
    for _n in _k.split(): PAL[_n]['em'] = _e
