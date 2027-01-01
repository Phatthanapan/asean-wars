// แผงตรวจภาพ เปิดด้วยลิงก์ที่ต่อท้าย ?pic=1 ใช้หาว่าภาพเพี้ยนบนเครื่องของผู้เล่นมาจากส่วนไหน ผู้เล่นทั่วไปไม่เห็น
export function picPanel(G) {
  const ON = {}, D = document, box = D.createElement('div'), info = D.createElement('div');
  box.id = 'pic'; box.style.cssText = 'position:fixed;left:50%;top:30%;transform:translateX(-50%);z-index:60;display:flex;flex-wrap:wrap;gap:6px;justify-content:center;max-width:min(620px,94vw);padding:8px;border-radius:8px;background:rgba(20,8,5,.86);color:#ffe9c0;font:600 15px Sarabun,sans-serif';
  info.style.cssText = 'width:100%;text-align:center;font-size:12px;font-weight:400'; const gl = G.R.getContext(), x = gl.getExtension('WEBGL_debug_renderer_info'), gpu = x ? gl.getParameter(x.UNMASKED_RENDERER_WEBGL) : gl.getParameter(gl.RENDERER);
  const T = { // ชื่อปุ่ม, ทำเมื่อกดปิดหรือเปิดกลับ
    shadow: ['เงา', off => { G.L.castShadow = !off; }],
    water: ['น้ำ', () => { }],
    post: ['แต่งแสงสี', off => G.post(!off)],
    full: ['ย่อภาพ', off => G.full(off)],
  };
  for (const k in T) { const b = D.createElement('button'), [n, f] = T[k], ren = () => { b.textContent = `${n}: ${ON[k] ? 'ปิด' : 'เปิด'}`; b.style.background = ON[k] ? '#8a2b1c' : '#3c5a2a'; }; b.dataset.p = k; b.style.cssText = 'min-height:44px;padding:0 14px;border:0;border-radius:6px;color:#fff;font:inherit'; b.onclick = () => { ON[k] = !ON[k]; f(ON[k]); ren(); }; ren(); box.append(b); }
  box.append(info); D.body.append(box);
  setInterval(() => { // น้ำถูกสร้างใหม่ทุกครั้งที่เปลี่ยนแผนที่ จึงสั่งซ้ำเรื่อยๆ
    G.scene.traverse(o => { if (o.material?.name === 'water') o.visible = !ON.water; });
    const c = G.R.domElement, r = c.getBoundingClientRect(); info.textContent = `${G.v} ${G.q} ภาพ ${c.width}x${c.height} จอ ${Math.round(r.width * devicePixelRatio)}x${Math.round(r.height * devicePixelRatio)} x${devicePixelRatio} ${Math.round(G.fps)} เฟรม ${gpu}`;
  }, 500);
}
