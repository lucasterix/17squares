'use strict';
// cons-e1local: DISCOVERY optimizer for 17 unit squares in [0,L]^2 (floats; never a certificate).
// Geometry conventions identical to the master verifier:
//   square i: centre (x,y), angle t, u=(cos t, sin t), v=(-sin t, cos t),
//   vertices a+(e*u+d*v)/2, (e,d) = (-1,-1),(1,-1),(1,1),(-1,1) -> k=0..3,
//   faces F0 normal u, F1 normal v, F2 normal -u, F3 normal -v.
//   face gap g(o,f,j,k) = n_f.(w_jk - a_o) - 1/2 ; pair residual = max over the 8 faces
//   of min_k g  (= verifier's max over 4 axes of the two-sided separating gap);
//   wall residual = min over vertices of (x, y, L-x, L-y).  Nonnegative = feasible.
// Variables z[3i],z[3i+1],z[3i+2] = x_i,y_i,t_i ; L separate (index 51 in LP vectors).
const N = 17, NV = 52, IL = 51;
const E = [-1, 1, 1, -1], D = [-1, -1, 1, 1];

function vertsOf(z, i) {
  const x = z[3 * i], y = z[3 * i + 1], t = z[3 * i + 2];
  const c = Math.cos(t), s = Math.sin(t);
  const w = new Float64Array(8);
  for (let k = 0; k < 4; k++) {
    w[2 * k] = x + (E[k] * c - D[k] * s) / 2;
    w[2 * k + 1] = y + (E[k] * s + D[k] * c) / 2;
  }
  return w;
}
function allVerts(z) { const V = []; for (let i = 0; i < N; i++) V.push(vertsOf(z, i)); return V; }
function normal(t, f) {
  const c = Math.cos(t), s = Math.sin(t);
  switch (f) { case 0: return [c, s]; case 1: return [-s, c]; case 2: return [-c, -s]; default: return [s, -c]; }
}

// best separating face of pair (i,j): {res, o, f, j (other), k (argmin vertex), gaps[4]}
function bestFace(z, V, i, j) {
  let best = null;
  for (let pass = 0; pass < 2; pass++) {
    const o = pass === 0 ? i : j, other = pass === 0 ? j : i;
    const t = z[3 * o + 2], c = Math.cos(t), s = Math.sin(t);
    const ax = z[3 * o], ay = z[3 * o + 1];
    const W = V[other];
    const pu = [0, 0, 0, 0], pv = [0, 0, 0, 0];
    for (let k = 0; k < 4; k++) {
      const dx = W[2 * k] - ax, dy = W[2 * k + 1] - ay;
      pu[k] = c * dx + s * dy; pv[k] = -s * dx + c * dy;
    }
    for (let f = 0; f < 4; f++) {
      const sgn = f < 2 ? 1 : -1, p = (f % 2 === 0) ? pu : pv;
      let g = Infinity, kk = -1;
      for (let k = 0; k < 4; k++) { const v = sgn * p[k] - 0.5; if (v < g) { g = v; kk = k; } }
      if (best === null || g > best.res) best = { res: g, o, f, j: other, k: kk };
    }
  }
  return best;
}
// all faces of pair (i,j) whose min vertex gap is >= thr
function faceCandidates(z, V, i, j, thr) {
  const out = [];
  for (let pass = 0; pass < 2; pass++) {
    const o = pass === 0 ? i : j, other = pass === 0 ? j : i;
    for (let f = 0; f < 4; f++) { const g = faceGaps(z, V, o, f, other); const m = Math.min(...g); if (m >= thr) out.push({ res: m, o, f, j: other }); }
  }
  return out;
}
// gaps of all 4 vertices of `other` against face (o,f)
function faceGaps(z, V, o, f, other) {
  const n = normal(z[3 * o + 2], f);
  const ax = z[3 * o], ay = z[3 * o + 1], W = V[other], g = [0, 0, 0, 0];
  for (let k = 0; k < 4; k++) g[k] = n[0] * (W[2 * k] - ax) + n[1] * (W[2 * k + 1] - ay) - 0.5;
  return g;
}
// gradient row (length NV) of face gap g(o,f,j,k)
function faceRow(z, V, o, f, j, k) {
  const n = normal(z[3 * o + 2], f);
  const wx = V[j][2 * k], wy = V[j][2 * k + 1];
  const idx = [3 * o, 3 * o + 1, 3 * o + 2, 3 * j, 3 * j + 1, 3 * j + 2];
  const val = [-n[0], -n[1], (-n[1]) * (wx - z[3 * o]) + n[0] * (wy - z[3 * o + 1]),
    n[0], n[1], n[0] * (-(wy - z[3 * j + 1])) + n[1] * (wx - z[3 * j])];
  return { idx, val };
}
// wall rows: w in 0..3 = x>=0, y>=0, x<=L, y<=L
function wallMargin(V, L, i, k, w) {
  const x = V[i][2 * k], y = V[i][2 * k + 1];
  return w === 0 ? x : w === 1 ? y : w === 2 ? L - x : L - y;
}
function wallRow(z, V, i, k, w) {
  const px = V[i][2 * k] - z[3 * i], py = V[i][2 * k + 1] - z[3 * i + 1];
  if (w === 0) return { idx: [3 * i, 3 * i + 2], val: [1, -py] };
  if (w === 1) return { idx: [3 * i + 1, 3 * i + 2], val: [1, px] };
  if (w === 2) return { idx: [IL, 3 * i, 3 * i + 2], val: [1, -1, py] };
  return { idx: [IL, 3 * i + 1, 3 * i + 2], val: [1, -1, -px] };
}

