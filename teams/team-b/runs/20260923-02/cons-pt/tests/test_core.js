'use strict';
// Smoke / unit tests for ptcore_v1.js (discovery-level float checks).
const C = require('../ptcore_v1.js');
const fs = require('fs');
const path = require('path');
const N = C.N;
const e1 = JSON.parse(fs.readFileSync(path.join(__dirname, '..', 'refs', 'E1_float.json'), 'utf8'));
const zE1 = new Float64Array(3 * N);
e1.squares.forEach((s, i) => { zE1[3 * i] = s.x; zE1[3 * i + 1] = s.y; zE1[3 * i + 2] = s.theta; });
const out = {};
// 1. E1 at its side: energy and residuals
out.E1_energy_at_L = C.energy(zE1, e1.L, 0, null, null);
out.E1_residuals = C.residuals(zE1, e1.L);
// 2. gradient check (finite differences) on random dense configurations
const rng = new C.RNG(12345);
let worst = 0;
for (let trial = 0; trial < 20; trial++) {
  const L = 4.6;
  const z = new Float64Array(3 * N);
  for (let i = 0; i < N; i++) { z[3 * i] = 0.3 + rng.rand() * (L - 0.6); z[3 * i + 1] = 0.3 + rng.rand() * (L - 0.6); z[3 * i + 2] = (rng.rand() - 0.5) * Math.PI; }
  const g = new Float64Array(3 * N), gl = [0];
  const m = trial % 2 ? 1e-3 : 0;
  const E = C.energy(z, L, m, g, gl);
  const h = 1e-7;
  for (let k = 0; k < 3 * N; k++) {
    const zp = Float64Array.from(z); zp[k] += h; const zm = Float64Array.from(z); zm[k] -= h;
    const fd = (C.energy(zp, L, m, null, null) - C.energy(zm, L, m, null, null)) / (2 * h);
    const err = Math.abs(fd - g[k]) / Math.max(1, Math.abs(fd));
    if (err > worst) worst = err;
  }
  const fdL = (C.energy(z, L + h, m, null, null) - C.energy(z, L - h, m, null, null)) / (2 * h);
  worst = Math.max(worst, Math.abs(fdL - gl[0]) / Math.max(1, Math.abs(fdL)));
  // energyOne consistency: E - E_without(q) = energyOne... check via moving q far away is messy; check sum identity
  if (m === 0) {
    let s = 0; for (let q = 0; q < N; q++) s += C.energyOne(z, L, q);
    // each pair counted twice, walls once: s = 2*Epairs + Ewalls
    out['sumcheck_' + trial] = { E, sumOne: s };
  }
}
out.grad_fd_worst_rel_err = worst;
// 3. E1 scaled to other sides (normalised coordinates) and quenched
const sides = [4.66, 4.665, 4.669, 4.672, 4.674, 4.675, 4.677, 4.685, 4.70, 4.72];
out.E1_scaled = [];
for (const L of sides) {
  const z = Float64Array.from(zE1);
  for (let i = 0; i < N; i++) { z[3 * i] *= L / e1.L; z[3 * i + 1] *= L / e1.L; }
  const E0 = C.energy(z, L, 0, null, null);
  const st = { quenches: 0, evals: 0 };
  const t0 = Date.now();
  const Eq = C.quench(z, L, 3000, st);
  out.E1_scaled.push({ L, E_scaled: E0, E_quenched: Eq, evals: st.evals, ms: Date.now() - t0 });
}
// 4. distance: E1 to itself under a symmetry + relabelling
const F = C.normForm(zE1, e1.L);
const z2 = new Float64Array(3 * N);
for (let i = 0; i < N; i++) { const j = (i * 7) % N; z2[3 * j] = e1.L - zE1[3 * i + 1]; z2[3 * j + 1] = zE1[3 * i]; z2[3 * j + 2] = zE1[3 * i + 2] + Math.PI / 2; }
out.dist_E1_rot90_relabel = C.trimDist(F, C.normForm(z2, e1.L), Infinity);
const z3 = new Float64Array(3 * N);
for (let i = 0; i < N; i++) { z3[3 * i] = e1.L - zE1[3 * i]; z3[3 * i + 1] = zE1[3 * i + 1]; z3[3 * i + 2] = -zE1[3 * i + 2]; }
out.dist_E1_reflect = C.trimDist(F, C.normForm(z3, e1.L), Infinity);
// 5. timing: energy+grad evaluations per second at E1
{
  const g = new Float64Array(3 * N); const t0 = Date.now(); let s = 0;
  for (let k = 0; k < 200000; k++) s += C.energy(zE1, 4.66, 0, g, null);
  out.energy_grad_evals_per_sec = Math.round(200000 / ((Date.now() - t0) / 1000));
}
// 6. polish E1 from a slightly dilated copy
{
  const z = Float64Array.from(zE1); const k = 1.002;
  for (let i = 0; i < N; i++) { z[3 * i] *= k; z[3 * i + 1] *= k; }
  const t0 = Date.now();
  const P = C.polish(z, e1.L * k);
  out.polish_E1 = P.map(p => ({ mu: p.mu, m: p.m, iters: p.iters, reason: p.reason, L: p.L, LminusU: p.L - C.U_FLOAT, E0: p.E0, minWall: p.res.minWall, minPair: p.res.minPair }));
  out.polish_ms = Date.now() - t0;
}
// 7. RNG determinism
{ const r1 = new C.RNG(7), r2 = new C.RNG(7); let same = true; for (let k = 0; k < 1000; k++) if (r1.rand() !== r2.rand()) same = false; out.rng_deterministic = same; out.rng_first = new C.RNG(1).rand(); }
console.log(JSON.stringify(out, null, 1));
