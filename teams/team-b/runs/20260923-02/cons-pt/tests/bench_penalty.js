'use strict';
const C = require('../ptcore_v1.js'); const fs = require('fs'), path = require('path');
const d = JSON.parse(fs.readFileSync(path.join(__dirname, '..', 'refs', 'refs_v1.json'), 'utf8'));
const refs = d.refs.map(r => { const z = new Float64Array(51); r.squares.forEach((s, i) => { z[3*i]=s[0]; z[3*i+1]=s[1]; z[3*i+2]=s[2]; }); return { id: r.id, F: C.normForm(z, r.L), z, L: r.L }; });
function B(F, d0) { let b = 0, n = 0; for (const r of refs) { const x = C.trimDist(F, r.F, d0); if (x < d0) { b += (1 - x / d0) ** 2; n++; } } return [b, n]; }
const rng = new C.RNG(5);
for (const d0 of [0.06, 0.12, 0.25]) {
  for (const which of ['E1', 'free-c02-F1', 'sym-S100', 'random']) {
    let F;
    if (which === 'random') { const z = new Float64Array(51); for (let i = 0; i < 17; i++) { z[3*i] = 0.6 + rng.rand() * 3.5; z[3*i+1] = 0.6 + rng.rand() * 3.5; z[3*i+2] = rng.rand(); } F = C.normForm(z, 4.68); }
    else { const r = refs.find(q => q.id === which); const z = Float64Array.from(r.z); for (let i = 0; i < 51; i++) z[i] += 0.01 * rng.normal(); F = C.normForm(z, r.L); }
    const t0 = process.hrtime.bigint(); let res; for (let k = 0; k < 20; k++) res = B(F, d0); const us = Number(process.hrtime.bigint() - t0) / 20 / 1000;
    console.log('d0', d0, which.padEnd(12), 'B', res[0].toFixed(3), 'refs within d0', res[1], 'us', us.toFixed(0));
  }
}