function residuals(z, L) {
  const V = allVerts(z);
  let wmin = Infinity, pmin = Infinity, pw = null, pp = null;
  for (let i = 0; i < N; i++) for (let k = 0; k < 4; k++) for (let w = 0; w < 4; w++) {
    const m = wallMargin(V, L, i, k, w); if (m < wmin) { wmin = m; pw = [i, k, w]; }
  }
  for (let i = 0; i < N; i++) for (let j = i + 1; j < N; j++) {
    const dx = z[3 * i] - z[3 * j], dy = z[3 * i + 1] - z[3 * j + 1];
    if (dx * dx + dy * dy > 2.0001 + 0.0) { continue; }
    const b = bestFace(z, V, i, j); if (b.res < pmin) { pmin = b.res; pp = [i, j]; }
  }
  if (pmin === Infinity) pmin = 1;
  return { wall: wmin, pair: pmin, wallAt: pw, pairAt: pp };
}
// verifier-exact-formula pair residual for all pairs (for reporting)
function allPairRes(z) {
  const V = allVerts(z), out = [];
  for (let i = 0; i < N; i++) for (let j = i + 1; j < N; j++) out.push([i, j, bestFace(z, V, i, j).res]);
  return out;
}

// ---------------- extra constraints ----------------
// {type:'pair', i, j, delta}          pair residual >= delta
// {type:'wall', i, w, delta}          all vertices of square i: wall-w margin >= delta
// {type:'face', o, f, j, delta}       all vertices of j beyond face f of o by >= delta
function extraValue(z, V, L, e) {
  if (e.type === 'pair') return bestFace(z, V, e.i, e.j).res - e.delta;
  if (e.type === 'wall') { let m = Infinity; for (let k = 0; k < 4; k++) m = Math.min(m, wallMargin(V, L, e.i, k, e.w)); return m - e.delta; }
  if (e.type === 'face') return Math.min(...faceGaps(z, V, e.o, e.f, e.j)) - e.delta;
  throw new Error('bad extra');
}

