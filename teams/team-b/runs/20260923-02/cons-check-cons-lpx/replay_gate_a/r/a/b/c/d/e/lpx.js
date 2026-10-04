'use strict';
// cons-lpx: fixed-angle branch LP engine (DISCOVERY, float64).  Nothing here is a certificate:
// every exported packing is re-solved and checked in exact rational arithmetic by exact_lpx.py
// and then by the master verifier.  No lower-bound inference is drawn from any LP result.
//
// Model (TEAM-B-R01-LPSUPPORT 8-branch formulation, trivial direction only):
//   variables z = (x_0..x_16, y_0..y_16, L)           (35)
//   wall rows  4i+0: x_i >= h_i ; 4i+1: L - x_i >= h_i ; 4i+2: y_i >= h_i ; 4i+3: L - y_i >= h_i   (68)
//   pair rows  68+p, p=(i<j) lexicographic: sg*<e_k(theta_o), a_j - a_i> >= tau_ij                  (136)
//   h_i = (|c_i|+|s_i|)/2 ; tau_ij = (1+|cos D|+|sin D|)/2, D = theta_j - theta_i
//   branch b in 0..7: o = (b&4 ? j : i), k = (b>>1)&1 (e1=(c,s), e2=(-s,c)), sg = (b&1 ? -1 : +1)
// LP: min L s.t. A z >= b.  Solved as primal simplex on the dual  max b^T y, A^T y = e_L, y >= 0
// (equivalently a dual simplex on the primal), starting from an explicit dual-feasible wall basis.
const fs = require('fs');

const N = 17, NV = 35, NP = 136, NW = 68, NR = 204, IL = 34;
const PI = new Int32Array(NP), PJ = new Int32Array(NP);
const PIDX = [];
{
  let p = 0;
  for (let i = 0; i < N; i++) PIDX.push(new Int32Array(N).fill(-1));
  for (let i = 0; i < N; i++) for (let j = i + 1; j < N; j++) { PI[p] = i; PJ[p] = j; PIDX[i][j] = p; PIDX[j][i] = p; p++; }
}

// ---------- rationals -> float (strings "p/q", possibly long) ----------
function ratToFloat(v) {
  if (typeof v === 'number') return v;
  const s = String(v).trim();
  const parts = s.split('/');
  if (parts.length === 1) return Number(parts[0]);
  if (parts[0].length < 16 && parts[1].length < 16) return Number(parts[0]) / Number(parts[1]);
  const num = BigInt(parts[0]), den = BigInt(parts[1]);
  const SC = 10n ** 30n;
  return Number((num * SC) / den) / 1e30;
}

// ---------- RNG (splitmix32-seeded xoshiro128**) ----------
function makeRng(seed) {
  let h = (seed >>> 0) ^ 0x9e3779b9;
  function sm() { h = (h + 0x9e3779b9) >>> 0; let z = h; z = Math.imul(z ^ (z >>> 16), 0x85ebca6b) >>> 0; z = Math.imul(z ^ (z >>> 13), 0xc2b2ae35) >>> 0; return (z ^ (z >>> 16)) >>> 0; }
  let a = sm(), b = sm(), c = sm(), d = sm();
  const next = () => {
    const r = Math.imul(((Math.imul(b, 5) << 7) | (Math.imul(b, 5) >>> 25)), 9) >>> 0;
    const t = (b << 9) >>> 0;
    c ^= a; d ^= b; b ^= c; a ^= d; c ^= t; d = ((d << 11) | (d >>> 21)) >>> 0;
    return r / 4294967296;
  };
  for (let k = 0; k < 16; k++) next();
  return next;
}
function gauss(r) { return Math.sqrt(-2 * Math.log(r() + 1e-300)) * Math.cos(2 * Math.PI * r()); }

