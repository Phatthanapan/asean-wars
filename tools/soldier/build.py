"""สร้างทหารหนึ่งแบบ: python build.py ay_sword /tmp/out   ได้ .npz กับ .png"""
import sys, os, time, pickle, types; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, men, bl, paint; from core import *; from PIL import Image
from garment import smw
SZ = 1024
def islands(f, uv):
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    k = np.concatenate([f.ravel()[:, None], np.round(uv.reshape(-1, 2)*1e5)], 1).astype(np.int64); u, i = np.unique(k, axis=0, return_inverse=True); i = i.reshape(-1, 3); _, l = connected_components(coo_matrix((np.ones(len(i)*2), (np.r_[i[:, 0], i[:, 1]], np.r_[i[:, 1], i[:, 2]])), (len(u),)*2)); return l[i[:, 0]]
def area(a): return .5*np.linalg.norm(np.cross(a[:, 1]-a[:, 0], a[:, 2]-a[:, 0]), axis=1)
def transfer(src, W, v): d, i = cKDTree(src).query(v, k=3); w = 1/(d+1e-5); w /= w.sum(1, keepdims=True); return (W[i]*w[..., None]).sum(1)
def covered(v, f, outer, back=.015, far=.07):
    '''จุดไหนมีผ้าชั้นนอกทับอยู่ ดูโดยยิงเส้นออกตามแนวผิว (ใบหน้าและคอไม่มีผ้าทับ จึงไม่ถูกซ่อน)'''
    from mathutils.bvhtree import BVHTree; N = nrm(v, f); c = np.zeros(len(v), bool)
    for g in outer: t = BVHTree.FromPolygons(g['v'].tolist(), g['f'].tolist()); c |= np.array([t.ray_cast(a, b, back+far)[0] is not None for a, b in zip((v-N*back).tolist(), N.tolist())])
    for g in outer:   # ซอกรักแร้: แนวผิวชี้ออกช่องแขน เส้นยิงจึงพลาดผ้า ใช้ระยะถึงกลางผืนผ้าแทน
        if g.get('name') != 'shirt': continue
        e = np.sort(np.concatenate([g['f'][:, [0, 1]], g['f'][:, [1, 2]], g['f'][:, [2, 0]]]), 1); q, k = np.unique(e, axis=0, return_counts=True); rim = np.unique(q[k == 1])
        if len(rim) < 3: continue
        d, j = cKDTree(g['v']).query(v); dr = cKDTree(g['v'][rim]).query(v)[0]; c |= (d < .05) & (dr > d+.028)
    return c, N
def spread(x, f, n, op):
    e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); e = np.r_[e, e[:, ::-1]]
    for _ in range(n): y = x.copy(); getattr(np, op).at(y, e[:, 0], x[e[:, 1]]); x = y
    return x
def drop_small(f, k, n=300):
    '''ทิ้งเศษผิวที่เหลือเป็นเกาะเล็กใต้ผ้า ซึ่งจะโผล่ทะลุเสื้อตอนขยับ'''
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    q = f[k]; N = f.max()+1; _, l = connected_components(coo_matrix((np.ones(len(q)*2), (np.r_[q[:, 0], q[:, 1]], np.r_[q[:, 1], q[:, 2]])), (N, N))); c = np.bincount(l[q[:, 0]]); k = k.copy(); k[np.where(k)[0][c[l[q[:, 0]]] < n]] = False; return k
def tuck(v, f, outer, d):
    '''ดันชั้นในที่ถูกทับให้จมลง ไม่ให้ทะลุผ้าชั้นนอกตอนขยับ'''
    c, N = covered(v, f, outer); k = spread(c.astype(float), f, 1, 'minimum'); return v-N*(d*k+d*2.0*spread(k, f, 1, 'minimum'))[:, None], c
