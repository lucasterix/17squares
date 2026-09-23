'use strict';
// Smoke test (discovery): polish E1, then re-optimise small random perturbations.
// Replay: node smoke.js   (from this directory)
const P = require('./pack.js');
const path = require('path');
const E1 = P.loadE1(path.join(__dirname, '../../../../../archive/legacy_workspace/candidate_data.json'));
const U = E1.L;
let t = Date.now();
const r0 = P.residuals(E1.z, E1.L);
console.log('E1 float residuals', r0.wall, r0.pair);
const out = P.slp(E1.z, E1.L, {});
console.log('polish E1: L-U=', out.L - U, 'it', out.it, 'acc', out.accepted, 'res', out.res.wall, out.res.pair, 'ms', Date.now() - t);
let seed = 12345; const rnd = () => { seed = (seed * 1103515245 + 12345) % 2147483648; return seed / 2147483648; };
const gauss = () => Math.sqrt(-2 * Math.log(rnd() + 1e-300)) * Math.cos(2 * Math.PI * rnd());
for (const sig of [1e-3, 1e-2]) {
  t = Date.now();
  const z = Float64Array.from(E1.z); for (let q = 0; q < 51; q++) z[q] += sig * gauss();
  const o = P.optimize(z, E1.L, {});
  const d = P.distanceTo(o.z, o.L, E1.z, E1.L);
  console.log('sigma', sig, 'L-U=', o.L - U, 'it', o.it, 'acc', o.accepted, 'feasTries', o.feasTries, 'res', o.res.wall.toExponential(2), o.res.pair.toExponential(2), 'dist', d.d.toFixed(4), 'sym', d.sym, 'ms', Date.now() - t);
}