// ---------- geometry ----------
function makeGeom(cosA, sinA) {
  const c = Float64Array.from(cosA), s = Float64Array.from(sinA);
  const h = new Float64Array(N), tau = new Float64Array(NP);
  for (let i = 0; i < N; i++) h[i] = (Math.abs(c[i]) + Math.abs(s[i])) / 2;
  // branch normals BN[p*16 + 2b], BN[p*16+2b+1]
  const BN = new Float64Array(NP * 16);
  for (let p = 0; p < NP; p++) {
    const i = PI[p], j = PJ[p];
    const cd = c[i] * c[j] + s[i] * s[j], sd = c[i] * s[j] - s[i] * c[j];
    tau[p] = (1 + Math.abs(cd) + Math.abs(sd)) / 2;
    for (let b = 0; b < 8; b++) {
      const o = (b & 4) ? j : i, k = (b >> 1) & 1, sg = (b & 1) ? -1 : 1;
      let nx, ny;
      if (k === 0) { nx = c[o]; ny = s[o]; } else { nx = -s[o]; ny = c[o]; }
      BN[p * 16 + 2 * b] = sg * nx; BN[p * 16 + 2 * b + 1] = sg * ny;
    }
  }
  // angular adjacency of branches (distinct normals sorted by angle)
  const ADJ = [];
  for (let p = 0; p < NP; p++) {
    const ang = [];
    for (let b = 0; b < 8; b++) ang.push([Math.atan2(BN[p * 16 + 2 * b + 1], BN[p * 16 + 2 * b]), b]);
    ang.sort((u, v) => u[0] - v[0]);
    // collapse duplicates (parallel squares)
    const uniq = [];
    for (const a of ang) if (!uniq.length || Math.abs(a[0] - uniq[uniq.length - 1][0]) > 1e-12) uniq.push(a);
    if (uniq.length > 1 && Math.abs(uniq[0][0] + 2 * Math.PI - uniq[uniq.length - 1][0]) < 1e-12) uniq.pop();
    const adj = [];
    for (let b = 0; b < 8; b++) {
      const t = Math.atan2(BN[p * 16 + 2 * b + 1], BN[p * 16 + 2 * b]);
      let idx = uniq.findIndex(a => Math.abs(a[0] - t) < 1e-12 || Math.abs(Math.abs(a[0] - t) - 2 * Math.PI) < 1e-12);
      const m = uniq.length;
      adj.push([uniq[(idx + 1) % m][1], uniq[(idx + m - 1) % m][1]]);
    }
    ADJ.push(adj);
  }
  return { c, s, h, tau, BN, ADJ };
}

function gapOf(g, x, y, p, b) {
  const i = PI[p], j = PJ[p];
  return g.BN[p * 16 + 2 * b] * (x[j] - x[i]) + g.BN[p * 16 + 2 * b + 1] * (y[j] - y[i]) - g.tau[p];
}
function bestBranch(g, x, y, p) {
  let bb = 0, bv = -Infinity;
  for (let b = 0; b < 8; b++) { const v = gapOf(g, x, y, p, b); if (v > bv + 1e-15) { bv = v; bb = b; } }
  return [bb, bv];
}
// separation measure without tau (for dilation): max_b n.(a_j-a_i)
function sepRaw(g, x, y, p) {
  const i = PI[p], j = PJ[p]; let bv = -Infinity, bb = 0;
  for (let b = 0; b < 8; b++) { const v = g.BN[p * 16 + 2 * b] * (x[j] - x[i]) + g.BN[p * 16 + 2 * b + 1] * (y[j] - y[i]); if (v > bv) { bv = v; bb = b; } }
  return [bb, bv];
}

// ---------- LP ----------
function buildLP(g, beta) {
  const A = new Float64Array(NR * NV), bv = new Float64Array(NR);
  for (let i = 0; i < N; i++) {
    let r = 4 * i; A[r * NV + i] = 1; bv[r] = g.h[i];
    r = 4 * i + 1; A[r * NV + i] = -1; A[r * NV + IL] = 1; bv[r] = g.h[i];
    r = 4 * i + 2; A[r * NV + 17 + i] = 1; bv[r] = g.h[i];
    r = 4 * i + 3; A[r * NV + 17 + i] = -1; A[r * NV + IL] = 1; bv[r] = g.h[i];
  }
  for (let p = 0; p < NP; p++) setPairRow(g, A, bv, p, beta[p]);
  return { A, bv };
}
function setPairRow(g, A, bv, p, b) {
  const r = NW + p, i = PI[p], j = PJ[p], o = r * NV;
  for (let k = 0; k < NV; k++) A[o + k] = 0;
  const nx = g.BN[p * 16 + 2 * b], ny = g.BN[p * 16 + 2 * b + 1];
  A[o + j] = nx; A[o + 17 + j] = ny; A[o + i] = -nx; A[o + 17 + i] = -ny;
  bv[r] = g.tau[p];
}