// ---------------- penalty energy (feasibility at fixed L) ----------------
function energy(z, L, g, extras) {
  g.fill(0);
  const V = allVerts(z);
  let En = 0;
  const addRow = (m, row) => { En += m * m; for (let q = 0; q < row.idx.length; q++) if (row.idx[q] < 51) g[row.idx[q]] += 2 * m * row.val[q]; };
  for (let i = 0; i < N; i++) for (let k = 0; k < 4; k++) for (let w = 0; w < 4; w++) {
    const m = wallMargin(V, L, i, k, w); if (m < 0) addRow(m, wallRow(z, V, i, k, w));
  }
  for (let i = 0; i < N; i++) for (let j = i + 1; j < N; j++) {
    const dx = z[3 * i] - z[3 * j], dy = z[3 * i + 1] - z[3 * j + 1];
    if (dx * dx + dy * dy >= 2.0) continue;
    const b = bestFace(z, V, i, j);
    if (b.res < 0) addRow(b.res, faceRow(z, V, b.o, b.f, b.j, b.k));
  }
  if (extras) for (const e of extras) {
    if (e.type === 'pair') { const b = bestFace(z, V, e.i, e.j); const m = b.res - e.delta; if (m < 0) addRow(m, faceRow(z, V, b.o, b.f, b.j, b.k)); }
    else if (e.type === 'wall') { for (let k = 0; k < 4; k++) { const m = wallMargin(V, L, e.i, k, e.w) - e.delta; if (m < 0) addRow(m, wallRow(z, V, e.i, k, e.w)); } }
    else if (e.type === 'face') { const gg = faceGaps(z, V, e.o, e.f, e.j); for (let k = 0; k < 4; k++) { const m = gg[k] - e.delta; if (m < 0) addRow(m, faceRow(z, V, e.o, e.f, e.j, k)); } }
  }
  return En;
}

function lbfgs(z0, L, extras, fixed, opts) {
  const n = 51, M = 12, maxit = opts.maxit || 20000, tol = opts.tol || 1e-30;
  const z = Float64Array.from(z0), g = new Float64Array(n);
  const mask = new Float64Array(n).fill(1); if (fixed) for (const f of fixed) mask[f] = 0;
  let f = energy(z, L, g, extras); for (let q = 0; q < n; q++) g[q] *= mask[q];
  const S = [], Y = [], R = [];
  let it = 0;
  for (; it < maxit && f > tol; it++) {
    // two-loop
    const d = Float64Array.from(g, v => -v); const alpha = [];
    for (let m = S.length - 1; m >= 0; m--) { let a = 0; for (let q = 0; q < n; q++) a += S[m][q] * d[q]; a *= R[m]; alpha[m] = a; for (let q = 0; q < n; q++) d[q] -= a * Y[m][q]; }
    if (S.length) { const m = S.length - 1; let yy = 0, sy = 0; for (let q = 0; q < n; q++) { yy += Y[m][q] * Y[m][q]; sy += S[m][q] * Y[m][q]; } const gam = sy / yy; for (let q = 0; q < n; q++) d[q] *= gam; }
    else { let gn = 0; for (let q = 0; q < n; q++) gn += g[q] * g[q]; gn = Math.sqrt(gn); const sc = Math.min(1, 0.01 / (gn + 1e-300)); for (let q = 0; q < n; q++) d[q] *= sc; }
    for (let m = 0; m < S.length; m++) { let b = 0; for (let q = 0; q < n; q++) b += Y[m][q] * d[q]; b *= R[m]; for (let q = 0; q < n; q++) d[q] += S[m][q] * (alpha[m] - b); }
    for (let q = 0; q < n; q++) d[q] *= mask[q];
    let gd = 0; for (let q = 0; q < n; q++) gd += g[q] * d[q];
    if (gd >= 0) { S.length = 0; Y.length = 0; R.length = 0; for (let q = 0; q < n; q++) d[q] = -g[q] * 1e-2; gd = 0; for (let q = 0; q < n; q++) gd += g[q] * d[q]; }
    let step = 1, zn = new Float64Array(n), gn = new Float64Array(n), fn;
    let ok = false;
    for (let ls = 0; ls < 40; ls++) {
      for (let q = 0; q < n; q++) zn[q] = z[q] + step * d[q];
      fn = energy(zn, L, gn, extras);
      if (fn <= f + 1e-4 * step * gd) { ok = true; break; }
      step *= 0.5;
    }
    if (!ok) { if (S.length === 0) break; S.length = 0; Y.length = 0; R.length = 0; continue; }
    for (let q = 0; q < n; q++) gn[q] *= mask[q];
    const s = new Float64Array(n), y = new Float64Array(n); let sy = 0;
    for (let q = 0; q < n; q++) { s[q] = zn[q] - z[q]; y[q] = gn[q] - g[q]; sy += s[q] * y[q]; }
    if (sy > 1e-300) { S.push(s); Y.push(y); R.push(1 / sy); if (S.length > M) { S.shift(); Y.shift(); R.shift(); } }
    z.set(zn); g.set(gn); f = fn;
  }
  return { z, f, it };
}

