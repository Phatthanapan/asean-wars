// โมเดลหน่วยรบ: โหลดเมช อบท่าเคลื่อนไหวลงเท็กซ์เจอร์ แล้ววาดแบบ instancing
import * as THREE from 'three';
import { CLOUD } from './world.js';
const M4 = THREE.Matrix4, V3 = THREE.Vector3;
export const FR = 24; // เฟรมต่อคลิป
const S = Math.sin, C = Math.cos, PI2 = Math.PI * 2;
const sm = (a, b, x) => { x = Math.min(1, Math.max(0, (x - a) / (b - a))); return x * x * (3 - 2 * x); };

/* ---- ท่าทาง: คืนค่า {ชื่อกระดูก:[rx,ry,rz], _y, _x, _scale} ตามเฟส t (0..1) ---- */
const human = {
  carry(w) { // แขนตอนถืออาวุธเฉยๆ
    return {
      melee: { uaR: [-.35, 0, -.05], faR: [-1.0, 0, 0], wpn: [.45, 0, 0], uaL: [-.45, 0, .1], faL: [-.9, .35, 0] },
      spear: { uaR: [-.3, 0, -.1], faR: [-1.1, 0, 0], wpn: [.0, 0, 0], uaL: [-.1, 0, .1], faL: [-.3, 0, 0] },
      bow: { uaR: [-.1, 0, 0], faR: [-.3, 0, 0], uaL: [-.35, 0, .1], faL: [-.5, 0, 0] },
      gun: { uaR: [-.35, 0, -.1], faR: [-1.35, .3, 0], wpn: [.75, .45, 0], uaL: [-.6, 0, 0], faL: [-1.15, -.6, 0] },
    }[w];
  },
  idle(t, w) { const p = { ...this.carry(w) }, b = S(t * PI2); p.hips = [.02 * b, .05 * b, 0]; p.head = [0, .25 * S(t * PI2 + 1), 0]; p._y = -.012 + .008 * b; p.thR = [-.08, 0, -.06]; p.thL = [.1, 0, .08]; p.shR = [.06, 0, 0]; return p; },
  walk(t, w, k = 1) {
    const p = {}, a = t * PI2, c = this.carry(w); for (const i in c) p[i] = [...c[i]];
    p.thR = [-.62 * k * S(a) - .1, 0, 0]; p.thL = [.62 * k * S(a) - .1, 0, 0];
    p.shR = [.15 + 1.0 * k * Math.max(0, C(a)), 0, 0]; p.shL = [.15 + 1.0 * k * Math.max(0, -C(a)), 0, 0];
    p.hips = [.13 * k, .10 * S(a), .03 * C(a)]; p.head = [-.1 * k, -.08 * S(a), 0]; p._y = -.03 + .035 * Math.abs(C(a));
    p.uaL = [p.uaL[0] - .3 * S(a), p.uaL[1], p.uaL[2]]; p.uaR = [p.uaR[0] + .22 * S(a), p.uaR[1], p.uaR[2]]; return p;
  },
  attack(t, w) {
    const p = {};
    if (w === 'melee') { const up = sm(0, .32, t) - sm(.36, .52, t), dn = sm(.36, .5, t) - sm(.7, 1, t); p.uaR = [-.35 - 2.1 * up - .7 * dn, .0 + .4 * dn, -.05 - .3 * up]; p.faR = [-1.0 - .5 * up + .75 * dn, 0, 0]; p.wpn = [.45 - .5 * up + .5 * dn, 0, 0]; p.uaL = [-.6, 0, .1]; p.faL = [-1.0, .4, 0]; p.hips = [.05 + .28 * dn - .1 * up, .4 * up - .45 * dn, 0]; p.head = [0, -.3 * up + .3 * dn, 0]; p.thR = [-.1 - .5 * dn, 0, -.05]; p.shR = [.2 + .4 * dn, 0, 0]; p.thL = [.2 + .2 * dn, 0, .06]; p.shL = [.15, 0, 0]; p._y = -.05 - .06 * dn; p._z = .12 * dn; }
    if (w === 'spear') { const bk = sm(0, .3, t) - sm(.35, .48, t), th = sm(.35, .48, t) - sm(.65, 1, t); p.uaR = [.35 * bk - .2 - .8 * th, 0, -.15]; p.faR = [-1.35 + .9 * th - .2 * bk, 0, 0]; p.wpn = [1.27 - .1 * th - .15 * bk, 0, 0]; p.uaL = [-.7 - .3 * th, 0, -.2]; p.faL = [-.8 + .3 * th, -.5, 0]; p.hips = [.12 + .2 * th, .35 * bk - .3 * th, 0]; p.head = [-.1, -.2 * bk + .25 * th, 0]; p.thR = [.15, 0, -.08]; p.thL = [-.35 - .3 * th, 0, .06]; p.shL = [.4 + .2 * th, 0, 0]; p.shR = [.25, 0, 0]; p._y = -.07; p._z = .15 * th; }
    if (w === 'bow') { const dr = sm(.12, .5, t) * (1 - sm(.56, .6, t)), on = 1 - .25 * sm(.75, .9, t) + .25 * sm(.9, 1, t); p.hips = [0, -1.0, 0]; p.head = [0, .95, 0]; p.uaL = [-1.52 * on, 0, 1.0]; p.faL = [0, 0, .05]; p.uaR = [-1.45 * on, 0, .5 - 1.95 * dr]; p.faR = [0, 0, .5 + 1.85 * dr]; p.thR = [.05, 0, -.2]; p.thL = [0, 0, .2]; p._y = -.03; }
    if (w === 'gun') { const aim = 1 - sm(.55, .72, t) + sm(.86, 1, t), kk = sm(.4, .43, t) - sm(.45, .56, t), q = 1 - aim; p.uaR = [-.55 * aim - .35 * q, 0, 0]; p.faR = [-1.75 * aim - 1.35 * q, .3 * q, 0]; p.wpn = [2.32 * aim + .55 * q - .22 * kk, .3 * q, 0]; p.uaL = [-1.42 * aim - .8 * q, 0, -.55 * aim - .2 * q]; p.faL = [-.6 * q, 0, -.18]; p.hips = [-.12 * kk + .05, 0, 0]; p.head = [.12 * aim, 0, .12 * aim]; p.thR = [.18, 0, -.06]; p.thL = [-.28, 0, .06]; p.shL = [.22, 0, 0]; p.shR = [.05, 0, 0]; p._y = -.035; p._z = -.05 * kk; }
    return p;
  },
  die(t) { const f = sm(.05, .7, t), b = sm(.62, .8, t) * (1 - sm(.8, 1, t)); return { _root: [-1.5 * f + .06 * b, .25 * f, 0], _y: -.78 * f, thR: [-.5 * f + .3 * sm(.7, 1, t), 0, -.15 * f], shR: [.9 * f - .4 * sm(.7, 1, t), 0, 0], thL: [-.1 * f, 0, .25 * f], shL: [.4 * f, 0, 0], uaR: [-.4 * f, 0, -1.2 * f], faR: [-.3, 0, 0], uaL: [-.3 * f, 0, .9 * f], faL: [-.5 * f, 0, 0], head: [.25 * f, .5 * f, 0] }; },
};
function quad(names, o) { // names: [FR,FL,BR,BL] ท่อนบน/ล่าง
  const legs = (t, k, gait) => { const p = {}; ['fR', 'fL', 'bR', 'bL'].forEach((n, i) => { const a = (t + gait[i]) * PI2; p[n + 'u'] = [-k * S(a), 0, 0]; const lift = Math.max(0, C(a)); p[n + 'l'] = [(n[0] === 'f' ? 1 : 1) * o.kn * k * lift * 2, 0, 0]; }); return p; };
  return {
    idle: t => ({ ...o.idle(t) }),
    walk: t => ({ ...legs(t, o.k, o.gait), ...o.move(t) }),
    attack: t => ({ ...o.attack(t) }),
    die: t => { const f = sm(0, .75, t); return { _root: [0, 0, 1.42 * f], _y: -o.dy * f, _x: 0, fRu: [-.3 * f, 0, 0], fLu: [.4 * f, 0, 0], bRu: [.3 * f, 0, 0], bLu: [-.2 * f, 0, 0], fRl: [.6 * f, 0, 0], bLl: [.5 * f, 0, 0], ...(o.die ? o.die(f) : {}) }; },
  };
}
const ANIM = {
  human: w => ({ idle: t => human.idle(t, w), walk: t => human.walk(t, w), attack: t => human.attack(t, w), die: t => human.die(t) }),
  elephant: () => quad(0, {
    k: .34, kn: .75, gait: [0, .5, .75, .25], dy: 1.05,
    idle: t => { const a = t * PI2; return { head: [.03 * S(a), .07 * S(a), 0], t1: [.06 * S(a), 0, .10 * S(a)], t2: [.08 * S(a + .7), 0, .14 * S(a + .5)], t3: [.12 * S(a + 1.4), 0, .16 * S(a + 1)], earR: [0, .38 * S(a * 2), 0], earL: [0, -.38 * S(a * 2), 0], tail: [0, 0, .25 * S(a * 2)], riderArm: [.04 * S(a), 0, 0] }; },
    move: t => { const a = t * PI2; return { _y: .035 * Math.abs(S(a)), body: [.012 * S(a * 2), 0, .03 * S(a)], head: [.07 * S(a * 2), 0, .03 * S(a)], t1: [.1 * S(a * 2 + 1), 0, .06 * S(a)], t2: [.12 * S(a * 2), 0, .1 * S(a + .5)], t3: [.15 * S(a * 2 - .8), 0, .12 * S(a + 1)], earR: [0, .3 * S(a * 2), 0], earL: [0, -.3 * S(a * 2), 0], tail: [0, 0, .3 * S(a)], rider: [.05 * S(a * 2), 0, 0] }; },
    attack: t => { const u = sm(0, .32, t) - sm(.36, .5, t), d = sm(.36, .5, t) - sm(.65, 1, t); return { body: [-.09 * u + .06 * d, 0, 0], head: [-.35 * u + .42 * d, .15 * u - .2 * d, 0], t1: [-.7 * u - .3 * d, 0, 0], t2: [-.9 * u - .1 * d, 0, 0], t3: [-1.0 * u, 0, 0], earR: [0, .7 * u, 0], earL: [0, -.7 * u, 0], fRu: [-.5 * u - .1 * d, 0, 0], fRl: [.8 * u, 0, 0], fLu: [.12 * d, 0, 0], riderArm: [-.9 * u + .7 * d, .5 * d, 0], rider: [.15 * d, 0, 0], _z: .35 * d }; },
    die: f => ({ head: [.2 * f, .2 * f, 0], t1: [-.3 * f, 0, 0], t2: [-.4 * f, 0, 0] }),
  }),
  horse: () => quad(0, {
    k: .72, kn: .8, gait: [0, .12, .55, .67], dy: .75,
    idle: t => { const a = t * PI2; return { neck: [.09 * S(a), .06 * S(a), 0], tail: [0, 0, .3 * S(a * 2)], fRu: [-.05, 0, 0], riderArm: [.05 * S(a), 0, 0] }; },
    move: t => { const a = t * PI2; return { _y: .07 * S(a) + .04, body: [.07 * S(a + 1), 0, 0], neck: [.16 * S(a + 2.4) + .15, 0, 0], tail: [-.7 + .15 * S(a), 0, 0], rider: [.18 - .07 * S(a + 1), 0, 0], riderArm: [.12 * S(a), 0, 0] }; },
    attack: t => { const u = sm(0, .32, t) - sm(.36, .5, t), d = sm(.36, .5, t) - sm(.65, 1, t); return { body: [-.22 * u + .05 * d, 0, 0], neck: [-.15 * u + .15 * d, 0, 0], fRu: [-.7 * u, 0, 0], fLu: [-.5 * u, 0, 0], fRl: [1.1 * u, 0, 0], fLl: [.9 * u, 0, 0], bRu: [.22 * u, 0, 0], bLu: [.22 * u, 0, 0], riderArm: [-.5 * u + 1.0 * d, .3 * d, 0], rider: [-.1 * u + .3 * d, 0, 0], _y: .05 * u }; },
  }),
  oxcart: () => {
    const mv = (t, load) => { const a = t * PI2, p = { wheel: [t * PI2 * .3, 0, 0], load: load }; for (const s of [-1, 1]) { const q = a + (s > 0 ? 1.3 : 0); p['fR' + s] = [-.38 * S(q), 0, 0]; p['fL' + s] = [.38 * S(q), 0, 0]; p['bR' + s] = [.38 * S(q + .6), 0, 0]; p['bL' + s] = [-.38 * S(q + .6), 0, 0]; p['hd' + s] = [.05 * S(q * 2), 0, 0]; } return p; };
    const id = (t, load) => { const a = t * PI2; return { load, 'hd-1': [.35 + .1 * S(a), 0, 0], hd1: [.08 * S(a), .1 * S(a), 0] }; };
    return { idle: t => id(t, 'hide'), walk: t => mv(t, 'hide'), attack: t => mv(t, null), die: t => ({ _root: [0, 0, .5 * sm(0, .5, t)], _y: -.5 * sm(0, 1, t) }), idle2: t => id(t, null) };
  },
  turtle: () => ({ idle: t => ({ ram: [0, 0, 0] }), walk: t => ({ wheel: [0, 0, 0], _y: .015 * Math.abs(S(t * PI2 * 2)), car: [.006 * S(t * PI2), 0, .008 * S(t * PI2 * 2)] }), attack: t => { const b = sm(0, .32, t) - sm(.36, .47, t), h = sm(.36, .47, t) - sm(.55, 1, t); return { _z: -.25 * b + .55 * h, car: [-.03 * b + .035 * h, 0, 0] }; }, die: t => ({ _root: [0, 0, .28 * sm(0, .4, t)], _y: -.45 * sm(0, .5, t) }) }),
  cannon: () => {
    const crew = (t, k) => { const a = t * PI2; return { ARl: [-k * S(a), 0, 0], ALl: [k * S(a), 0, 0], BRl: [k * S(a), 0, 0], BLl: [-k * S(a), 0, 0], wheel: [t * PI2 * .125 * (k ? 1 : 0), 0, 0] }; };
    return { idle: t => ({ A: [0, .3 * S(t * PI2), 0], B: [0, .2 * S(t * PI2 + 2), 0] }), walk: t => crew(t, .55), attack: t => { const k = sm(.4, .43, t) - sm(.45, .75, t); return { car: [-.05 * k, 0, 0], barrel: [-.08 - .1 * k, 0, 0], _z: -.45 * k, A: [0, -.8, 0], B: [0, .8, 0] }; }, die: t => ({ _root: [0, 0, .35 * sm(0, .4, t)], _y: -.25 * sm(0, .4, t), A: [-1.5 * sm(0, .6, t), 0, 0], B: [-1.5 * sm(.1, .8, t), 0, 0] }) };
  },
  elegun: () => { const e = ANIM.elephant(); return { ...e, idle: t => ({ ...e.idle(t) }), attack: t => { const k = sm(.4, .43, t) - sm(.45, .8, t); return { gun: [-.10 * k, 0, 0], body: [-.03 * k, 0, 0], head: [-.12 * k, 0, 0], earR: [0, .7 * k, 0], earL: [0, -.7 * k, 0], t1: [-.3 * k, 0, 0], _z: -.12 * k }; } }; },
  boat: n => {
    const row = (t, k, lift) => { const p = {}, a = t * PI2; for (let i = 0; i < +n; i++) { const q = a + i * .12, r = -.05 + .42 * k * S(q), u = lift + .30 * k * Math.max(0, C(q)); p['r' + i + 'R'] = [r, 0, -u]; p['r' + i + 'L'] = [r, 0, u]; } return p; };
    const sway = t => { const a = t * PI2; return { hull: [.008 * S(a), 0, .018 * S(a + 1)], _y: .03 * S(a) }; };
    return {
      idle: t => ({ ...row(t, .06, .26), ...sway(t), st: [0, .1 * S(t * PI2), 0] }), walk: t => ({ ...row(t, 1, 0), hull: [-.02 + .012 * S(t * PI2), 0, .012 * S(t * PI2 + 1)], _y: .03 * S(t * PI2), st: [0, .12 * S(t * PI2), 0] }),
      attack: t => { const k = sm(.4, .43, t) - sm(.45, .8, t); return { ...row(t, 0, .26), hull: [-.012 * k, 0, .03 * k], gun: [-.03 * k, 0, 0], mA: [-.10 * k, 0, 0], mB: [-.10 * k, 0, 0], gA: [0, -.5, 0], gB: [0, .5, 0], _z: -.22 * k }; },
      die: t => { const f = sm(0, .9, t), p = row(t, .4, .3); return { ...p, _root: [.10 * f, 0, .95 * sm(.05, .8, t)], _y: -1.1 * f }; },
    };
  },
};
export const CLIP = { idle: 0, walk: 1, attack: 2, die: 3, idle2: 4 };

