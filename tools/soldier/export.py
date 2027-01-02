"""รวมทหารทุกแบบเป็นไฟล์ของเกม: python export.py /tmp/out ../../site/assets ชื่อชุด"""
import sys, os, json, base64, pickle; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, anim; from anim7 import bake_horse, bake_crew; from core import *; from PIL import Image
# คนขี่: ท่านั่งหลายที่ใช้ตัวเดียวกัน
RIDE = {'ay_ewar': dict(neck=('war', 'neck')), 'ay_elord': dict(neck=('war', 'neck')), 'ay_emahout': dict(neck=('mahout', 'neck'), rump=('mahout', 'rump')), 'ay_ecrew': dict(feather=('feather', 'deck'), gun=('gun', 'deck'))}
KIND = dict(sword='sword', spear='spear', bow='bow', gun='gun', elite='katana')
KINDS, RIDERS, FOOT = {}, {}, {}   # ท่าเฉพาะที่ไม่ใช่ค่าปกติ เช่น hongsa_elite ใช้ท่าปืน
for _m in ('men_sea', 'men_east', 'men7', 'men_scout'):
    try: _q = __import__(_m); KINDS.update(_q.KINDS); RIDERS.update(getattr(_q, 'RIDERS', {})); FOOT.update(getattr(_q, 'FOOT', {}))   # คนขี่ม้า และหน่วยเดินเท้านอกห้าแบบปกติ
    except ModuleNotFoundError as e:
        if e.name != _m: raise
def main(src, dst, pk):
    lo, hi = bytearray(), bytearray(); ML, MH_ = {}, {}
    def put(b, a):
        while len(b) % 4: b.append(0)
        o = len(b); b.extend(a.tobytes()); return o
    for n, k in RIDE.items() if pk == 'ayr' else [(n, k) for n, k in KINDS.items() if n == pk[3:]+'_scout'] if pk.startswith('sc_') else [(f'{pk}_{u}', KINDS.get(f'{pk}_{u}', k)) for u, k in KIND.items()]+([(f'{pk}_{u}', dict(neck=('war', 'neck'))) for u in ('ewar', 'elord')] if pk != 'ay' else [])+FOOT.get(pk, [])+[(n, k) for n, k in KINDS.items() if n.rsplit('_', 1)[0] == pk and n.rsplit('_', 1)[1] not in (*KIND, 'scout')]+[(n, (o, k)) for n, o, k in RIDERS.get(pk, [])]:
        o_ = n; 
        if isinstance(k, tuple): o_, k = k   # ใช้โมเดลร่วมกับทหารเดินเท้า เพิ่มแค่ท่า
        p = f'{src}/{o_}.pkl'
        if not os.path.exists(p): print('ไม่มี', n); continue
        d = pickle.load(open(p, 'rb')); ride = isinstance(k, dict); A = np.concatenate([bake_horse(d['J'], x[1], d['string'], x[2]) if x[0] == 'h' else bake_crew(d['J'], x[1]) if x[0] == 'crew' else anim.bake_ride(d['J'], x) for x in k.values()]) if ride else anim.bake(d['J'], k, d['string']); q = A.copy(); q[..., :4] *= 32767; q[..., 4:7] *= 8192; q[..., 7] *= 8192; ML[n] = dict(nb=len(BN), anim=put(lo, np.clip(np.round(q), -32767, 32767).astype(np.int16)), clips=len(A), lods=[None, None, None]); MH_[n] = {}
        if ride: ML[n].update(sets={x: i for i, x in enumerate(k)}, clips=4, hip=[float(x) for x in d['J']['hips']])
        if o_ != n: ML[n]['of'] = o_; del ML[n]['lods'], MH_[n]; continue
        for lv, L in enumerate(d['lods']):
            b = hi if lv == 0 else lo; ix = np.argsort(-L['W'], 1)[:, :2]; w = np.take_along_axis(L['W'], ix, 1); w = w/w.sum(1, keepdims=True); N = len(L['v']); pos = np.zeros((N, 4), np.int16); pos[:, :3] = np.round(L['v']*8192); nr = np.zeros((N, 4), np.int8); nr[:, :3] = np.round(unit(L['n'])*127); o = dict(n=N, i=int(L['f'].size), pos=put(b, pos), nor=put(b, nr), uv=put(b, np.round(np.clip(L['uv'], 0, 1)*65535).astype(np.uint16)), bi=put(b, np.stack([ix[:, 0], ix[:, 1], np.round(w[:, 0]*255), ix[:, 0]*0], 1).astype(np.uint8)), att=put(b, np.round(np.clip(L['att'], 0, 1)*255).astype(np.uint8)), idx=put(b, L['f'].astype(np.uint16).ravel()))
            if lv == 0: MH_[n] = o
            else: ML[n]['lods'][lv] = o
        for t, ql in (('c', 84), ('n', 88)):
            im = Image.open(f'{src}/{n}_{t}.png').convert('RGB'); im.save(f'{dst}/{n}_{t}.webp', quality=ql, method=6)
            im.resize((512, 512), Image.LANCZOS).save(f'{dst}/{n}_{t}s.webp', quality=ql, method=6)
    for M, b, s in ((ML, lo, ''), (MH_, hi, '_hi')): M['_b'] = base64.b64encode(bytes(b)).decode(); json.dump(M, open(f'{dst}/s_{pk}{s}.json', 'w'), separators=(',', ':')); print(s or 'lo', os.path.getsize(f'{dst}/s_{pk}{s}.json')//1024, 'KB')
main(*sys.argv[1:4])