// ---------------- dense Cholesky ----------------
function cholSolve(M, n, b) {
  const Lm = new Float64Array(n * n);
  for (let i = 0; i < n; i++) {
    for (let j = 0; j <= i; j++) {
      let s = M[i * n + j];
      for (let k = 0; k < j; k++) s -= Lm[i * n + k] * Lm[j * n + k];
      if (i === j) { Lm[i * n + i] = Math.sqrt(Math.max(s, 1e-300)); }
      else Lm[i * n + j] = s / Lm[j * n + j];
    }
  }
  const y = new Float64Array(n);
  for (let i = 0; i < n; i++) { let s = b[i]; for (let k = 0; k < i; k++) s -= Lm[i * n + k] * y[k]; y[i] = s / Lm[i * n + i]; }
  const x = new Float64Array(n);
  for (let i = n - 1; i >= 0; i--) { let s = y[i]; for (let k = i + 1; k < n; k++) s -= Lm[k * n + i] * x[k]; x[i] = s / Lm[i * n + i]; }
  return x;
}

// ---------------- LP: min c.x s.t. rows: sum val*x[idx] <= h, |x_q| <= 1 (scaled) ----------------
// Mehrotra predictor-corrector primal-dual interior point. Rows sparse. Bounds as rows.
function lpIPM(c, rows, h, n) {
  const R = rows.slice(), H = Array.from(h);
  for (let q = 0; q < n; q++) { R.push({ idx: [q], val: [1] }); H.push(1); R.push({ idx: [q], val: [-1] }); H.push(1); }
  const m = R.length;
  const x = new Float64Array(n), s = new Float64Array(m), zz = new Float64Array(m);
  for (let i = 0; i < m; i++) { s[i] = Math.max(H[i], 0) + 1; zz[i] = 1; }
  const Gx = (v) => { const o = new Float64Array(m); for (let i = 0; i < m; i++) { const r = R[i]; let a = 0; for (let q = 0; q < r.idx.length; q++) a += r.val[q] * v[r.idx[q]]; o[i] = a; } return o; };
  const GTz = (v) => { const o = new Float64Array(n); for (let i = 0; i < m; i++) { const r = R[i]; if (v[i] === 0) continue; for (let q = 0; q < r.idx.length; q++) o[r.idx[q]] += r.val[q] * v[i]; } return o; };
  let it = 0, status = 'maxit';
  for (; it < 80; it++) {
    const gx = Gx(x), rp = new Float64Array(m); let rpn = 0, mu = 0;
    for (let i = 0; i < m; i++) { rp[i] = gx[i] + s[i] - H[i]; rpn = Math.max(rpn, Math.abs(rp[i])); mu += s[i] * zz[i]; }
    mu /= m;
    const gtz = GTz(zz), rd = new Float64Array(n); let rdn = 0;
    for (let q = 0; q < n; q++) { rd[q] = gtz[q] + c[q]; rdn = Math.max(rdn, Math.abs(rd[q])); }
    if (rpn < 1e-11 && rdn < 1e-11 && mu < 1e-13) { status = 'optimal'; break; }
    const W = new Float64Array(m); for (let i = 0; i < m; i++) W[i] = zz[i] / s[i];
    const M = new Float64Array(n * n);
    for (let i = 0; i < m; i++) { const r = R[i], w = W[i]; for (let a = 0; a < r.idx.length; a++) for (let b = 0; b < r.idx.length; b++) M[r.idx[a] * n + r.idx[b]] += w * r.val[a] * r.val[b]; }
    let md = 0; for (let q = 0; q < n; q++) md = Math.max(md, M[q * n + q]);
    for (let q = 0; q < n; q++) M[q * n + q] += 1e-13 * md + 1e-300;
    const solve = (rc) => {
      const t = new Float64Array(m); for (let i = 0; i < m; i++) t[i] = W[i] * rp[i] + rc[i] / s[i];
      const gt = GTz(t), rhs = new Float64Array(n); for (let q = 0; q < n; q++) rhs[q] = -rd[q] - gt[q];
      const dx = cholSolve(M, n, rhs); const gdx = Gx(dx);
      const dz = new Float64Array(m), ds = new Float64Array(m);
      for (let i = 0; i < m; i++) { dz[i] = W[i] * (gdx[i] + rp[i]) + rc[i] / s[i]; ds[i] = (rc[i] - s[i] * dz[i]) / zz[i]; }
      return { dx, dz, ds };
    };
    const maxStep = (v, dv) => { let a = 1e300; for (let i = 0; i < v.length; i++) if (dv[i] < 0) a = Math.min(a, -v[i] / dv[i]); return a; };
    const rc0 = new Float64Array(m); for (let i = 0; i < m; i++) rc0[i] = -s[i] * zz[i];
    const aff = solve(rc0);
    const ap = Math.min(1, maxStep(s, aff.ds)), ad = Math.min(1, maxStep(zz, aff.dz));
    let muaff = 0; for (let i = 0; i < m; i++) muaff += (s[i] + ap * aff.ds[i]) * (zz[i] + ad * aff.dz[i]); muaff /= m;
    const sigma = Math.pow(muaff / mu, 3);
    const rc = new Float64Array(m); for (let i = 0; i < m; i++) rc[i] = -s[i] * zz[i] - aff.ds[i] * aff.dz[i] + sigma * mu;
    const st = solve(rc);
    const a1 = Math.min(1, 0.995 * maxStep(s, st.ds)), a2 = Math.min(1, 0.995 * maxStep(zz, st.dz));
    for (let q = 0; q < n; q++) x[q] += a1 * st.dx[q];
    for (let i = 0; i < m; i++) { s[i] += a1 * st.ds[i]; zz[i] += a2 * st.dz[i]; }
  }
  return { x, status, it };
}

