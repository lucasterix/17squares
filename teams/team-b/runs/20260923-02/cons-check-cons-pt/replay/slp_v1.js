'use strict';
// cons-pt SLP polish, version slp_v1 (DISCOVERY ONLY: floats).
// Minimise the container side L over actual unit-square configurations by sequential linear
// programming: at a float-feasible (z, L) linearise
//   * vertex-wall constraints  w_x >= 0, L - w_x >= 0, w_y >= 0, L - w_y >= 0  (all 68 vertices),
//   * pair constraints on the currently best separating edge normal n of square a (owner of n),
//     s * n(theta_a) . (w - c_a) - 1/2 >= 0 for all 4 vertices w of the other square b,
// solve  max -dL  s.t. linearised constraints, |dz_k| <= Delta, 0 <= -dL <= Delta  (bounded simplex),
// apply the step, re-evaluate ACTUAL float residuals (all pairs, all 4 axes, all vertices), repair by
// uniform dilation (centres and L times k >= 1; gap' >= k g + (k-1), wall' >= k w + (k-1)/2) and
// accept iff the repaired side decreased.  Every accepted iterate is float-feasible (residuals >= 0
// up to rounding of the dilation itself); nothing is relaxed.
const C = require('./ptcore_v1.js');
const N = C.N;

// ---------------------------------------------------------------- bounded primal simplex
// maximise c.x  s.t.  A x <= b (b >= 0),  0 <= x_j <= u_j.   Dense tableau, Dantzig pricing with
// Bland fallback after degenerate stalls.  Returns {x, status, pivots}.
function lpBounded(A, b, c, u, maxPiv) {
  const m = A.length, n = c.length, W = n + m;
  const T = new Array(m);
  for (let i = 0; i < m; i++) {
    const row = new Float64Array(W);
    for (let j = 0; j < n; j++) row[j] = A[i][j];
    row[n + i] = 1;
    T[i] = row;
  }
  const beta = Float64Array.from(b); // values of basic variables
  const basis = new Int32Array(m); for (let i = 0; i < m; i++) basis[i] = n + i;
  const ub = new Float64Array(W); for (let j = 0; j < n; j++) ub[j] = u[j]; for (let j = n; j < W; j++) ub[j] = Infinity;
  const atUp = new Uint8Array(W);
  const isBasic = new Uint8Array(W); for (let i = 0; i < m; i++) isBasic[n + i] = 1;
  // reduced-cost row for maximisation: r_j = c_j - c_B B^-1 A_j ; initially c_B = 0
  const r = new Float64Array(W); for (let j = 0; j < n; j++) r[j] = c[j];
  const EPS = 1e-12;
  let piv = 0, degenerate = 0, status = 'optimal';
  for (;;) {
    if (piv >= maxPiv) { status = 'pivotLimit'; break; }
    const bland = degenerate > 50;
    let e = -1, best = 0;
    for (let j = 0; j < W; j++) {
      if (isBasic[j]) continue;
      let gain;
      if (!atUp[j]) { if (r[j] > EPS && ub[j] > 0) gain = r[j]; else continue; }
      else { if (r[j] < -EPS) gain = -r[j]; else continue; }
      if (bland) { e = j; break; }
      if (gain > best) { best = gain; e = j; }
    }
    if (e < 0) break;
    const dir = atUp[e] ? -1 : 1; // x_e moves by dir * t, t >= 0
    // basic values change: beta_i -= dir * t * T[i][e]
    let tmax = ub[e], leave = -1, leaveToUp = false;
    for (let i = 0; i < m; i++) {
      const a = dir * T[i][e];
      if (a > EPS) { const t = beta[i] / a; if (t < tmax - 1e-15 || (bland && t <= tmax && leave >= 0 && basis[i] < basis[leave])) { tmax = t; leave = i; leaveToUp = false; } }
      else if (a < -EPS) { const ubi = ub[basis[i]]; if (ubi < Infinity) { const t = (ubi - beta[i]) / (-a); if (t < tmax - 1e-15) { tmax = t; leave = i; leaveToUp = true; } } }
    }
    if (tmax === Infinity) { status = 'unbounded'; break; }
    if (tmax < 0) tmax = 0;
    degenerate = tmax < 1e-15 ? degenerate + 1 : 0;
    for (let i = 0; i < m; i++) beta[i] -= dir * tmax * T[i][e];
    if (leave < 0) { // bound flip
      atUp[e] = atUp[e] ? 0 : 1;
      piv++;
      continue;
    }
    // pivot: entering e replaces basis[leave]
    const lv = basis[leave];
    const newVal = (atUp[e] ? ub[e] : 0) + dir * tmax;
    const prow = T[leave], pv = prow[e];
    for (let j = 0; j < W; j++) prow[j] /= pv;
    for (let i = 0; i < m; i++) {
      if (i === leave) continue;
      const f = T[i][e]; if (f === 0) continue;
      const row = T[i]; for (let j = 0; j < W; j++) row[j] -= f * prow[j];
    }
    const fr = r[e]; if (fr !== 0) for (let j = 0; j < W; j++) r[j] -= fr * prow[j];
    isBasic[lv] = 0; atUp[lv] = leaveToUp ? 1 : 0;
    isBasic[e] = 1; atUp[e] = 0; basis[leave] = e; beta[leave] = newVal;
    piv++;
  }
  const x = new Float64Array(n);
  for (let j = 0; j < n; j++) if (!isBasic[j] && atUp[j]) x[j] = ub[j];
  for (let i = 0; i < m; i++) if (basis[i] < n) x[basis[i]] = beta[i];
  return { x, status, pivots: piv };
}

