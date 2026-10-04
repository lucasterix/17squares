'use strict';
// cons-frame calibration accounting bench, version bench_v1 (DISCOVERY bookkeeping only).
// (1) CPU ms of one energy+gradient evaluation of the verbatim cons-free kernel (comparator/cons_free_search.js):
//     200 random configurations (makeRng(7777, k)) at L = 4.70, 1000 passes -> 200,000 evaluations.
// (2) CPU ms of one verbatim polishSLP(z, L, {iters: 300}) call (comparator/slp_polish.js) on the first 8 SLP inputs
//     (record.config, the dilation-repaired runner output = SLP input) of each CMP1 family (24 calls); the SLP output
//     side is compared with the recorded L_slp (bit-identical replay of the comparator's SLP on this host).
// C_SLP = (2) / (1): the evaluation-equivalent charged to every SLP call in BOTH arms.
// usage: node tools/bench_v1.js OUT.json
const fs = require('fs'), path = require('path');
const CF = require('../comparator/cons_free_search.js');
const { polishSLP } = require('../comparator/slp_polish.js');
const CMP1 = path.join(__dirname, '../../../20260924-04/cons-obst/campaigns/CMP1');
const N = 17, NV = 51;
function cpuMs(f) { const a = process.cpuUsage(); const r = f(); const b = process.cpuUsage(a); return [r, (b.user + b.system) / 1000]; }
const zs = [];
for (let k = 0; k < 200; k++) { const rng = CF.makeRng(7777, k); const z = new Float64Array(NV); for (let i = 0; i < N; i++) { z[3 * i] = rng.range(0.5, 4.2); z[3 * i + 1] = rng.range(0.5, 4.2); z[3 * i + 2] = rng.range(-0.78, 0.78); } zs.push(z); }
const g = new Float64Array(NV);
let acc = 0;
const [, eMs] = cpuMs(() => { for (let p = 0; p < 1000; p++) for (const z of zs) acc += CF.energy(z, 4.70, g); return acc; });
const perEval = eMs / 200000;
const slp = [];
for (const fam of ['uniform', 'grid', 'insert']) {
  const recs = fs.readFileSync(path.join(CMP1, fam, 'starts.jsonl'), 'utf8').split('\n').filter(Boolean).map(JSON.parse).filter(r => r.ok && r.L_slp !== undefined).slice(0, 8);
  for (const r of recs) {
    const z = new Float64Array(NV); r.config.squares.forEach((s, i) => { z[3 * i] = +s.x; z[3 * i + 1] = +s.y; z[3 * i + 2] = +s.theta; });
    const [sp, ms] = cpuMs(() => polishSLP(z, +r.config.L, { iters: 300 }));
    slp.push({ family: fam, start: r.start, cpu_ms: ms, L_out: sp.L, L_recorded: r.L_slp, identical: sp.L === r.L_slp });
  }
}
const slpMean = slp.reduce((a, b) => a + b.cpu_ms, 0) / slp.length;
const out = { tool: 'tools/bench_v1.js', energy_evals: 200000, energy_cpu_ms: eMs, cpu_ms_per_eval: perEval, slp_calls: slp.length, slp_mean_cpu_ms: slpMean,
  C_SLP_eval_equivalents: slpMean / perEval, slp_replay_identical: slp.filter(s => s.identical).length, slp };
fs.writeFileSync(process.argv[2], JSON.stringify(out, null, 1) + '\n');
console.log(JSON.stringify({ perEval, slpMean, C_SLP: out.C_SLP_eval_equivalents, identical: out.slp_replay_identical + '/' + slp.length }));
