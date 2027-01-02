"""ฉัตรและร่มยศ: เศวตฉัตรหลายชั้น ร่มขาวแบบพม่า และสัปทน
ชั้นของฉัตรตามธรรมเนียมไทย: 9 ชั้น กษัตริย์ที่ราชาภิเษกแล้ว  7 ชั้น พระอัครมเหสี (thaipbs.or.th/now/content/563178)
พม่า: ร่มขาวเป็นของกษัตริย์ ไม่ได้ซ้อนชั้น (en.wikipedia.org/wiki/Hti)"""
from gear import *
def frame(d): d = unit(d); x = unit(np.cross(d, V(0, 0, 1))); return np.stack([x, d, np.cross(x, d)], 1)
def out(g, o=None): n = nrm(g[0], g[1]); k = n[:, 1].mean() if o is None else (n*(g[0]-o)).sum(); return g if k > 0 else (g[0], g[1][:, ::-1], g[2][:, ::-1])
def tier(s, o, R, r, H, rise=.30, sc=.0, lod=(420, 130, 46), ribs=16, drops=0, rows=1, gilt=0):
    """ร่มหนึ่งชั้น: ผืนผ้า ขอบทอง และระบายรอบ ซ้อนระบายได้หลายแถว"""
    n = 48 if gilt else 64; a = np.linspace(0, 2*math.pi, n, endpoint=False); aa = np.linspace(0, 2*math.pi, n+1); k = lambda a: 1-sc*np.abs(np.sin(a*ribs/2)); G = []
    pr = np.array([(1e-4, rise), (.18, rise*.91), (.40, rise*.70), (.62, rise*.43), (.82, rise*.18), (1, -rise*.06)])*r; pr = np.stack([np.interp(np.linspace(0, 5, 21), range(6), pr[:, i]) for i in (0, 1)], 1)
    P = np.stack([pr[:, :1]*np.sin(a)*k(a), pr[:, 1:]+0*a, pr[:, :1]*np.cos(a)*k(a)], -1)@R.T+o; uv = np.stack([pr[:, :1]*np.sin(a), pr[:, :1]*np.cos(a)], -1); v, f, _ = grid(P, uv, True); s.put('para', out((v, f, uv.reshape(-1, 2)[f])), 'parasol', bone='body', lod=lod, two=1, imp=1.25 if gilt else .85, c=o, R=r, ribs=ribs, gilt=gilt); y0 = -rise*.06*r
    for q in range(rows):   # ระบายแถวล่างเล็กเข้าไปนิดเดียว เห็นเป็นชั้นผ้าซ้อน
        r_ = r*(1-.035*q)+.004; h0 = y0-q*H*.62; m = 3 if gilt else 5; Q = np.zeros((m, n+1, 3)); uq = np.zeros((m, n+1, 2))
        for i in range(m): h = i/(m-1); w = r_*k(aa)+.008*np.sin(aa*32)*h*(not gilt); Q[i] = np.stack([np.sin(aa)*w, h0-h*(H-.022*(sc > 0)*np.abs(np.sin(aa*ribs/2))), np.cos(aa)*w], 1)@R.T+o; uq[i] = np.stack([aa*r, 0*aa+h*H], 1)
        s.put('para', out(grid(Q, uq), o), 'fringe', bone='body', lod=(192, 96, 40) if gilt else tuple(int(x*.55) for x in lod), two=1, imp=1.5 if gilt else .9, H=H, gilt=gilt)
    G.append(tube([o+R@V(math.sin(x)*r*k(x), y0, math.cos(x)*r*k(x)) for x in aa[::2 if not sc else 1]], .004+.008*r+.002*gilt, 6, cap=False))
    for x in np.linspace(0, 2*math.pi, drops, endpoint=False): G.append(lathe([(1e-4, -.032), (.011, -.020), (.006, .0), (1e-4, .012)], 7, tuple(o+R@V(math.sin(x)*r, y0-H*.95, math.cos(x)*r))))
    return G
def finial(o, R, k=1.): return lathe([(x*k, y*k) for x, y in ((.050, -.02), (.044, .01), (.022, .025), (.030, .045), (.018, .065), (.024, .082), (.010, .11), (.006, .18), (1e-4, .26))], 16, tuple(o), R)
def chat(s, n=9, r0=.50, r1=.125, b=V(0, 2.72, -1.00), y0=4.60, lean=-.05, mat='gold', gap=(.088, .215)):
    """ฉัตร n ชั้น ชั้นล่างกว้าง เรียวขึ้นไปหายอด เว้นช่องให้เห็นทีละชั้น ชั้นล่างสุดห้อยจำปาทอง"""
    d = unit(V(0, 1, lean)); R = frame(d); q = np.linspace(0, 1, n); rs = r0+(r1-r0)*q**.86; L = y0-b[1]; G = []; u = 0; o = b
    for i, r in enumerate(rs):
        o = b+d*(L+u); G += tier(s, o, R, r, .040+.070*r, rise=.30, lod=tuple(int(x*(.35+.65*r/r0)) for x in (420, 130, 44)), gilt=1, ribs=12); u += gap[0]+gap[1]*r
        if not i:
            for x in np.linspace(0, 2*math.pi, 16, endpoint=False): G.append(lathe([(1e-4, -.060), (.007, -.050), (.011, -.034), (.005, -.022), (.007, -.014), (.003, 0), (1e-4, .004)], 7, tuple(o+R@V(math.sin(x)*r, -.018*r-.040-.070*r, math.cos(x)*r))))
    top = o+d*(rs[-1]*.30); s.put('parap', tube([b, top], [.022, .011], 10), mat, bone='body', lod=(60, 30, 12), imp=.5); G.append(finial(top, R, .85)); s.put('paraf', join(*G), 'gold', bone='body', lod=(560*n, 150*n, 30*n), imp=.5)
def single(s, b, t, r, H=.11, lod=(1100, 360, 120), pole='gold', rows=1, k=1., drops=16):
    """ร่มชั้นเดียวคันยาว ขอบหยักตามซี่"""
    R = frame(t-b); d = R[:, 1]; G = tier(s, t, R, r, H, rise=.30, sc=.022, lod=lod, drops=drops, rows=rows); e = t+d*(.30*r); s.put('parap', tube([b, e], [.022*k, .016*k], 10), pole, bone='body', lod=(60, 30, 12), imp=.5); G.append(finial(e, R, k)); s.put('paraf', join(*G), 'gold', bone='body', lod=(1500, 380, 80), imp=.5)
