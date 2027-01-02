"""แกนสร้างทหาร: ร่างกายจาก MakeHuman (CC0) ผ้าจำลองด้วย Blender แล้วอบเป็นเท็กซ์เจอร์
ข้อมูลร่างกายมาจากแพ็กเกจ PyPI anny (โฟลเดอร์ data/mpfb2, CC0) และผิวจาก npm ara3d-data (CC0)
ตั้งตัวแปร MH = .../anny/data/mpfb2  และ SKINS = .../ara3d-data/package/assets/textures"""
import numpy as np, gzip, json, os, math
from scipy.spatial import cKDTree
MH = os.environ.get('MH', '/tmp/dl/xanny/anny/data/mpfb2'); SKINS = os.environ.get('SKINS', '/tmp/dl/xn/ara3d-data/package/assets/textures')
V = lambda *a: np.array(a, float)
BN = ['hips', 'spine', 'chest', 'neck', 'head', 'clR', 'uaR', 'faR', 'haR', 'clL', 'uaL', 'faL', 'haL', 'thR', 'shR', 'ftR', 'thL', 'shL', 'ftL', 'wpn', 'off', 'aux']
BI = {n: i for i, n in enumerate(BN)}
PAR = [-1, 0, 1, 2, 3, 2, 5, 6, 7, 2, 9, 10, 11, 0, 13, 14, 0, 16, 17, 8, 12, 8]
def _map(n):
    s = 'L' if n.endswith('_l') else 'R'
    for k, b in dict(pelvis='hips', Root='hips', spine_01='spine', spine_02='spine', spine_03='chest', neck_01='neck', head='head').items():
        if n == k: return BI[b]
    return BI[{'clavicle': 'cl', 'upperarm': 'ua', 'lowerarm': 'fa', 'hand': 'ha', 'thigh': 'th', 'calf': 'sh', 'foot': 'ft', 'ball': 'ft'}.get(n.split('_')[0], 'ha') + s]
def nrm(v, f):
    n = np.zeros_like(v); q = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
    for i in range(3): np.add.at(n, f[:, i], q)
    return n / (np.linalg.norm(n, axis=1, keepdims=True) + 1e-12)
def unit(a): return a / (np.linalg.norm(a, axis=-1, keepdims=True) + 1e-12)
def axang(ax, a):
    x, y, z = unit(np.asarray(ax, float)); c, s = math.cos(a), math.sin(a); t = 1 - c
    return np.array([[t*x*x+c, t*x*y-s*z, t*x*z+s*y], [t*x*y+s*z, t*y*y+c, t*y*z-s*x], [t*x*z-s*y, t*y*z+s*x, t*z*z+c]])
sm = lambda a, b, x: (lambda t: t*t*(3-2*t))(np.clip((x-a)/(b-a), 0, 1))
def noise(p, f=1., seed=0, oc=4):
    """value noise 3 มิติ 0..1"""
    r = np.random.default_rng(seed); L = r.random((32, 32, 32)); o = 0; a = 1; t = 0
    for _ in range(oc):
        q = p*f+seed*7.3; i = np.floor(q).astype(int); k = q-i; k = k*k*(3-2*k); s = 0
        for dx in (0, 1):
            for dy in (0, 1):
                for dz in (0, 1): s = s+L[(i[..., 0]+dx) % 32, (i[..., 1]+dy) % 32, (i[..., 2]+dz) % 32]*(k[..., 0] if dx else 1-k[..., 0])*(k[..., 1] if dy else 1-k[..., 1])*(k[..., 2] if dz else 1-k[..., 2])
        o = o+s*a; t += a; a *= .5; f *= 2.03
    return o/t
_obj = None
def _load():
    global _obj
    if _obj is None:
        v, vt, F, g = [], [], {}, ''
        for l in open(MH+'/3dobjs/base.obj'):
            p = l.split()
            if not p: continue
            if p[0] == 'v': v.append([float(x) for x in p[1:4]])
            elif p[0] == 'vt': vt.append([float(x) for x in p[1:3]])
            elif p[0] == 'g': g = p[1]
            elif p[0] == 'f': F.setdefault(g, []).append([[int(x) - 1 for x in q.split('/')[:2]] for q in p[1:]])
        W = np.zeros((len(v), len(BN))); J = json.load(open(MH+'/rigs/standard/weights.game_engine.json'))['weights']
        for b, l in J.items():
            for i, w in l: W[i, _map(b)] += w
        FW = {b: l for b, l in J.items() if any(k in b for k in ('index', 'middle', 'ring', 'pinky', 'thumb'))}
        _obj = np.array(v), np.array(vt), F, W/np.maximum(W.sum(1, keepdims=True), 1e-6), json.load(open(MH+'/rigs/standard/rig.game_engine.json')), FW
    return _obj
def target(v, name, w):
    if not w: return
    with gzip.open(f'{MH}/targets/{name}.target.gz', 'rt') as f:
        for l in f:
            p = l.split()
            if len(p) == 4 and p[0] != '#': v[int(p[0])] += w*np.array([float(x) for x in p[1:]])
