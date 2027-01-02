// คำสั่งของผู้เล่นทุกอย่างผ่านที่นี่ ทั้งเล่นคนเดียวและเล่นกับเพื่อน คำสั่งจากอีกเครื่องเชื่อไม่ได้ จึงตรวจทุกช่องก่อนใช้
import { UN, BL, SKILL } from './data.js'; import { Math } from './dmath.js'; import { H, FIELDS } from './world.js'; import { UPG, FORM } from './tactics.js';
const lord = c => [1, 2, 3].includes(c.g) ? c.g : 0, own = (o, k) => typeof k === 'string' && Object.hasOwn(o, k), num = v => typeof v === 'number' && Number.isFinite(v), lim = v => Math.max(1 - H, Math.min(H - 1, v)), pt = p => Array.isArray(p) && num(p[0]) && num(p[1]) ? [lim(p[0]), lim(p[1])] : null;
export function apply(S, team, c) { // คืนข้อความเมื่อทำไม่ได้ หรือผลของการสร้างกำแพง
  if (!c || S.over || S.teams[team]?.out) return null; const ids = Array.isArray(c.ids) ? [...new Set(c.ids.filter(i => Number.isInteger(i) && !S.ents.get(i)?.npc))].slice(0, 200) : [], xy = num(c.x) && num(c.z) ? [lim(c.x), lim(c.z)] : null, mine = k => ids.map(i => S.ents.get(i)).filter(e => e && e.k === 'u' && e.team === team && (!k || (e.type === 'cart') === (k === 'cart')));
  if (S.sc) { if (c.k === 'sc') return S.scCmd(c); const r = S.scBars(c); if (r) return r; } // กติกาของด่าน ดู scen.js
  switch (c.k) {
    case 'go': if (!xy) return null; S.order(team, ids, { t: c.slow ? 'move' : 'amove', x: xy[0], z: xy[1], lay: 1, mch: 1 }); return null;
    case 'hit': { const t = S.ents.get(c.id); if (t && S.foe(t.team, team)) S.order(team, ids, { t: 'attack', id: t.id }); return null; }
    case 'farm': { const L = mine('cart'); for (const e of L) { e.pad = null; if (c.back) e.back = 1; } S.order(team, L.map(e => e.id), Number.isInteger(c.f) && FIELDS[c.f] ? { t: 'harv', f: c.f } : { t: 'harv' }); return null; }
    case 'patrol': { const P = Array.isArray(c.pts) ? c.pts.slice(0, 7).map(pt).filter(Boolean) : []; if (P.length > 1) S.order(team, ids, { t: 'patrol', pts: P, lay: 1 }); return null; }
    case 'stop': S.order(team, ids, { t: 'idle' }); for (const e of mine()) e.hx = null; return null;
    case 'rally': { const b = S.ents.get(c.id); if (xy && b?.k === 'b' && b.team === team) b.rally = { x: xy[0], z: xy[1] }; return null; }
    case 'build': return own(BL, c.t) && c.t !== 'hq' && c.t !== 'wall' && xy ? S.build(team, c.t, ...xy) : null;
    case 'wall': { if (c.ring) return S.wallUp(team, S.ring(team)); const a = pt(c.a), b = pt(c.b); return a && b ? S.wallUp(team, S.plan(team, S.line(a, b))) : null; }
    case 'train': return own(UN, c.t) ? S.train(team, c.id, c.t) : null;
    case 'cancel': S.cancel(team, c.id); return null;
    case 'up': return own(UPG, c.u) ? S.upgrade(team, c.id, c.u) : null;
    case 'form': if (Number.isInteger(c.f) && FORM[c.f]) S.form(team, ids, c.f); return null;
    case 'sell': S.sell(team, c.id); return null;
    case 'repair': S.repair(team, c.id); return null;
    case 'cast': return own(SKILL, c.s) && (!SKILL[c.s].aim || xy) ? S.cast(team, c.s, ...(xy || [undefined, undefined]), lord(c)) : null;
    case 'chal': return S.challenge(team, lord(c));
    case 'king': return c.out ? S.kingOut(team) : S.kingIn(team); // กษัตริย์ออกศึกหรือเข้าวัง ดู lords.js
    case 'ans': S.answer(team, c.y ? 1 : 0); return null;
    case 'pick': if ([0, 1, 2].includes(c.m)) S.choose(team, c.m); return null;
    case 'give': { const T = S.teams[team], o = Number.isInteger(c.to) && c.to !== team ? S.teams[c.to] : null, n = num(c.n) ? Math.min(Math.floor(c.n), Math.floor(T.rice)) : 0; if (!o || o.out || !S.ally(c.to, team)) return null; if (n < 1) return 'เสบียงไม่พอ'; T.rice -= n; o.rice += n; S.ev.push({ e: 'gift', team, to: c.to, n }); return null; }
    case 'lev': return S.rl ? S.rlCall(team, String(c.n)) : 'เรียกทัพจากเมืองนี้ไม่ได้';
    case 'aid': return typeof c.f === 'string' ? S.aidCall(team, c.f) : S.aidMode(team, c.m);
    case 'gg': S.fall(team, 'gg'); return null;
  } return null;
}