// ---------------------------------------------------------------- constraint linearisation
const QV = [[-0.5, -0.5], [0.5, -0.5], [0.5, 0.5], [-0.5, 0.5]];
function verts(z, i) {
  const c = Math.cos(z[3 * i + 2]), s = Math.sin(z[3 * i + 2]);
  const out = [];
  for (const [p, q] of QV) out.push([c * p - s * q, s * p + c * q]); // offsets from centre
  return out;
}
// returns list of rows {g, idx:[var indices], val:[coeffs]}; variables 0..3N-1 = dz, 3N = dL
function linearise(z, L, tau) {
  const rows = [];
  const V = []; for (let i = 0; i < N; i++) V.push(verts(z, i));
  for (let i = 0; i < N; i++) {
    const x = z[3 * i], y = z[3 * i + 1];
    for (const [ox, oy] of V[i]) {
      const wx = x + ox, wy = y + oy;
      // d(w)/dtheta = (-oy, ox)
      if (wx <= tau) rows.push({ g: wx, idx: [3 * i, 3 * i + 2], val: [1, -oy] });
      if (L - wx <= tau) rows.push({ g: L - wx, idx: [3 * N, 3 * i, 3 * i + 2], val: [1, -1, oy] });
      if (wy <= tau) rows.push({ g: wy, idx: [3 * i + 1, 3 * i + 2], val: [1, ox] });
      if (L - wy <= tau) rows.push({ g: L - wy, idx: [3 * N, 3 * i + 1, 3 * i + 2], val: [1, -1, -ox] });
    }
  }
  const lim2 = Math.pow(Math.SQRT2 * (1 + tau) + 1e-9, 2);
  for (let i = 0; i < N; i++) for (let j = i + 1; j < N; j++) {
    const dx = z[3 * j] - z[3 * i], dy = z[3 * j + 1] - z[3 * i + 1];
    if (dx * dx + dy * dy >= lim2) continue;
    // best axis
    let best = -Infinity, bk = null;
    for (const [a, b] of [[i, j], [j, i]]) {
      const ca = Math.cos(z[3 * a + 2]), sa = Math.sin(z[3 * a + 2]);
      for (const [nx, ny, kind] of [[ca, sa, 0], [-sa, ca, 1]]) {
        const ddx = z[3 * b] - z[3 * a], ddy = z[3 * b + 1] - z[3 * a + 1];
        const pc = ddx * nx + ddy * ny; const s = pc >= 0 ? 1 : -1;
        let mn = Infinity; for (const [ox, oy] of V[b]) mn = Math.min(mn, s * ((ddx + ox) * nx + (ddy + oy) * ny));
        const gap = mn - 0.5;
        if (gap > best) { best = gap; bk = { a, b, nx, ny, kind, s }; }
      }
    }
    if (best > tau) continue;
    const { a, b, nx, ny, kind, s } = bk;
    // n'(theta_a): u' = v = (-sa, ca) ; v' = -u
    const ca = Math.cos(z[3 * a + 2]), sa = Math.sin(z[3 * a + 2]);
    const dnx = kind === 0 ? -sa : -ca, dny = kind === 0 ? ca : -sa;
    for (const [ox, oy] of V[b]) {
      const rx = z[3 * b] + ox - z[3 * a], ry = z[3 * b + 1] + oy - z[3 * a + 1];
      const g = s * (rx * nx + ry * ny) - 0.5;
      if (g > tau) continue;
      rows.push({ g, idx: [3 * a, 3 * a + 1, 3 * b, 3 * b + 1, 3 * a + 2, 3 * b + 2],
        val: [-s * nx, -s * ny, s * nx, s * ny, s * (rx * dnx + ry * dny), s * (-oy * nx + ox * ny)] });
    }
  }
  return rows;
}

