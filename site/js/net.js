// ต่อสองเครื่องเข้าหากันด้วยรหัสห้อง ไม่มีเซิร์ฟเวอร์ของเราเอง
// 1) นัดพบผ่านจุดรับส่งข้อความสาธารณะ (MQTT) หลายแห่งพร้อมกัน แห่งใดล่มก็ยังเหลือแห่งอื่น ทุกข้อความเข้ารหัสด้วยกุญแจที่ได้จากรหัสห้อง
// 2) ลองต่อตรงถึงกันด้วย WebRTC ถ้าเครือข่ายมือถือไม่ยอมให้ต่อตรง ใช้จุดรับส่งเดิมต่อไปได้เลย
const te = new TextEncoder(), td = new TextDecoder(), ABC = '23456789ABCDEFGHJKMNPQRSTUVWXYZ';
export const BROKERS = ['wss://broker.emqx.io:8084/mqtt', 'wss://broker.hivemq.com:8884/mqtt', 'wss://test.mosquitto.org:8081/mqtt'], ICE = [{ urls: ['stun:stun.l.google.com:19302', 'stun:stun.cloudflare.com:3478'] }];
const rnd = n => [...crypto.getRandomValues(new Uint8Array(n))].map(v => v.toString(16).padStart(2, '0')).join('');
export const newCode = () => { let s = ''; while (s.length < 6) { const v = crypto.getRandomValues(new Uint8Array(1))[0]; if (v < 248) s += ABC[v % 31]; } return s; };
export const cleanCode = s => String(s || '').toUpperCase().replace(/[^0-9A-Z]/g, ''), okCode = s => s.length === 6 && [...s].every(c => ABC.includes(c)), newId = () => rnd(8);

class Mqtt { // MQTT 3.1.1 เท่าที่เกมใช้: ต่อ รับหัวข้อเดียว ส่งแบบไม่รอรับรอง
  constructor(url, sub, onmsg, onup) { Object.assign(this, { url, sub, onmsg, onup }); this.up = false; this.n = 0; this.open(); }
  open() {
    if (this.dead) return; clearTimeout(this.tm); this.buf = new Uint8Array(0); let w; try { w = this.ws = new WebSocket(this.url, 'mqtt'); } catch { return this.retry(); } w.binaryType = 'arraybuffer'; this.at = Date.now();
    w.onopen = () => { const id = te.encode('aw' + rnd(8)); this.pkt(0x10, [0, 4, 77, 81, 84, 84, 4, 2, 0, 60, 0, id.length, ...id]); };
    w.onmessage = e => { if (w !== this.ws) return; this.at = Date.now(); this.feed(new Uint8Array(e.data)); }; w.onclose = () => { if (w === this.ws) this.retry(); }; w.onerror = () => { };
  }
  retry() { this.up = false; this.ws = null; if (this.dead) return; clearTimeout(this.tm); this.tm = setTimeout(() => this.open(), Math.min(15000, 700 * 2 ** this.n++)); }
  kick() { if (this.dead) return; if (!this.ws) { this.n = 0; this.open(); } else if (Date.now() - this.at > 40000) { const w = this.ws; this.ws = null; w.close(); this.n = 0; this.open(); } }
  pkt(h, body) { if (this.ws?.readyState !== 1) return; const L = []; let n = body.length; do { let b = n % 128; n = n / 128 | 0; if (n) b |= 128; L.push(b); } while (n); const o = new Uint8Array(1 + L.length + body.length); o[0] = h; o.set(L, 1); o.set(body, 1 + L.length); this.ws.send(o); }
  feed(a) { const b = new Uint8Array(this.buf.length + a.length); b.set(this.buf); b.set(a, this.buf.length); let p = 0; while (p + 2 <= b.length) { let n = 0, m = 1, q = p + 1, c; do { if (q >= b.length) { this.buf = b.slice(p); return; } c = b[q++]; n += (c & 127) * m; m *= 128; } while (c & 128 && m < 3e8); if (q + n > b.length) break; this.got(b[p] >> 4, b[p] & 15, b.subarray(q, q + n)); p = q + n; } this.buf = b.slice(p); }
  got(t, f, d) { if (t === 2) { if (d[1]) return this.ws.close(); const s = te.encode(this.sub); this.pkt(0x82, [0, 1, 0, s.length, ...s, 0]); } else if (t === 9) { if (d[2] === 128) return this.ws.close(); this.up = true; this.n = 0; this.onup(); } else if (t === 3) { const n = d[0] << 8 | d[1]; this.onmsg(d.slice(2 + n + (f & 6 ? 2 : 0)), this); } }
  pub(topic, data) { const t = te.encode(topic), o = new Uint8Array(2 + t.length + data.length); o[1] = t.length; o.set(t, 2); o.set(data, 2 + t.length); this.pkt(0x30, o); }
  ping() { if (this.up) this.pkt(0xC0, []); }
  close() { this.dead = true; clearTimeout(this.tm); this.ws?.close(); }
}

