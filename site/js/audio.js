// เสียงสังเคราะห์ทั้งหมด: ดาบ ปืน ช้าง กลองศึก และทำนองคล้ายระนาด (บันไดเสียง 7 ขั้นเท่ากัน)
let A, out, mus, nb, on = true, last = {};
export function initAudio() { if (A) { A.resume?.(); return; } try { A = new (window.AudioContext || window.webkitAudioContext)(); } catch { return; } const c = A.createDynamicsCompressor(); c.connect(A.destination); out = A.createGain(); out.gain.value = .55; out.connect(c); mus = A.createGain(); mus.gain.value = .16; mus.connect(c); nb = A.createBuffer(1, A.sampleRate, A.sampleRate); const d = nb.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1; music(); }
export const setAudio = v => { on = v; if (A) { out.gain.value = v ? .55 : 0; mus.gain.value = v ? .16 : 0; } };
export const audioOn = () => on;
const env = (g, t, a, d, v) => { g.gain.setValueAtTime(0.0001, t); g.gain.linearRampToValueAtTime(v, t + a); g.gain.exponentialRampToValueAtTime(.0001, t + a + d); };
function noise(t, d, f, q, v, type = 'bandpass', f2) { const s = A.createBufferSource(); s.buffer = nb; s.loop = true; const b = A.createBiquadFilter(); b.type = type; b.frequency.setValueAtTime(f, t); if (f2) b.frequency.exponentialRampToValueAtTime(f2, t + d); b.Q.value = q; const g = A.createGain(); env(g, t, .003, d, v); s.connect(b).connect(g).connect(out); s.start(t, Math.random() * .8); s.stop(t + d + .05); }
function tone(t, f, d, v, type = 'sine', f2, dst = out, a = .004) { const o = A.createOscillator(); o.type = type; o.frequency.setValueAtTime(f, t); if (f2) o.frequency.exponentialRampToValueAtTime(f2, t + d); const g = A.createGain(); env(g, t, a, d, v); o.connect(g).connect(dst); o.start(t); o.stop(t + d + a + .05); }
const S = {
  hit: (t, v) => { const f = 1800 + Math.random() * 1800; noise(t, .07, 5200, 1.2, .25 * v); tone(t, f, .16, .05 * v, 'triangle'); tone(t, f * 2.41, .10, .03 * v, 'triangle'); },
  thud: (t, v) => { noise(t, .16, 220, .8, .8 * v, 'lowpass'); tone(t, 90, .18, .35 * v, 'sine', 45); },
  arrow: (t, v) => noise(t, .14, 2600, 1.4, .13 * v, 'bandpass', 900),
  gun: (t, v) => { noise(t, .05, 3500, .4, .7 * v, 'highpass'); noise(t, .32, 1300, .5, .7 * v, 'lowpass', 160); },
  boom: (t, v) => { noise(t, .9, 700, .4, 1.3 * v, 'lowpass', 60); tone(t, 95, .7, .9 * v, 'sine', 32); },
  trumpet: (t, v) => { for (const [f, k] of [[410, .11], [823, .07], [1236, .05]]) { tone(t, f, .75, k * v, 'sawtooth', f * 1.55, out, .09); } noise(t, .7, 1500, 2, .10 * v); },
  build: (t, v) => { for (let i = 0; i < 3; i++) noise(t + i * .13, .05, 900 + i * 90, 3, .5 * v); },
  drum: (t, v) => { for (let i = 0; i < 4; i++) { tone(t + i * .24, 120, .4, .6 * v, 'sine', 52); noise(t + i * .24, .06, 400, .7, .25 * v, 'lowpass'); } },
  gong: (t, v) => { for (const [f, k] of [[146, .3], [219, .14], [331, .09], [402, .06]]) tone(t, f, 2.6, k * v, 'sine', f * .985); },
  ui: (t, v) => tone(t, 640, .07, .10 * v, 'triangle', 820), bad: (t, v) => tone(t, 200, .16, .16 * v, 'square', 140), order: (t, v) => { tone(t, 420, .06, .09 * v, 'triangle'); tone(t + .06, 560, .08, .09 * v, 'triangle'); }, collapse: (t, v) => { noise(t, 1.4, 500, .5, 1.1 * v, 'lowpass', 70); for (let i = 0; i < 6; i++) noise(t + Math.random() * .9, .08, 700, 2, .4 * v); },
};
export function sfx(n, v = 1) { if (!A || !on || v < .03) return; const t = A.currentTime; if (t - (last[n] || -1) < ({ hit: .05, arrow: .05, gun: .05, trumpet: 3 }[n] || .03)) return; last[n] = t; S[n](t, v); }
function music() { // ทำนองแต่งใหม่แบบสุ่มมีโครง
  const sc = n => 262 * 2 ** (n / 7), motif = [[0, 2, 4, 2], [4, 5, 4, 2], [7, 5, 4, 5], [2, 4, 2, 0], [0, 4, 5, 7], [9, 7, 5, 4]]; let nx = A.currentTime + 1, bar = 0; const tk = () => { while (nx < A.currentTime + 1.2) { const rest = (bar >> 3) % 3 === 2; if (!rest) { const m = motif[(bar * 5 + (bar >> 2)) % motif.length]; m.forEach((n, i) => { for (const o of [0, 7]) { tone(nx + i * .3, sc(n + o - 7), .38, .32, 'sine', 0, mus); tone(nx + i * .3, sc(n + o - 7) * 3.9, .05, .07, 'sine', 0, mus); } if (bar % 2 && i % 2) tone(nx + i * .3 + .15, sc(n), .25, .16, 'sine', 0, mus); }); } if (bar % 4 === 0) for (const [f, k] of [[131, .5], [197, .2]]) tone(nx, f, 2.4, k, 'sine', f * .99, mus); if (bar % 2 === 0) { tone(nx, 100, .22, .55, 'sine', 62, mus); tone(nx + .9, 140, .14, .35, 'sine', 90, mus); } nx += 1.2; bar++; } setTimeout(tk, 400); }; tk();
}
let rg = null; export function rainSound(k) { // เสียงฝนต่อเนื่อง
  if (!A || (!rg && k < .02)) return; if (!rg) { const s = A.createBufferSource(), f = A.createBiquadFilter(), h = A.createBiquadFilter(); s.buffer = nb; s.loop = true; f.type = 'lowpass'; f.frequency.value = 5200; h.type = 'highpass'; h.frequency.value = 700; rg = A.createGain(); rg.gain.value = 0; s.connect(f).connect(h).connect(rg).connect(out); s.start(); } if (Math.abs((rg.k ?? 0) - k) > .02 || (!k && rg.k)) { rg.k = k; rg.gain.setTargetAtTime(k * .07, A.currentTime, .4); } }
