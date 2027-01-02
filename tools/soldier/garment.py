"""เสื้อผ้า: ผิวที่เผื่อห่างจากร่างกาย แล้วปล่อยผ้าจริงให้ยับ"""
import numpy as np, math
from core import *
from skimage.measure import marching_cubes
import bl
class Body:
    def __init__(s, b):
        s.b = b; v, f = b['v'], b['f']; s.n = nrm(v, f); c = v[f]; cn = s.n[f]; cw = b['W'][f]
        L = [(1/3, 1/3), (.6, .2), (.2, .6), (.2, .2)]; s.P = np.concatenate([v]+[c[:, 0]*(1-a-d)+c[:, 1]*a+c[:, 2]*d for a, d in L]); s.N = unit(np.concatenate([s.n]+[cn[:, 0]*(1-a-d)+cn[:, 1]*a+cn[:, 2]*d for a, d in L])); s.W = np.concatenate([b['W']]+[cw[:, 0]*(1-a-d)+cw[:, 1]*a+cw[:, 2]*d for a, d in L]); s.t = cKDTree(s.P)
    def sd(s, p):
        d, i = s.t.query(p, k=4); q = p[:, None]-s.P[i]; sg = (q*s.N[i]).sum(-1); w = 1/(d+1e-4)**2; w /= w.sum(1, keepdims=True); sg = (sg*w).sum(1); far = d[:, 0] > .02; return np.where(far, d[:, 0]*np.sign(sg), sg)
    def wt(s, p, k=12):
        d, i = s.t.query(p, k=k); w = 1/(d+.004)**2; w /= w.sum(1, keepdims=True); return (s.W[i]*w[..., None]).sum(1)
def shell(B, lo, hi, off, keep, res=.012, smooth=6):
    ax = [np.arange(lo[i], hi[i], res) for i in range(3)]; G = np.stack(np.meshgrid(*ax, indexing='ij'), -1); P = G.reshape(-1, 3); vol = (B.sd(P)-off(P)).reshape(G.shape[:3])
    v, f, _, _ = marching_cubes(vol, 0, spacing=(res,)*3); v = v+np.array(lo)
    if np.einsum('ij,ij->i', np.cross(v[f[:, 1]]-v[f[:, 0]], v[f[:, 2]]-v[f[:, 0]]), v[f[:, 0]]-v.mean(0)).sum() < 0: f = f[:, ::-1]
    v = lap(v, f, smooth); k = keep(v); f = f[k[f].all(1)]; f = biggest(f, len(v)); v, f = compact(v, f); return hemfix(v, f), f
def border(f):
    e = np.sort(np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), 1); u, c = np.unique(e, axis=0, return_counts=True); return u[c == 1]
def hemfix(v, f, n=14):
    '''รีดริมผ้าที่ตัดจากตารางให้เรียบ'''
    from scipy.sparse import coo_matrix
    e = border(f); A = coo_matrix((np.ones(len(e)*2), (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), (len(v),)*2).tocsr(); d = np.asarray(A.sum(1)).ravel(); b = d > 0; v = v.copy()
    for _ in range(n): u = (A@v)/np.maximum(d, 1)[:, None]; v[b] += .6*(u-v)[b]
    fix = b; return lap(v, f, 4, fix)
def lap(v, f, n, fix=None):
    from scipy.sparse import coo_matrix
    e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); e = np.concatenate([e, e[:, ::-1]]); A = coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (len(v),)*2).tocsr(); A.data[:] = 1; d = np.asarray(A.sum(1)).ravel()+1e-9
    for i in range(n): u = (A@v)/d[:, None]; v = np.where((d > 1)[:, None] if fix is None else ((d > 1) & ~fix)[:, None], v+(u-v)*(.55 if i % 2 == 0 else -.57 if v.shape[1] == 3 else .55), v)
    return v
def smw(W, f, n):
    from scipy.sparse import coo_matrix
    e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); e = np.concatenate([e, e[:, ::-1]]); A = coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (len(W),)*2).tocsr(); d = np.asarray(A.sum(1)).ravel()+1e-9
    for _ in range(n): W = .5*W+.5*(A@W)/d[:, None]
    return W/W.sum(1, keepdims=True)