// ห้องหนึ่งห้อง: ส่งข้อความเรียงลำดับไม่มีหาย แม้เปลี่ยนเส้นทางหรือเน็ตหลุดชั่วคราว
// on = { peer(ใหม่), msg(ข้อความ), full(), ver(เวอร์ชันเขา), state() }
export class Room {
  constructor({ code, host, pid, ver, on, brokers = BROKERS, rtc = true }) { Object.assign(this, { code, host, pid, ver, on, brokers, rtc }); this.sid = rnd(6); this.old = new Set(); this.rtt = 300; this.reset(null); this.nets = []; this.seen = 0; this.ready = this.init(); this.ready.catch(e => { console.error(e); this.err = 1; on.state?.(); }); }
  reset(peer) { this.peer = peer; this.up = false; this.out = []; this.seq = 0; this.in = 0; this.hold = new Map(); this.parts = null; this.ackAt = 0; this.dcOff(); this.gen = 0; this.via = new Set(); }
  async init() {
    const k = await crypto.subtle.importKey('raw', te.encode('asean-wars:' + this.code), 'PBKDF2', false, ['deriveBits', 'deriveKey']), P = s => ({ name: 'PBKDF2', hash: 'SHA-256', salt: te.encode(s), iterations: 150000 });
    this.key = await crypto.subtle.deriveKey(P('aw-key'), k, { name: 'AES-GCM', length: 256 }, false, ['encrypt', 'decrypt']); const t = 'aw1/' + [...new Uint8Array(await crypto.subtle.deriveBits(P('aw-room'), k, 128))].map(v => v.toString(16).padStart(2, '0')).join(''); if (this.dead) return;
    this.tx = t + (this.host ? '/h' : '/g'); const rx = t + (this.host ? '/g' : '/h'); this.nets = this.brokers.map(u => new Mqtt(u, rx, (d, n) => this.raw(d, n), () => { this.hi(); this.on.state?.(); }));
    this.iv = setInterval(() => this.tick(), 200); this.wake = () => { if (document.hidden) return; for (const n of this.nets) n.kick(); this.hi(); }; addEventListener('online', this.wake); document.addEventListener('visibilitychange', this.wake);
  }
  get online() { return this.nets.some(n => n.up); }
  get direct() { return this.dc?.readyState === 'open' && Date.now() - this.dcAt < 3500; }
  get quiet() { return this.up ? Date.now() - this.seen : 1e9; } // ไม่ได้ยินจากเพื่อนมานานเท่าไร (มิลลิวินาที)
  // ---------- ส่ง ----------
  send(m) { if (!this.up) return; const s = JSON.stringify(m); if (s.length > 9000) { const n = Math.ceil(s.length / 8000), id = ++this.pn || (this.pn = 1); for (let i = 0; i < n; i++) this.put({ c: '_p', id, i, n, x: s.slice(i * 8000, i * 8000 + 8000) }); } else this.put(m); }
  put(m) { const o = { s: ++this.seq, m, at: Date.now() }; this.out.push(o); this.pk({ k: 'd', s: o.s, m }); }
  hi() { if (this.dead || !this.key) return; this.hiAt = Date.now(); this.pk({ k: 'hi', v: this.ver }, true); }
  pk(o, relay) { // เลือกเส้นทาง: ต่อตรงถ้าใช้ได้ ไม่อย่างนั้นส่งทุกจุดที่เคยได้ยินเพื่อน
    o.f = this.sid; o.p = this.pid; o.to = this.peer?.sid || ''; if (o.k !== 'hi') { o.a = this.in; this.ackAt = 0; } const s = JSON.stringify(o); if (!relay && this.direct) { try { this.dc.send(s); return; } catch { } } const L = this.via.size && !relay && [...this.via].some(n => n.up) ? [...this.via] : this.nets; this.seal(s).then(d => { for (const n of L) if (n.up) n.pub(this.tx, d); }).catch(() => { });
  }
  async seal(s) { const iv = crypto.getRandomValues(new Uint8Array(12)), c = new Uint8Array(await crypto.subtle.encrypt({ name: 'AES-GCM', iv }, this.key, te.encode(s))), o = new Uint8Array(12 + c.length); o.set(iv); o.set(c, 12); return o; }
  // ---------- รับ ----------
  async raw(d, net) { let o; try { o = JSON.parse(td.decode(await crypto.subtle.decrypt({ name: 'AES-GCM', iv: d.slice(0, 12) }, this.key, d.slice(12)))); } catch { return; } if (!this.dead) this.pkIn(o, net); }
  pkIn(o, net) {
    if (!o || typeof o.f !== 'string' || typeof o.p !== 'string' || o.p === this.pid || this.old.has(o.f)) return; const now = Date.now();
    if (o.k === 'full') { if (o.to === this.sid) this.on.full?.(); return; }
    if (o.f !== this.peer?.sid) { if (o.k !== 'hi') return; if (this.peer && o.p !== this.peer.pid && (this.locked || this.quiet < 8000)) { if (this.host && now - (this.fullAt || 0) > 1000) { this.fullAt = now; const t = JSON.stringify({ k: 'full', f: this.sid, p: this.pid, to: o.f }); this.seal(t).then(d => net?.pub(this.tx, d)); } return; }
      if (o.v !== this.ver) { if (now - (this.hiAt || 0) > 1000) this.hi(); return this.on.ver?.(String(o.v).slice(0, 12)); } if (this.peer) this.old.add(this.peer.sid); this.reset({ sid: o.f, pid: o.p }); }
    this.seen = now; if (net) this.via.add(net); else this.dcAt = now;
    if (o.to !== this.sid) { if (o.k === 'hi' && now - (this.hiAt || 0) > 150) this.hi(); return; } if (!this.up) { this.up = true; this.hi(); this.on.peer?.(); if (this.host) this.dial(); }
    if (Number.isInteger(o.a)) while (this.out.length && this.out[0].s <= o.a) this.out.shift();
    if (o.k === 'pi') this.pk({ k: 'po', t: o.t }); else if (o.k === 'po') { const r = now - o.t; if (r >= 0 && r < 9000) this.rtt += (r - this.rtt) * (r > this.rtt ? .5 : .2); }
    else if (o.k === 'd' && Number.isInteger(o.s)) { this.ackAt ||= now; if (o.s > this.in && o.s < this.in + 3000) this.hold.set(o.s, o.m); while (this.hold.has(this.in + 1)) { const m = this.hold.get(++this.in); this.hold.delete(this.in); this.deliver(m); } }
  }
  deliver(m) { if (!m || typeof m !== 'object') return; if (m.c === '_p') { if (!this.parts || this.parts.id !== m.id) this.parts = { id: m.id, x: [] }; this.parts.x.push(m.x); if (this.parts.x.length > 400) this.parts = null; else if (m.i === m.n - 1) { const s = this.parts.x.join(''); this.parts = null; try { m = JSON.parse(s); } catch { return; } this.on.msg(m); } } else if (m.c === '_s') this.sig(m).catch(e => console.warn('rtc', e)); else try { this.on.msg(m); } catch (e) { console.error(e); } }
  tick() {
    const now = Date.now(); if (now - (this.pgAt || 0) > 25000) { this.pgAt = now; for (const n of this.nets) n.ping(); } if (now - (this.hiAt || 0) > (this.up && this.quiet < 4000 ? 1e9 : 1800)) this.hi(); if (!this.up) return;
    if (now - (this.piAt || 0) > 1000) { this.piAt = now; this.pk({ k: 'pi', t: now }); } const rto = Math.max(350, this.rtt * 2); let n = 0; for (const o of this.out) { if (now - o.at < rto || n++ > 24) break; o.at = now; this.pk({ k: 'd', s: o.s, m: o.m }); } if (this.ackAt && now - this.ackAt > 120) this.pk({ k: 'ok' });
    if (this.host && this.rtc && !this.direct && now > (this.dialAt || 0) && this.quiet < 3000) this.dial();
  }
  // ---------- ต่อตรง ----------
  dcOff() { const p = this.pc; this.pc = this.dc = null; this.dcAt = 0; p?.close(); }
  rtcNew(g) { this.dcOff(); this.gen = g; const pc = this.pc = new RTCPeerConnection({ iceServers: this.ice || ICE }), dc = pc.createDataChannel('g', { negotiated: true, id: 0 }); this.cand = []; pc.onicecandidate = e => { if (e.candidate && pc === this.pc) this.put({ c: '_s', g, i: e.candidate.toJSON() }); }; dc.onopen = () => { if (pc === this.pc) { this.dc = dc; this.dcAt = Date.now(); this.on.state?.(); } }; dc.onclose = () => { if (this.dc === dc) { this.dc = null; this.on.state?.(); } }; dc.onmessage = e => { let o; try { o = JSON.parse(e.data); } catch { return; } if (pc === this.pc) this.pkIn(o, null); }; return pc; }
  async dial() { if (!this.rtc || typeof RTCPeerConnection === 'undefined') return; this.dials = (this.dials || 0) + 1; this.dialAt = Date.now() + Math.min(120000, 15000 * this.dials); const g = this.gen + 1, pc = this.rtcNew(g); await pc.setLocalDescription(await pc.createOffer()); if (pc === this.pc) this.put({ c: '_s', g, d: pc.localDescription.toJSON() }); }
  async sig(m) { if (!this.rtc || typeof RTCPeerConnection === 'undefined') return; if (m.d?.type === 'offer' && !this.host) { const pc = this.rtcNew(m.g); this.cand = (this.early || []).filter(e => e.g === m.g).map(e => e.i); this.early = []; await pc.setRemoteDescription(m.d); for (const c of this.cand.splice(0)) pc.addIceCandidate(c).catch(() => { }); await pc.setLocalDescription(await pc.createAnswer()); if (pc === this.pc) this.put({ c: '_s', g: m.g, d: pc.localDescription.toJSON() }); return; } if (m.i && m.g > this.gen) (this.early ??= []).push(m); if (m.g !== this.gen || !this.pc) return; const pc = this.pc; if (m.d) { await pc.setRemoteDescription(m.d); for (const c of this.cand.splice(0)) pc.addIceCandidate(c).catch(() => { }); } else if (m.i) { if (pc.remoteDescription) await pc.addIceCandidate(m.i).catch(() => { }); else this.cand.push(m.i); } }
  close() { this.dead = true; clearInterval(this.iv); this.dcOff(); for (const n of this.nets) n.close(); removeEventListener('online', this.wake); document.removeEventListener('visibilitychange', this.wake); }
}
// ย่อสถานะศึกก่อนส่ง
export const pack = async s => { if (typeof CompressionStream === 'undefined') return { z: 0, x: s }; const b = new Uint8Array(await new Response(new Blob([s]).stream().pipeThrough(new CompressionStream('gzip'))).arrayBuffer()); let t = ''; for (let i = 0; i < b.length; i += 8192) t += String.fromCharCode(...b.subarray(i, i + 8192)); return { z: 1, x: btoa(t) }; };
export const unpack = async o => { if (!o.z) return o.x; const b = Uint8Array.from(atob(o.x), c => c.charCodeAt(0)); return new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip'))).text(); };
