// ฉัตรและร่มประจำกษัตริย์ในสนามรบ ปักบนพาหนะด้านหลังผู้ขี่ เป็นภาพอย่างเดียว
// อุษาคเนย์ลุ่มเจ้าพระยา โขง ใช้เศวตฉัตร 9 ชั้น (กษัตริย์ที่ราชาภิเษกแล้ว) พม่าและยะไข่ใช้ร่มขาวชั้นเดียว ที่อื่นเป็นสัปทนที่ออกแบบเอง
import * as THREE from 'three';
const NINE = ['ayut', 'lovek', 'lanxang', 'lanna'], WHITE = ['hongsa', 'arakan'], CLOTH = { ming: 0xe0ac26, viet: 0xe0ac26, joseon: 0xa8281c, japan: 0xa8281c, mughal: 0xb02a20, otto: 0x9c1f2a, portu: 0x8f1f24, spain: 0xa83a1a }, WH = 0xf3ead6, GD = 0xd9a431;
const lathe = (L, n) => new THREE.LatheGeometry(L.map(p => new THREE.Vector2(...p)), n);
export function royal(fac, ride) { // คืน { g, at(x, y, z, yaw, k, fall), top, off, dispose }
  const g = new THREE.Group(), q = new THREE.Group(), cloth = new THREE.MeshStandardMaterial({ color: NINE.includes(fac) || WHITE.includes(fac) ? WH : CLOTH[fac] ?? 0xa8281c, roughness: .72, side: THREE.DoubleSide }), gold = new THREE.MeshStandardMaterial({ color: GD, metalness: .55, roughness: .36, side: THREE.DoubleSide }), add = (ge, m, y) => { const o = new THREE.Mesh(ge, m); o.position.y = y; o.castShadow = true; q.add(o); return o; };
  const n = NINE.includes(fac) ? 9 : 1, B = ride ? [0, 1.5, -.5] : [0, 2.72, -.5], y0 = ride ? 2.15 : 2.3, r0 = n > 1 ? ride ? .62 : .95 : ride ? .95 : 1.3, r1 = .17; let y = y0;
  for (let i = 0; i < n; i++) { // ผืนร่มโค้ง ระบายผ้า ขอบทองบนล่าง
    const r = n > 1 ? r0 + (r1 - r0) * (i / (n - 1)) ** .86 : r0, H = n > 1 ? .05 + .085 * r : .2, h = .3 * r; add(lathe([[.001, h], [r * .2, h * .9], [r * .45, h * .66], [r * .72, h * .32], [r, 0]], 28), cloth, y); add(lathe([[r, .004], [r * 1.015, -H * .5], [r * 1.02, -H]], 28), cloth, y); for (const [dy, w] of [[0, .016], [-H, .02]]) { const t = add(new THREE.TorusGeometry(r * 1.015, w, 5, 28), gold, y + dy); t.rotation.x = Math.PI / 2; t.castShadow = false; }
    if (!i) for (let k = 0; k < 14; k++) { const a = k / 14 * 6.2832, d = add(new THREE.ConeGeometry(.022, .1, 5), gold, y - H - .05); d.position.x = Math.sin(a) * r; d.position.z = Math.cos(a) * r; d.rotation.x = Math.PI; d.castShadow = false; } y += n > 1 ? .095 + .23 * r : h; }
  add(new THREE.CylinderGeometry(.03, .045, y, 7), gold, y / 2); add(lathe([[.001, .42], [.014, .26], [.045, .14], [.026, .1], [.06, .05], [.03, 0]], 10), gold, y); q.position.set(...B); q.rotation.x = -.05; g.add(q); const M = [cloth, gold];
  return { g, top: B[1] + y + .4, at(x, yy, z, yaw, k, fall = 0) { g.visible = true; g.position.set(x, yy, z); g.rotation.set(0, yaw, 0); g.scale.setScalar(k); q.rotation.z = fall * 1.35; q.position.y = B[1] * (1 - fall * .8); }, off() { g.visible = false; }, dispose() { q.traverse(o => o.geometry?.dispose()); for (const m of M) m.dispose(); } };
}
