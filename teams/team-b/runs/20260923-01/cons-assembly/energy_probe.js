'use strict';
// energy_probe.js POOL.json LT OUT.json      (FLOAT DISCOVERY DIAGNOSTIC, not a certificate)
// For every representative of a pool file (catools.pool format), scale its centres to the side LT and
// minimise the overlap penalty P of assembly.js (same function, loaded from assembly.js without running
// its CLI) by L-BFGS. The resulting P is the "squeezed basin energy" of that local optimum at LT; it is
// used only to identify which known basin a B6 near-feasible record (lowest P at LT) belongs to.
// A positive P proves nothing about infeasibility at LT (it is a local minimum of a penalty).
const fs = require('fs');
const path = require('path');
const Module = require('module');
const file = path.join(__dirname, 'assembly.js');
const src = fs.readFileSync(file, 'utf8').replace(/\nmain\(\);\s*$/, '\nmodule.exports = { penalty, minimize, residuals, scaleTo, N, D };\n');
const m = new Module(file, module); m.filename = file; m.paths = Module._nodeModulePaths(__dirname); m._compile(src, file);
const A = m.exports;
const [poolFile, LtS, out] = process.argv.slice(2);
const Lt = Number(LtS);
const pool = JSON.parse(fs.readFileSync(poolFile, 'utf8'));
const rows = [];
for (const c of pool.candidates) {
  const L = Number(c.config.L);
  const z = new Float64Array(A.D); c.config.squares.forEach((q, i) => { z[3 * i] = Number(q.x); z[3 * i + 1] = Number(q.y); z[3 * i + 2] = Number(q.theta); });
  A.scaleTo(z, L, Lt);
  let E = A.minimize(z, Lt, 20000, 0.99999);
  for (let k = 0; k < 5; k++) E = A.minimize(z, Lt, 20000, 0.99999);   // restarts of L-BFGS memory
  const r = A.residuals(z, Lt);
  rows.push({ id: c.id, L_local_optimum: L, Lt, E_at_Lt: E, minWall_at_Lt: r.minWall, minPair_at_Lt: r.minPair });
  console.log(c.id, L.toFixed(10), E.toExponential(4));
}
fs.writeFileSync(out, JSON.stringify({ method: 'energy_probe.js: scale representative to Lt, minimise assembly.js penalty (L-BFGS, 6 x 20000 it); float discovery diagnostic', pool: poolFile, Lt, rows }, null, 1) + '\n');