function defaultBasis() {
  const B = new Int32Array(NV);
  for (let i = 0; i < N; i++) { B[i] = 4 * i; B[17 + i] = 4 * i + 2; }
  B[IL] = 1; // L - x_0 >= h_0
  return B;
}

function invertRows(A, basis) {
  const n = NV, M = new Float64Array(n * 2 * n);
  for (let r = 0; r < n; r++) {
    for (let k = 0; k < n; k++) M[r * 2 * n + k] = A[basis[r] * NV + k];
    M[r * 2 * n + n + r] = 1;
  }
  for (let col = 0; col < n; col++) {
    let piv = col, pv = Math.abs(M[col * 2 * n + col]);
    for (let r = col + 1; r < n; r++) { const v = Math.abs(M[r * 2 * n + col]); if (v > pv) { pv = v; piv = r; } }
    if (pv < 1e-11) return null;
    if (piv !== col) for (let k = 0; k < 2 * n; k++) { const t = M[col * 2 * n + k]; M[col * 2 * n + k] = M[piv * 2 * n + k]; M[piv * 2 * n + k] = t; }
    const d = M[col * 2 * n + col];
    for (let k = 0; k < 2 * n; k++) M[col * 2 * n + k] /= d;
    for (let r = 0; r < n; r++) {
      if (r === col) continue;
      const f = M[r * 2 * n + col];
      if (f === 0) continue;
      for (let k = 0; k < 2 * n; k++) M[r * 2 * n + k] -= f * M[col * 2 * n + k];
    }
  }
  const inv = new Float64Array(n * n);
  for (let r = 0; r < n; r++) for (let k = 0; k < n; k++) inv[r * n + k] = M[r * 2 * n + n + k];
  return inv; // inv = (A_B)^{-1}, with A_B rows = A[basis[r]]
}

const LPSTAT = { solves: 0, iters: 0, cold: 0, warm: 0 };
function lpSolve(A, bv, basisInit, opts = {}) {
  const n = NV, tol = opts.tol || 1e-10, maxIter = opts.maxIter || 3000;
  LPSTAT.solves++;
  let basis = null, Minv = null;
  if (basisInit) {
    basis = Int32Array.from(basisInit);
    Minv = invertRows(A, basis);
    if (Minv) { for (let r = 0; r < n; r++) if (Minv[IL * n + r] < -1e-9) { Minv = null; break; } }
    if (Minv) LPSTAT.warm++;
  }
  if (!Minv) { basis = defaultBasis(); Minv = invertRows(A, basis); LPSTAT.cold++; }
  const inB = new Uint8Array(NR); for (let r = 0; r < n; r++) inB[basis[r]] = 1;
  const z = new Float64Array(n), w = new Float64Array(n), u = new Float64Array(n);
  let lastObj = -Infinity, stall = 0, bland = false;
  for (let it = 0; it < maxIter; it++) {
    LPSTAT.iters++;
    if (it > 0 && it % 60 === 0) { const M2 = invertRows(A, basis); if (M2) Minv = M2; }
    for (let k = 0; k < n; k++) { let s = 0; for (let r = 0; r < n; r++) s += Minv[k * n + r] * bv[basis[r]]; z[k] = s; }
    const obj = z[IL];
    if (obj > lastObj + 1e-12) { lastObj = obj; stall = 0; } else if (++stall > 40) bland = true;
    // entering row
    let q = -1, best = -tol;
    for (let j = 0; j < NR; j++) {
      if (inB[j]) continue;
      let s = -bv[j]; const o = j * NV;
      if (j < NW) { const i = j >> 2, t = j & 3; s += (t === 0) ? z[i] : (t === 1) ? z[IL] - z[i] : (t === 2) ? z[17 + i] : z[IL] - z[17 + i]; }
      else { const p = j - NW, i = PI[p], jj = PJ[p]; s += A[o + jj] * (z[jj] - z[i]) + A[o + 17 + jj] * (z[17 + jj] - z[17 + i]); }
      if (bland) { if (s < -tol) { q = j; break; } }
      else if (s < best) { best = s; q = j; }
    }
    if (q < 0) {
      const y = new Float64Array(n); for (let r = 0; r < n; r++) y[r] = Minv[IL * n + r];
      return { status: 'opt', z: Float64Array.from(z), L: z[IL], basis, y, iters: it };
    }
    // w = Minv^T A_q
    const oq = q * NV;
    for (let r = 0; r < n; r++) { let s = 0; for (let k = 0; k < n; k++) { const a = A[oq + k]; if (a !== 0) s += a * Minv[k * n + r]; } w[r] = s; }
    let rs = -1, rv = Infinity;
    for (let r = 0; r < n; r++) {
      if (w[r] > 1e-9) {
        const yr = Math.max(0, Minv[IL * n + r]); const ratio = yr / w[r];
        if (ratio < rv - 1e-13 || (bland && Math.abs(ratio - rv) <= 1e-13 && basis[r] < basis[rs])) { rv = ratio; rs = r; }
      }
    }
    if (rs < 0) return { status: 'infeasible', iters: it };
    for (let i = 0; i < n; i++) u[i] = Minv[i * n + rs];
    const wr = w[rs];
    for (let i = 0; i < n; i++) {
      const ui = u[i]; if (ui === 0) continue;
      const f = ui / wr;
      for (let k = 0; k < n; k++) { const vk = (k === rs) ? w[k] - 1 : w[k]; if (vk !== 0) Minv[i * n + k] -= f * vk; }
    }
    inB[basis[rs]] = 0; basis[rs] = q; inB[q] = 1;
  }
  return { status: 'maxiter' };
}

