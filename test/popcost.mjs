// ภาระของกติกาเมื่อทัพเต็มเพดานทุกฝ่ายและกำลังรบกัน (มิลลิวินาทีต่อจังหวะ 15 จังหวะต่อวินาที): node --preserve-symlinks test/popcost.mjs [แผนที่] [จำนวนฝ่าย] [ไพร่พลต่อฝ่าย]
globalThis.document = { createElement: () => ({ getContext: () => ({}) }) };
const { Sim, AI, DT } = await import('../site/js/sim.js'), { UN } = await import('../site/js/data.js'), [map = 'quad', n = '4', pop = '60'] = process.argv.slice(2);
const facs = ['ayut', 'hongsa', 'japan', 'viet'].slice(0, +n), S = new Sim({ facs, map, seed: 3 }); facs.forEach((_, i) => new AI(S, i, 'normal'));
const mix = ['sword', 'spear', 'bow', 'gun', 'sword', 'bow', 'horse', 'elite', 'spear', 'elephant', 'bow', 'cannon'];
const fill = () => facs.forEach((_, i) => { S.count(); const b = S.base[i]; for (let k = 0, p = S.teams[i].pop; p < +pop; k++) { const t = mix[k % 12]; S.addU(t, i, b.x * .35 + k % 12 * 2 - 11, b.z * .35 + (k / 12 | 0) * 2); p += UN[t].pop; } });
fill(); const T = []; let pk = 0; for (let i = 0; i < 1800 && !S.over; i++) { if (i % 300 === 299) fill(); const a = performance.now(); S.step(); S.think(DT); T.push(performance.now() - a); pk = Math.max(pk, [...S.ents.values()].filter(e => e.k === 'u').length); S.ev.length = 0; }
T.splice(0, 60); T.sort((a, b) => a - b); console.log(map, n + ' ฝ่าย ฝ่ายละ ' + pop, 'ทหารสูงสุด', pk, 'เฉลี่ย', (T.reduce((a, b) => a + b, 0) / T.length).toFixed(2), 'p95', T[T.length * .95 | 0].toFixed(1), 'p99', T[T.length * .99 | 0].toFixed(1), 'ms'); process.exit(0);
