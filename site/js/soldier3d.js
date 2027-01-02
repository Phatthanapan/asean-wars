// ทหารแบบละเอียด: ร่างกายจริง ผ้ามีรอยยับ เท็กซ์เจอร์ต่อแบบ และโมเดล 3 ระดับตามระยะกล้อง สร้างด้วย tools/soldier
import * as THREE from 'three';
import { CLOUD } from './world.js';
import { FAC } from './data.js';
import { FR, SAFE, shared, UnitBatch, loadModels, metaOf, poseOf } from './units3d.js';
const SOL = {}, PK = {}, TX = {}; let Q = 2, CAM = null;
export const setSoldierCam = c => CAM = c, soldier = n => SOL[n];
const grab = async f => { const r = await fetch(`assets/${f}.json`); if (!r.ok) throw new Error(f + ' ' + r.status); const M = await r.json(), b = atob(M._b), u = new Uint8Array(b.length); for (let i = 0; i < b.length; i++) u[i] = b.charCodeAt(i); delete M._b; return [M, u.buffer]; };
const pic = (f, srgb) => TX[f] ??= new THREE.TextureLoader().loadAsync(`assets/${f}.webp`).then(t => { t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace; t.anisotropy = Q ? 4 : 1; return t; });
// lv: 0 ประหยัด 1 กลาง 2 สูง โหลดไม่ได้ก็ยังเล่นได้ เกมใช้โมเดลเดิมแทน
export function loadSoldiers(pk, lv = 1) {
  Q = lv; return PK[pk] ??= (async () => {
    const [[M, B], hi] = await Promise.all([grab('s_' + pk), lv > 1 ? grab('s_' + pk + '_hi').catch(() => null) : null]), s = lv ? '' : 's', N = Object.keys(M).filter(n => !M[n].of);
    const T = await Promise.all(N.map(n => Promise.all([pic(`${n}_c${lv > 1 && M[n].hx ? 'h' : s}`, 1), pic(`${n}_n${lv > 1 ? M[n].hx ? 'h' : '' : 's'}`)])));
    N.forEach((n, i) => { const m = M[n], L = m.lods.map(o => o && geo(o, B)); if (hi) L[0] = geo(hi[0][n], hi[1]); SOL[n] = { m, B, nb: m.nb, tex: m.sets ? null : bones(m, B), L, c: T[i][0], n: T[i][1] }; }); for (const n in M) if (M[n].of) { const s = SOL[M[n].of]; SOL[n] = { m: M[n], B, nb: M[n].nb, tex: null, L: s.L, c: s.c, n: s.n }; } return true;
  })().catch(e => { console.warn('soldiers', pk, e); delete PK[pk]; return false; });
}
function geo(o, B) {
  const g = new THREE.BufferGeometry(), A = (k, a, n, nm) => g.setAttribute(k, new THREE.BufferAttribute(a, n, nm)), N = o.n;
  A('position', new Int16Array(B, o.pos, N * 4), 4, false); A('normal', new Int8Array(B, o.nor, N * 4), 4, true); A('uv', new Uint16Array(B, o.uv, N * 2), 2, true); A('vbi', new Uint8Array(B, o.bi, N * 4), 4, false); A('vatt', new Uint8Array(B, o.att, N * 4), 4, true); g.setIndex(new THREE.BufferAttribute(new Uint16Array(B, o.idx, o.i), 1)); return g;
}
export function bones(m, B, set = 0, seat = null) { // ควอเทอร์เนียนต่อเฟรม -> เมทริกซ์ 3 แถวต่อกระดูก   seat = (ท่า, เฟรม) => เมทริกซ์ที่นั่ง
  const n = m.nb * FR * m.clips, s = new Int16Array(B, m.anim + set * n * 16, n * 8), d = new Float32Array(n * 12), M = new THREE.Matrix4(), p = new THREE.Vector3(), q = new THREE.Quaternion(), k = new THREE.Vector3();
  for (let i = 0; i < n; i++) { const o = i * 8; q.set(s[o], s[o + 1], s[o + 2], s[o + 3]).normalize(); p.set(s[o + 4], s[o + 5], s[o + 6]).multiplyScalar(1 / 8192); k.setScalar(Math.max(.001, s[o + 7] / 8192)); M.compose(p, q, k); if (seat) M.premultiply(seat(i / m.nb | 0)); const e = M.elements; for (let r = 0; r < 3; r++) for (let c = 0; c < 4; c++) d[i * 12 + r * 4 + c] = e[c * 4 + r]; }
  const t = new THREE.DataTexture(d, m.nb * 3, FR * m.clips, THREE.RGBAFormat, THREE.FloatType); t.needsUpdate = true; return t;
}
const VP = `
attribute vec4 vbi; attribute vec4 vatt; attribute vec4 iPos; attribute vec4 iAnim; attribute vec4 iTint; uniform sampler2D boneT;
varying vec4 vAt; varying vec3 vTint; varying vec2 vWxz; varying float vFl; varying float vSd; varying float vHy;
mat4 bm(float b,float row){ int y=int(row+.5); int x=int(b+.5)*3; vec4 a=texelFetch(boneT,ivec2(x,y),0),c=texelFetch(boneT,ivec2(x+1,y),0),d=texelFetch(boneT,ivec2(x+2,y),0); return mat4(a.x,c.x,d.x,0.,a.y,c.y,d.y,0.,a.z,c.z,d.z,0.,a.w,c.w,d.w,1.); }
mat4 skin(float w){ float r0=iAnim.x*${FR}.,f=iAnim.y; float a=floor(f),k=f-a; float nx=iAnim.x==3.?min(a+1.,${FR - 1}.):mod(a+1.,${FR}.); mat4 A=bm(vbi.x,r0+a)*w+bm(vbi.y,r0+a)*(1.-w); mat4 B=bm(vbi.x,r0+nx)*w+bm(vbi.y,r0+nx)*(1.-w); return A*(1.-k)+B*k; }
mat3 yaw(){ float c=cos(iPos.w),s=sin(iPos.w); return mat3(c,0.,-s,0.,1.,0.,s,0.,c); }
`;
function mat(o, depth) {
  const m = depth ? new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking }) : new THREE.MeshStandardMaterial({ roughness: .8, metalness: 0, map: o.c, normalMap: o.n });
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, { boneT: { value: o.tex }, fogT: shared.fogT, fogS: shared.fogS, cT: shared.time });
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\n' + VP).replace('#include <beginnormal_vertex>', depth ? '' : 'mat4 SK=skin(vbi.z/255.); mat3 YW=yaw(); vec3 objectNormal=YW*(mat3(SK)*normal.xyz);')
      .replace('#include <begin_vertex>', (depth ? 'mat4 SK=skin(vbi.z/255.); mat3 YW=yaw();' : '') + 'vec3 bp=position.xyz/8192.; vec3 transformed=YW*((SK*vec4(bp,1.)).xyz*iAnim.z)+iPos.xyz; vAt=vatt; vTint=iTint.rgb; vFl=iTint.a; vWxz=transformed.xz; vSd=iAnim.w; vHy=bp.y;');
    if (depth) return;
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>
varying vec4 vAt; varying vec3 vTint; varying vec2 vWxz; varying float vFl; varying float vSd; varying float vHy; uniform sampler2D fogT; uniform float fogS; uniform float cT; ${CLOUD} ${SAFE}
float hs(float n){ return fract(sin(vSd*91.7+n*17.3)*437.58); }`)
      .replace('#include <map_fragment>', `vec3 bc=texture2D(map,vMapUv).rgb; vec3 sN=texture2D(normalMap,vNormalMapUv).xyz; float aoV=sN.z; float team=vAt.y, kd=vAt.z*2.; float mx=max(bc.r,max(bc.g,bc.b)), mn=min(bc.r,min(bc.g,bc.b)); float gold=smoothstep(.45,.75,(mx-mn)/max(mx,.02));
 float skn=step(.8,kd)*step(kd,1.2), jong=step(1.8,kd)*(1.-step(.5,team)), shi=step(1.3,kd)*step(kd,1.7), h1=hs(1.), h2=hs(2.), h3=hs(3.);
 bc*=mix(vec3(1.),mix(vec3(.60,.56,.54),vec3(1.16,1.10,1.04),h1),skn);
 vec3 pj=h2<.34?vec3(.235,.265,.37):h2<.58?vec3(.52,.33,.20):h2<.80?vec3(.44,.15,.11):vec3(.78,.70,.54); bc=mix(bc,bc*pj*1.25,jong*(1.-gold));
 vec3 ps=h3<.4?vec3(.95,.88,.74):h3<.7?vec3(.56,.56,.57):vec3(.80,.62,.42); bc=mix(bc,bc*ps,shi);
 vec3 tc=bc*(vTint*1.55+.012)*mix(.80,1.16,h3); tc=mix(tc,bc*vec3(.42,.20,.15),step(team,.9)*.30*h1); bc=mix(bc,tc,step(.5,team)*(1.-gold));
 diffuseColor.rgb=bc*(1.+vFl);`)
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor=clamp(vAt.w+(mx-.3)*-.12,.2,1.);').replace('#include <metalnessmap_fragment>', 'float metalnessFactor=vAt.x;')
      .replace('#include <normal_fragment_maps>', 'vec3 mN=vec3(sN.xy*2.-1.,0.); mN.z=sqrt(max(.05,1.-dot(mN.xy,mN.xy))); { vec3 nn=tbn*mN; float l2=dot(nn,nn); if(l2>1e-6) normal=nn/sqrt(l2); }')
      .replace('#include <aomap_fragment>', '{ vec3 wn=inverseTransformDirection(normal,viewMatrix); float up=wn.y*.5+.5; vec3 amb=mix(vec3(.30,.20,.11),vec3(.34,.40,.50),up)*1.05; reflectedLight.indirectDiffuse+=amb*diffuseColor.rgb*(1.-metalnessFactor); float fr=pow(1.-clamp(dot(normal,normalize(vViewPosition)),0.,1.),3.); reflectedLight.indirectDiffuse+=fr*(.08+.26*up)*mix(diffuseColor.rgb,vec3(.4),.2)*vec3(1.,.93,.8); reflectedLight.indirectDiffuse+=skn*diffuseColor.rgb*vec3(.13,.05,.025); } reflectedLight.indirectDiffuse*=aoV; reflectedLight.indirectSpecular*=aoV; reflectedLight.directDiffuse*=mix(.62,1.,aoV);')
      .replace('#include <opaque_fragment>', 'outgoingLight*=cloudS(vWxz); outgoingLight*=mix(.42,1.,texture2D(fogT,vWxz/fogS+.5).g);\n outgoingLight=safeC(outgoingLight,2.6);\n#include <opaque_fragment>');
  };
  m.customProgramCacheKey = () => 'soldier' + (depth ? 'd' : ''); return m;
}
const CUT = [[0, 34], [0, 62], [50, 95]]; // ระยะกล้องที่เปลี่ยนไปใช้โมเดลเบาลง ต่อระดับกราฟิก
const hash = n => { const x = Math.sin((n + 1) * 12.9898) * 43758.5453; return x - Math.floor(x); };
export class SoldierBatch {
  constructor(name, cap, scene, shadow = true, tex = null) {
    const src = SOL[name]; src.rc = (src.rc || 0) + 1; this.ride = !!tex; const o = tex ? { ...SOL[name], tex } : SOL[name], M = mat(o), D = mat(o, 1); this.cap = cap; this.mesh = new THREE.Group(); this.mesh.material = { dispose() { M.dispose(); D.dispose(); } }; this.L = o.L.map(b => {
      if (!b) return null; const g = new THREE.InstancedBufferGeometry(); g.index = b.index; for (const k in b.attributes) g.setAttribute(k, b.attributes[k]);
      const a = ['iPos', 'iAnim', 'iTint'].map(k => { const t = new THREE.InstancedBufferAttribute(new Float32Array(cap * 4), 4); t.setUsage(THREE.DynamicDrawUsage); g.setAttribute(k, t); return t; }), m = new THREE.Mesh(g, M); m.customDepthMaterial = D; m.frustumCulled = false; m.castShadow = shadow; m.receiveShadow = true; this.mesh.add(m); return { g, a, m, n: 0 };
    }); this.g = { dispose: () => { this.L.forEach(l => l?.g.dispose()); tex?.dispose(); if (!--src.rc) { src.c.dispose(); src.n.dispose(); src.tex?.dispose(); } } }; scene.add(this.mesh);
  }
  begin() { for (const l of this.L) if (l) l.n = 0; }
  push(x, y, z, yaw, clip, frame, scale, tint, flash = 0, id = 0) {
    let k = 0; if (this.cap > 1 && CAM) { const p = CAM.position, d = Math.hypot(p.x - x, p.y - y, p.z - z) * CAM.fov / 32; const e = d * (this.far || 1); k = e < CUT[Q][0] && !this.zs ? 0 : e < CUT[Q][1] ? 1 : 2; }
    while (k < 2 && !this.L[k]) k++; const l = this.L[k]; if (l.n >= this.cap) return; const i = l.n++ * 4, h = hash(id), [p, a, t] = l.a; if (!clip && h > .55 && !this.ride) clip = 4; // ท่ายืนสองแบบ
    p.array[i] = x; p.array[i + 1] = y; p.array[i + 2] = z; p.array[i + 3] = yaw; a.array[i] = clip; a.array[i + 1] = frame; a.array[i + 2] = this.ride ? scale : scale * (.965 + .07 * hash(id + .5)); a.array[i + 3] = h; t.array[i] = tint.r; t.array[i + 1] = tint.g; t.array[i + 2] = tint.b; t.array[i + 3] = flash;
  }
  end() { for (const l of this.L) if (l) { l.g.instanceCount = l.n; l.m.visible = l.n > 0; if (l.n) for (const x of l.a) { x.clearUpdateRanges(); x.addUpdateRange(0, l.n * 4); x.needsUpdate = true; } } }
}

// อาณาจักรที่มีทหารแบบละเอียด ไฟล์ s_<อาณาจักร>.json โหลดเมื่อเลือกใช้ ชื่อทหาร <อาณาจักร>_sword _spear _bow _gun _elite (อยุธยาใช้ ay_)
export const ARMY = new Set(['hongsa', 'lovek', 'lanxang', 'lanna', 'viet', 'aceh', 'ming', 'japan', 'joseon', 'mughal', 'mataram', 'portu', 'arakan', 'makas', 'vijaya', 'otto', 'spain', 'songhai', 'mamluk']), sname = (f, u) => (f === 'ayut' ? 'ay' : f) + '_' + u;
// คนบนหลังช้าง [คน, ท่านั่ง, กระดูกช้าง, ตำแหน่งสะโพก, ขนาด]  _ewar กับ _elord เป็นของแต่ละอาณาจักร ควาญกับพลสัญญาณใช้ร่วมกัน
const AR = f => f === 'mughal' ? ['ea_mughal'] : [], SIG = ['ay_ecrew', 'feather', 'body', [0, 2.98, -.30], 1.1], MAHOUT = ['ay_emahout', 'rump', 'body', [0, 2.90, -1.24], 1.1], CREW = {
  elephant: f => [['ele_b', ...AR(f)], 'elephant', [[sname(f, 'ewar'), 'neck', 'rider', [0, 2.93, .80], 1.14], SIG, MAHOUT]],
  general: f => [['ele_b', 'gp_ay', ...AR(f)], 'elephant', [[sname(f, 'elord'), 'neck', 'rider', [0, 2.93, .80], 1.2], [...SIG.slice(0, 3), [0, 2.98, -.45], 1.1], MAHOUT]],
  elegun: () => [['eleg_b'], 'elegun', [['ay_emahout', 'neck', 'rider', [0, 2.93, .82], 1.1], ['ay_ecrew', 'gun', 'gnr', [-.17, 2.98, -.58], 1.1]]],
};
// คนขี่ม้าและพลปืนใหญ่ของอาณาจักรที่มีชุดคนขี่ <อาณาจักร>_rhorse _rheavy _rlord และพลปืน _ccrew
const HS = [0, 1.44, -.04], onh = (f, n, ...x) => [['horse_b', ...x], 'horse', [[sname(f, n), 'h', 'rider', HS, 1.1]]], gun2 = (f, part, x = .88, z = -.75) => [[part], 'cannon', [[sname(f, 'ccrew'), 'match', null, [-x, .95, z], 1.2], [sname(f, 'ccrew'), 'cover', null, [x, .95, z - .3], 1.2]]];
const onele = (f, n, k, ...x) => { const c = CREW[n](f); return [[...(k ? c[0] : ['ele_b']), ...x], c[1], c[2]]; }, RIDE = f => ({ horse: () => onh(f, 'rhorse'), cannon: () => gun2(f, 'cb_' + f) });
// คนในเรือและคนขับเกวียน ตำแหน่งอยู่ใน crew ของโมเดลเรือ (tools/models5.py) ท่าอยู่ใน tools/soldier/boat.py
const SHIP = { warboat: ['wb_', 'boat:6'], gunboat: ['gb_', 'boat:4'], cart: ['', 'oxcart'] }, BK = 1.12, ship = (f, u) => { // ฝีพายทั้งแถวใช้ชุดเดียว วางซ้ำตามความยาวเรือ
  const own = FAC[f].pk && f !== 'lanna' && u !== 'cart', part = own ? SHIP[u][0] + f : u === 'cart' ? 'oxcart' : u, c = metaOf(part)?.crew; if (!c) return null; const g = n => sname(f, n), gn = f === 'arakan' && u === 'gunboat' ? 'arakan_bfer' : g('bgun'), rows = {}, men = [];
  for (const [who, x, y, z, bone, mx] of c) if (who === 'row') { const s = mx ? 'rowL' : 'rowR'; (rows[s] ??= [g('brow'), s, 'hull', [x, y + .96, 0], BK, 0, []])[6].push(z); } else men.push(who === 'drive' ? [g('bgun'), 'drive', bone, [x, y, z], BK] : who === 'steer' ? [g('bgun'), 'steer', bone, [x, y, z], BK, 1] : who === 'cap' ? [g('bcap'), 'cap', bone, [x, y, z], BK, 1] : who === 'gnr' ? [gn, mx ? 'cover' : 'match', 'hull', [x, y, z], BK, 1] : [gn, 'mus', bone, [x, y, z], BK, 1]);
  return () => [[part], SHIP[u][1], [...men, ...Object.values(rows)]];
};
const CREWF = {
  ...Object.fromEntries(['ayut', 'hongsa', 'lovek', 'lanxang'].map(f => [f, { horse: () => onh(f, 'rhorse'), cannon: () => gun2(f, 'cb_sea') }])), lanna: RIDE('lanna'), viet: RIDE('viet'), aceh: RIDE('aceh'),
  ming: { ...RIDE('ming'), general: f => onh(f, 'rlord', 'hg_ming'), elephant: f => gun2(f, 'cw_ming', .55, -1.55), elegun: f => gun2(f, 'cr_ming', .95, -.95) }, japan: { ...RIDE('japan'), general: f => onh(f, 'rlord', 'hg_japan') },
  joseon: { ...RIDE('joseon'), elephant: f => onh(f, 'rheavy', 'hb_joseon'), general: f => onh(f, 'rlord', 'hg_joseon'), elegun: f => gun2(f, 'cr_joseon', .95, -.95) },
  mughal: { ...RIDE('mughal'), elite: f => onh(f, 'relite', 'hb_mughal'), elegun: f => [['cm_mughal'], 'horse', [[f + '_rcamel', 'h', 'rider', [0, 2.16, -.46], 1.1]]] },
  mataram: { ...RIDE('mataram'), elegun: f => gun2(f, 'cl_mataram', .78) }, portu: { ...RIDE('portu'), general: f => onh(f, 'rlord', 'hg_portu'), elegun: f => gun2(f, 'cl_portu', .78) },
  arakan: { ...RIDE('arakan'), general: f => onele(f, 'general', 0, 'gp_arakan') }, makas: { ...RIDE('makas'), general: f => onh(f, 'rlord', 'hg_makas'), elegun: f => gun2(f, 'makas_lgun', .62, -.95) },
  vijaya: { ...RIDE('vijaya'), elephant: f => onele(f, 'elephant', 0, 'eb_vijaya'), general: f => onele(f, 'general', 0, 'gp_vijaya', 'eb_vijaya'),
    elegun: f => [['ele_b', 'hd_vijaya'], 'elephant', [['ay_emahout', 'neck', 'rider', [0, 2.93, .82], 1.1], [f + '_rbow', 'h', 'body', [-.24, 3.06, -.10], 1.05], [f + '_rbow', 'h', 'body', [.26, 3.06, -.45], 1.05], [f + '_rbow', 'h', 'body', [-.20, 3.06, -.85], 1.05]]] },
  otto: { ...RIDE('otto'), elephant: f => onh(f, 'rheavy', 'hb_otto'), general: f => onh(f, 'rlord', 'hg_otto'), cannon: f => gun2(f, 'cb_otto', 1.15, -.95), elegun: f => gun2(f, 'otto_lgun', .78) },
  spain: { ...RIDE('spain'), elephant: f => onh(f, 'rheavy'), general: f => onh(f, 'rlord', 'hg_spain'), elegun: f => gun2(f, 'spain_lgun', .78) },
  songhai: { ...RIDE('songhai'), elite: f => onh(f, 'relite', 'hb_songhai'), general: f => onh(f, 'rlord', 'hg_songhai'), elegun: f => [['songhai_camel'], 'horse', [[f + '_rcamel', 'h', 'rider', [0, 2.17, -.16], 1.1]]] },
  mamluk: { ...RIDE('mamluk'), elephant: f => onh(f, 'rheavy', 'hb_mamluk'), general: f => onh(f, 'rlord', 'hg_mamluk') },
}, crewOf = (f, u) => { if (SHIP[u]) return ship(f, u); const F = CREWF[f]; return F ? F[u] || (FAC[f].ride ? null : CREW[u]) : CREW[u]; };
let crewOk = false; const cut = n => { const i = n.lastIndexOf('_'), f = n.slice(0, i); return [f === 'ay' ? 'ayut' : f, n.slice(i + 1)]; };
export const crew = n => { if (!crewOk || SOL[n]) return false; const [f, u] = cut(n); const C = (f === 'ayut' || ARMY.has(f)) && crewOf(f, u); return !!C && C(f)[2].every(m => SOL[m[0]]); };
export const loadCrew = lv => Promise.all([loadModels('m_common'), loadModels('m_ayr'), loadSoldiers('ayr', lv)]).then(r => crewOk = r[2], e => { console.warn('crew', e); return false; });
export class CrewBatch {
  constructor(name, cap, scene, shadow = true) {
    const [f, u] = cut(name), [parts, kind, men] = crewOf(f, u)(f), P = poseOf(parts[0], kind), g = this.mesh = new THREE.Group(); scene.add(g); this.cart = kind === 'oxcart'; this.b = [new UnitBatch(parts, kind, cap, g, shadow), ...men.map(([n, set, bone, at, k, feet, zs]) => {
      const o = SOL[n], h = o.m.hip, j = bone && P.i(bone), L = new THREE.Matrix4().makeScale(k, k, k).setPosition(at[0] - h[0] * k, !bone ? 0 : feet ? at[1] : at[1] - h[1] * k, at[2] - h[2] * k), M = new THREE.Matrix4(), d = P.d;
      const seat = r => { const o = (r * P.nb + j) * 12; return M.set(d[o], d[o + 1], d[o + 2], d[o + 3], d[o + 4], d[o + 5], d[o + 6], d[o + 7], d[o + 8], d[o + 9], d[o + 10], d[o + 11], 0, 0, 0, 1).multiply(L); };
      const b = new SoldierBatch(n, cap * (zs?.length || 1), g, shadow, bones(o.m, o.B, o.m.sets[set], bone ? seat : () => L)); if (SHIP[u]) b.far = zs ? 3 : 2; if (zs) b.zs = zs; return b; // ไม่มีกระดูก = ยืนบนพื้นเอง
    })]; g.material = { dispose: () => this.b.forEach(b => b.mesh.material.dispose()) }; this.g = { dispose: () => this.b.forEach(b => b.g.dispose()) };
  }
  begin() { for (const b of this.b) b.begin(); }
  push(x, y, z, yaw, clip, frame, scale, tint, flash, id = 0) {
    const c = this.cart ? (clip === 4 ? 0 : clip === 2 ? 1 : clip) : clip; // เกวียนบรรทุกข้าวใช้ท่าโจมตีเป็นท่าเดิน
    this.b.forEach((b, i) => { const q = i ? id * 3.1 + i * 7.7 : id; if (!b.zs) return b.push(x, y, z, yaw, i ? c : clip, frame, scale, tint, flash, q); const s = Math.sin(yaw) * scale, k = Math.cos(yaw) * scale; b.zs.forEach((dz, j) => b.push(x + s * dz, y, z + k * dz, yaw, c, c < 2 ? (frame + j * .12 * FR / 6.2832) % FR : frame, scale, tint, flash, q + j * 5.3)); }); // พายไล่จังหวะกันตามลำเรือ
  }
  end() { for (const b of this.b) b.end(); }
}
