'use strict';
// cons-free: apply the SLP polisher (slp_polish.js) post hoc to the records of one or more
// starts.jsonl files. Feasible records start from their runner configuration ("config");
// near-feasible fixed-L records start from their least-violation configuration, which
// polishSLP first dilation-repairs into a float packing. Writes <dir>/<tag>.jsonl.
// DISCOVERY floats only. Usage: node slp_batch.js [--below Lmax] [--tag slp2] DIR [DIR ...]
const fs = require('fs'), path = require('path');
const { polishSLP, residuals } = require('./slp_polish.js');
const N = 17;
const argv = process.argv.slice(2);
let below = Infinity, tag = 'slp';
let bi = argv.indexOf('--below'); if (bi >= 0) { below = parseFloat(argv[bi + 1]); argv.splice(bi, 2); }
bi = argv.indexOf('--tag'); if (bi >= 0) { tag = argv[bi + 1]; argv.splice(bi, 2); }
for (const dir of argv) {
  const src = path.join(dir, 'starts.jsonl'); if (!fs.existsSync(src)) continue;
  const out = path.join(dir, tag + '.jsonl'); fs.writeFileSync(out, '');
  let n = 0;
  for (const line of fs.readFileSync(src, 'utf8').split('\n')) {
    if (!line.trim()) continue; const r = JSON.parse(line);
    let cfg = null, kind = null;
    if (r.ok && r.L_repaired < below) { cfg = r.config; kind = 'feasible'; }
    else if (!r.ok && r.near && r.near.L_after_dilation_repair < below) { cfg = r.near.config_infeasible_at_target; kind = 'near_repaired_slp'; }
    if (!cfg) continue;
    const z = new Float64Array(3 * N); cfg.squares.forEach((s, i) => { z[3 * i] = +s.x; z[3 * i + 1] = +s.y; z[3 * i + 2] = +s.theta; });
    const p = polishSLP(z, +cfg.L, { iters: 300 });
    const res = residuals(p.z, p.L);
    const out_cfg = { L: p.L.toPrecision(17), squares: [] };
    for (let i = 0; i < N; i++) out_cfg.squares.push({ x: p.z[3 * i].toPrecision(17), y: p.z[3 * i + 1].toPrecision(17), theta: p.z[3 * i + 2].toPrecision(17) });
    fs.appendFileSync(out, JSON.stringify({ start: r.start, seed: r.seed, family: r.family, kind, L_in: +cfg.L, L_slp: p.L, res_slp: res, accepted: p.hist.length, failed: p.failed || null, config: out_cfg }) + '\n');
    n++;
  }
  console.log('done', dir, n);
}