def body(muscle=.7, weight=.42, age=.15, ideal=.6, H=1.70, face={}, grip=(1, 1), race={'asian': 1}, sex='male'):
    """คืนร่างกาย ท่ากางแขน A-pose แกน y ขึ้น หันหน้า +z หน่วยเมตร"""
    b0, vt, F, W, rig, FW = _load(); v = b0.copy(); M = {'max': np.clip(muscle*2-1, 0, 1), 'min': np.clip(1-muscle*2, 0, 1)}; M['average'] = 1-M['max']-M['min']
    G = {'max': np.clip(weight*2-1, 0, 1), 'min': np.clip(1-weight*2, 0, 1)}; G['average'] = 1-G['max']-G['min']
    for ag, aw in (('young', 1-age), ('old', age)):
        for r_, rw in race.items(): target(v, f'macrodetails/{r_}-{sex}-{ag}', aw*rw)
        for m, mw in M.items():
            for g, gw in G.items():
                target(v, f'macrodetails/universal-{sex}-{ag}-{m}muscle-{g}weight', aw*mw*gw)
                if ag == 'young': target(v, f'macrodetails/proportions/{sex}-young-{m}muscle-{g}weight-idealproportions', ideal*mw*gw)
    for k, w in face.items(): target(v, k, w)
    bf = F['body']; used = np.unique([c[0] for q in bf for c in q]); J = {}
    def joint(d):
        return v[d['vertex_indices']].mean(0) if 'vertex_indices' in d else v[list(d['vertex_indices'])].mean(0)
    lo, hi = v[used, 1].min(), v[used, 1].max(); s = H/(hi-lo)
    def strat(d):
        if d.get('strategy') == 'CUBE': return v[[c[0] for q in F[d['cube_name']] for c in q]].mean(0)
        if d.get('strategy') == 'VERTEX': return v[d['vertex_index']]
        if d.get('strategy') == 'MEAN': return v[d['vertex_indices']].mean(0)
        raise KeyError(str(d))
    R = rig.get('bones', rig); J = {b: (strat(q['head']), strat(q['tail'])) for b, q in R.items()}
    # กำนิ้วให้จับอาวุธ
    for sd, gr in (('r', grip[0]), ('l', grip[1])):
        if not gr: continue
        side = -1 if sd == 'r' else 1; hd = J['hand_'+sd][0]; kn = [J[f'{k}_01_{sd}'][0] for k in ('index', 'pinky')]; fw = unit(np.mean(kn, 0)-hd); ac = unit(kn[0]-kn[1]); 
        for fg in ('index', 'middle', 'ring', 'pinky', 'thumb'):
            Rm, T = np.eye(3), np.zeros(3); prev = None
            for j in (1, 2, 3):
                b = f'{fg}_0{j}_{sd}'; h, t = J[b]; d = unit(t-h)
                if fg == 'thumb': ax = side*unit(fw*.95+ac*.35); an = (.25, .55, .75)[j-1]*gr
                else: ax = -side*unit(ac-d*(ac@d)); an = (1.15, 1.45, .95)[j-1]*gr
                Q = axang(ax, an); R2 = Rm@Q; T2 = Rm@(h-Q@h)+T; Rm, T = R2, T2; J[b] = J[b]+((Rm, T),)
        vv = v.copy(); dl = np.zeros_like(v)
        for b in [k for k in FW if k.endswith('_'+sd)]:
            Rm, T = J[b][2]
            for i, w in FW[b]: dl[i] += w*(Rm@vv[i]+T-vv[i])
        v = vv+dl
        for b in [k for k in FW if k.endswith('_'+sd)]: Rm, T = J[b][2]; J[b] = (Rm@J[b][0]+T, Rm@J[b][1]+T)
    c = V(v[used, 0].mean(), lo, J['pelvis'][0][2]); X = lambda p: (p-c)*s
    f, uv = [], []
    for q in bf:
        for k in range(1, len(q)-1): t = [q[0], q[k], q[k+1]]; f.append([a[0] for a in t]); uv.append([vt[a[1]] for a in t])
    f = np.array(f); uv = np.array(uv); m = np.full(len(v), -1); m[used] = np.arange(len(used)); eyes = {}
    for g in ('helper-r-eye', 'helper-l-eye'):
        u = np.unique([a[0] for q in F[g] for a in q]); eyes[g] = X(v[u]).mean(0), np.ptp(X(v[u]), axis=0).max()/2
    Jp = {b: tuple(X(p) for p in J[b][:2]) for b in J}; B = {}
    hnd = lambda s_: np.mean([Jp[f'{k}_02_{s_}'][0] for k in ('index', 'middle', 'ring', 'pinky')]+[Jp[f'{k}_01_{s_}'][0] for k in ('index', 'middle', 'ring', 'pinky')]+[Jp[f'{k}_03_{s_}'][1] for k in ('index', 'middle', 'ring', 'pinky')], 0)
    P = dict(hips='pelvis', spine='spine_01', chest='spine_03', neck='neck_01', head='head'); 
    for n in BN[:5]: B[n] = Jp[P[n]][0]
    for s_, S in (('r', 'R'), ('l', 'L')):
        for a, b in dict(cl='clavicle', ua='upperarm', fa='lowerarm', ha='hand', th='thigh', sh='calf', ft='foot').items(): B[a+S] = Jp[f'{b}_{s_}'][0]
        B['wpn' if S == 'R' else 'off'] = hnd(s_); k = Jp[f'index_01_{s_}'][0], Jp[f'pinky_01_{s_}'][0]; B['across'+S] = unit(k[0]-k[1]); B['fwd'+S] = unit((k[0]+k[1])/2-B['ha'+S]); B['toe'+S] = Jp['ball_'+s_][1]
    return dict(v=X(v[used]), f=m[f], uv=uv, W=W[used], J=B, eyes=eyes)