// ---------- state operations ----------
// state: { beta: Int8Array(136), x: Float64Array(17), y: Float64Array(17), L, basis, yB }
function branchesFromPositions(g, x, y) {
  const beta = new Int8Array(NP);
  for (let p = 0; p < NP; p++) beta[p] = sepRaw(g, x, y, p)[0];
  return beta;
}
function solveBeta(g, beta, basisInit) {
  const { A, bv } = buildLP(g, beta);
  let res = lpSolve(A, bv, basisInit);
  if (res.status === 'maxiter' && basisInit) res = lpSolve(A, bv, null);
  if (res.status !== 'opt') return null;
  const x = Float64Array.from(res.z.subarray(0, 17)), y = Float64Array.from(res.z.subarray(17, 34));
  return { beta: Int8Array.from(beta), x, y, L: res.L, basis: res.basis, yB: res.y };
}
// rebranch descent: switch each pair to its max-gap branch at the current point (current point stays feasible)
function descend(g, st, maxRounds = 30) {
  let cur = st;
  for (let round = 0; round < maxRounds; round++) {
    const beta = Int8Array.from(cur.beta); let changed = 0;
    for (let p = 0; p < NP; p++) {
      const g0 = gapOf(g, cur.x, cur.y, p, beta[p]);
      const [bb, bvv] = bestBranch(g, cur.x, cur.y, p);
      if (bb !== beta[p] && bvv > g0 + 1e-10) { beta[p] = bb; changed++; }
    }
    if (!changed) break;
    const nxt = solveBeta(g, beta, cur.basis);
    if (!nxt) break; // should not happen (current point feasible); keep cur
    if (nxt.L > cur.L + 1e-9) break; // numerical safety
    const improved = nxt.L < cur.L - 1e-12;
    cur = nxt;
    if (!improved && round > 3) break;
  }
  return cur;
}
function fromPositions(g, x, y) {
  const beta = branchesFromPositions(g, x, y);
  const st = solveBeta(g, beta, null);
  if (!st) return null;
  return descend(g, st);
}

function maxViolation(g, st) {
  let mv = 0;
  for (let i = 0; i < N; i++) {
    const h = g.h[i];
    mv = Math.min(mv, st.x[i] - h, st.L - st.x[i] - h, st.y[i] - h, st.L - st.y[i] - h);
  }
  for (let p = 0; p < NP; p++) mv = Math.min(mv, bestBranch(g, st.x, st.y, p)[1]);
  return mv; // <= 0; min over residuals (nonnegative = feasible)
}
function minResiduals(g, st) {
  let wall = Infinity, pair = Infinity;
  for (let i = 0; i < N; i++) { const h = g.h[i]; wall = Math.min(wall, st.x[i] - h, st.L - st.x[i] - h, st.y[i] - h, st.L - st.y[i] - h); }
  for (let p = 0; p < NP; p++) pair = Math.min(pair, bestBranch(g, st.x, st.y, p)[1]);
  return { wall, pair };
}
function stressed(st, tol = 1e-9) {
  const out = [];
  for (let r = 0; r < NV; r++) if (st.yB[r] > tol) out.push([st.basis[r], st.yB[r]]);
  return out;
}

