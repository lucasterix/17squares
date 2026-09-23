'use strict';
// Self-test of the float discovery core: gradient check (full and symmetric
// parametrisations), orbit sanity, residual sanity on a hand-made packing.
const C = require('./symcore.js');
const R = C.rng(12345);
let fails = 0;
function check(name, ok, info) { console.log((ok ? 'ok   ' : 'FAIL ') + name + (info ? ' ' + info : '')); if (!ok) fails++; }

// 1. gradient check of the full free-L objective at random overlapping states
for (let trial = 0; trial < 5; trial++) {
  const n = 3 * C.N + 1; const z = new Float64Array(n);
  for (let i = 0; i < C.N; i++) { z[i] = (R() - 0.5) * 3.5; z[C.N + i] = (R() - 0.5) * 3.5; z[2 * C.N + i] = (R() - 0.5) * 4; }
  z[3 * C.N] = 4.2;
  const f = C.fullFreeL(3.0); const g = new Float64Array(n); f(z, g);
  let maxerr = 0, maxg = 0;
  for (let k = 0; k < n; k++) {
    const hs = 1e-6; const zp = Float64Array.from(z), zm = Float64Array.from(z); zp[k] += hs; zm[k] -= hs;
    const tmp = new Float64Array(n);
    const fd = (f(zp, tmp) - f(zm, tmp)) / (2 * hs);
    maxerr = Math.max(maxerr, Math.abs(fd - g[k])); maxg = Math.max(maxg, Math.abs(g[k]));
  }
  check(`full gradient trial ${trial}`, maxerr < 1e-5 * Math.max(1, maxg), `maxerr=${maxerr.toExponential(2)} maxg=${maxg.toFixed(2)}`);
}
// 2. gradient check of every symmetric cell
for (const name of Object.keys(C.CELLS)) {
  const cc = C.compileCell(name);
  const disc = Array.from({ length: cc.ndisc }, () => (R() < 0.5 ? 0 : 1));
  const z = new Float64Array(cc.np + 1);
  for (let i = 0; i < cc.np; i++) z[i] = (R() - 0.5) * 3;
  z[cc.np] = 4.3;
  const f = C.symFreeL(cc, disc, 2.0); const g = new Float64Array(cc.np + 1); f(z, g);
  let maxerr = 0, maxg = 0;
  for (let k = 0; k <= cc.np; k++) {
    const hs = 1e-6; const zp = Float64Array.from(z), zm = Float64Array.from(z); zp[k] += hs; zm[k] -= hs;
    const tmp = new Float64Array(cc.np + 1);
    const fd = (f(zp, tmp) - f(zm, tmp)) / (2 * hs);
    maxerr = Math.max(maxerr, Math.abs(fd - g[k])); maxg = Math.max(maxg, Math.abs(g[k]));
  }
  // orbit sanity: applying every group element to the expanded configuration
  // permutes the squares (centres equal, orientations equal mod pi/2)
  const X = new Float64Array(C.N), Y = new Float64Array(C.N), T = new Float64Array(C.N);
  C.expand(cc, z.subarray(0, cc.np), disc, X, Y, T);
  let symerr = 0;
  for (const gname of C.GROUPS[cc.group]) {
    const gg = C.G[gname];
    for (let i = 0; i < C.N; i++) {
      const u = gg[0] * X[i] + gg[1] * Y[i], v = gg[2] * X[i] + gg[3] * Y[i], t = gg[4] * T[i];
      let best = Infinity;
      for (let j = 0; j < C.N; j++) best = Math.min(best, Math.hypot(u - X[j], v - Y[j]) + Math.abs(C.fold(t - T[j])));
      symerr = Math.max(symerr, best);
    }
  }
  check(`cell ${name} np=${cc.np} ndisc=${cc.ndisc}`, maxerr < 1e-5 * Math.max(1, maxg) && symerr < 1e-12, `graderr=${maxerr.toExponential(2)} symerr=${symerr.toExponential(1)}`);
}
// 3. residual sanity: 4x4 axis grid + one square cannot fit at L=4; the 16-grid at L=4 has zero residuals.
{
  const X = new Float64Array(C.N), Y = new Float64Array(C.N), T = new Float64Array(C.N);
  for (let i = 0; i < 16; i++) { X[i] = (i % 4) - 1.5; Y[i] = Math.floor(i / 4) - 1.5; }
  X[16] = 10; Y[16] = 10; // far away; ignore walls for this one via large L check below
  const r = C.residuals(X.subarray ? X : X, Y, T, 4);
  check('grid pair residual 0', Math.abs(r.pair) < 1e-15, `pair=${r.pair}`);
  // overlapping pair of 45-degree squares whose centres are 1 apart: gap = 1 - sqrt(2)/2*... (diamond extents 0.7071 each)
  const X2 = new Float64Array(C.N).fill(100), Y2 = new Float64Array(C.N), T2 = new Float64Array(C.N);
  for (let i = 0; i < C.N; i++) { X2[i] = 10 * i; }
  X2[0] = 0; X2[1] = 1.2; T2[0] = Math.PI / 4; T2[1] = Math.PI / 4;
  const r2 = C.residuals(X2, Y2, T2, 1000);
  // two diamonds side by side along x: separating axis is their own edge normal (1,1)/sqrt2: |p| = 1.2/sqrt2 = 0.8485 -> gap = -0.1515
  check('diamond pair gap', Math.abs(r2.pair - (1.2 / Math.SQRT2 - 1)) < 1e-12, `pair=${r2.pair}`);
}
// 4. deep polish: finite-difference check of every smooth constraint gradient
{
  const DP = require('./deep_polish.js');
  const z = new Float64Array(3 * C.N + 1);
  for (let i = 0; i < C.N; i++) { z[i] = (i % 4) * 1.1 - 1.6 + 0.05 * (R() - 0.5); z[C.N + i] = Math.floor(i / 4) * 1.1 - 2.2 + 0.05 * (R() - 0.5); z[2 * C.N + i] = (R() - 0.5) * 1.5; }
  z[3 * C.N] = 4.8;
  const pairs = DP.chooseStructure(z.subarray(0, C.N), z.subarray(C.N, 2 * C.N), z.subarray(2 * C.N, 3 * C.N), 2.2);
  const cons = DP.buildConstraints(pairs);
  const nc = cons.length, g0 = new Float64Array(nc), W = new Float64Array(nc);
  let maxerr = 0;
  for (let q = 0; q < nc; q += 7) {
    W.fill(0); W[q] = 1; const G = new Float64Array(z.length); DP.evalCons(z, cons, g0, W, G);
    for (let k = 0; k < z.length; k++) {
      const hs = 1e-6, zp = Float64Array.from(z), zm = Float64Array.from(z); zp[k] += hs; zm[k] -= hs;
      const gp = new Float64Array(nc), gm = new Float64Array(nc);
      DP.evalCons(zp, cons, gp, W, null); DP.evalCons(zm, cons, gm, W, null);
      maxerr = Math.max(maxerr, Math.abs((gp[q] - gm[q]) / (2 * hs) - G[k]));
    }
  }
  check(`deep-polish constraint gradients (${nc} constraints, every 7th checked)`, maxerr < 1e-7, `maxerr=${maxerr.toExponential(2)}`);
}
console.log(fails === 0 ? 'SELFTEST PASS' : `SELFTEST FAIL (${fails})`);
process.exit(fails === 0 ? 0 : 1);
