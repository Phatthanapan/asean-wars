// ภาพขั้นสุดท้าย: แสงฟุ้ง เงาซอกมุม และปรับสี ใช้เฉพาะกราฟิกระดับกลางกับสูง
import * as THREE from 'three';
import { SAFE } from './units3d.js';
const VS = 'varying vec2 u; void main(){ u=position.xy*.5+.5; gl_Position=vec4(position.xy,0.,1.); }';
// ขอบเงา: three หมุนจุดสุ่มตามลายทแยงของพิกเซล ซึ่งเห็นเป็นเส้นเมื่อภาพถูกขยาย ใช้มุมเดียวแทน ขอบเงายังนุ่มเท่าเดิม
export function calmShadow() { const a = 'interleavedGradientNoise( gl_FragCoord.xy ) * PI2', C = THREE.ShaderChunk, k = 'shadowmap_pars_fragment'; if (!C[k].includes(a)) console.warn('calmShadow: three เปลี่ยนโค้ดเงา'); C[k] = C[k].replaceAll(a, '0.6'); }
// อ่านความลึกด้วยเลขพิกเซลตรงๆ (texelFetch) เพราะภาพนี้เล็กกว่าครึ่งหนึ่ง จุดกึ่งกลางจึงตกบนรอยต่อพิกเซลพอดี ถ้าใช้ texture2D การ์ดจอแต่ละรุ่นปัดเศษไม่เหมือนกันแล้วเกิดเส้นคลื่น
// เม็ดภาพแบบสุ่ม กันสีไล่ระดับเป็นขั้น ห้ามใช้ลายที่มีแบบแผน เพราะเมื่อเบราว์เซอร์ขยายภาพให้เต็มจอ iPad ลายจะซ้อนกันเป็นเส้นคลื่น
// พิกเซลเสีย (NaN) ใช้สีของเพื่อนบ้านแทน และไม่ให้เข้าแสงฟุ้ง
// ห้ามเขียนภาษาไทยในโค้ด shader เพราะเบราว์เซอร์บางตัวไม่รับอักษรนอก ASCII
export class Post {
  static ok(R) { return R.extensions.has('EXT_color_buffer_float') || R.extensions.has('EXT_color_buffer_half_float'); }
  constructor(R, lv) {
    this.R = R; this.lv = lv; const H = { type: THREE.HalfFloatType, depthBuffer: false, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter };
    this.rt = new THREE.WebGLRenderTarget(4, 4, { type: THREE.HalfFloatType, samples: lv > 1 ? 4 : 2 }); if (lv > 1) { this.rt.depthTexture = new THREE.DepthTexture(4, 4, THREE.UnsignedIntType); this.ao = new THREE.WebGLRenderTarget(4, 4, { depthBuffer: false }); }
    this.b = [0, 1, 2, 3].map(() => new THREE.WebGLRenderTarget(4, 4, H)); this.up = [0, 1, 2].map(() => new THREE.WebGLRenderTarget(4, 4, H));
    const mk = (fs, un, o = {}) => new THREE.ShaderMaterial({ vertexShader: VS, fragmentShader: 'varying vec2 u;\n' + fs, uniforms: un, depthTest: false, depthWrite: false, toneMapped: false, ...o }), U = v => ({ value: v });
    this.mD = mk(SAFE + ' uniform sampler2D t; uniform vec2 px; uniform float th; vec3 S(vec2 q){ return safeC(texture2D(t,q).rgb,8.); } void main(){ vec3 c=S(u)*.5; c+=(S(u+px)+S(u-px)+S(u+vec2(px.x,-px.y))+S(u+vec2(-px.x,px.y)))*.125; float l=max(c.r,max(c.g,c.b)); c*=th>0.?smoothstep(th,th*2.2,l):1.; gl_FragColor=vec4(c,1.); }', { t: U(null), px: U(new THREE.Vector2()), th: U(0) });
    this.mU = mk('uniform sampler2D t,s; uniform vec2 px; void main(){ vec3 c=vec3(0.); for(int i=-1;i<=1;i++)for(int j=-1;j<=1;j++) c+=texture2D(t,u+vec2(i,j)*px).rgb*(i==0?2.:1.)*(j==0?2.:1.)/16.; gl_FragColor=vec4(c*.9+texture2D(s,u).rgb,1.); }', { t: U(null), s: U(null), px: U(new THREE.Vector2()) });
    if (lv > 1) this.mA = mk(`uniform highp sampler2D d; uniform mat4 ip; uniform vec2 px; uniform float pk;
vec3 P(ivec2 i){ i=clamp(i,ivec2(0),textureSize(d,0)-1); vec4 a=ip*vec4(vec3((vec2(i)+.5)*px,texelFetch(d,i,0).r)*2.-1.,1.); return a.xyz/a.w; }
void main(){ ivec2 c=ivec2(gl_FragCoord.xy)*2; vec2 w=(vec2(c)+.5)*px; vec3 p=P(c); vec3 l=p-P(c-ivec2(1,0)),r=P(c+ivec2(1,0))-p,b=p-P(c-ivec2(0,1)),t=P(c+ivec2(0,1))-p; vec3 n=normalize(cross(abs(l.z)<abs(r.z)?l:r,abs(b.z)<abs(t.z)?b:t)); float ro=6.283*fract(52.9829*fract(dot(gl_FragCoord.xy,vec2(.06711,.00584)))), R=1.5, o=0.; float s=min(R*pk/-p.z,.10);
for(int i=0;i<12;i++){ float k=(float(i)+.5)/12.,a=ro+k*17.3; vec2 q=w+vec2(cos(a),sin(a)*px.y/px.x)*s*sqrt(k); vec3 v=P(ivec2(floor(q/px)))-p; float dd=dot(v,v); o+=max(0.,dot(n,v)/sqrt(dd+1e-4)-.12)*smoothstep(R*R*2.,0.,dd); } gl_FragColor=vec4(vec3(clamp(1.-o/12.*2.6,0.,1.)),1.); }`, { d: U(null), ip: U(new THREE.Matrix4()), px: U(new THREE.Vector2()), pk: U(1) });
    this.mC = mk(`${SAFE} uniform sampler2D t,bl,ao; uniform vec2 px; uniform float tm;
float hs(vec2 p){ vec3 q=fract(p.xyx*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); }
void main(){ vec3 c=texture2D(t,u).rgb, m=vec3(0.); float n=0.; for(int i=0;i<4;i++){ vec3 s=texture2D(t,u+(i<2?vec2(float(i)*2.-1.,0.):vec2(0.,float(i)*2.-5.))*px).rgb; if(!badC(s)){ m+=s; n+=1.; } }
 m=n>0.?m/n:vec3(0.); if(badC(c)) c=m;
 c=max(c+clamp(c-m,-.15,.15)*.28,0.);
#if LV>1
 float a=0.; for(int i=0;i<4;i++)for(int j=0;j<4;j++) a+=texture2D(ao,u+(vec2(i,j)-1.5)*px*2.).r; a/=16.; c*=mix(vec3(.34,.30,.27),vec3(1.),a);
#endif
 c+=texture2D(bl,u).rgb*.13; gl_FragColor=vec4(c,1.);
 #include <tonemapping_fragment>
 #include <colorspace_fragment>
 vec3 g=clamp(gl_FragColor.rgb,0.,1.); g=mix(g,g*g*(3.-2.*g),.30); float l=dot(g,vec3(.2126,.7152,.0722)); g=mix(vec3(l),g,1.07); g+=mix(vec3(-.008,.002,.012),vec3(.016,.006,-.014),smoothstep(.1,.75,l)); g+=(hs(gl_FragCoord.xy+fract(tm)*61.)+hs(gl_FragCoord.yx+fract(tm)*37.+19.)-1.)*.006; gl_FragColor=vec4(g,1.); }`, { t: U(null), bl: U(null), ao: U(null), px: U(new THREE.Vector2()), tm: U(0) }, { toneMapped: true, defines: { LV: lv } });
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 3, -1, 0, -1, 3, 0], 3)); this.q = new THREE.Mesh(g, this.mC); this.q.frustumCulled = false; this.c = new THREE.Camera(); this.s = new THREE.Scene(); this.s.add(this.q);
  }
  size(w, h) { w = Math.max(8, w | 0); h = Math.max(8, h | 0); this.w = w; this.h = h; this.rt.setSize(w, h); this.ao?.setSize(w >> 1, h >> 1); this.b.forEach((b, i) => b.setSize(Math.max(2, w >> i + 2), Math.max(2, h >> i + 2))); this.up.forEach((b, i) => b.setSize(Math.max(2, w >> i + 2), Math.max(2, h >> i + 2))); }
  pass(m, t) { this.q.material = m; this.R.setRenderTarget(t); this.R.render(this.s, this.c); }
  render(scene, cam, tm) {
    const R = this.R; R.setRenderTarget(this.rt); R.render(scene, cam); const sa = R.shadowMap.autoUpdate; R.shadowMap.autoUpdate = false; let src = this.rt.texture, w = this.w, h = this.h;
    this.b.forEach((b, i) => { const u = this.mD.uniforms; u.t.value = src; u.px.value.set(1 / w, 1 / h); u.th.value = i ? 0 : .85; this.pass(this.mD, b); src = b.texture; w = b.width; h = b.height; });
    for (let i = 2; i >= 0; i--) { const u = this.mU.uniforms, f = i === 2 ? this.b[3] : this.up[i + 1]; u.t.value = f.texture; u.s.value = this.b[i].texture; u.px.value.set(1 / f.width, 1 / f.height); this.pass(this.mU, this.up[i]); }
    if (this.ao) { const u = this.mA.uniforms; u.d.value = this.rt.depthTexture; u.ip.value.copy(cam.projectionMatrixInverse); u.px.value.set(1 / this.w, 1 / this.h); u.pk.value = cam.projectionMatrix.elements[0] * .5; this.pass(this.mA, this.ao); }
    const u = this.mC.uniforms; u.t.value = this.rt.texture; u.bl.value = this.up[0].texture; u.ao.value = this.ao?.texture ?? null; u.px.value.set(1 / this.w, 1 / this.h); u.tm.value = tm; this.pass(this.mC, null); R.shadowMap.autoUpdate = sa;
  }
}
