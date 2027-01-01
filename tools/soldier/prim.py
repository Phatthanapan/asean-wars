"""รูปทรงพื้นฐานพร้อม UV: (จุด, หน้า, uv ต่อมุม)"""
import numpy as np, math
from core import V, unit, axang
I3 = np.eye(3)
def join(*g):
    v, f, u, o = [], [], [], 0
    for a in g: v.append(a[0]); f.append(a[1]+o); u.append(a[2]); o += len(a[0])
    return np.concatenate(v), np.concatenate(f), np.concatenate(u)
def grid(P, uv, wrap=False, flip=False):
    """P (L,n,3) ผืนตาราง; wrap = วนปิดในแกน n"""
    L, n = P.shape[:2]; f, u = [], []; m = n if wrap else n-1
    U = np.concatenate([uv, uv[:, :1]+np.array([uv[:, -1:, 0]-uv[:, :1, 0]]).reshape(-1, 1, 1)*np.array([1, 0])*(n/(n-1))], 1) if wrap else uv
    for i in range(L-1):
        for j in range(m):
            a, b, c, d = i*n+j, i*n+(j+1) % n, (i+1)*n+(j+1) % n, (i+1)*n+j; q = [U[i, j], U[i, j+1], U[i+1, j+1], U[i+1, j]]
            f += [(a, b, c), (a, c, d)]; u += [(q[0], q[1], q[2]), (q[0], q[2], q[3])]
    f = np.array(f); u = np.array(u, float)
    if flip: f = f[:, ::-1]; u = u[:, ::-1]
    return P.reshape(-1, 3), f, u
def lathe(prof, n=32, o=(0, 0, 0), R=I3, sq=(1, 1)):
    """prof [(รัศมี, y)] จากล่างขึ้นบน ด้านนอกหันออก"""
    pr = np.array(prof, float); a = np.linspace(0, 2*math.pi, n, endpoint=False); P = np.stack([pr[:, :1]*np.sin(a)*sq[0], np.repeat(pr[:, 1:], n, 1), pr[:, :1]*np.cos(a)*sq[1]], -1)@np.asarray(R).T+V(*o)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pr, axis=0), axis=1))]; r = max(pr[:, 0].mean(), .004); uv = np.stack([np.repeat((a*r)[None], len(pr), 0), np.repeat(s[:, None], n, 1)], -1); return grid(P, uv, True)
def disc(prof, n=40, o=(0, 0, 0), R=I3):
    """เหมือน lathe แต่ UV เป็นวงกลม ใช้กับโล่และหมวกทรงแบน"""
    v, f, _ = lathe(prof, n, (0, 0, 0)); pr = np.array(prof, float); s = np.cumsum(np.r_[pr[0, 0], np.linalg.norm(np.diff(pr, axis=0), axis=1)]); s = s if pr[0, 0] < pr[-1, 0] else s.max()-s+pr[-1, 0]
    a = np.arctan2(v[:, 0], v[:, 2]); r = np.repeat(s, n); q = np.stack([np.sin(a)*r, np.cos(a)*r], 1); return v@np.asarray(R).T+V(*o), f, q[f]
