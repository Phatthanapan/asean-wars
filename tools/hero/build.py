"""สร้างวีรบุรุษ: python build.py nare /tmp/hero        (ตัวคน)
              python build.py g_nare /tmp/hero        (องครักษ์)
              python build.py mt_ele /tmp/hero nare    (ช้างทรง ใช้สีของคนนั้น)"""
import sys, os, time, pickle; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'soldier')); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, bl, paint, hpaint; from core import *; from PIL import Image; import importlib.util as iu
_s = iu.spec_from_file_location('sbuild', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'soldier', 'build.py')); SB = iu.module_from_spec(_s); _s.loader.exec_module(SB)
SZ = int(os.environ.get('SZ', 2048)); T0 = time.time(); log = lambda *a: print(*a, round(time.time()-T0, 1), flush=True)
def person(n, out):
    import heroes, guards, kings; bl.reset(); c_ = f'{out}/{n}.man'
    if os.environ.get('REUSE') and os.path.exists(c_): d = pickle.load(open(c_, 'rb'))
    else: m = heroes.HERO[n](); d = dict(b=m.b, parts=m.parts, pal=m.pal, skin=getattr(m, 'skin', 'young_asian_male'), tone=getattr(m, 'tone', None)); pickle.dump(d, open(c_, 'wb'))
    if hasattr(heroes, 'PAL_'): d['pal'] = heroes.PAL_.get(n, d['pal'])
    b = d['b']; bv, bf, W = b['v'], b['f'], b['W']; P_ = {p['name']: p for p in d['parts']}; sh, jo = P_.get('shirt'), P_.get('jong'); do = [P_[k] for k in ('dou', 'collar') if k in P_]
    if sh and do: sh['v'] = SB.tuck(sh['v'], sh['f'], do, .006)[0]
    if sh and jo: jo['v'] = SB.tuck(jo['v'], jo['f'], [sh], .010)[0]
    bv, c = SB.tuck(bv, bf, [p for p in d['parts'] if p['name'] in ('shirt', 'jong', 'shoeR', 'shoeL')], .010); h = SB.spread(c.astype(float), bf, 2, 'minimum') > .5; cu = b['uv'].mean(1); mouth = ((cu[:, 0] > .75) & (cu[:, 1] < .145)) | ((cu[:, 0] < .16) & (cu[:, 1] > .54) & (cu[:, 1] < .64)); k = ~h[bf].all(1) & ~mouth; u = np.unique(bf[k]); mp = np.full(len(bv), -1); mp[u] = np.arange(len(u)); hd = W[u][:, BI['head']]; hn = W[u][:, [BI['haR'], BI['haL']]].sum(1)
    parts = [dict(name='body', v=bv[u], f=mp[bf[k]], uv=b['uv'][k], W=W[u], mat='skin', imp=1.15, lod=(4200, 1100, 340), keep=np.clip(hd*(bv[u][:, 2] > .04)+.3*hn, 0, 1))]+d['parts']
    parts[0]['eyes'] = [(np.array(c), r) for c, r in b['eyes'].values()]; ey = np.mean([c for c, _ in b['eyes'].values()], 0); q = bv[(np.abs(bv[:, 0]) < .006) & (bv[:, 1] < ey[1]-.045) & (bv[:, 1] > ey[1]-.085)]; i = q[:, 2].argmax(); parts[0]['lip'] = q[i]; q = bv[(np.abs(bv[:, 0]) < .006) & (bv[:, 1] < ey[1]-.055) & (bv[:, 1] > ey[1]-.085)]; parts[0]['lips'] = q[q[:, 2].argmax()]-np.array([0, .008, 0]) # lip = ใต้จมูก (หนวด) lips = กลางปาก
    for p in parts: p['ex'] = {'wpn': 4, 'off': 8, 'aux': 12}.get(BN[p['W'].sum(0).argmax()], 0)
    assemble(n, out, parts, dict(skin=d['skin'], pal=d['pal'], **({'tone': d['tone']} if d.get('tone') else {})), dict(J=b['J']), hw=lambda q: W[u][:, BI['head']][q].mean())
def mount(kind, out, pal):
    import heroes, mounts, kmounts; bl.reset(); c_ = f'{out}/{kind}.man'; n = f'{kind}_{pal}'
    if os.environ.get('REUSE') and os.path.exists(c_): parts = pickle.load(open(c_, 'rb'))
    else: parts = mounts.MOUNT[kind](); pickle.dump(parts, open(c_, 'wb'))
    for p in parts: p['em'] = mounts.PAL[pal].get('em')
    assemble(n, out, parts, dict(pal=mounts.PAL[pal]), dict(mount=kind), ao=.9)