function bakeBones(bones, clips) {
  const nb = bones.length, names = Object.keys(clips), data = new Float32Array(nb * 3 * 4 * FR * names.length), idx = {}; bones.forEach((b, i) => idx[b[0]] = i);
  const W = bones.map(() => new M4()), e = new THREE.Euler(), q = new THREE.Quaternion(), T = new V3(), one = new V3(1, 1, 1), L = new M4(), tmp = new M4();
  names.forEach((cn, ci) => {
    for (let f = 0; f < FR; f++) {
      const loop = cn !== 'die', t = loop ? f / FR : f / (FR - 1), p = clips[cn](t);
      const root = new M4(); if (p._root) root.makeRotationFromEuler(e.set(...p._root)); 
      if (p._root) { const py = bones[0][2][1]; root.premultiply(tmp.makeTranslation(0, py, 0)).multiply(tmp.makeTranslation(0, -py, 0)); }
      root.premultiply(tmp.makeTranslation(p._x || 0, p._y || 0, p._z || 0));
      bones.forEach((b, i) => {
        const r = p[b[0]] ?? [0, 0, 0], pv = b[2]; const hide = r === 'hide';
        q.setFromEuler(Array.isArray(r) ? e.set(...r) : e.set(0, 0, 0)); L.compose(T.set(...pv), q, hide ? new V3(.001, .001, .001) : one); L.multiply(tmp.makeTranslation(-pv[0], -pv[1], -pv[2]));
        W[i].multiplyMatrices(b[1] < 0 ? root : W[b[1]], L);
        const m = W[i].elements, o = ((ci * FR + f) * nb * 3 + i * 3) * 4;
        for (let r_ = 0; r_ < 3; r_++) for (let c = 0; c < 4; c++) data[o + r_ * 4 + c] = m[c * 4 + r_];
      });
    }
  });
  const tex = new THREE.DataTexture(data, nb * 3, FR * names.length, THREE.RGBAFormat, THREE.FloatType); tex.needsUpdate = true; return tex;
}

