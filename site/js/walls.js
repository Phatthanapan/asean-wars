// กำแพงเมือง: วาดทุกช่องด้วย InstancedMesh ต่อแนวให้อัตโนมัติ มีป้อมที่มุมและปลายแนว
import * as THREE from 'three';
import { ground, H, N } from './world.js';
const D4 = [[4, 0, 0], [-4, 0, Math.PI], [0, 4, -Math.PI / 2], [0, -4, Math.PI / 2]], M = new THREE.Matrix4(), Q = new THREE.Quaternion(), P = new THREE.Vector3(), SC = new THREE.Vector3(1, 1, 1), TALL = new THREE.Vector3(1, 1.3, 1), UP = new THREE.Vector3(0, 1, 0), C = new THREE.Color();
const cell = (x, z) => Math.floor((z + H) / 2) * N + Math.floor((x + H) / 2);
export class Walls {
  constructor(scene, kit, world) { Object.assign(this, { scene, kit, world, sets: [], w: new Map(), sink: [], dirty: true, t: 0 }); const g = new THREE.BoxGeometry(3.8, 4.4, 3.8); this.pv = new THREE.InstancedMesh(g, new THREE.MeshBasicMaterial({ transparent: true, opacity: .5, depthWrite: false }), 240); this.pv.frustumCulled = false; this.pv.count = 0; this.pv.renderOrder = 4; scene.add(this.pv); }
  reset(facs, tint) { for (const s of this.sets) for (const k in s) for (const m of s[k]) { this.scene.remove(m); m.dispose(); } this.w.clear(); this.sink = []; this.dirty = true; this.preview(null); this.facs = facs; this.mk = (f, c) => { const o = {}; for (const [t, cap] of [['arm', 900], ['post', 320]]) { const g = this.kit.geos(t, f, tint(c)); o[t] = Object.keys(g).map(k => { const m = new THREE.InstancedMesh(g[k], this.kit.MAT[k], cap); m.count = 0; m.frustumCulled = false; m.castShadow = m.receiveShadow = true; this.scene.add(m); return m; }); } return o; }; this.sets = facs.map(f => this.mk(f, f)); this.sty = {}; }
  set(e) { if (!e.sy || e.sy === this.facs[e.team]) return this.sets[e.team]; const k = e.team + e.sy; if (!this.sty[k]) this.sets.push(this.sty[k] = this.mk(e.sy, this.facs[e.team])); return this.sty[k]; } // กำแพงของเมืองที่ยึดมาคงแบบเดิม
  add(e) { this.w.set(e.id, { e, known: 0 }); this.dirty = true; }
  rm(id, fall) { const b = this.w.get(id); if (!b) return; this.w.delete(id); this.dirty = true; if (fall && b.known) this.sink.push({ e: b.e, t: 0, L: b.L || [], post: b.post }); }
  links(S, e) { // ทิศที่ต้องต่อแนว
    const t = e.team + 1, o = []; for (let k = 0; k < 4; k++) { const [dx, dz] = D4[k], c = cell(e.x + dx * .7, e.z + dz * .7), c2 = cell(e.x + dx - 1, e.z + dz - 1); const n = S.ents.get(S.bb[c]); if (!n || n.team !== e.team) continue; if (n.type === 'gate') { const ax = Math.abs(Math.sin(n.rot || 0)) > .5; if (ax ? dz && Math.abs(n.x - e.x) < 1 : dx && Math.abs(n.z - e.z) < 1) o.push(k); } else if (n.type !== 'wall' || S.wl[c2] === t) o.push(k); } return o;
  }
  update(S, dt, me) {
    this.t += dt; let busy = this.sink.length; for (const b of this.w.values()) { const e = b.e; if (!b.known && (S.menu || e.team === S.view || S.seen(S.view, e))) { b.known = 1; me.add(e.id); this.dirty = true; } if (b.pr !== e.prog) { b.pr = e.prog; busy = 1; } const h = Math.ceil(e.hp / e.mhp * 5); if (b.h !== h) { b.h = h; this.dirty = true; } }
    if (this.ver !== S.ver) { this.ver = S.ver; this.dirty = true; } if (!this.dirty && !busy) return; const re = this.dirty; this.dirty = false; for (const s of this.sets) for (const k in s) for (const m of s[k]) m.count = 0;
    const put = (e, type, x, y, z, r, hp) => { M.compose(P.set(x, y, z), Q.setFromAxisAngle(UP, r), e.pal ? TALL : SC); C.setScalar(.55 + .45 * hp); for (const m of this.set(e)[type]) { if (m.count >= m.instanceMatrix.count) continue; m.setMatrixAt(m.count, M); m.setColorAt(m.count++, C); } };
    const draw = (e, L, post, y, hp) => { for (const k of L) put(e, 'arm', e.x, y, e.z, D4[k][2], hp); if (post) put(e, 'post', e.x, y, e.z, 0, hp); };
    for (const b of this.w.values()) { if (!b.known) continue; const e = b.e; if (re || !b.L) { b.L = this.links(S, e); const s = b.L.length === 2 && (b.L[0] ^ 1) === b.L[1]; b.post = !s || ((e.x + e.z) / 4 & 7) === 0; if (!b.L.length) b.post = true; } draw(e, b.L, b.post, ground(e.x, e.z) - (1 - e.prog) * 5, Math.ceil(e.hp / e.mhp * 5) / 5 * .999 + (e.prog < 1 ? 1 - e.hp / e.mhp : 0)); }
    for (const s of this.sink) { s.t += dt; draw(s.e, s.L, s.post, ground(s.e.x, s.e.z) - s.t * 4, .2); } this.sink = this.sink.filter(s => s.t < 1.5); if (!this.sink.length && busy) this.dirty = true;
    for (const s of this.sets) for (const k in s) for (const m of s[k]) { m.visible = m.count > 0; m.instanceMatrix.needsUpdate = true; if (m.instanceColor) m.instanceColor.needsUpdate = true; }
  }
  preview(L) { // L = {ok, bad, gates}
    const m = this.pv; m.count = 0; if (!L) { m.visible = false; return; } const put = (x, z, c, sx = 1, sz = 1, sy = 1) => { if (m.count >= 240) return; M.compose(P.set(x, Math.max(0, ground(x, z)) + 2.2 * sy, z), Q.identity(), SC.set(sx, sy, sz)); m.setMatrixAt(m.count, M); m.setColorAt(m.count++, C.set(c)); };
    for (const [x, z] of L.ok) put(x, z, 0x62d070); for (const [x, z] of L.bad) put(x, z, 0xe03a22, 1, 1, .5); for (const [x, z, r] of L.gates) { const q = Math.abs(Math.sin(r)) > .5; put(x, z, 0xffc94a, q ? 1 : 3.1, q ? 3.1 : 1, 1.7); } SC.set(1, 1, 1); m.visible = m.count > 0; m.instanceMatrix.needsUpdate = true; if (m.instanceColor) m.instanceColor.needsUpdate = true;
  }
}