def biggest(f, n):
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    _, l = connected_components(coo_matrix((np.ones(len(f)*2), (np.r_[f[:, 0], f[:, 1]], np.r_[f[:, 1], f[:, 2]])), (n, n))); c = np.bincount(l[f[:, 0]]); return f[l[f[:, 0]] == c.argmax()]
def compact(v, f): u = np.unique(f); m = np.full(len(v), -1); m[u] = np.arange(len(u)); return v[u], m[f]
def tidy(f, c, n=.04):
    '''ชิ้นผ้าเล็กๆ ที่หลงอยู่กลางชิ้นใหญ่ ให้รวมกับชิ้นรอบข้าง ไม่งั้นตอนลดเหลี่ยมจะเกิดจุดดำ'''
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    c = c.copy(); N = len(f); e = np.sort(np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), 1); fi = np.tile(np.arange(N), 3); o = np.lexsort((e[:, 1], e[:, 0])); e, fi = e[o], fi[o]; q = np.where((e[1:] == e[:-1]).all(1))[0]; a, b = fi[q], fi[q+1]
    for _ in range(3):
        s = c[a] == c[b]; _, l = connected_components(coo_matrix((np.ones(s.sum()), (a[s], b[s])), (N, N))); z = np.bincount(l); sm_ = z[l] < n*N
        if not sm_.any(): break
        c[sm_] = 1-c[sm_]
    return c
def frontback(v, f, extra=None):
    """แบ่งหน้าผ้าเป็นชิ้นหน้าและหลัง เหมือนตัดเย็บจริง"""
    n = nrm(v, f); n = lap(n, f, 24); c = tidy(f, (n[f][:, :, 2].mean(1) > 0).astype(int)); return c if extra is None else c+2*extra
def crumpled(v, f):
    '''สัดส่วนรอยพับหักเกิน 70 องศา ผ้าปกติไม่เกิน .018 ผ้าที่จำลองพังราว .034'''
    f = np.asarray(f); n = unit(np.cross(v[f[:, 1]]-v[f[:, 0]], v[f[:, 2]]-v[f[:, 0]])); e = np.sort(np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), 1); fi = np.tile(np.arange(len(f)), 3); o = np.lexsort((e[:, 1], e[:, 0])); e, fi = e[o], fi[o]; q = np.where((e[1:] == e[:-1]).all(1))[0]; return ((n[fi[q]]*n[fi[q+1]]).sum(1) < .3).mean()
def sew(B, body_ob, v, f, pin, cls, lv=1, over=None, **k):
    r = sew1(B, body_ob, v, f, pin, cls, lv, over, **k); c = crumpled(r[0], r[1])
    if c > .022: r = sew1(B, body_ob, v, f, pin, cls, lv, over, **{**k, 'self_col': False, 'grow': k.get('grow', .08)*.5}); print('ผ้ายับเกิน ทำใหม่', c, crumpled(r[0], r[1]))
    if np.ptp(r[0], axis=0).max() > np.ptp(v, axis=0).max()+.5 or crumpled(r[0], r[1]) > .03: raise RuntimeError('ผ้าจำลองพัง')
    return r
def sew1(B, body_ob, v, f, pin, cls, lv=1, over=None, **k):
    o = bl.mesh('cl', v, f); bl.unwrap(o, cls); import bpy; col = [body_ob]+([bl.mesh('under', *over)] if over else []); r = bl.cloth(o, col, pin, **k)
    if over: bpy.data.objects.remove(col[1])
    bpy.data.objects.remove(o); sd = B.sd(r[0]); n = np.minimum(sd, 0); v2 = r[0]+B.N[B.t.query(r[0])[1]]*np.clip(.004-sd, 0, .03)[:, None]
    if over:
        n = nrm(*over); t = cKDTree(over[0]); d, i = t.query(v2, k=6); h = ((v2[:, None]-over[0][i])*n[i]).sum(-1).mean(1); q = np.where(d[:, 0] < .05, np.clip(.011-h, 0, .06), 0); v2 = v2+unit(n[i].mean(1))*q[:, None]
    return bl.subdiv(v2, r[1], r[2], lv)