// float repair: dilate until the float residuals are >= 0 (target 1e-15, at most 6 rounds)
function repair(z, L, res) {
  for (let t = 0; t < 6 && (res.minWall < 0 || res.minPair < 0); t++) {
    const k = C.dilationFactor(res, 1e-15 * (1 << t));
    const d = C.dilate(z, L, k * (1 + 2e-16 * (1 << t))); z = d.z; L = d.L; res = C.residuals(z, L);
  }
  return { z, L, res };
}

// ---------------------------------------------------------------- SLP driver
// z, L must be (nearly) float-feasible.  opts: {maxIt, delta0, deltaMin, deltaMax}
function slp(z0, L0, opts) {
  opts = opts || {};
  const maxIt = opts.maxIt || 400, dmin = opts.deltaMin || 1e-13, dmax = opts.deltaMax || 0.02;
  let z = Float64Array.from(z0), L = L0;
  // initial repair to exact float feasibility
  let res = C.residuals(z, L);
  ({ z, L, res } = repair(z, L, res));
  let delta = opts.delta0 || 0.005;
  let it = 0, accepted = 0, lpFail = 0, totalPiv = 0;
  const nv = 3 * N;
  for (it = 0; it < maxIt && delta > dmin; it++) {
    const tau = 4 * delta + 1e-9;
    const rows = linearise(z, L, tau);
    // variables: p_k, q_k (k < nv) in [0, delta], pL in [0, delta]; dz = p - q, dL = -pL
    const nvar = 2 * nv + 1;
    const A = [], bb = [];
    for (const r of rows) {
      const row = new Float64Array(nvar);
      for (let t = 0; t < r.idx.length; t++) {
        const k2 = r.idx[t], v = r.val[t];
        if (k2 === nv) row[2 * nv] += v; // coefficient of dL = -pL:  -grad.d <= g  ->  -(v*dL)=v*pL
        else { row[k2] -= v; row[nv + k2] += v; }
      }
      // constraint g + grad.d >= 0  <=>  -grad.d <= g ; grad.d = sum v*dz + v_L*dL, dL=-pL
      // row currently holds -v for p, +v for q, and +v_L for pL (since -v_L*dL = v_L*pL)
      A.push(row); bb.push(Math.max(r.g, 0));
    }
    const cvec = new Float64Array(nvar); cvec[2 * nv] = 1; // maximise pL
    const ub = new Float64Array(nvar).fill(delta);
    const sol = lpBounded(A, bb, cvec, ub, 5000);
    totalPiv += sol.pivots;
    if (sol.status !== 'optimal') { lpFail++; delta *= 0.5; continue; }
    const zt = Float64Array.from(z);
    for (let k2 = 0; k2 < nv; k2++) zt[k2] += sol.x[k2] - sol.x[nv + k2];
    const Lt = L - sol.x[2 * nv];
    const rt = C.residuals(zt, Lt);
    const { z: zn, L: Ln, res: rn } = repair(zt, Lt, rt);
    if (Ln < L && rn.minWall >= 0 && rn.minPair >= 0) {
      z = zn; L = Ln; res = rn; accepted++;
      if (sol.x[2 * nv] >= 0.9 * delta) delta = Math.min(delta * 2, dmax);
    } else delta *= 0.3;
  }
  return { z, L, res, iters: it, accepted, lpFail, pivots: totalPiv, finalDelta: delta };
}

module.exports = { slp, lpBounded, linearise, repair };
