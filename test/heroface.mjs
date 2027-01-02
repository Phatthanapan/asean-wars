// ภาพวีรบุรุษในหน้าสะสม: node test/heroface.mjs [ชื่อ ...] ได้ site/assets/hp_<ชื่อ>.webp (640x800) และ hp_<ชื่อ>s.webp (160x200)
import { execFileSync, spawn } from 'node:child_process';
const V = { nare: ['.25', '.05,4.2,3.6', '.06,3.60,.72', '5a4326-17100a'], suri: ['.25', '.05,4.15,3.6', '.06,3.58,.72', '3f4a63-10131c'], bayi: ['.25', '.05,4.2,3.6', '.06,3.60,.72', '35513d-0c1510'], yama: ['.25', '-.1,2.65,2.6', '.04,2.14,.0', '5c2a24-180c0a'], gold: ['.25', '.05,4.2,3.6', '.06,3.60,.72', '5b4a2c-171208'] };
const L = process.argv.slice(2).length ? process.argv.slice(2) : Object.keys(V), dir = process.env.OUT || 'site/assets', run = h => new Promise((ok, no) => { const [y, e, l, bg] = V[h]; spawn('node', ['test/hero.mjs', `/tmp/hp_${h}.png`, h, 0, 0, y, e, l, 640, 800], { env: { ...process.env, DPR: 2, BG: bg }, stdio: 'inherit' }).on('exit', c => c ? no(Error(h)) : ok()); });
for (let i = 0; i < L.length; i += 2) await Promise.all(L.slice(i, i + 2).map(run));
execFileSync('python3.13', ['-c', `import sys; from PIL import Image
for h in sys.argv[2:]: m = Image.open(f'/tmp/hp_{h}.png').convert('RGB'); m.resize((640, 800), 3).save(f'{sys.argv[1]}/hp_{h}.webp', quality=86, method=6); m.crop((320, 120, 960, 920)).resize((160, 200), 3).save(f'{sys.argv[1]}/hp_{h}s.webp', quality=84, method=6)`, dir, ...L], { stdio: 'inherit' });