// ---------------- repair by scaling centres about the origin ----------------
function allOK(z, L, extras, margin) {
  const r = residuals(z, L);
  if (r.wall < margin || r.pair < margin) return false;
  if (extras && extras.length) { const V = allVerts(z); for (const e of extras) if (extraValue(z, V, L, e) < margin) return false; }
  return true;
}
function worstViolation(z, L, extras) {
  const r = residuals(z, L); let v = Math.min(r.wall, r.pair);
  if (extras && extras.length) { const V = allVerts(z); for (const e of extras) v = Math.min(v, extraValue(z, V, L, e)); }
  return v;
}
function repair(z, L, extras, margin = 1e-14) {
  let v = worstViolation(z, L, extras);
  if (v >= margin) return { z: Float64Array.from(z), L, kappa: 1 };
  let kap = 1 + 2.5 * (margin - v);
  for (let tries = 0; tries < 60; tries++) {
    const zz = Float64Array.from(z); for (let i = 0; i < N; i++) { zz[3 * i] *= kap; zz[3 * i + 1] *= kap; }
    const LL = L * kap;
    const vv = worstViolation(zz, LL, extras);
    if (vv >= margin) return { z: zz, L: LL, kappa: kap };
    kap = 1 + (kap - 1) * 2;
    if (kap > 1.5) break;
  }
  return null;
}