def build(n, out):
    t = time.time(); bl.reset(); c_ = f'{out}/{n}.man'   # REUSE=1 ข้ามการจำลองผ้า ใช้ตอนแก้สีอย่างเดียว
    if os.environ.get('REUSE') and os.path.exists(c_): 
        m = pickle.load(open(c_, 'rb'))
        for p in m.parts:   # ไฟล์เก่าที่ลูกตาหันกลับด้าน
            if p['name'] == 'eye' and nrm(p['v'], p['f'])[:, 2].mean() < 0: p['f'], p['uv'] = p['f'][:, ::-1], p['uv'][:, ::-1]
    else:
        q = men.MEN[n](); m = types.SimpleNamespace(b=q.b, parts=q.parts, armoured=getattr(q, 'armoured', 0), skin=getattr(q, 'skin', 'young_asian_male'), string=getattr(q, 'string', None), tat=getattr(q, 'tat', 0), dark=getattr(q, 'dark', 1), tone=getattr(q, 'tone', None), hose=getattr(q, 'hose', None)); pickle.dump(m, open(c_, 'wb'))
    b = m.b; bv, bf, W = b['v'], b['f'], b['W']; man = dict(eyes=[(np.array(c, float), float(r)) for c, r in b['eyes'].values()], dark=getattr(m, 'dark', 1), tat=getattr(m, 'tat', 0), arm=getattr(m, 'armoured', 0), skin=getattr(m, 'skin', 'young_asian_male'), tone=getattr(m, 'tone', None), hose=getattr(m, 'hose', None), beard=any(p['name'] == 'beard' and len(p['f']) > 2500 for p in m.parts))
    P_ = {p['name']: p for p in m.parts}; sh, jo, do, sk = (P_.get(k) for k in ('shirt', 'jong', 'dou', 'skirt'))
    if sh and do: sh['v'] = tuck(sh['v'], sh['f'], [do], .006)[0]
    if sh and sk: sh['v'] = tuck(sh['v'], sh['f'], [sk], .008)[0]
    for g in (sh, sk):   # ผ้านุ่งใต้เสื้อคลุม: ส่วนที่ลึกเกินชายลงไปไม่มีวันเห็น ตัดทิ้งไม่ให้ทะลุตอนเดิน
        if not g: continue
        jo['v'], c = tuck(jo['v'], jo['f'], [g], .010)
        if g.get('hem'): k = ~((c & (jo['v'][:, 1] > g['hem']+.055))[jo['f']].all(1)); jo['f'], jo['uv'] = jo['f'][k], jo['uv'][k]
    for p in m.parts:   # ชายผ้าคาดเอวขยับตามขาข้างเดียวทั้งผืน ไม่ถูกขาสองข้างดึงจนฉีกเป็นสามเหลี่ยม
        if not p['name'].startswith('sashtail'): continue
        q = p['v'].copy(); cx = q[:, 0].mean(); q[:, 0] = cx; tt = p['W'][:, BI['thL']]+p['W'][:, BI['thR']]; k_ = float(np.clip((cx+.05)/.10, 0, 1)); w = np.zeros_like(p['W']); w[:, 0] = 1-tt; w[:, BI['thL']] = tt*k_; w[:, BI['thR']] = tt*(1-k_); o = sk or sh
        if o: dd, j = cKDTree(o['v']).query(q); u = np.clip((.34-dd)/.12, 0, 1)[:, None]; w = w*(1-u)+o['W'][j]*u
        p['W'] = w
    HD = [p for p in m.parts if p['name'] in ('hat', 'turban', 'turbancap', 'hatgold', 'hatband', 'helm', 'crown')]; AR = [p for p in m.parts if p['name'].startswith('ring')]
    if HD and 'hair' in P_: P_['hair']['v'] = tuck(P_['hair']['v'], P_['hair']['f'], HD, .008)[0]
    if HD+AR: bv = tuck(bv, bf, HD+AR, .007)[0]
    bv, c = tuck(bv, bf, [p for p in (sh, jo, sk, *(P_.get('boot'+k) for k in 'RL')) if p], .013); h = spread(c.astype(float), bf, 2, 'minimum') > .5
    if sh and hasattr(m, 'tone') and m.tone: # ผิวใต้เสื้อห่างจากชายผ้า ซ่อนให้หมด
        from garment import border; be = sh['v'][np.unique(border(sh['f']))]; nb = np.hypot(be[:, 0], be[:, 2]) < .17; nb &= be[:, 1] > m.b['J']['uaL'][1]-.03; h |= (cKDTree(sh['v']).query(bv)[0] < .075) & (cKDTree(be[nb]).query(bv)[0] > .005) & (cKDTree(be[~nb]).query(bv)[0] > .07) & (np.hypot(bv[:, 0]*.9, bv[:, 2]-.01) > .086)
    cu = b['uv'].mean(1); mouth = ((cu[:, 0] > .75) & (cu[:, 1] < .145)) | ((cu[:, 0] < .16) & (cu[:, 1] > .54) & (cu[:, 1] < .64)); k = ~h[bf].all(1) & ~mouth; k = drop_small(bf, k); u = np.unique(bf[k]); mp = np.full(len(bv), -1); mp[u] = np.arange(len(u)); hd = W[u][:, BI['head']]; hn = W[u][:, [BI['haR'], BI['haL']]].sum(1)
    parts = [dict(name='body', v=bv[u], f=mp[bf[k]], uv=b['uv'][k], W=W[u], mat='skin', imp=1., lod=(2700, 820, 300), keep=np.clip(hd*(bv[u][:, 2] > .04)+.2*hn, 0, 1))]+m.parts
    for o in list(bl.bpy.data.objects): bl.bpy.data.objects.remove(o)
    # คลี่ทุกชิ้นลงแผ่นเดียว ให้เนื้อที่ตามขนาดจริงคูณความสำคัญ
    off = 0; AV, AF, AU, PI = [], [], [], []
    for i, p in enumerate(parts):
        uv = p['uv'].astype(float).copy(); l = islands(p['f'], uv); p['uv0'] = p['uv']
        for c in np.unique(l): q = l == c; ua = area(np.pad(uv[q], ((0, 0), (0, 0), (0, 1)))).sum(); a3 = area(p['v'][p['f'][q]]).sum(); s = math.sqrt(a3/ua) if ua > 1e-9 and a3 > 1e-9 else 0; s = min(s, .03/max(np.ptp(uv[q].reshape(-1, 2), axis=0).max(), 1e-9)) if a3 < 2e-5 else s; hm = W[u][:, BI['head']][p['f'][q]].mean() if p['mat'] == 'skin' else 0; uv[q] *= s*p['imp']*(1+.75*hm)
        AV.append(p['v']); AF.append(p['f']+off); AU.append(uv); PI.append(np.full(len(p['f']), i)); off += len(p['v'])
    v, f, uv, pi = np.concatenate(AV), np.concatenate(AF), np.concatenate(AU), np.concatenate(PI); isl = islands(f, uv); uv = paint.pack(uv, isl); print(n, 'pack', round(time.time()-t, 1), len(f), flush=True)
    # เงาอับ: แยกอาวุธออกจากตัว
    va = v.copy(); o = 0
    for i, p in enumerate(parts):
        bn = BN[p['W'].sum(0).argmax()]; L = len(p['v'])
        if bn in ('wpn', 'off', 'aux'): va[o:o+L] += V({'wpn': 4, 'off': 8, 'aux': 12}[bn], 1, 0)
        elif p['name'] in ('sashtail', 'sashtail2', 'strap', 'tasset', 'belt', 'quiver'): va[o:o+L] += V(-4-i, 0, 0)   # ชิ้นที่ขยับได้ ไม่ทิ้งเงาค้างบนผ้า
        o += L
    ao = .22+.78*np.clip(bl.ao_bake(va, f, uv, SZ, 40), 0, 1); print('ao', round(time.time()-t, 1), flush=True)
    F, BC = paint.raster(uv, None, SZ); M = F >= 0; fi = F[M]; w1, w2 = BC[M].T; w0 = 1-w1-w2; I = lambda A: A[fi, 0]*w0[:, None]+A[fi, 1]*w1[:, None]+A[fi, 2]*w2[:, None]
    N = np.concatenate([nrm(p['v'], p['f']) for p in parts]); P = I(v[f]); nh = unit(I(N[f])); uv0 = I(np.concatenate([p['uv0'] for p in parts])); pid = pi[fi]; A = ao[M]; rgb = np.zeros((len(fi), 3)); ro = np.zeros(len(fi)); 
    for i, p in enumerate(parts):
        q = pid == i
        if not q.any(): continue
        Q, e = P[q], 2e-4; g = np.stack([(paint.height(p['mat'], Q+np.eye(3)[j]*e, p)-paint.height(p['mat'], Q-np.eye(3)[j]*e, p))/(2*e) for j in range(3)], 1); g = np.clip(g, -.7, .7); nn = nh[q]; g -= nn*(nn*g).sum(1, keepdims=True); rgb[q], ro[q] = paint.color(p['mat'], Q, nn, A[q], uv0[q], p, man); nh[q] = unit(nn-g)
        p['ro'] = float(ro[q].mean())
    # โมเดลเบา 3 ระดับ
    lods = []; o = 0; fo = 0
    for i, p in enumerate(parts): p['uv'] = uv[fo:fo+len(p['f'])]; fo += len(p['f'])
    for lv in range(3):
        R = []
        for p in parts:
            if not p['lod'][lv]: continue
            d = bl.decimate(p['v'], p['f'], p['uv'], p['lod'][lv], p.get('keep')); fx = (np.cross(d[0][d[1][:, 1]]-d[0][d[1][:, 0]], d[0][d[1][:, 2]]-d[0][d[1][:, 0]])*nrm(p['v'], p['f'])[cKDTree(p['v']).query(d[0][d[1]].mean(1))[1]]).sum(1) < 0 if p['name'] in ('shirt', 'jong', 'skirt') else np.zeros(len(d[1]), bool); d[1][fx] = d[1][fx][:, ::-1]; d[2][fx] = d[2][fx][:, ::-1]; n_ = nrm(*d[:2])
            if p['mat'] not in ('steel',): j = cKDTree(p['v']).query(d[0])[1]; n_ = unit(nrm(p['v'], p['f'])[j]*.5+n_*.5) if lv else n_
            WW = transfer(p['v'], p['W'], d[0]); mt = p.get('att') or paint.ATT.get(p['mat'], (0, 0, 0)); fl = d[1]; uu = d[2]
            if p.get('two') : fl = np.concatenate([fl, fl[:, ::-1]]); uu = np.concatenate([uu, uu[:, ::-1]])
            # แตกจุดตามตะเข็บ UV
            c = np.concatenate([fl.ravel()[:, None], np.round(uu.reshape(-1, 2)*65535)], 1).astype(np.int64)
            if p.get('two'): c = np.concatenate([c, np.repeat([0, 1], len(fl)//2)[:, None].repeat(3, 1).reshape(-1, 1)], 1)
            q, ix = np.unique(c, axis=0, return_inverse=True); vi = q[:, 0]; sg = np.where(q[:, 3] == 1, -1, 1)[:, None] if p.get('two') else 1
            R.append(dict(v=d[0][vi], n=n_[vi]*sg, uv=q[:, 1:3]/65535., W=WW[vi], f=ix.reshape(-1, 3), att=np.tile([mt[0], mt[1], mt[2]/2, p.get('ro', .8)], (len(vi), 1))))
        o = 0; fs = []
        for r in R: fs.append(r['f']+o); o += len(r['v'])
        lods.append({**{k: np.concatenate([r[k] for r in R]) for k in ('v', 'n', 'uv', 'W', 'att')}, 'f': np.concatenate(fs)}); print('lod', lv, len(lods[-1]['f']), len(lods[-1]['v']), flush=True)
    # normal map เทียบกับผิวของโมเดลระดับละเอียด
    L = lods[0]; F2, B2 = paint.raster(L['uv'][L['f']], None, SZ); ok = F2[M] >= 0; g = np.where(ok, F2[M], 0); a1, a2 = B2[M].T; a0 = 1-a1-a2; fn = L['f'][g]; nl = unit(L['n'][fn[:, 0]]*a0[:, None]+L['n'][fn[:, 1]]*a1[:, None]+L['n'][fn[:, 2]]*a2[:, None]); flip = (nl*nh).sum(1) < 0; nl[flip] *= -1
    e1, e2 = L['v'][fn[:, 1]]-L['v'][fn[:, 0]], L['v'][fn[:, 2]]-L['v'][fn[:, 0]]; d1, d2 = L['uv'][fn[:, 1]]-L['uv'][fn[:, 0]], L['uv'][fn[:, 2]]-L['uv'][fn[:, 0]]; D = d1[:, 0]*d2[:, 1]-d1[:, 1]*d2[:, 0]; s = np.sign(np.where(D == 0, 1, D))[:, None]; T = (e1*d2[:, 1:]-e2*d1[:, 1:])*s; Bt = (e2*d1[:, :1]-e1*d2[:, :1])*s; T = unit(T-nl*(T*nl).sum(1, keepdims=True)); Bt = unit(Bt-nl*(Bt*nl).sum(1, keepdims=True)); tn = np.stack([(nh*T).sum(1), (nh*Bt).sum(1)], 1); tn = np.where(ok[:, None], tn, 0); l = np.linalg.norm(tn, axis=1, keepdims=True); tn *= np.minimum(1, .80/np.maximum(l, 1e-6))
    col = np.zeros((SZ, SZ, 3)); col[M] = np.clip(rgb, 0, 1); nm = np.zeros((SZ, SZ, 3)); nm[M] = np.stack([tn[:, 0]*.5+.5, tn[:, 1]*.5+.5, np.clip(A, 0, 1)], 1)
    sv = lambda a, k: Image.fromarray((np.clip(paint.dilate(a, M), 0, 1)*255).round().astype(np.uint8)[::-1]).save(f'{out}/{n}_{k}.png')
    sv(col, 'c'); sv(nm, 'n'); pickle.dump(dict(lods=lods, J=b['J'], string=getattr(m, 'string', None)), open(f'{out}/{n}.pkl', 'wb')); print(n, 'done', round(time.time()-t, 1), 'cover', M.mean())
if __name__ == '__main__': os.makedirs(sys.argv[2], exist_ok=True); build(sys.argv[1], sys.argv[2])
