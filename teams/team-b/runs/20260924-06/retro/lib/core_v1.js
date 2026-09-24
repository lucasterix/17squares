'use strict';
// cons-obst core kernel, version core_v1. DISCOVERY (floating point only; nothing here is a certificate).
//
// Adapted with attribution from Team B cons-free (commit 1908b1a,
// teams/team-b/runs/20260923-01/cons-free/cons_free_search.js, sha256 bd7db178...a1e0):
// the PRNG, the SAT-penetration penalty with its gradient, L-BFGS, the separation-gap residuals and the
// uniform dilation repair are the cons-free formulas, re-parameterised here for an arbitrary number n of
// unit squares, plus an optional quadratic TETHER term (used only to let obstacle squares move "slightly").
//
// Penalty at fixed L:  E(z) = sum_pairs pen_ij^2 + sum_vertices sum_walls viol^2  (+ tether)
//   pen_ij = SAT penetration depth of the two ACTUAL unit squares on their 4 edge normals (0 iff interiors disjoint)
//   viol   = amount by which a vertex lies outside [0,L] in x or y.
// Without tether, E = 0 iff the configuration is an admissible packing (no shrinking, no relaxation).
// Residual convention (floats): wall = min over vertices of min(x, y, L-x, L-y); pair = min over pairs of
// max over the 4 edge normals of max(min B - max A, min A - max B); nonnegative = feasible.

const CORNERS = [[-0.5, -0.5], [0.5, -0.5], [0.5, 0.5], [-0.5, 0.5]];

// ---------------- PRNG (xoshiro128**, seeded by splitmix32) — verbatim cons-free ----------------
function makeRng(seedA, seedB) {
  let h = (seedA * 0x9E3779B1 + seedB * 0x85EBCA77 + 0x165667B1) >>> 0;
  function sm() { h = (h + 0x9E3779B9) >>> 0; let z = h; z = Math.imul(z ^ (z >>> 16), 0x85EBCA6B) >>> 0; z = Math.imul(z ^ (z >>> 13), 0xC2B2AE35) >>> 0; return (z ^ (z >>> 16)) >>> 0; }
  let a = sm(), b = sm(), c = sm(), d = sm();
  function next() {
    const t = b << 9; let r = Math.imul(b, 5); r = Math.imul((r << 7) | (r >>> 25), 9);
    c ^= a; d ^= b; b ^= c; a ^= d; c ^= t; d = (d << 11) | (d >>> 21);
    return (r >>> 0) / 4294967296;
  }
  const rng = { u: next };
  rng.range = (lo, hi) => lo + (hi - lo) * next();
  rng.int = (n) => Math.floor(next() * n);
  rng.normal = () => { let u = 0, v = 0; while (u === 0) u = next(); v = next(); return Math.sqrt(-2 * Math.log(u)) * Math.cos(2 * Math.PI * v); };
  return rng;
}