const META = {}, PK = {}; export const metaOf = k => META[k];
export function loadModels(f = 'models') { // โหลดทีละชุด ชุดที่โหลดแล้วไม่โหลดซ้ำ
  return PK[f] ??= (async () => { const r = await fetch(`assets/${f}.json`); if (!r.ok) throw new Error(f + ' ' + r.status); const M = await r.json(), b = atob(M._b), u = new Uint8Array(b.length); for (let i = 0; i < b.length; i++) u[i] = b.charCodeAt(i); delete M._b; for (const k in M) { M[k].B = u.buffer; META[k] = M[k]; } })().catch(e => { delete PK[f]; throw e; });
}
function geo(list) { // รวมหลายเมช (ตัว + หมวก) เป็นก้อนเดียว
  let n = 0, ni = 0; for (const k of list) { n += META[k].n; ni += META[k].i; }
  const pos = new Float32Array(n * 3), nor = new Int8Array(n * 4), col = new Uint8Array(n * 4), aux = new Uint8Array(n * 4), bi = new Uint8Array(n * 4), ix = new Uint16Array(ni); let o = 0, oi = 0;
  for (const k of list) {
    const m = META[k]; pos.set(new Float32Array(m.B, m.pos, m.n * 3), o * 3); nor.set(new Int8Array(m.B, m.nor, m.n * 4), o * 4); col.set(new Uint8Array(m.B, m.col, m.n * 4), o * 4); aux.set(new Uint8Array(m.B, m.aux, m.n * 4), o * 4); bi.set(new Uint8Array(m.B, m.bi, m.n * 4), o * 4);
    const s = new Uint16Array(m.B, m.idx, m.i); for (let i = 0; i < m.i; i++) ix[oi + i] = s[i] + o; o += m.n; oi += m.i;
  }
  const g = new THREE.InstancedBufferGeometry(); const A = (k, a, s, nm) => g.setAttribute(k, new THREE.BufferAttribute(a, s, nm));
  A('position', pos, 3); A('normal', nor, 4, true); A('vcol', col, 4, true); A('vaux', aux, 4, true); A('vbi', bi, 4, false); g.setIndex(new THREE.BufferAttribute(ix, 1)); return g;
}
let DET = 2; export const setUnitDetail = d => DET = d; // 0 ประหยัด 1 กลาง 2 สูง
export const shared = { time: { value: 0 }, hide: { value: null }, hideN: { value: null }, fogT: { value: null }, fogS: { value: 1 } };
export function setUnitShared(hide, fogT, size, time, hn) { if (time) shared.time = time; if (hn) shared.hideN.value = hn; shared.hide.value = hide; shared.fogT.value = fogT; shared.fogS.value = size; }

