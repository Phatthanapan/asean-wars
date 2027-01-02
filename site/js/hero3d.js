// โมเดลวีรบุรุษ: พาหนะตัวใหม่ คนขี่ตามกระดูกพาหนะ และลูกมือจากชุดช้างศึก สร้างด้วย tools/hero
import * as THREE from 'three';
import { bones, loadSoldiers, loadCrew, soldier, SoldierBatch } from './soldier3d.js';
// at = ตำแหน่งสะโพกของคนขี่บนพาหนะ k = ขนาดคน men = ลูกมือ [คน, ท่านั่ง, สะโพก, ขนาด]
const AIDE = ['ay_ecrew', 'feather', [0, 2.99, -.42], 1.06], REAR = ['ay_emahout', 'rump', [0, 2.72, -1.32], 1.06];
export const LOOK = {
  nare: { at: [0, 2.83, .74], k: 1.16, men: [AIDE, REAR] }, suri: { at: [0, 2.83, .74], k: 1.16, men: [AIDE, REAR] },
  bayi: { at: [0, 2.83, .74], k: 1.16, men: [AIDE, REAR] }, gold: { at: [0, 2.83, .74], k: 1.16, men: [AIDE, REAR] },
  kayut: { at: [0, 2.83, .74], k: 1.18, men: [AIDE, REAR] },
  yama: { at: [0, 1.50, -.02], k: 1.0 },
};
for (const f of 'hongsa lovek lanxang lanna viet aceh mughal mataram arakan vijaya'.split(' ')) LOOK['k' + f] = { at: [0, 2.83, .74], k: 1.18, men: [AIDE, REAR] };
for (const f of 'ming japan joseon portu makas otto spain songhai mamluk'.split(' ')) LOOK['k' + f] = { at: [0, 1.50, -.02], k: 1.06 };
// กษัตริย์ของโหมดพิชิตโลกที่มีโมเดลเฉพาะ ชื่อคือ k + อาณาจักร อาณาจักรที่ยังไม่มีใช้ช้างหรือม้าเดิมกับฉัตรจาก royal.js
export const kingLook = f => LOOK['k' + f] ? 'k' + f : null;
export const heroReady = h => !!soldier('h_' + h);
export const loadHero = (h, lv) => LOOK[h] ? Promise.all([loadSoldiers('h_' + h, lv), LOOK[h].men ? loadCrew(lv) : true]).then(r => r[0]) : Promise.resolve(false);
export class HeroBatch {
  constructor(h, cap, scene, shadow = true) {
    const L = LOOK[h], mt = soldier('hm_' + h), g = this.mesh = new THREE.Group(), P = bones(mt.m, mt.B), d = P.image.data, nb = mt.m.nb, K = .6; scene.add(g);
    const seat = (o, at, k) => { const q = o.m.hip, T = new THREE.Matrix4().makeScale(k, k, k).setPosition(at[0] - q[0] * k, at[1] - q[1] * k, at[2] - q[2] * k), M = new THREE.Matrix4(); return r => { const i = r * nb * 12, e = k => d[i + k] * (k % 4 === 3 ? 1 : K); return M.set(e(0), e(1), e(2), e(3), e(4), e(5), e(6), e(7), e(8), e(9), e(10), e(11), 0, 0, 0, 1).multiply(T); }; };
    const rd = soldier('h_' + h); this.b = [new SoldierBatch('hm_' + h, cap, g, shadow, P), new SoldierBatch('h_' + h, cap, g, shadow, bones(rd.m, rd.B, 0, seat(rd, L.at, L.k)))];
    for (const [n, set, at, k] of L.men || []) { const o = soldier(n); if (o) this.b.push(new SoldierBatch(n, cap, g, shadow, bones(o.m, o.B, o.m.sets[set], seat(o, at, k)))); }
    g.material = { dispose: () => this.b.forEach(b => b.mesh.material.dispose()) }; this.g = { dispose: () => this.b.forEach(b => b.g.dispose()) };
  }
  begin() { for (const b of this.b) b.begin(); }
  push(x, y, z, yaw, clip, frame, scale, tint, flash = 0) { this.b.forEach((b, i) => b.push(x, y, z, yaw, clip, frame, scale, tint, flash, i < 2 ? 3 : i * 7)); }
  end() { for (const b of this.b) b.end(); }
}
