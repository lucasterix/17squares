'use strict';
// polish_batch.js OUT.json THRESH RUN_DIR...   (FLOAT DISCOVERY)
// SLP-polishes (slp.js) every retained configuration (summary.json "top") with L_best < THRESH and
// writes one record per configuration, with its provenance (campaign dir, start index, seed, params).
const fs = require('fs');
const path = require('path');
const { slp, minResidual } = require('./slp.js');
const N = 17, D = 3 * N;
const [out, thr, ...dirs] = process.argv.slice(2);
const recs = [];
for (const d of dirs) {
  const s = JSON.parse(fs.readFileSync(path.join(d, 'summary.json'), 'utf8'));
  for (const r of s.top) {
    if (!Number.isFinite(r.L_best) || r.L_best >= Number(thr)) continue;   // null = non-finite (SLP bug of run B4, see campaign record)
    const z = new Float64Array(D); r.config.squares.forEach((q, i) => { z[3 * i] = Number(q.x); z[3 * i + 1] = Number(q.y); z[3 * i + 2] = Number(q.theta); });
    const t0 = Date.now();
    const res = slp(z, Number(r.config.L), false);
    const m = minResidual(res.z, res.L);
    recs.push({ campaign_dir: d.replace(/\\/g, '/').replace(/\/$/, ''), family: s.family, base_seed: s.base_seed, start_idx: r.idx, start_seed: r.seed, params: r.params,
      L_runner: r.L_best, L_slp: res.L, min_residual_float: m, slp_ms: Date.now() - t0,
      config: { L: res.L.toPrecision(17), squares: [...Array(N).keys()].map(i => ({ x: res.z[3 * i].toPrecision(17), y: res.z[3 * i + 1].toPrecision(17), theta: res.z[3 * i + 2].toPrecision(17) })) } });
    console.log(s.family, r.idx, r.L_best.toPrecision(12), '->', res.L.toPrecision(15), m.toExponential(2));
  }
}
recs.sort((a, b) => a.L_slp - b.L_slp);
fs.writeFileSync(out, JSON.stringify({ method: 'slp.js vertex-level SLP polish of runner outputs (float discovery; not a certificate)', threshold: Number(thr), records: recs }, null, 1) + '\n');