// กรองค่าเสีย (NaN, อนันต์) ตรวจจากบิตโดยตรง เพราะการ์ดจอ Apple ตัด isnan ทิ้งได้ และ min/max กับค่าเสียให้ผลไม่เหมือนกันในแต่ละรุ่น
export const SAFE = 'bool badC(vec3 c){ return any(equal(floatBitsToUint(c)&uvec3(0x7f800000u),uvec3(0x7f800000u)))||max(c.r,max(c.g,c.b))>200.; } vec3 safeC(vec3 c,float m){ return badC(c)?vec3(0.):clamp(c,0.,m); }';
const VPARS = `
attribute vec4 vcol; attribute vec4 vaux; attribute vec4 vbi; attribute vec4 iPos; attribute vec4 iAnim; attribute vec4 iTint;
uniform sampler2D boneT; uniform float nb;
varying vec4 vC; varying vec3 vA; varying vec3 vOP; varying vec3 vON; varying vec3 vTint; varying vec2 vWxz; varying float vFl; varying vec3 vHd; varying vec2 vM; varying float vWy; uniform vec4 heads[NH];
mat4 bm(float b,float row){ int y=int(row); int x=int(b+.5)*3; vec4 a=texelFetch(boneT,ivec2(x,y),0),c=texelFetch(boneT,ivec2(x+1,y),0),d=texelFetch(boneT,ivec2(x+2,y),0); return mat4(a.x,c.x,d.x,0.,a.y,c.y,d.y,0.,a.z,c.z,d.z,0.,a.w,c.w,d.w,1.); }
mat4 skin(){ float r0=iAnim.x*${FR}.,f=iAnim.y; float a=floor(f),k=f-a; float nx=iAnim.x==3.?min(a+1.,${FR - 1}.):mod(a+1.,${FR}.); mat4 A=bm(vbi.x,r0+a)*vaux.w+bm(vbi.y,r0+a)*(1.-vaux.w); mat4 B=bm(vbi.x,r0+nx)*vaux.w+bm(vbi.y,r0+nx)*(1.-vaux.w); return A*(1.-k)+B*k; }
mat3 yaw(){ float c=cos(iPos.w),s=sin(iPos.w); return mat3(c,0.,-s,0.,1.,0.,s,0.,c); }
`;
function mat(tex, nb, depth, heads, hum) {
  const H_ = heads.length ? heads.map(h => new THREE.Vector4(...h)) : [new THREE.Vector4(0, -99, 0, 1)], defs = `#define NH ${H_.length}\n#define HUM ${hum ? 1 : 0}\n#define DET ${DET}\n`;
  const m = depth ? new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking }) : new THREE.MeshStandardMaterial({ roughness: .8, metalness: 0, envMapIntensity: 1 });
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, { boneT: { value: tex }, nb: { value: nb }, big: { value: nb > 14 ? 1 : 0 }, hideT: shared.hide, hideN: shared.hideN, fogT: shared.fogT, fogS: shared.fogS, cT: shared.time, heads: { value: H_ } });
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\n' + defs + VPARS)
      .replace('#include <beginnormal_vertex>', 'mat4 SK=skin(); mat3 YW=yaw(); vec3 objectNormal=YW*(mat3(SK)*normal.xyz);')
      .replace('#include <begin_vertex>', (depth ? 'mat4 SK=skin(); mat3 YW=yaw();' : '') + 'vec3 transformed=YW*((SK*vec4(position,1.)).xyz*iAnim.z)+iPos.xyz; vC=vcol; vA=vaux.xyz; vOP=position; vON=normal.xyz; vTint=iTint.rgb; vFl=iTint.a; vWxz=transformed.xz; vWy=transformed.y; vM=vbi.zw/255.; { float bd=1e9; vHd=vec3(9.); for(int i=0;i<NH;i++){ vec3 q=(position-heads[i].xyz)/heads[i].w; float d=dot(q,q); if(d<bd){ bd=d; vHd=q; } } }');
    if (depth) { s.vertexShader = s.vertexShader.replace('#include <beginnormal_vertex>', ''); return; }
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>
${defs}
varying vec3 vHd; varying vec2 vM; varying float vWy; uniform float cT; ${CLOUD} ${SAFE}
vec2 dH; uniform sampler2D hideN; void nT(vec2 uv,float w,float a){ vec2 n=texture2D(hideN,uv).xy*2.-1.; dH-=w*a*vec2(dot(n,dFdx(uv)),dot(n,dFdy(uv))); } void nS(float g,float a){ dH+=a*cos(g)*vec2(dFdx(g),dFdy(g)); } void nT3(vec3 p,vec3 b,float a){ nT(p.zy,b.x,a); nT(p.xz,b.y,a); nT(p.xy,b.z,a); }
varying vec4 vC; varying vec3 vA; varying vec3 vOP; varying vec3 vON; varying vec3 vTint; varying vec2 vWxz; varying float vFl; uniform sampler2D hideT,fogT; uniform float fogS,big;`)
      .replace('#include <color_fragment>', `vec3 bw=pow(abs(vON),vec3(4.)); bw/=max(bw.x+bw.y+bw.z,1e-5); float tm=smoothstep(.42,.58,vC.a), gd=0.; if(vC.a>.15&&vC.a<.35){ float e; if(big>.5){ float cy=1.42+.05*sin(vOP.z*17.); e=min(min(vOP.y-cy,vOP.z+1.02),.42-vOP.z); e=max(e,min(min(vOP.y-2.35,(vOP.y-2.15)*.34-abs(vOP.x)),vOP.z-1.66)); } else { e=min(min(vOP.y-1.0,vOP.z+.44),.22-vOP.z); } float px=big>.5?.05:.028; tm=smoothstep(0.,.008,e); gd=tm*(1.-smoothstep(px,px+.008,e))+tm*(1.-smoothstep(px*.35,px*.5,abs(e-px*2.6))); if(big>.5){ vec2 q=fract(vec2(vOP.z,vOP.y)*4.5)-.5; gd=max(gd,tm*(1.-smoothstep(.10,.13,abs(q.x)+abs(q.y)))*step(.2,e)); } gd=clamp(gd,0.,1.);} 
 float hd=texture2D(hideT,vOP.zy*.8).r*bw.x+texture2D(hideT,vOP.xz*.8).r*bw.y+texture2D(hideT,vOP.xy*.8).r*bw.z;
 float skn=smoothstep(.45,.55,vM.x), hde=smoothstep(.45,.55,vM.y)*(1.-tm), met=step(.5,vA.y), clo=(1.-skn)*(1.-hde)*(1.-met)*max(tm,smoothstep(.72,.8,vA.z)); dH=vec2(0.); float eye=0., wrk=0.;
 vec3 bc=vC.rgb*vC.rgb;
