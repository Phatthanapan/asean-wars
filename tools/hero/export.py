"""รวมวีรบุรุษหนึ่งคนเป็นไฟล์ของเกม: python export.py /tmp/hero ../../site/assets nare mt_ele"""
import sys, os, json, base64, pickle; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'soldier')); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, anim; from core import *; from PIL import Image
K = .6   # ย่อพาหนะตอนเก็บ เพราะพิกัด 16 บิตเก็บได้ไม่เกิน 4 เมตร แล้วขยายคืนด้วยกระดูก
def main(src, dst, h, mt, set_='neck'):
    import mounts, pose, guards, kings, kmounts; lo, hi = bytearray(), bytearray(); ML, MH_ = {}, {}
    def put(b, a):
        while len(b) % 4: b.append(0)
        o = len(b); b.extend(a.tobytes()); return o
    for n, f in ((f'hm_{h}', f'{mt}_{h}'), (f'h_{h}', h), (f'hg_{h}', f'g_{h}')):
        d = pickle.load(open(f'{src}/{f}.pkl', 'rb')); k = K if 'mount' in d else 1
        if 'mount' in d: S = mounts.ANIM[mt]; A = anim.flipq(np.array([[[np.r_[anim.quat(R), T, 1/K] for R, T in S(c, t/24 if c < 3 else t/23)] for t in range(24)] for c in range(4)])); ML[n] = dict(bone=mounts.SEAT[mt])
        elif n[:2] == 'hg': A = anim.bake(d['J'], guards.KIND[f], d.get('string')); ML[n] = {}
        else: A = pose.bake(d['J'], mounts.POSE[h]); ML[n] = dict(hip=[float(x) for x in d['J']['hips']])
        q = A.copy(); q[..., :4] *= 32767; q[..., 4:] *= 8192; ML[n].update(nb=A.shape[2], anim=put(lo, np.clip(np.round(q), -32767, 32767).astype(np.int16)), clips=len(A), lods=[None]*3); MH_[n] = {}; g_ = n[:2] == 'hg'
        if not g_: ML[n].update(sets={'a': 0}, hx=1)
        for lv, L in enumerate(d['lods']):
            b = hi if lv == 0 else lo; ix = np.argsort(-L['W'], 1)[:, :2]; w = np.take_along_axis(L['W'], ix, 1); w = w/w.sum(1, keepdims=True); N = len(L['v']); pos = np.zeros((N, 4), np.int16); pos[:, :3] = np.round(L['v']*k*8192); nr = np.zeros((N, 4), np.int8); nr[:, :3] = np.round(unit(L['n'])*127); o = dict(n=N, i=int(L['f'].size), pos=put(b, pos), nor=put(b, nr), uv=put(b, np.round(np.clip(L['uv'], 0, 1)*65535).astype(np.uint16)), bi=put(b, np.stack([ix[:, 0], ix[:, 1], np.round(w[:, 0]*255), ix[:, 0]*0], 1).astype(np.uint8)), att=put(b, np.round(np.clip(L['att'], 0, 1)*255).astype(np.uint8)), idx=put(b, L['f'].astype(np.uint16).ravel()))
            if lv == 0: MH_[n] = o
            else: ML[n]['lods'][lv] = o
        for t, ql in (('c', 84), ('n', 86)):
            im = Image.open(f'{src}/{f}_{t}.png').convert('RGB')
            for s, z in (('h', 2048), ('', 1024), ('s', 512))[g_:]: (im if im.width == z else im.resize((z, z), Image.LANCZOS)).save(f'{dst}/{n}_{t}{s}.webp', quality=ql, method=6)
    for M, b, s in ((ML, lo, ''), (MH_, hi, '_hi')): M['_b'] = base64.b64encode(bytes(b)).decode(); json.dump(M, open(f'{dst}/s_h_{h}{s}.json', 'w'), separators=(',', ':')); print(s or 'lo', os.path.getsize(f'{dst}/s_h_{h}{s}.json')//1024, 'KB')
main(*sys.argv[1:5])