def tube(pts, rad, n=10, flat=1., up=(0, 1, 0), cap=True, sub=1):
    pts = np.array(pts, float); rad = np.broadcast_to(np.asarray(rad, float), (len(pts),)).copy()
    if sub > 1: # โค้งลื่น (Catmull-Rom)
        t = np.linspace(0, len(pts)-1, (len(pts)-1)*sub+1); Q = np.concatenate([pts[:1]*2-pts[1:2], pts, pts[-1:]*2-pts[-2:-1]]); i = np.minimum(t.astype(int), len(pts)-2); k = (t-i)[:, None]; a, b, c, d = Q[i], Q[i+1], Q[i+2], Q[i+3]
        pts2 = .5*((2*b)+(-a+c)*k+(2*a-5*b+4*c-d)*k*k+(-a+3*b-3*c+d)*k**3); rad = np.interp(t, np.arange(len(pts)), rad); pts = pts2
    if cap: pts = np.concatenate([pts[:1], pts, pts[-1:]]); rad = np.r_[1e-4, rad, 1e-4]
    T = np.gradient(pts, axis=0); T = unit(np.where(np.linalg.norm(T, axis=1, keepdims=True) < 1e-9, V(0, 0, 1), T)); U = np.cross(V(*up), T); bad = np.linalg.norm(U, axis=1) < .05; U[bad] = np.cross(V(1, 0, .1), T[bad]); U = unit(U); W = np.cross(T, U)
    a = np.linspace(0, 2*math.pi, n, endpoint=False); P = pts[:, None]+rad[:, None, None]*(np.cos(a)[None, :, None]*U[:, None]*flat+np.sin(a)[None, :, None]*W[:, None])
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1)+np.abs(np.diff(rad))*.7)]; r = max(rad.mean(), .003)*(1+flat)/2; uv = np.stack([np.repeat((a*r)[None], len(pts), 0), np.repeat(s[:, None], n, 1)], -1); return grid(P, uv, True)
def box(o, h, R=I3, bev=.15):
    """กล่องลบมุมเล็กน้อย"""
    h = np.array(h, float); b = h.min()*bev; v, f, u = [], [], []
    for ax in range(3):
        for s in (-1, 1):
            i, j = [(1, 2), (2, 0), (0, 1)][ax]; c = []
            for a_, b_ in ((-1, -1), (1, -1), (1, 1), (-1, 1)): p = np.zeros(3); p[ax] = s*h[ax]; p[i] = a_*(h[i]-b); p[j] = b_*(h[j]-b); c.append(p)
            k = len(v); v += c; q = [(0, 1, 2), (0, 2, 3)] if s > 0 else [(0, 2, 1), (0, 3, 2)]
            for t in q: f.append([k+x for x in t]); u.append([[c[x][i], c[x][j]] for x in t])
    # ขอบ
    from itertools import combinations
    from scipy.spatial import ConvexHull
    v = np.array(v); H = ConvexHull(v); F = []; 
    for s_, eq in zip(H.simplices, H.equations):
        if np.abs(eq[:3]).max() > .999: continue
        n = np.cross(v[s_[1]]-v[s_[0]], v[s_[2]]-v[s_[0]]); s_ = s_ if n@eq[:3] > 0 else s_[::-1]; F.append(list(s_)); q = v[s_]; u.append((q@np.linalg.svd(q-q.mean(0))[2][:2].T).tolist())
    return v@np.asarray(R).T+V(*o), np.array(f+F), np.array(u, float)
def blade(L=.66, w=.030, curve=.07, th=.007, tipk=.16, n=26, z0=.10, belly=.25):
    """ใบดาบคมเดียวโค้ง สันอยู่ -y คมอยู่ +y ชี้ +z"""
    P = []
    for i in range(n):
        t = i/(n-1); z = z0+t*L; y = -curve*t*t; ww = w*(1+belly*math.sin(t*2.7)); k = 1 if t < 1-tipk else math.sqrt(max(0, 1-((t-1+tipk)/tipk)**2)); top = ww*k; bk = -ww*.55
        top = bk+(top-bk)*(1 if t < 1-tipk else max(.02, k)); tt = th*(1-t*.45)*(1 if k > .3 else .6); P.append([(0, y+top, z), (tt*.5, y+bk*.1+top*.35, z), (tt*.55, y+bk*.8, z), (0, y+bk, z), (-tt*.55, y+bk*.8, z), (-tt*.5, y+bk*.1+top*.35, z)])
    P = np.array(P); uv = np.zeros(P.shape[:2]+(2,)); uv[..., 1] = P[..., 2]; uv[..., 0] = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P[n//3], axis=0), axis=1))]; return grid(P, uv, True, flip=True)