// envelope gradient dL/dtheta_c for each class c (valid for a nondegenerate dual)
function envelopeGrad(g, cls, nClass, st) {
  const grad = new Float64Array(nClass);
  for (let r = 0; r < NV; r++) {
    const row = st.basis[r], yv = st.yB[r];
    if (!(yv > 1e-12)) continue;
    if (row < NW) {
      const i = row >> 2, c = g.c[i], s = g.s[i];
      const dh = (Math.sign(c) * (-s) + Math.sign(s) * c) / 2; // d h_i / d theta_i
      grad[cls[i]] += yv * dh;
    } else {
      const p = row - NW, i = PI[p], j = PJ[p], b = st.beta[p];
      const cd = g.c[i] * g.c[j] + g.s[i] * g.s[j], sd = g.c[i] * g.s[j] - g.s[i] * g.c[j];
      const dtau = (-Math.sign(cd) * sd + Math.sign(sd) * cd) / 2; // d tau / d Delta, Delta = th_j - th_i
      if (cls[i] !== cls[j]) { grad[cls[j]] += yv * dtau; grad[cls[i]] -= yv * dtau; }
      // d(A_r z)/d theta_o = sg * <e_k'(theta_o), d>, e1' = e2, e2' = -e1
      const o = (b & 4) ? j : i, k = (b >> 1) & 1, sg = (b & 1) ? -1 : 1;
      const dx = st.x[j] - st.x[i], dy = st.y[j] - st.y[i];
      let dAz;
      if (k === 0) dAz = sg * (-g.s[o] * dx + g.c[o] * dy); else dAz = sg * (-g.c[o] * dx - g.s[o] * dy);
      grad[cls[o]] -= yv * dAz;
    }
  }
  return grad;
}


