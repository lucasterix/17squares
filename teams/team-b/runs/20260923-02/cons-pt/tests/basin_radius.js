'use strict';
// distance of E1 quenched at the ladder sides to the E1 reference (how wide is "E1's basin" in the metric)
const C = require('../ptcore_v1.js'); const fs = require('fs'), path = require('path');
const e1 = JSON.parse(fs.readFileSync(path.join(__dirname, '..', 'refs', 'E1_float.json'), 'utf8'));
const z0 = new Float64Array(51); e1.squares.forEach((s, i) => { z0[3*i]=s.x; z0[3*i+1]=s.y; z0[3*i+2]=s.theta; });
const F0 = C.normForm(z0, e1.L);
const rng = new C.RNG(3);
for (const L of [4.66, 4.665, 4.669, 4.672, 4.675, 4.677, 4.685, 4.70, 4.72]) {
  const out = [];
  for (let t = 0; t < 5; t++) {
    const z = Float64Array.from(z0); for (let i = 0; i < 17; i++) { z[3*i] *= L / e1.L; z[3*i+1] *= L / e1.L; }
    if (t > 0) for (let i = 0; i < 51; i++) z[i] += 0.02 * rng.normal();
    const E = C.quench(z, L, 300, null);
    out.push(C.trimDist(C.normForm(z, L), F0, Infinity).toFixed(3) + '(E=' + E.toExponential(1) + ')');
  }
  console.log(L, out.join(' '));
}