#if DET>0
 vec3 sc3=vOP*(big>.5?1.7:5.5); float h2=texture2D(hideT,sc3.zy).r*bw.x+texture2D(hideT,sc3.xz+.37).r*bw.y+texture2D(hideT,sc3.xy+.71).r*bw.z;
 if(hde>.01){ float h3=texture2D(hideT,vOP.zy*3.9).r*bw.x+texture2D(hideT,vOP.xz*3.9).r*bw.y+texture2D(hideT,vOP.xy*3.9).r*bw.z; float fold=sin(vOP.y*26.+vOP.z*5.+h2*7.)*.5+.5; wrk=mix(h2,fold*h3,.35); if(hde>.5){ nT3(sc3,bw,.20); nT3(vOP*3.9,bw,.07); nS(vOP.y*26.+vOP.z*5.+sin(vOP.z*9.)*.8,.0060); } bc*=mix(1.,mix(.52,1.55,smoothstep(.25,.75,h2*.6+h3*.4)),hde); bc=mix(bc,vec3(.19,.115,.060),hde*clamp(smoothstep(1.0,.0,vOP.y)*.55+smoothstep(.45,.9,hd)*.22+smoothstep(.6,1.,vON.y)*.18,0.,.75)); }
 if(clo>.01){ float a=atan(vOP.x,abs(vOP.z)<1e-5?1e-5:vOP.z); float fy=HUM>0?vOP.y:vOP.y*.7; if(clo>.5){ float cr=step(.03,vOP.x*vOP.x+vOP.z*vOP.z)*(big>.5?2.:1.); nT3(sc3,bw,.07*cr); vec3 q=vOP*(big>.5?.5:1.); nS(q.x*58.+q.y*23.+q.z*31.,.0042*cr); nS(q.z*67.-q.y*17.+q.x*21.,.0036*cr); } bc*=mix(1.,.66+.62*h2,clo); vec2 wq=vec2(a*16.,vOP.y*52.); float fw=1.-smoothstep(.25,1.,fwidth(wq.y)); vec2 dq=abs(fract(wq*vec2(.9,.5))-.5); float dm=1.-smoothstep(.16,.24,dq.x+dq.y); bc=mix(bc,bc*1.9+vec3(.035,.022,.004),dm*fw*clo*.38*float(HUM)); 
  if(HUM>0){ float hem=smoothstep(.006,.0,abs(vOP.y-.565)-.014)+smoothstep(.004,.0,abs(vOP.y-.60)-.003); gd=max(gd,hem*clo*(1.-tm)*step(vOP.y,.7)); } }
 if(skn>.01){ vec3 f=vHd; float front=smoothstep(.035,.06,f.z)*step(dot(f,f),.03); vec2 e=vec2(abs(f.x)-.031,f.y-.012); float lid=dot(e*vec2(1.,1.9),e*vec2(1.,1.9)); eye=front*(1.-smoothstep(.00016,.00022,lid)); float iris=1.-smoothstep(.00005,.00008,dot(e*vec2(1.,1.1),e*vec2(1.,1.1)));
  float brow=front*(1.-smoothstep(.0035,.0065,abs(f.y-.041+e.x*e.x*14.-.06*e.x)))*(1.-smoothstep(.019,.024,abs(e.x))); float crease=front*smoothstep(.00050,.00024,lid)*(1.-eye); float mo=front*(1.-smoothstep(.022,.029,abs(f.x))); float lip=mo*(1.-smoothstep(.005,.010,abs(f.y+.052+abs(f.x)*.08))); float ml=mo*(1.-smoothstep(.0012,.0028,abs(f.y+.051))); float nost=front*(1.-smoothstep(.003,.006,length(vec2(abs(f.x)-.009,(f.y+.030)*1.5)))); float cheek=front*smoothstep(.045,.0,length(vec2(abs(f.x)-.045,f.y+.022)));
  float head=step(dot(f,f),.03); bc*=mix(1.,mix(.72,1.28,h2)*mix(.9,1.1,hd),skn); bc=mix(bc,bc*vec3(1.12,.86,.80),cheek*.5*skn); bc=mix(bc,bc*.42,crease*.8); bc=mix(bc,bc*vec3(.80,.42,.38),lip*.75); bc=mix(bc,bc*.16,max(ml,nost)); bc=mix(bc,vec3(.012,.009,.007),brow*.72); bc=mix(bc,mix(vec3(.50,.46,.40),vec3(.010,.006,.004),iris),eye);
  if(skn>.5) nT3(sc3*1.3,bw,.018); bc=mix(bc,bc*vec3(.72,.66,.60),skn*(1.-head)*smoothstep(.35,.0,vOP.y)*float(HUM)*.6); }
 if(met>.5) bc*=mix(.62,1.18,h2);
