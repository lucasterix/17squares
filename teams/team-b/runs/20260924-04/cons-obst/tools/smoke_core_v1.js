'use strict';
// smoke test: core_v1 kernel (n=17, no tether) vs the verbatim cons-free runner copy; FD gradient check with tether.
const C = require('../lib/core_v1.js');
const CF = require('../comparator/cons_free_search.js');
const K = C.makeKernel(17);
const rng = C.makeRng(7, 7);
let maxd = 0;
for (let t = 0; t < 200; t++) {
  const z = new Float64Array(51); const L = 4.7;
  for (let i = 0; i < 17; i++) { z[3*i] = rng.range(0.5, L-0.5); z[3*i+1] = rng.range(0.5, L-0.5); z[3*i+2] = rng.range(-0.8, 0.8); }
  const g1 = new Float64Array(51), g2 = new Float64Array(51);
  const e1 = K.energy(z, L, g1), e2 = CF.energy(z, L, g2);
  maxd = Math.max(maxd, Math.abs(e1 - e2)); for (let k = 0; k < 51; k++) maxd = Math.max(maxd, Math.abs(g1[k] - g2[k]));
}
// FD with tether
const K5 = C.makeKernel(5); K5.T.w = 0.3; K5.T.anchor = new Float64Array(15).map((_, k) => 0.1 * k); K5.T.mask = [1, 0, 1, 0, 1];
const z = new Float64Array([0.6,0.7,0.3, 1.2,0.9,-0.2, 1.8,1.4,0.5, 0.9,1.7,0.1, 1.5,0.6,0.7]);
const g = new Float64Array(15); K5.energy(z, 2.2, g); let fdmax = 0;
for (let k = 0; k < 15; k++) { const zp = Float64Array.from(z), zm = Float64Array.from(z); zp[k] += 1e-7; zm[k] -= 1e-7; const d = (K5.energy(zp, 2.2, null) - K5.energy(zm, 2.2, null)) / 2e-7; fdmax = Math.max(fdmax, Math.abs(d - g[k]) / (1 + Math.abs(g[k]))); }
console.log(JSON.stringify({ max_abs_diff_vs_consfree_energy_and_gradient: maxd, fd_rel_err_with_tether: fdmax }));