// ---------------- SLP: minimise L subject to actual geometry ----------------
function slp(z0, L0, opts = {}) {
  const extras = opts.extras || [], fixed = new Set(opts.fixed || []);
  let rep = repair(z0, L0, extras);
  if (!rep) return null;
  let z = rep.z, L = rep.L;
  let r = opts.r0 || 0.02; const rmax = opts.rmax || 0.1, maxit = opts.maxit || 400;
  const free = []; for (let q = 0; q < NV; q++) if (!fixed.has(q)) free.push(q);
  const pos = new Int32Array(NV).fill(-1); free.forEach((q, a) => pos[q] = a);
  const nf = free.length; const c = new Float64Array(nf); c[pos[IL]] = 1;
  let it = 0, accepted = 0, stall = 0; const hist = [];
  let tieSeed = (opts.tieSeed === undefined ? 12345 : opts.tieSeed) >>> 0;
  const tieRnd = opts.tieSeed === null ? null : () => { tieSeed ^= tieSeed << 13; tieSeed >>>= 0; tieSeed ^= tieSeed >>> 17; tieSeed ^= tieSeed << 5; tieSeed >>>= 0; return tieSeed / 4294967296; };
  for (; it < maxit; it++) {
    const V = allVerts(z); const rows = [], h = [];
    const reach = 6 * r + 1e-9;
    const push = (row, g) => { // constraint g + row.dz >= 0  ->  -row.x <= g/r  (x = dz/r)
      const idx = [], val = [];
      for (let q = 0; q < row.idx.length; q++) { const p = pos[row.idx[q]]; if (p >= 0 && row.val[q] !== 0) { idx.push(p); val.push(-row.val[q]); } }
      if (!idx.length) return; rows.push({ idx, val }); h.push(g / r);
    };
    for (let i = 0; i < N; i++) for (let k = 0; k < 4; k++) for (let w = 0; w < 4; w++) {
      const m = wallMargin(V, L, i, k, w); if (m < reach) push(wallRow(z, V, i, k, w), m);
    }
    for (let i = 0; i < N; i++) for (let j = i + 1; j < N; j++) {
      const dx = z[3 * i] - z[3 * j], dy = z[3 * i + 1] - z[3 * j + 1];
      if (Math.sqrt(dx * dx + dy * dy) > Math.SQRT2 + 2 * reach) continue;
      let b = bestFace(z, V, i, j); if (b.res > reach) continue;
      if (tieRnd) { // randomised tie-breaking between (nearly) tied separating faces
        const cands = faceCandidates(z, V, i, j, b.res - 1e-7);
        if (cands.length > 1) b = cands[Math.floor(tieRnd() * cands.length)];
      }
      const gg = faceGaps(z, V, b.o, b.f, b.j);
      for (let k = 0; k < 4; k++) if (gg[k] < reach) push(faceRow(z, V, b.o, b.f, b.j, k), gg[k]);
    }
    for (const e of extras) {
      if (e.type === 'pair') { const b = bestFace(z, V, e.i, e.j); const gg = faceGaps(z, V, b.o, b.f, b.j); for (let k = 0; k < 4; k++) push(faceRow(z, V, b.o, b.f, b.j, k), gg[k] - e.delta); }
      else if (e.type === 'wall') { for (let k = 0; k < 4; k++) push(wallRow(z, V, e.i, k, e.w), wallMargin(V, L, e.i, k, e.w) - e.delta); }
      else if (e.type === 'face') { const gg = faceGaps(z, V, e.o, e.f, e.j); for (let k = 0; k < 4; k++) push(faceRow(z, V, e.o, e.f, e.j, k), gg[k] - e.delta); }
    }
    const lp = lpIPM(c, rows, h, nf);
    const dz = new Float64Array(NV); for (let a = 0; a < nf; a++) dz[free[a]] = lp.x[a] * r;
    const pred = -dz[IL];
    if (pred < 1e-15 * L) { if (r < 1e-12) break; r *= 0.25; stall++; if (stall > 12) break; continue; }
    const zt = Float64Array.from(z); for (let q = 0; q < 51; q++) zt[q] += dz[q];
    const Lt = L + dz[IL];
    const rp = repair(zt, Lt, extras);
    if (rp && L - rp.L > 0.1 * pred) {
      const ratio = (L - rp.L) / pred;
      z = rp.z; L = rp.L; accepted++; stall = 0;
      if (ratio > 0.75) r = Math.min(rmax, r * 2);
      hist.push(L);
    } else { r *= 0.25; if (r < 1e-13) break; }
  }
  const res = residuals(z, L);
  return { z, L, it, accepted, r, res, extrasOK: extras.length ? worstViolation(z, L, extras) : null };
}