def assemble(n, out, parts, man, meta, hw=None, ao=.35):
    for o in list(bl.bpy.data.objects): bl.bpy.data.objects.remove(o)
    off = 0; AV, AF, AU, PI = [], [], [], []
    for i, p in enumerate(parts):
        uv = p['uv'].astype(float).copy(); l = SB.islands(p['f'], uv); p['uv0'] = p['uv']
        if p.pop('suv', 0): pass
        for c in np.unique(l): q = l == c; ua = SB.area(np.pad(uv[q], ((0, 0), (0, 0), (0, 1)))).sum(); a3 = SB.area(p['v'][p['f'][q]]).sum(); s = math.sqrt(a3/ua) if ua > 1e-9 and a3 > 1e-9 else 0; hm = hw(p['f'][q]) if p['mat'] == 'skin' and hw else 0; uv[q] *= s*p['imp']*(1+.9*hm)
        AV.append(p['v']); AF.append(p['f']+off); AU.append(uv); PI.append(np.full(len(p['f']), i)); off += len(p['v'])
    v, f, uv, pi = np.concatenate(AV), np.concatenate(AF), np.concatenate(AU), np.concatenate(PI); isl = SB.islands(f, uv); log(n, len(f), 'faces', isl.max()+1, 'islands'); pc = f"{out}/{meta.get('mount', n)}.pack.npy"   # การจัดชิ้นลงแผ่นช้าที่สุด เก็บไว้ใช้ซ้ำเมื่อแก้แค่สี
    if os.environ.get('REUSE') and os.path.exists(pc): uv = np.load(pc)
    else: uv = paint.pack(uv, isl, G=256 if 'mount' in meta else 384); np.save(pc, uv)
    log('pack')
    va = v.copy(); o = 0
    for p in parts: L = len(p['v']); va[o:o+L] += V(p.get('ex', 0), 0, 0); o += L
    A_ = .22+.78*np.clip(bl.ao_bake(va, f, uv, SZ, 24, dist=ao), 0, 1); log('ao')
    F, BC = paint.raster(uv, None, SZ); M = F >= 0; fi = F[M]; w1, w2 = BC[M].T; w0 = 1-w1-w2; I = lambda A: A[fi, 0]*w0[:, None]+A[fi, 1]*w1[:, None]+A[fi, 2]*w2[:, None]
    N = np.concatenate([nrm(p['v'], p['f']) for p in parts]); P = I(v[f]); nh = unit(I(N[f])); U0 = np.concatenate([p['uv0'] for p in parts]); uv0 = I(U0); pid = pi[fi]; A = A_[M]; rgb = np.zeros((len(fi), 3)); ro = np.zeros(len(fi))
    X = v[f]; e1, e2 = X[:, 1]-X[:, 0], X[:, 2]-X[:, 0]; d1, d2 = U0[:, 1]-U0[:, 0], U0[:, 2]-U0[:, 0]; nf = np.cross(e1, e2); q2 = np.maximum((nf*nf).sum(1, keepdims=True), 1e-18); g1, g2 = np.cross(e2, nf)/q2, np.cross(nf, e1)/q2; GU = g1*d1[:, :1]+g2*d2[:, :1]; GV = g1*d1[:, 1:]+g2*d2[:, 1:]
    for i, p in enumerate(parts):
        q = pid == i
        if not q.any(): continue
        Q, e = P[q], 2e-4; nn = nh[q]
        if p['mat'] == 'wrap': A[q] = np.maximum(A[q], .72)   # ร่องผ้าโพกไม่ให้มืดเป็นรอยดำ
        def gr(h): return np.stack([(h(Q+np.eye(3)[j]*e)-h(Q-np.eye(3)[j]*e))/(2*e) for j in range(3)], 1)
        if p['mat'] in ('hide', 'earskin'): g = gr(lambda x: hpaint.hide_h(x, p))*.9
        else:
            u_ = uv0[q]; h0 = hpaint.height(p, Q, u_)
            if h0 is None: g = gr(lambda x: paint.height(p['mat'], x, p))
            elif p['mat'] in ('tunic', 'hjong'): g = gr(lambda x: hpaint.height(p, x, u_))
            else:
                k = hpaint.um(p); gu = (hpaint.height(p, Q, u_+np.array([e/k, 0]))-hpaint.height(p, Q, u_-np.array([e/k, 0])))/(2*e/k); gv = (hpaint.height(p, Q, u_+np.array([0, e/k]))-hpaint.height(p, Q, u_-np.array([0, e/k])))/(2*e/k); g = gu[:, None]*GU[fi[q]]+gv[:, None]*GV[fi[q]]
                if p['mat'] in ('yak', 'tassel', 'ivory', 'coat', 'mane'): g = gr(lambda x: hpaint.height(p, x, u_))
        g = np.clip(np.nan_to_num(g), -.8, .8); g -= nn*(nn*g).sum(1, keepdims=True); c = hpaint.color(p, Q, nn, A[q], uv0[q], man); rgb[q], ro[q] = c if c else paint.color(p['mat'], Q, nn, A[q], uv0[q], p, man); nh[q] = unit(nn-g); p['ro'] = float(np.mean(ro[q]))
    log('paint'); fo = 0; lods = []
    for p in parts: p['uv'] = uv[fo:fo+len(p['f'])]; fo += len(p['f'])
    for lv in range(3):
        R = []
        for p in parts:
            if not p['lod'][lv]: continue
            d = bl.decimate(p['v'], p['f'], p['uv'], p['lod'][lv], p.get('keep')); n_ = nrm(*d[:2]); j = cKDTree(p['v']).query(d[0])[1]
            if p['mat'] != 'steel': n_ = unit(nrm(p['v'], p['f'])[j]*.6+n_*.4)
            WW = SB.transfer(p['v'], p['W'], d[0]); mt = paint.ATT.get(p['mat'], (0, 0, 0)); fl, uu = d[1], d[2]
            if p.get('two'): fl = np.concatenate([fl, fl[:, ::-1]]); uu = np.concatenate([uu, uu[:, ::-1]])
            c = np.concatenate([fl.ravel()[:, None], np.round(uu.reshape(-1, 2)*65535)], 1).astype(np.int64)
            if p.get('two'): c = np.concatenate([c, np.repeat([0, 1], len(fl)//2)[:, None].repeat(3, 1).reshape(-1, 1)], 1)
            q, ix = np.unique(c, axis=0, return_inverse=True); ix = ix.ravel(); vi = q[:, 0]; sg = np.where(q[:, 3] == 1, -1, 1)[:, None] if p.get('two') else 1; R.append(dict(v=d[0][vi], n=n_[vi]*sg, uv=q[:, 1:3]/65535., W=WW[vi], f=ix.reshape(-1, 3), att=np.tile([mt[0], mt[1], mt[2]/2, p.get('ro', .8)], (len(vi), 1))))
        o = 0; fs = []
        for r in R: fs.append(r['f']+o); o += len(r['v'])
        lods.append({**{k: np.concatenate([r[k] for r in R]) for k in ('v', 'n', 'uv', 'W', 'att')}, 'f': np.concatenate(fs)}); log('lod', lv, len(lods[-1]['f']), len(lods[-1]['v']))
    L = lods[0]; F2, B2 = paint.raster(L['uv'][L['f']], None, SZ); ok = F2[M] >= 0; g = np.where(ok, F2[M], 0); a1, a2 = B2[M].T; a0 = 1-a1-a2; fn = L['f'][g]; nl = unit(L['n'][fn[:, 0]]*a0[:, None]+L['n'][fn[:, 1]]*a1[:, None]+L['n'][fn[:, 2]]*a2[:, None]); nl[(nl*nh).sum(1) < 0] *= -1
    e1, e2 = L['v'][fn[:, 1]]-L['v'][fn[:, 0]], L['v'][fn[:, 2]]-L['v'][fn[:, 0]]; d1, d2 = L['uv'][fn[:, 1]]-L['uv'][fn[:, 0]], L['uv'][fn[:, 2]]-L['uv'][fn[:, 0]]; D = d1[:, 0]*d2[:, 1]-d1[:, 1]*d2[:, 0]; s = np.sign(np.where(D == 0, 1, D))[:, None]; T = (e1*d2[:, 1:]-e2*d1[:, 1:])*s; Bt = (e2*d1[:, :1]-e1*d2[:, :1])*s; T = unit(T-nl*(T*nl).sum(1, keepdims=True)); Bt = unit(Bt-nl*(Bt*nl).sum(1, keepdims=True)); tn = np.stack([(nh*T).sum(1), (nh*Bt).sum(1)], 1); tn = np.where(ok[:, None], tn, 0); l = np.linalg.norm(tn, axis=1, keepdims=True); tn *= np.minimum(1, .80/np.maximum(l, 1e-6))
    col = np.zeros((SZ, SZ, 3)); col[M] = np.clip(rgb, 0, 1); nm = np.zeros((SZ, SZ, 3)); nm[M] = np.stack([tn[:, 0]*.5+.5, tn[:, 1]*.5+.5, np.clip(A, 0, 1)], 1)
    for a, k in ((col, 'c'), (nm, 'n')): Image.fromarray((np.clip(paint.dilate(a, M), 0, 1)*255).round().astype(np.uint8)[::-1]).save(f'{out}/{n}_{k}.png')
    pickle.dump(dict(lods=lods, **meta), open(f'{out}/{n}.pkl', 'wb')); log(n, 'done cover', round(M.mean(), 2))
if __name__ == '__main__':
    os.makedirs(sys.argv[2], exist_ok=True); mount(sys.argv[1], sys.argv[2], sys.argv[3]) if sys.argv[1].startswith('mt_') else person(sys.argv[1], sys.argv[2])
