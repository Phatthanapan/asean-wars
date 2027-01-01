// ลายนิ้วมือของศึกบอทกับบอทตัวต่อตัว ใช้เทียบก่อนและหลังแก้กติกาว่าโหมดเดิมไม่เปลี่ยน  node test/same.mjs [วินาที]
globalThis.document = { createElement: () => ({ getContext: () => ({}) }) };
const { Sim, AI, DT, simSum } = await import('../site/js/sim.js'), T = +(process.argv[2] || 700);
for (const [map, a, b] of [['land', 'ayut', 'hongsa'], ['water', 'aceh', 'viet'], ['pass', 'japan', 'ming'], ['delta', 'lanxang', 'lovek'], ['siege', 'ayut', 'lanna']]) { const S = new Sim({ facs: [a, b], seed: 5, map }), A = [new AI(S, 0, 'hard'), new AI(S, 1, 'normal')], h = []; while (!S.over && S.t < T) { S.step(); for (const x of A) x.run(DT); S.ev.length = 0; if (S.tick % 1500 === 0) h.push(simSum(S).toString(36)); } console.log(map, h.join(' '), S.over?.win, Math.round(S.t), simSum(S)); }