// ---------- generic dense LP (used by the angle SLP only) ----------
function invertG(A, n, basis) {
  const M = new Float64Array(n * 2 * n);
  for (let r = 0; r < n; r++) { for (let k = 0; k < n; k++) M[r * 2 * n + k] = A[basis[r] * n + k]; M[r * 2 * n + n + r] = 1; }
  for (let col = 0; col < n; col++) {
    let piv = col, pv = Math.abs(M[col * 2 * n + col]);
    for (let r = col + 1; r < n; r++) { const v = Math.abs(M[r * 2 * n + col]); if (v > pv) { pv = v; piv = r; } }
    if (pv < 1e-11) return null;
    if (piv !== col) for (let k = 0; k < 2 * n; k++) { const t = M[col * 2 * n + k]; M[col * 2 * n + k] = M[piv * 2 * n + k]; M[piv * 2 * n + k] = t; }
    const d = M[col * 2 * n + col];
    for (let k = 0; k < 2 * n; k++) M[col * 2 * n + k] /= d;
    for (let r = 0; r < n; r++) { if (r === col) continue; const f = M[r * 2 * n + col]; if (f === 0) continue; for (let k = 0; k < 2 * n; k++) M[r * 2 * n + k] -= f * M[col * 2 * n + k]; }
  }
  const inv = new Float64Array(n * n);
  for (let r = 0; r < n; r++) for (let k = 0; k < n; k++) inv[r * n + k] = M[r * 2 * n + n + k];
  return inv;
}
function lpSolveG(A, bv, m, n, iL, basis0, maxIter = 5000, tol = 1e-11) {
  const basis = Int32Array.from(basis0);
  let Minv = invertG(A, n, basis);
  if (!Minv) return { status: 'singular' };
  const inB = new Uint8Array(m); for (let r = 0; r < n; r++) inB[basis[r]] = 1;
  const z = new Float64Array(n), w = new Float64Array(n), u = new Float64Array(n);
  let lastObj = -Infinity, stall = 0, bland = false;
  for (let it = 0; it < maxIter; it++) {
    if (it > 0 && it % 60 === 0) { const M2 = invertG(A, n, basis); if (M2) Minv = M2; }
    for (let k = 0; k < n; k++) { let s = 0; for (let r = 0; r < n; r++) s += Minv[k * n + r] * bv[basis[r]]; z[k] = s; }
    if (z[iL] > lastObj + 1e-13) { lastObj = z[iL]; stall = 0; } else if (++stall > 40) bland = true;
    let q = -1, best = -tol;
    for (let j = 0; j < m; j++) {
      if (inB[j]) continue;
      let s = -bv[j]; const o = j * n; for (let k = 0; k < n; k++) s += A[o + k] * z[k];
      if (bland) { if (s < -tol) { q = j; break; } } else if (s < best) { best = s; q = j; }
    }
    if (q < 0) { const y = new Float64Array(n); for (let r = 0; r < n; r++) y[r] = Minv[iL * n + r]; return { status: 'opt', z: Float64Array.from(z), basis, y }; }
    const oq = q * n;
    for (let r = 0; r < n; r++) { let s = 0; for (let k = 0; k < n; k++) { const a = A[oq + k]; if (a !== 0) s += a * Minv[k * n + r]; } w[r] = s; }
    let rs = -1, rv = Infinity;
    for (let r = 0; r < n; r++) if (w[r] > 1e-10) { const ratio = Math.max(0, Minv[iL * n + r]) / w[r]; if (ratio < rv - 1e-14 || (bland && Math.abs(ratio - rv) <= 1e-14 && basis[r] < basis[rs])) { rv = ratio; rs = r; } }
    if (rs < 0) return { status: 'infeasible' };
    for (let i = 0; i < n; i++) u[i] = Minv[i * n + rs];
    const wr = w[rs];
    for (let i = 0; i < n; i++) { const ui = u[i]; if (ui === 0) continue; const f = ui / wr; for (let k = 0; k < n; k++) { const vk = (k === rs) ? w[k] - 1 : w[k]; if (vk !== 0) Minv[i * n + k] -= f * vk; } }
    inB[basis[rs]] = 0; basis[rs] = q; inB[q] = 1;
  }
  return { status: 'maxiter' };
}

