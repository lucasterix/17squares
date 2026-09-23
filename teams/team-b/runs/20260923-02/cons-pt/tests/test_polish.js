'use strict';
// Exploratory test of polish strategies on E1 (dilated / perturbed). Discovery only.
const C = require('../ptcore_v1.js');
const fs = require('fs'), path = require('path');
const N = C.N;
const e1 = JSON.parse(fs.readFileSync(path.join(__dirname, '..', 'refs', 'E1_float.json'), 'utf8'));
const zE1 = new Float64Array(3 * N);
e1.squares.forEach((s, i) => { zE1[3 * i] = s.x; zE1[3 * i + 1] = s.y; zE1[3 * i + 2] = s.theta; });

function compress(z, L, opt) {
  let d = opt.d0 || 1e-3, evals = 0, trials = 0;
  const zt = new Float64Array(3 * N);
  while (d > (opt.dmin || 1e-10) && trials < (opt.maxTrials || 400)) {
    trials++;
    const Lt = L - d, k = Lt / L;
    zt.set(z); for (let i = 0; i < N; i++) { zt[3 * i] *= k; zt[3 * i + 1] *= k; }
    const st = { quenches: 0, evals: 0 };
    const E = C.quench(zt, Lt, opt.qIter || 2000, st); evals += st.evals;
    if (E <= (opt.eAcc || 1e-24)) { z.set(zt); L = Lt; d = Math.min(d * 2, opt.dmax || 5e-3); }
    else d *= 0.25;
  }
  return { L, trials, evals };
}
const rng = new C.RNG(99);
const out = [];
for (const [label, k, noise] of [['E1x1.002', 1.002, 0], ['E1x1.01', 1.01, 0], ['E1x1.01+noise0.02', 1.01, 0.02], ['E1x1.005+noise0.05', 1.005, 0.05]]) {
  const z = Float64Array.from(zE1);
  for (let i = 0; i < N; i++) { z[3 * i] *= k; z[3 * i + 1] *= k; z[3 * i] += noise * rng.normal(); z[3 * i + 1] += noise * rng.normal(); z[3 * i + 2] += noise * rng.normal(); }
  let L = e1.L * k;
  C.quench(z, L, 3000, null);
  const t0 = Date.now();
  const r = compress(z, L, {});
  const t1 = Date.now();
  const P = C.polish(z, r.L, [{ mu: 1e8, m: 1e-9, it: 3000 }, { mu: 1e10, m: 1e-10, it: 3000 }, { mu: 1e12, m: 1e-10, it: 3000 }]);
  const t2 = Date.now();
  const last = P[P.length - 1];
  out.push({ label, compressL: r.L, compress_minus_U: r.L - C.U_FLOAT, trials: r.trials, evals: r.evals, ms_compress: t1 - t0,
    polish: P.map(p => ({ mu: p.mu, it: p.iters, reason: p.reason, LminusU: p.L - C.U_FLOAT, minW: p.res.minWall, minP: p.res.minPair })), ms_polish: t2 - t1,
    dE1: C.trimDist(C.normForm(last.z, last.L), C.normForm(zE1, e1.L), Infinity) });
}
console.log(JSON.stringify(out, null, 1));