// feasibility then SLP.  If start infeasible beyond scaling repair, run penalty at L_f.
function optimize(z0, L0, opts = {}) {
  const extras = opts.extras || [];
  let z = Float64Array.from(z0), L = L0;
  let rep = repair(z, L, extras);
  let feasTries = 0;
  if (!rep || rep.kappa > 1.02) {
    let Lf = opts.Lfeas || L0 * 1.02;
    for (; feasTries < 8; feasTries++) {
      const sc = Lf / L0; const zs = Float64Array.from(z0); for (let i = 0; i < N; i++) { zs[3 * i] *= sc; zs[3 * i + 1] *= sc; }
      const out = lbfgs(zs, Lf, extras, (opts.fixed || []).filter(q => q < 51), { maxit: opts.lbfgsIt || 20000, tol: 1e-28 });
      rep = repair(out.z, Lf, extras);
      if (rep && rep.kappa < 1.05) break;
      Lf *= 1.02;
    }
    if (!rep) return null;
  }
  let out = slp(rep.z, rep.L, opts);
  if (out && opts.repolish !== false) {
    // re-polish from a tiny deterministic kick (breaks face-choice ties); keep the better result
    let sd = 99991; const r = () => { sd = (sd * 48271) % 2147483647; return sd / 2147483647 - 0.5; };
    const zk = Float64Array.from(out.z); for (let q = 0; q < 51; q++) if (!(opts.fixed || []).includes(q)) zk[q] += 2e-6 * r();
    const o2 = slp(zk, out.L, Object.assign({}, opts, { tieSeed: 777 }));
    if (o2 && o2.L < out.L) { o2.repolished = true; out = o2; }
  }
  if (out) out.feasTries = feasTries;
  return out;
}