function geomFromClassAngles(cls, angs) {
  const cosA = [], sinA = [];
  for (let i = 0; i < N; i++) { const a = angs[cls[i]]; cosA.push(a === 0 ? 1 : Math.cos(a)); sinA.push(a === 0 ? 0 : Math.sin(a)); }
  return makeGeom(cosA, sinA);
}
// SLP over (positions, free class angles) with FIXED branch assignment; class 0 (narrow) fixed.
// Returns the refined float state and angles (discovery only).
function slpRefine(cls, nClass, angs0, st0, opts = {}) {
  const free = []; for (let c = 1; c < nClass; c++) free.push(c);
  const K = free.length, n = NV + K, m = NR + 2 * K;
  let angs = Float64Array.from(angs0), g = geomFromClassAngles(cls, angs);
  let st = solveBeta(g, st0.beta, st0.basis) || st0;
  let rho = opts.rho0 || 0.01;
  const hist = [];
  let it;
  for (it = 0; it < (opts.maxIter || 300); it++) {
    if (rho < (opts.rhoMin || 1e-12)) break;
    const A = new Float64Array(m * n), bv = new Float64Array(m);
    const { A: A0, bv: b0 } = buildLP(g, st.beta);
    for (let r = 0; r < NR; r++) { for (let k = 0; k < NV; k++) A[r * n + k] = A0[r * NV + k]; bv[r] = b0[r]; }
    // theta-derivative columns
    for (let i = 0; i < N; i++) {
      const c = g.c[i], s = g.s[i], ci = cls[i]; if (ci === 0) continue;
      const dh = (Math.sign(c) * (-s) + Math.sign(s) * c) / 2;
      const col = NV + free.indexOf(ci);
      for (let t = 0; t < 4; t++) A[(4 * i + t) * n + col] -= dh;
    }
    for (let p = 0; p < NP; p++) {
      const i = PI[p], j = PJ[p], b = st.beta[p], r = NW + p;
      const o = (b & 4) ? j : i, k = (b >> 1) & 1, sg = (b & 1) ? -1 : 1;
      const dx = st.x[j] - st.x[i], dy = st.y[j] - st.y[i];
      if (cls[o] !== 0) {
        const dAz = (k === 0) ? sg * (-g.s[o] * dx + g.c[o] * dy) : sg * (-g.c[o] * dx - g.s[o] * dy);
        A[r * n + NV + free.indexOf(cls[o])] += dAz;
      }
      if (cls[i] !== cls[j]) {
        const cd = g.c[i] * g.c[j] + g.s[i] * g.s[j], sd = g.c[i] * g.s[j] - g.s[i] * g.c[j];
        const dtau = (-Math.sign(cd) * sd + Math.sign(sd) * cd) / 2;
        if (cls[j] !== 0) A[r * n + NV + free.indexOf(cls[j])] -= dtau;
        if (cls[i] !== 0) A[r * n + NV + free.indexOf(cls[i])] += dtau;
      }
    }
    for (let q = 0; q < K; q++) {
      A[(NR + 2 * q) * n + NV + q] = 1; bv[NR + 2 * q] = -rho;
      A[(NR + 2 * q + 1) * n + NV + q] = -1; bv[NR + 2 * q + 1] = -rho;
    }
    const B0 = Array.from(defaultBasis()); for (let q = 0; q < K; q++) B0.push(NR + 2 * q);
    const res = lpSolveG(A, bv, m, n, IL, B0);
    if (res.status !== 'opt') { rho *= 0.25; hist.push({ it, rho, status: res.status }); continue; }
    const na = Float64Array.from(angs);
    for (let q = 0; q < K; q++) na[free[q]] += res.z[NV + q];
    const g2 = geomFromClassAngles(cls, na);
    let st2 = solveBeta(g2, st.beta, st.basis);
    if (st2) st2 = descend(g2, st2);
    if (st2 && st2.L < st.L - 1e-14) {
      angs = na; g = g2; st = st2; hist.push({ it, rho, L: st.L, pred: res.z[IL] });
      rho = Math.min(rho * 2, opts.rhoMax || 0.05);
    } else { rho *= 0.25; hist.push({ it, rho, reject: st2 ? st2.L : null, pred: res.z[IL] }); }
  }
  return { angs, st, g, iters: it, hist };
}

// ---------- strata ----------
// stratum JSON: { name, classes: [{cos:"p/q", sin:"p/q", deg: float(optional)}], cls: [17 class indices] }
function loadStratum(obj) {
  const cosA = [], sinA = [];
  for (let i = 0; i < N; i++) { const k = obj.cls[i]; cosA.push(ratToFloat(obj.classes[k].cos)); sinA.push(ratToFloat(obj.classes[k].sin)); }
  return { g: makeGeom(cosA, sinA), cls: Int32Array.from(obj.cls), nClass: obj.classes.length, obj };
}
function stratumFromDegrees(name, degs, counts) {
  // float angles (discovery only); exact classes are produced by rationalising t = tan(theta/2) in Python
  const classes = degs.map(d => ({ cos: String(Math.cos(d * Math.PI / 180)), sin: String(Math.sin(d * Math.PI / 180)), deg: d }));
  const cls = []; counts.forEach((m, k) => { for (let q = 0; q < m; q++) cls.push(k); });
  return { name, classes, cls };
}

function stateToJSON(st, extra = {}) {
  return Object.assign({ L: st.L, x: Array.from(st.x), y: Array.from(st.y), beta: Array.from(st.beta), basis: Array.from(st.basis), yB: Array.from(st.yB) }, extra);
}
function stateFromJSON(o) {
  return { L: o.L, x: Float64Array.from(o.x), y: Float64Array.from(o.y), beta: Int8Array.from(o.beta), basis: Int32Array.from(o.basis), yB: Float64Array.from(o.yB || new Array(NV).fill(0)) };
}

module.exports = { N, NV, NP, NW, NR, IL, PI, PJ, PIDX, ratToFloat, makeRng, gauss, makeGeom, gapOf, bestBranch, sepRaw,
  buildLP, setPairRow, lpSolve, LPSTAT, solveBeta, descend, fromPositions, branchesFromPositions, maxViolation, minResiduals,
  stressed, envelopeGrad, loadStratum, lpSolveG, geomFromClassAngles, slpRefine, stratumFromDegrees, stateToJSON, stateFromJSON, defaultBasis };