#endif
 bc=mix(bc,vTint*.8,tm); bc=mix(bc,vec3(.72,.42,.11),gd); bc*=mix(.62,1.35,hd); diffuseColor.rgb=bc*(1.+vFl);`)
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor=clamp(vA.z+(hd-.55)*.35,.08,1.);')
      .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
#if DET>0
 { vec3 sp=-vViewPosition, dx=dFdx(sp), dy=dFdy(sp), r1=cross(dy,normal), r2=cross(normal,dx); float dt=dot(dx,r1); float k=1.-smoothstep(.012,.06,length(dx)); vec3 g=sign(dt)*(dH.x*r1+dH.y*r2); float gl=length(g)/max(abs(dt),1e-9); g*=k*min(1.,1.1/max(gl,1e-4)); vec3 nn=abs(dt)*normal-g; float nl=dot(nn,nn); if(nl>1e-16) normal=nn*inversesqrt(nl); }
#endif`).replace('#include <metalnessmap_fragment>', 'float metalnessFactor=max(vA.y,gd*.7); roughnessFactor=mix(roughnessFactor,.4,gd); roughnessFactor=mix(roughnessFactor,.52-.14*hd,skn); roughnessFactor=mix(roughnessFactor,.12,eye);')
      .replace('#include <aomap_fragment>', 'float aoV=vA.x; { vec3 wn=inverseTransformDirection(normal,viewMatrix); float up=wn.y*.5+.5; vec3 amb=mix(vec3(.30,.20,.11),vec3(.34,.40,.50),up)*1.05; reflectedLight.indirectDiffuse+=amb*diffuseColor.rgb*(1.-metalnessFactor); float fr=pow(1.-clamp(dot(normal,normalize(vViewPosition)),0.,1.),3.); reflectedLight.indirectDiffuse+=fr*(.10+.30*up)*mix(diffuseColor.rgb,vec3(.5),.25)*vec3(1.,.93,.8); reflectedLight.indirectDiffuse+=skn*diffuseColor.rgb*vec3(.13,.05,.025); } reflectedLight.indirectDiffuse*=aoV; reflectedLight.indirectSpecular*=aoV; reflectedLight.directDiffuse*=mix(.55,1.,aoV);')
      .replace('#include <opaque_fragment>', 'outgoingLight*=cloudS(vWxz); outgoingLight*=mix(.42,1.,texture2D(fogT,vWxz/fogS+.5).g);\n outgoingLight=safeC(outgoingLight,2.6);\n#include <opaque_fragment>'); // จำกัดความจ้า ไม่งั้นพิกเซลเดียวที่เสียหรือจ้าเกินจะถูกแสงฟุ้งขยายเป็นจุดขาวแว๊ปๆ
  };
  m.customProgramCacheKey = () => 'unit' + (depth ? 'd' : '') + H_.length + (hum ? 'h' : '') + DET; return m;
}
// เมทริกซ์กระดูกของโมเดลหนึ่งตัว ให้คนที่นั่งอยู่บนหลังขยับตาม
export const poseOf = (part, kind) => { const b = META[part].bones, [k, w] = kind.split(':'); return { d: bakeBones(b, ANIM[k](w)).image.data, nb: b.length, i: n => b.findIndex(x => x[0] === n) }; };
export class UnitBatch {
  constructor(parts, anim, cap, scene, shadow = true, clips = null) { // clips: ท่าของตัวเองแทนชุด ANIM
    if (!DET) parts = parts.map(p => META[p + '_l'] ? p + '_l' : p); const heads = parts.flatMap(p => META[p].heads || []), hum = anim.startsWith('human');
    const bones = META[parts[0]].bones, [k, w] = anim.split(':'), tex = bakeBones(bones, clips || ANIM[k](w));
    this.g = geo(parts); this.cap = cap; this.n = 0;
    this.p = new THREE.InstancedBufferAttribute(new Float32Array(cap * 4), 4); this.a = new THREE.InstancedBufferAttribute(new Float32Array(cap * 4), 4); this.t = new THREE.InstancedBufferAttribute(new Float32Array(cap * 4), 4);
    for (const x of [this.p, this.a, this.t]) x.setUsage(THREE.DynamicDrawUsage); this.g.setAttribute('iPos', this.p); this.g.setAttribute('iAnim', this.a); this.g.setAttribute('iTint', this.t);
    this.mesh = new THREE.Mesh(this.g, mat(tex, bones.length, false, heads, hum)); this.mesh.customDepthMaterial = mat(tex, bones.length, true, heads, hum); this.mesh.frustumCulled = false; this.mesh.castShadow = shadow; this.mesh.receiveShadow = true; scene.add(this.mesh);
  }
  begin() { this.n = 0; }
  push(x, y, z, yaw, clip, frame, scale, tint, flash = 0) { if (this.n >= this.cap) return; const i = this.n++ * 4; this.p.array.set([x, y, z, yaw], i); this.a.array.set([clip, frame, scale, 0], i); this.t.array.set([tint.r, tint.g, tint.b, flash], i); }
  end() { this.g.instanceCount = this.n; this.mesh.visible = this.n > 0; for (const x of [this.p, this.a, this.t]) { x.clearUpdateRanges(); x.addUpdateRange(0, this.n * 4); x.needsUpdate = true; } }
}