function makeKernel(N) {
  const NV = 3 * N;
  const VX = new Float64Array(N * 4), VY = new Float64Array(N * 4);
  const CS = new Float64Array(N), SN = new Float64Array(N);
  const SQV = new Float64Array(N);
  // tether: weight w, anchor array (3N), mask (N) of tethered squares; angle tether uses the raw difference
  const T = { w: 0, anchor: null, mask: null };
  let EVALS = 0; // counts energy evaluations inside lbfgs only (same convention as cons-free)

  function computeVerts(z) {
    for (let i = 0; i < N; i++) {
      const x = z[3 * i], y = z[3 * i + 1], t = z[3 * i + 2];
      const c = Math.cos(t), s = Math.sin(t); CS[i] = c; SN[i] = s;
      for (let k = 0; k < 4; k++) {
        const px = CORNERS[k][0], py = CORNERS[k][1];
        VX[4 * i + k] = x + c * px - s * py; VY[4 * i + k] = y + s * px + c * py;
      }
    }
  }
  const INFO = new Float64Array(7);
  function pairPen(i, j, wantInfo) {
    let best = Infinity;
    for (let a = 0; a < 4; a++) {
      const own = a < 2 ? i : j;
      let nx, ny;
      if ((a & 1) === 0) { nx = CS[own]; ny = SN[own]; } else { nx = -SN[own]; ny = CS[own]; }
      let minA = Infinity, maxA = -Infinity, minB = Infinity, maxB = -Infinity, iminA = 0, imaxA = 0, iminB = 0, imaxB = 0;
      for (let k = 0; k < 4; k++) {
        const pa = nx * VX[4 * i + k] + ny * VY[4 * i + k];
        if (pa < minA) { minA = pa; iminA = k; } if (pa > maxA) { maxA = pa; imaxA = k; }
        const pb = nx * VX[4 * j + k] + ny * VY[4 * j + k];
        if (pb < minB) { minB = pb; iminB = k; } if (pb > maxB) { maxB = pb; imaxB = k; }
      }
      const o1 = maxA - minB, o2 = maxB - minA;
      const o = o1 < o2 ? o1 : o2;
      if (o <= 0) return o;
      if (o < best) {
        best = o;
        if (wantInfo) {
          INFO[0] = own; INFO[1] = nx; INFO[2] = ny;
          if (o1 < o2) { INFO[3] = i; INFO[4] = imaxA; INFO[5] = j; INFO[6] = iminB; }
          else { INFO[3] = j; INFO[4] = imaxB; INFO[5] = i; INFO[6] = iminA; }
        }
      }
    }
    return best;
  }
  function pairGap(i, j) {
    let best = -Infinity;
    for (let a = 0; a < 4; a++) {
      const own = a < 2 ? i : j;
      let nx, ny;
      if ((a & 1) === 0) { nx = CS[own]; ny = SN[own]; } else { nx = -SN[own]; ny = CS[own]; }
      let minA = Infinity, maxA = -Infinity, minB = Infinity, maxB = -Infinity;
      for (let k = 0; k < 4; k++) {
        const pa = nx * VX[4 * i + k] + ny * VY[4 * i + k]; if (pa < minA) minA = pa; if (pa > maxA) maxA = pa;
        const pb = nx * VX[4 * j + k] + ny * VY[4 * j + k]; if (pb < minB) minB = pb; if (pb > maxB) maxB = pb;
      }
      const g = Math.max(minB - maxA, minA - maxB);
      if (g > best) best = g;
    }
    return best;
  }
  function residuals(z, L) {
    computeVerts(z);
    let wmin = Infinity, pmin = Infinity, pw = null;
    for (let q = 0; q < 4 * N; q++) { const m = Math.min(VX[q], VY[q], L - VX[q], L - VY[q]); if (m < wmin) wmin = m; }
    for (let i = 0; i < N; i++) for (let j = i + 1; j < N; j++) { const g = pairGap(i, j); if (g < pmin) { pmin = g; pw = [i, j]; } }
    return { wall: wmin, pair: N > 1 ? pmin : Infinity, worstPair: pw };
  }
  function energy(z, L, g) {
    computeVerts(z);
    if (g) g.fill(0);
    SQV.fill(0);
    let E = 0;
    for (let i = 0; i < N; i++) {
      const x = z[3 * i], y = z[3 * i + 1];
      for (let k = 0; k < 4; k++) {
        const vx = VX[4 * i + k], vy = VY[4 * i + k];
        let gx = 0, gy = 0;
        if (vx < 0) { E += vx * vx; gx += 2 * vx; SQV[i] += -vx; } else if (vx > L) { const d = vx - L; E += d * d; gx += 2 * d; SQV[i] += d; }
        if (vy < 0) { E += vy * vy; gy += 2 * vy; SQV[i] += -vy; } else if (vy > L) { const d = vy - L; E += d * d; gy += 2 * d; SQV[i] += d; }
        if (g && (gx !== 0 || gy !== 0)) {
          g[3 * i] += gx; g[3 * i + 1] += gy;
          const rx = vx - x, ry = vy - y;
          g[3 * i + 2] += gx * (-ry) + gy * rx;
        }
      }
    }
    for (let i = 0; i < N; i++) {
      const xi = z[3 * i], yi = z[3 * i + 1];
      for (let j = i + 1; j < N; j++) {
        const dx = z[3 * j] - xi, dy = z[3 * j + 1] - yi;
        if (dx * dx + dy * dy >= 2) continue;
        const o = pairPen(i, j, !!g);
        if (o <= 0) continue;
        E += o * o; SQV[i] += o; SQV[j] += o;
        if (g) {
          const own = INFO[0], nx = INFO[1], ny = INFO[2], p = INFO[3], v = INFO[4], q = INFO[5], w = INFO[6];
          const c = 2 * o;
          const Ppx = VX[4 * p + v], Ppy = VY[4 * p + v], Pqx = VX[4 * q + w], Pqy = VY[4 * q + w];
          g[3 * p] += c * nx; g[3 * p + 1] += c * ny;
          g[3 * q] -= c * nx; g[3 * q + 1] -= c * ny;
          const rpx = Ppx - z[3 * p], rpy = Ppy - z[3 * p + 1];
          const rqx = Pqx - z[3 * q], rqy = Pqy - z[3 * q + 1];
          g[3 * p + 2] += c * (nx * (-rpy) + ny * rpx);
          g[3 * q + 2] -= c * (nx * (-rqy) + ny * rqx);
          g[3 * own + 2] += c * ((-ny) * (Ppx - Pqx) + nx * (Ppy - Pqy));
        }
      }
    }
    if (T.w > 0) {
      for (let i = 0; i < N; i++) {
        if (!T.mask[i]) continue;
        for (let c = 0; c < 3; c++) {
          const d = z[3 * i + c] - T.anchor[3 * i + c];
          E += T.w * d * d; if (g) g[3 * i + c] += 2 * T.w * d;
        }
      }
    }
    return E;
  }
  // ---------------- L-BFGS (verbatim cons-free logic, n-generic) ----------------
  const M = 8;
  const Sm = [], Ym = [], RHO = new Float64Array(M), ALPHA = new Float64Array(M);
  for (let k = 0; k < M; k++) { Sm.push(new Float64Array(NV)); Ym.push(new Float64Array(NV)); }
  const G = new Float64Array(NV), G2 = new Float64Array(NV), D = new Float64Array(NV), Z2 = new Float64Array(NV);
  function lbfgs(z, L, maxIter, Etol) {
    let E = energy(z, L, G); EVALS++;
    let mcount = 0, mhead = 0, iter = 0, stall = 0;
    while (iter < maxIter && E > Etol) {
      iter++;
      for (let k = 0; k < NV; k++) D[k] = -G[k];
      let idx = mhead;
      for (let t = 0; t < mcount; t++) {
        idx = (idx - 1 + M) % M;
        let a = 0; const s = Sm[idx]; for (let k = 0; k < NV; k++) a += s[k] * D[k];
        a *= RHO[idx]; ALPHA[idx] = a; const y = Ym[idx]; for (let k = 0; k < NV; k++) D[k] -= a * y[k];
      }
      if (mcount > 0) {
        const last = (mhead - 1 + M) % M; let sy = 0, yy = 0;
        for (let k = 0; k < NV; k++) { sy += Sm[last][k] * Ym[last][k]; yy += Ym[last][k] * Ym[last][k]; }
        const gam = sy / yy; for (let k = 0; k < NV; k++) D[k] *= gam;
      } else {
        let gn = 0; for (let k = 0; k < NV; k++) gn += G[k] * G[k]; gn = Math.sqrt(gn);
        const sc = Math.min(1, 0.05 / (gn + 1e-300)); for (let k = 0; k < NV; k++) D[k] *= sc;
      }
      for (let t = 0; t < mcount; t++) {
        const y = Ym[idx]; let b = 0; for (let k = 0; k < NV; k++) b += y[k] * D[k]; b *= RHO[idx];
        const s = Sm[idx]; const a = ALPHA[idx]; for (let k = 0; k < NV; k++) D[k] += (a - b) * s[k];
        idx = (idx + 1) % M;
      }
      let gd = 0; for (let k = 0; k < NV; k++) gd += G[k] * D[k];
      if (!(gd < 0)) {
        mcount = 0; let gn = 0; for (let k = 0; k < NV; k++) gn += G[k] * G[k]; gn = Math.sqrt(gn);
        const sc = Math.min(1, 0.05 / (gn + 1e-300)); gd = 0;
        for (let k = 0; k < NV; k++) { D[k] = -G[k] * sc; gd += G[k] * D[k]; }
        if (!(gd < 0)) break;
      }
      let step = 1, En = 0, ok = false;
      for (let ls = 0; ls < 40; ls++) {
        for (let k = 0; k < NV; k++) Z2[k] = z[k] + step * D[k];
        En = energy(Z2, L, G2); EVALS++;
        if (En <= E + 1e-4 * step * gd) { ok = true; break; }
        step *= 0.5;
      }
      if (!ok) { if (mcount === 0) break; mcount = 0; continue; }
      for (let k = 0; k < NV; k++) { Sm[mhead][k] = Z2[k] - z[k]; Ym[mhead][k] = G2[k] - G[k]; }
      let sy = 0; for (let k = 0; k < NV; k++) sy += Sm[mhead][k] * Ym[mhead][k];
      if (sy > 1e-300) { RHO[mhead] = 1 / sy; mhead = (mhead + 1) % M; if (mcount < M) mcount++; }
      const rel = (E - En) / (E + 1e-300);
      z.set(Z2); G.set(G2);
      if (rel < 1e-10) { stall++; if (stall > 30) { E = En; break; } } else stall = 0;
      E = En;
    }
    return { E, iter };
  }
  // dilation repair (cons-free): centres scaled by k about the origin, L -> kL, k from the float residuals
  function dilateRepair(z, L, margin) {
    const r = residuals(z, L);
    const k = Math.max(1, (1 + margin) / (1 + Math.min(r.pair, 0)), (0.5 + margin) / (0.5 + Math.min(r.wall, 0)));
    const w = new Float64Array(z); for (let i = 0; i < N; i++) { w[3 * i] *= k; w[3 * i + 1] *= k; }
    return { z: w, L: L * k, k };
  }
  function sqDist(px, py, z, i) {
    const c = Math.cos(z[3 * i + 2]), s = Math.sin(z[3 * i + 2]);
    const dx = px - z[3 * i], dy = py - z[3 * i + 1];
    const qx = Math.abs(c * dx + s * dy), qy = Math.abs(-s * dx + c * dy);
    const ex = qx - 0.5, ey = qy - 0.5;
    if (ex <= 0 && ey <= 0) return Math.max(ex, ey);
    const ax = Math.max(ex, 0), ay = Math.max(ey, 0); return Math.sqrt(ax * ax + ay * ay);
  }
  function largestHole(z, L, exclude, rng, nplaced) {
    const GN = 36; let best = -Infinity, bx = L / 2, by = L / 2;
    const np = nplaced === undefined ? N : nplaced;
    for (let a = 0; a < GN; a++) for (let b = 0; b < GN; b++) {
      const px = (a + rng.u()) * L / GN, py = (b + rng.u()) * L / GN;
      let cl = Math.min(px, py, L - px, L - py);
      for (let i = 0; i < np && cl > best; i++) { if (i === exclude) continue; const d = sqDist(px, py, z, i); if (d < cl) cl = d; }
      if (cl > best) { best = cl; bx = px; by = py; }
    }
    return [bx, by, best];
  }
  return { N, NV, energy, residuals, lbfgs, dilateRepair, largestHole, sqDist, SQV, T, evals: () => EVALS, resetEvals: () => { EVALS = 0; } };
}

function wrapAngle(t) { const q = Math.PI / 2; return t - q * Math.floor((t + Math.PI / 4) / q); }
function foldDeg(t) { const q = Math.PI / 2; let a = t % q; if (a < 0) a += q; return Math.min(a, q - a) * 180 / Math.PI; }
function exportConfig(z, L, N) {
  const sq = [];
  for (let i = 0; i < N; i++) sq.push({ x: z[3 * i].toPrecision(17), y: z[3 * i + 1].toPrecision(17), theta: wrapAngle(z[3 * i + 2]).toPrecision(17) });
  return { L: L.toPrecision(17), squares: sq };
}

module.exports = { makeRng, makeKernel, wrapAngle, foldDeg, exportConfig, CORNERS };
