// COPIED (unchanged below this header) from Team B worker wpoint's discovery solver
// teams/team-b/runs/20260922-01/wpoint/discovery/lp2.js (committed in 65d74da; source sha256 f68c6937...9aa7b).
// DISCOVERY ONLY; no certificate depends on this file.
'use strict';
// DISCOVERY ONLY (floating point).  lp2.js = lp.js + dual steepest-edge pricing (row norms of the
// explicit inverse, maintained in pivot) and a final feasibility/optimality re-check loop.  Revised simplex with explicit dense inverse,
// warm start from a basis hint, dual simplex phase for added rows, primal phase
// for added columns.
// Solves  max sum_j c_j x_j  s.t.  sum_j a_ij x_j <= b_i (b_i >= 0), x >= 0.
// cols[j] = {idx: Int32Array (row indices), val: Float64Array}.
// basisHint: array of length m with entries  j >= 0 (structural column j) or  -(i+1) (slack of row i).
// Returns {x, y, obj, iters, status, basis}.

function solveLP(m, cols, c, b, opts = {}) {
  const n = cols.length;
  const tol = opts.tol || 1e-8;
  const maxIter = opts.maxIter || 500000;
  const basic = new Int32Array(m);           // column index in [0, n+m)
  const isBasic = new Int8Array(n + m);
  let hintUsed = false;
  if (opts.basisHint && opts.basisHint.length === m) {
    for (let i = 0; i < m; i++) { const h = opts.basisHint[i]; basic[i] = h >= 0 ? h : n + (-h - 1); }
    hintUsed = true;
  } else {
    for (let i = 0; i < m; i++) basic[i] = n + i;
  }
  const bb = new Float64Array(m);
  const bpert = opts.bpert || 1e-8;
  for (let i = 0; i < m; i++) bb[i] = b[i] * (1 + bpert * (((i * 0.7548776662466927) % 1) + 0.1));
  let Binv = null, xB = null;
  let rn2 = null;   // squared norms of the rows of Binv (dual steepest edge)
  const cB = new Float64Array(m);
  const y = new Float64Array(m);
  const colDense = new Float64Array(m);
  function setBasicFlags() { isBasic.fill(0); for (let i = 0; i < m; i++) { isBasic[basic[i]] = 1; cB[i] = basic[i] < n ? c[basic[i]] : 0; } }
  function computeY() {
    y.fill(0);
    for (let i = 0; i < m; i++) { const ci = cB[i]; if (ci === 0) continue; const row = Binv[i]; for (let k = 0; k < m; k++) y[k] += ci * row[k]; }
  }
  function reinvert() {
    const Bm = [];
    for (let i = 0; i < m; i++) Bm.push(new Float64Array(2 * m));
    for (let k = 0; k < m; k++) {
      const j = basic[k];
      if (j >= n) Bm[j - n][k] = 1;
      else { const cl = cols[j]; for (let t = 0; t < cl.idx.length; t++) Bm[cl.idx[t]][k] = cl.val[t]; }
    }
    for (let i = 0; i < m; i++) Bm[i][m + i] = 1;
    for (let k = 0; k < m; k++) {
      let piv = k, best = Math.abs(Bm[k][k]);
      for (let i = k + 1; i < m; i++) { const v = Math.abs(Bm[i][k]); if (v > best) { best = v; piv = i; } }
      if (best < 1e-12) return false;
      if (piv !== k) { const t = Bm[k]; Bm[k] = Bm[piv]; Bm[piv] = t; }
      const rk = Bm[k]; const d = rk[k];
      for (let t = k; t < 2 * m; t++) rk[t] /= d;
      for (let i = 0; i < m; i++) {
        if (i === k) continue;
        const ri = Bm[i]; const f = ri[k];
        if (f === 0) continue;
        for (let t = k; t < 2 * m; t++) ri[t] -= f * rk[t];
      }
    }
    Binv = [];
    for (let i = 0; i < m; i++) Binv.push(Bm[i].slice(m));
    xB = new Float64Array(m);
    for (let i = 0; i < m; i++) { let s = 0; const r = Binv[i]; for (let k = 0; k < m; k++) s += r[k] * bb[k]; xB[i] = s; }
    rn2 = new Float64Array(m);
    for (let i = 0; i < m; i++) { let s = 0; const r = Binv[i]; for (let k = 0; k < m; k++) s += r[k] * r[k]; rn2[i] = s; }
    return true;
  }
  function colInBasis(j) {
    if (j >= n) { for (let i = 0; i < m; i++) colDense[i] = Binv[i][j - n]; return; }
    const cl = cols[j];
    for (let i = 0; i < m; i++) { const r = Binv[i]; let s = 0; for (let t = 0; t < cl.idx.length; t++) s += r[cl.idx[t]] * cl.val[t]; colDense[i] = s; }
  }
  function pivot(leave, enter) {
    const dl = colDense[leave];
    const rowL = Binv[leave];
    { let sn = 0; for (let k = 0; k < m; k++) { rowL[k] /= dl; sn += rowL[k] * rowL[k]; } rn2[leave] = sn; }
    xB[leave] /= dl;
    for (let i = 0; i < m; i++) {
      if (i === leave) continue;
      const f = colDense[i];
      if (f === 0) continue;
      const r = Binv[i];
      let sn = 0;
      for (let k = 0; k < m; k++) { const v = r[k] - f * rowL[k]; r[k] = v; sn += v * v; }
      rn2[i] = sn;
      xB[i] -= f * xB[leave];
    }
    isBasic[basic[leave]] = 0;
    basic[leave] = enter;
    isBasic[enter] = 1;
    cB[leave] = enter < n ? c[enter] : 0;
  }
  function redCost(j) {
    if (j >= n) return -y[j - n];
    const cl = cols[j]; let s = c[j];
    for (let t = 0; t < cl.idx.length; t++) s -= y[cl.idx[t]] * cl.val[t];
    return s;
  }
  setBasicFlags();
  if (!reinvert()) { // singular hint: fall back to slack basis
    for (let i = 0; i < m; i++) basic[i] = n + i;
    setBasicFlags(); reinvert(); hintUsed = false;
  }
  let iters = 0, status = 'optimal';
  let hintStats = '';
  if (hintUsed) {
    computeY();
    let maxd = -Infinity, cnt = 0, neg = 0, minx = 0;
    for (let j = 0; j < n + m; j++) { if (isBasic[j]) continue; if (opts.newCols && j < n && opts.newCols.has(j)) continue; const d = redCost(j); if (d > maxd) maxd = d; if (d > 1e-9) cnt++; }
    for (let i = 0; i < m; i++) { if (xB[i] < -1e-9) neg++; if (xB[i] < minx) minx = xB[i]; }
    hintStats = ` maxd=${maxd.toExponential(2)} dinf=${cnt} pinf=${neg} minx=${minx.toFixed(3)}`;
  }
  const reinvEvery = Math.max(400, 2 * m);
  let repairs = 0;
  let dualFailed = false;
  for (let rep = 0; rep < 4; rep++) {
  // ---- dual simplex phase (only if primal infeasible) ----
  dualFailed = false;
  const excl = opts.newCols || null;   // Set of column indices excluded from the dual phase
  let dualIters = 0;
  while (true) {
    if (++dualIters > 30 * m + 1000) { dualFailed = 'cap'; break; }
    let r = -1, bestSc = 0;
    for (let i = 0; i < m; i++) if (xB[i] < -1e-9) { const sc = xB[i] * xB[i] / Math.max(rn2[i], 1e-12); if (sc > bestSc) { bestSc = sc; r = i; } }
    if (r < 0) break;
    iters++;
    if (iters > maxIter) { status = 'iterlimit'; break; }
    if (iters % reinvEvery === 0) { reinvert(); computeY(); }
    else if (dualIters === 1) computeY();
    const rowR = Binv[r];
    let enter = -1, bestRatio = Infinity, bestAlpha = 0;
    for (let j = 0; j < n + m; j++) {
      if (isBasic[j]) continue;
      let alpha;
      if (j >= n) alpha = rowR[j - n];
      else { const cl = cols[j]; alpha = 0; for (let t = 0; t < cl.idx.length; t++) alpha += rowR[cl.idx[t]] * cl.val[t]; }
      if (alpha < -1e-9) {
        if (excl && j < n && excl.has(j)) continue;   // added column: not dual feasible
        const d = Math.min(0, redCost(j));
        const ratio = -d / (-alpha);
        if (ratio < bestRatio - 1e-12 || (ratio < bestRatio + 1e-12 && enter >= 0 && -alpha > bestAlpha)) { bestRatio = ratio; enter = j; bestAlpha = -alpha; }
      }
    }
    if (enter < 0) { dualFailed = 'noenter@' + dualIters + ' xB=' + xB[r].toExponential(2) + ' basic=' + basic[r] + '/' + n; break; }
    colInBasis(enter);
    { const dq = redCost(enter); const f = dq / colDense[r]; const rl = Binv[r]; for (let k = 0; k < m; k++) y[k] += f * rl[k]; }
    pivot(r, enter);
  }
  if (dualFailed) {
    for (let i = 0; i < m; i++) basic[i] = n + i;
    setBasicFlags(); reinvert();
  }
  // ---- primal simplex phase ----
  for (let i = 0; i < m; i++) if (xB[i] < 0) xB[i] = 0;
  let primalIters = 0;
  let needY = true;
  let pricePos = 0;
  const devex = !!opts.devex;
  const dw = devex ? new Float64Array(n + m).fill(1) : null;
  while (true) {
    iters++;
    if (++primalIters > 50 * m + 5000) { status = 'iterlimit'; break; }
    if (iters % reinvEvery === 0 || needY) { if (!needY) { reinvert(); for (let i = 0; i < m; i++) if (xB[i] < 0 && xB[i] > -1e-9) xB[i] = 0; } computeY(); needY = false; }
    else if (primalIters % 40 === 0) computeY();
    let enter = -1, bestD = tol;
    if (devex) {
      let bestScore = 0;
      for (let j = 0; j < n + m; j++) {
        if (isBasic[j]) continue;
        const d = redCost(j);
        if (d > tol) { const sc = d * d / dw[j]; if (sc > bestScore) { bestScore = sc; enter = j; bestD = d; } }
      }
    } else {
    // partial pricing: scan blocks cyclically, take the best in the first block with a candidate
    const NT = n + m, BLK = Math.max(256, Math.ceil(NT / 8));
    for (let scanned = 0; scanned < NT && enter < 0; ) {
      const end = Math.min(scanned + BLK, NT);
      for (let q = scanned; q < end; q++) {
        const j = (q + pricePos) % NT;
        if (isBasic[j]) continue;
        const d = redCost(j);
        if (d > bestD) { bestD = d; enter = j; }
      }
      scanned = end;
      if (enter >= 0) pricePos = (pricePos + end) % NT;
    }
    }
    if (enter < 0) break;
    colInBasis(enter);
    // Harris two-pass ratio test with pivot tolerance
    let leave = -1, bestPiv = 0;
    let theta = Infinity;
    for (let i = 0; i < m; i++) { const d = colDense[i]; if (d > 1e-9) { const r = (Math.max(0, xB[i]) + 1e-9) / d; if (r < theta) theta = r; } }
    for (let i = 0; i < m; i++) { const d = colDense[i]; if (d > 1e-9) { const r = Math.max(0, xB[i]) / d; if (r <= theta && d > bestPiv) { bestPiv = d; leave = i; } } }
    if (leave < 0) { status = 'unbounded'; break; }
    if (devex) { // reference-framework weight update using the pivot row
      const rl = Binv[leave]; const ap = colDense[leave]; const wq = dw[enter];
      for (let j = 0; j < n + m; j++) {
        if (isBasic[j] || j === enter) continue;
        let a;
        if (j >= n) a = rl[j - n]; else { const cl = cols[j]; a = 0; for (let t = 0; t < cl.idx.length; t++) a += rl[cl.idx[t]] * cl.val[t]; }
        if (a !== 0) { const r = a / ap; const nw = r * r * wq; if (nw > dw[j]) dw[j] = nw; }
      }
      dw[basic[leave]] = Math.max(wq / (ap * ap), 1);
    }
    { // incremental dual update: y += (d_q / alpha) * Binv_old[leave]
      const f = bestD / colDense[leave]; const rl = Binv[leave];
      for (let k = 0; k < m; k++) y[k] += f * rl[k];
    }
    pivot(leave, enter);
  }
  reinvert(); computeY();
  { let minx = 0; for (let i = 0; i < m; i++) if (xB[i] < minx) minx = xB[i];
    let maxd = 0; for (let j = 0; j < n + m; j++) { if (isBasic[j]) continue; const d = redCost(j); if (d > maxd) maxd = d; }
    if (minx > -1e-7 && maxd < 1e-6) break;
    repairs++; status = 'optimal'; }
  }
  reinvert();
  computeY();
  const x = new Float64Array(n);
  let obj = 0;
  for (let i = 0; i < m; i++) if (basic[i] < n) { x[basic[i]] = Math.max(0, xB[i]); obj += c[basic[i]] * x[basic[i]]; }
  const basis = Array.from(basic, j => j < n ? j : -(j - n + 1));
  return { x, y: Float64Array.from(y, v => Math.max(0, v)), obj, iters, status, basis, hintUsed, dualFailed, hintStats: hintStats + ` repairs=${repairs}` };
}

module.exports = { solveLP };