// ---------------- distance from a reference (E1) ----------------
// d = min over the 8 container symmetries g and relabellings pi of
//     max_i ( |c_i(gP') - c_pi(i)(E1)|_2 + fold(theta_i(gP') - theta_pi(i)(E1)) ),
// where P' is the candidate with centres scaled by Lref/L, fold(x) = distance of x to the
// nearest multiple of pi/2 (radians).  Computed as an exact bottleneck assignment.
function fold(a) { const q = Math.PI / 2; let r = ((a % q) + q) % q; return Math.min(r, q - r); }
function symmetries(z, L) {
  const out = [];
  const maps = [
    (x, y) => [x, y, 1], (x, y) => [L - x, y, -1], (x, y) => [x, L - y, -1], (x, y) => [L - x, L - y, 1],
    (x, y) => [y, x, -1], (x, y) => [L - y, x, 1], (x, y) => [y, L - x, 1], (x, y) => [L - y, L - x, -1]];
  for (const mp of maps) {
    const zz = new Float64Array(51);
    for (let i = 0; i < N; i++) { const [a, b, sg] = mp(z[3 * i], z[3 * i + 1]); zz[3 * i] = a; zz[3 * i + 1] = b; zz[3 * i + 2] = sg * z[3 * i + 2]; }
    out.push(zz);
  }
  return out;
}
function bottleneck(C) { // C: N x N costs; min over permutations of max C[i][pi(i)]
  const vals = Array.from(new Set(C.flat())).sort((a, b) => a - b);
  const feasible = (th) => {
    const match = new Int32Array(N).fill(-1);
    const tryK = (i, seen) => { for (let j = 0; j < N; j++) if (C[i][j] <= th && !seen[j]) { seen[j] = 1; if (match[j] < 0 || tryK(match[j], seen)) { match[j] = i; return true; } } return false; };
    for (let i = 0; i < N; i++) if (!tryK(i, new Uint8Array(N))) return null;
    return match;
  };
  let lo = 0, hi = vals.length - 1;
  while (lo < hi) { const mid = (lo + hi) >> 1; if (feasible(vals[mid])) hi = mid; else lo = mid + 1; }
  const m = feasible(vals[lo]); const perm = new Array(N); for (let j = 0; j < N; j++) perm[m[j]] = j;
  return { d: vals[lo], perm };
}
function distanceTo(z, L, zref, Lref) {
  const sc = Lref / L; const zs = Float64Array.from(z); for (let i = 0; i < N; i++) { zs[3 * i] *= sc; zs[3 * i + 1] *= sc; }
  let best = null;
  symmetries(zs, Lref).forEach((zz, gi) => {
    const C = [];
    for (let i = 0; i < N; i++) { const row = []; for (let j = 0; j < N; j++) { const dx = zz[3 * i] - zref[3 * j], dy = zz[3 * i + 1] - zref[3 * j + 1]; row.push(Math.hypot(dx, dy) + fold(zz[3 * i + 2] - zref[3 * j + 2])); } C.push(row); }
    const b = bottleneck(C); if (best === null || b.d < best.d) best = { d: b.d, sym: gi, perm: b.perm };
  });
  return best;
}

function loadE1(path) {
  const d = JSON.parse(require('fs').readFileSync(path, 'utf8'));
  const z = new Float64Array(51);
  d.squares.forEach((s, i) => { z[3 * i] = parseFloat(s.x); z[3 * i + 1] = parseFloat(s.y); z[3 * i + 2] = Math.atan2(parseFloat(s.sin), parseFloat(s.cos)); });
  return { z, L: parseFloat(d.L) };
}
function exportCfg(z, L) {
  return { L: L.toPrecision(17), squares: Array.from({ length: N }, (_, i) => ({ x: z[3 * i].toPrecision(17), y: z[3 * i + 1].toPrecision(17), theta: z[3 * i + 2].toPrecision(17) })) };
}
function tightContacts(z, L, tol = 1e-9) {
  const V = allVerts(z), out = { walls: [], pairs: [] };
  for (let i = 0; i < N; i++) for (let w = 0; w < 4; w++) { let m = Infinity; for (let k = 0; k < 4; k++) m = Math.min(m, wallMargin(V, L, i, k, w)); if (m < tol) out.walls.push([i, ['x>=0', 'y>=0', 'x<=L', 'y<=L'][w]]); }
  for (let i = 0; i < N; i++) for (let j = i + 1; j < N; j++) { const b = bestFace(z, V, i, j); if (b.res < tol) out.pairs.push([i, j]); }
  return out;
}

module.exports = { N, NV, IL, vertsOf, allVerts, bestFace, faceGaps, residuals, allPairRes, energy, lbfgs, lpIPM, repair, slp, optimize, distanceTo, loadE1, exportCfg, tightContacts, fold, worstViolation };
