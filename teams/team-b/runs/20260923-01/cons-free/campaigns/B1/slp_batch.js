'use strict';
// cons-free: apply the SLP polisher (slp_polish.js) to every feasible record of one or more
// starts.jsonl files; writes <dir>/slp.jsonl with the polished side and 17-digit configuration.
// DISCOVERY floats only. Usage: node slp_batch.js [--below Lmax] DIR [DIR ...]
const fs = require('fs'), path = require('path');
const { polishSLP, residuals } = require('./slp_polish.js');
const N = 17;
const argv = process.argv.slice(2); let below = Infinity; const bi = argv.indexOf('--below'); if (bi >= 0) { below = parseFloat(argv[bi + 1]); argv.splice(bi, 2); }
for (const dir of argv) {
  const src = path.join(dir, 'starts.jsonl'); if (!fs.existsSync(src)) continue;
  const out = path.join(dir, 'slp.jsonl'); fs.writeFileSync(out, '');
  for (const line of fs.readFileSync(src, 'utf8').split('\n')) {
    if (!line.trim()) continue; const r = JSON.parse(line); if (!r.ok || !(r.L_repaired < below)) continue;
    const z = new Float64Array(3 * N); r.config.squares.forEach((s, i) => { z[3 * i] = +s.x; z[3 * i + 1] = +s.y; z[3 * i + 2] = +s.theta; });
    const p = polishSLP(z, +r.config.L, { iters: 300 });
    const res = residuals(p.z, p.L);
    const cfg = { L: p.L.toPrecision(17), squares: [] };
    for (let i = 0; i < N; i++) cfg.squares.push({ x: p.z[3 * i].toPrecision(17), y: p.z[3 * i + 1].toPrecision(17), theta: p.z[3 * i + 2].toPrecision(17) });
    fs.appendFileSync(out, JSON.stringify({ start: r.start, seed: r.seed, family: r.family, ok: true, L_in: r.L_repaired, L_slp: p.L, res_slp: res, accepted: p.hist.length, config: cfg, stats: { minimizations: 0 } }) + '\n');
  }
  console.log('done', dir);
}
