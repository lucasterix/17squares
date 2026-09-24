'use strict';
// cons_free_search_ret_v1: the pinned comparator comparator/cons_free_search.js (verbatim 1908b1a cons-free, sha256
// bd7db178..., = cons-obst CMP1 pin) with ONLY main() changed to add retention (cons-frame, queue B-20260923-004 rev 8;
// non-author check of run 20260924-05, N3: the CMP1 replay ran without any retention). The search, polish, dilation,
// SLP and all start/record fields are unchanged; replays are checked bit-identical against the recorded CMP1 replays
// (tools/replay_regress_v1.js). Retention is MANDATORY (--retainBase, default <out>/retained) and uses
// lib/retain_v2.js on the full lineage of every start: mbh_end -> numeric (raw, BEFORE dilation) -> repaired -> slp,
// and for fixed-mode near records: target_end (infeasible at the target side, raw) -> repaired -> slp.
// --retentionControl INJECTIONS.json --out DIR runs the CONSTRUCTION_RULES_v2 negative controls through the same
// finishStart() that main() uses.
// Original header follows.
// cons-free: DISCOVERY runner (floating point only; nothing here is a certificate).
// Free-centre / free-signed-angle penalty formulation with continuation in L and
// monotonic basin hopping with adjacency-changing moves, for 17 unit squares in [0,L]^2.
//
// Penalty at fixed L:  E(z) = sum_pairs pen_ij^2 + sum_vertices sum_walls viol^2
//   pen_ij = max(0, min over the 4 edge normals n of min(maxA-minB, maxB-minA))
//          = SAT penetration depth of the two ACTUAL unit squares (0 iff interiors disjoint)
//   viol   = max(0, -v_x), max(0, v_x-L), same for y, for every one of the 68 vertices.
// No shrinking of squares, no relaxation: E=0 iff the configuration is an admissible packing.
//
// Usage: node cons_free_search.js --seed S --family uniform|grid|insert --starts N
//        [--minutes M] [--out DIR] [--L0 4.90] [--quiet]
// Each start k uses its own PRNG seeded from (S,k); per-start work is bounded by
// iteration counts only, so a start is replayable exactly with --first k --starts 1.

const fs = require('fs');
const path = require('path');
const { polishSLP, residuals: slpResiduals } = require('./slp_polish.js');
const RET = require('../lib/retain_v2.js');
const RET_VERSION = 'cons_free_search_ret_v1';

const N = 17, NV = 3 * N;
const HALF = 0.5;
const CORNERS = [[-0.5, -0.5], [0.5, -0.5], [0.5, 0.5], [-0.5, 0.5]];

// ---------------- PRNG (xoshiro128**, seeded by splitmix32) ----------------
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

// ---------------- geometry workspace ----------------
const VX = new Float64Array(N * 4), VY = new Float64Array(N * 4);
const CS = new Float64Array(N), SN = new Float64Array(N);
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

// pair penetration; returns depth (>0 overlapping) and fills info for gradient.
// info: [ownerAxisSquare, nx, ny, p, v, q, w] with f = n.(P_p,v - P_q,w)
const INFO = new Float64Array(7);
function pairPen(i, j, z, wantInfo) {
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
    if (o <= 0) return o; // separated on this axis (o = -gap <= 0)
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

// separation gap (float residual): max over 4 axes of max(minB-maxA, minA-maxB); >=0 feasible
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
  for (let q = 0; q < 4 * N; q++) {
    const m = Math.min(VX[q], VY[q], L - VX[q], L - VY[q]); if (m < wmin) wmin = m;
  }
  for (let i = 0; i < N; i++) for (let j = i + 1; j < N; j++) {
    const g = pairGap(i, j); if (g < pmin) { pmin = g; pw = [i, j]; }
  }
  return { wall: wmin, pair: pmin, worstPair: pw };
}

// energy + gradient; also per-square violation accumulation (for "worst square")
const SQV = new Float64Array(N);
function energy(z, L, g) {
  computeVerts(z);
  if (g) g.fill(0);
  SQV.fill(0);
  let E = 0;
  // walls
  for (let i = 0; i < N; i++) {
    const x = z[3 * i], y = z[3 * i + 1];
    for (let k = 0; k < 4; k++) {
      const vx = VX[4 * i + k], vy = VY[4 * i + k];
      let gx = 0, gy = 0;
      if (vx < 0) { E += vx * vx; gx += 2 * vx; SQV[i] += -vx; } else if (vx > L) { const d = vx - L; E += d * d; gx += 2 * d; SQV[i] += d; }
      if (vy < 0) { E += vy * vy; gy += 2 * vy; SQV[i] += -vy; } else if (vy > L) { const d = vy - L; E += d * d; gy += 2 * d; SQV[i] += d; }
      if (g && (gx !== 0 || gy !== 0)) {
        g[3 * i] += gx; g[3 * i + 1] += gy;
        const rx = vx - x, ry = vy - y; // d vertex / d theta = J r = (-ry, rx)
        g[3 * i + 2] += gx * (-ry) + gy * rx;
      }
    }
  }
  // pairs
  for (let i = 0; i < N; i++) {
    const xi = z[3 * i], yi = z[3 * i + 1];
    for (let j = i + 1; j < N; j++) {
      const dx = z[3 * j] - xi, dy = z[3 * j + 1] - yi;
      if (dx * dx + dy * dy >= 2) continue; // circumcircles disjoint
      const o = pairPen(i, j, z, !!g);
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
        // axis rotation: dn/dtheta_own = J n = (-ny, nx)
        g[3 * own + 2] += c * ((-ny) * (Ppx - Pqx) + nx * (Ppy - Pqy));
      }
    }
  }
  return E;
}

// ---------------- L-BFGS ----------------
const M = 8;
const Sm = [], Ym = [], RHO = new Float64Array(M), ALPHA = new Float64Array(M);
for (let k = 0; k < M; k++) { Sm.push(new Float64Array(NV)); Ym.push(new Float64Array(NV)); }
const G = new Float64Array(NV), G2 = new Float64Array(NV), D = new Float64Array(NV), Z2 = new Float64Array(NV);
let EVALS = 0;
function lbfgs(z, L, maxIter, Etol) {
  let E = energy(z, L, G); EVALS++;
  let mcount = 0, mhead = 0, iter = 0, stall = 0;
  while (iter < maxIter && E > Etol) {
    iter++;
    // two-loop recursion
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
    if (!(gd < 0)) { // reset to steepest descent
      mcount = 0; let gn = 0; for (let k = 0; k < NV; k++) gn += G[k] * G[k]; gn = Math.sqrt(gn);
      const sc = Math.min(1, 0.05 / (gn + 1e-300)); gd = 0;
      for (let k = 0; k < NV; k++) { D[k] = -G[k] * sc; gd += G[k] * D[k]; }
      if (!(gd < 0)) break;
    }
    // backtracking Armijo
    let step = 1, En = 0, ok = false;
    for (let ls = 0; ls < 40; ls++) {
      for (let k = 0; k < NV; k++) Z2[k] = z[k] + step * D[k];
      En = energy(Z2, L, G2); EVALS++;
      if (En <= E + 1e-4 * step * gd) { ok = true; break; }
      step *= 0.5;
    }
    if (!ok) {
      if (mcount === 0) break; // steepest descent failed: stationary (nonsmooth)
      mcount = 0; continue;
    }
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

// ---------------- starts ----------------
function wrapAngle(t) { // to [-pi/4, pi/4): square symmetry
  const q = Math.PI / 2; t = t - q * Math.floor((t + Math.PI / 4) / q); return t;
}
function startUniform(rng, L) {
  const z = new Float64Array(NV);
  for (let i = 0; i < N; i++) { z[3 * i] = rng.range(0.5, L - 0.5); z[3 * i + 1] = rng.range(0.5, L - 0.5); z[3 * i + 2] = rng.range(-Math.PI / 4, Math.PI / 4); }
  return z;
}
function startGrid(rng, L) {
  const dims = [[4, 5], [5, 4], [5, 5], [4, 6], [6, 4], [5, 6], [6, 5], [6, 6]];
  const [r, c] = dims[rng.int(dims.length)];
  const cells = []; for (let a = 0; a < r; a++) for (let b = 0; b < c; b++) cells.push([a, b]);
  for (let k = cells.length - 1; k > 0; k--) { const m = rng.int(k + 1); const t = cells[k]; cells[k] = cells[m]; cells[m] = t; }
  const z = new Float64Array(NV); const hx = L / c, hy = L / r;
  for (let i = 0; i < N; i++) {
    const [a, b] = cells[i];
    z[3 * i] = (b + 0.5 + rng.range(-0.35, 0.35)) * hx; z[3 * i + 1] = (a + 0.5 + rng.range(-0.35, 0.35)) * hy;
    z[3 * i + 2] = rng.range(-Math.PI / 4, Math.PI / 4);
  }
  return { z, dims: [r, c] };
}
function startTilted(rng, L) { // runner v4: uniform centres; k in 4..12 squares get |angle| in [20,45] deg with random sign, the rest angle 0
  const z = new Float64Array(NV); const k = 4 + rng.int(9); const idx = [];
  for (let i = 0; i < N; i++) idx.push(i);
  for (let a = N - 1; a > 0; a--) { const m = rng.int(a + 1); const t = idx[a]; idx[a] = idx[m]; idx[m] = t; }
  for (let i = 0; i < N; i++) { z[3 * i] = rng.range(0.5, L - 0.5); z[3 * i + 1] = rng.range(0.5, L - 0.5); z[3 * i + 2] = 0; }
  for (let a = 0; a < k; a++) { const i = idx[a]; z[3 * i + 2] = (rng.u() < 0.5 ? -1 : 1) * rng.range(20, 45) * Math.PI / 180; }
  return { z, k };
}
function sqDist(px, py, z, i) { // signed distance from point to square i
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
function startInsert(rng, L) { // sequential largest-hole insertion with random angles
  const z = new Float64Array(NV);
  for (let i = 0; i < N; i++) {
    const [x, y] = largestHole(z, L, -1, rng, i);
    z[3 * i] = x; z[3 * i + 1] = y; z[3 * i + 2] = rng.range(-Math.PI / 4, Math.PI / 4);
  }
  return z;
}

// ---------------- moves ----------------
function perturb(z, L, rng, stats, moveset) {
  const w = new Float64Array(z);
  if (moveset === 'v3' && rng.u() < 0.2) { // runner v5: remove k=2..4 squares (worst-first, some random) and reinsert them one by one into the largest holes
    energy(w, L, null);
    const order = []; for (let i = 0; i < N; i++) order.push(i);
    order.sort((a, b) => SQV[b] - SQV[a]);
    const k = 2 + rng.int(3), chosen = [];
    for (let t = 0; chosen.length < k && t < N; t++) { const i = rng.u() < 0.35 ? rng.int(N) : order[t]; if (!chosen.includes(i)) chosen.push(i); }
    for (const i of chosen) { w[3 * i] = -100 - 10 * i; w[3 * i + 1] = -100; } // park far outside: no influence on the hole search
    for (const i of chosen) {
      const [x, y] = largestHole(w, L, -1, rng);
      w[3 * i] = x; w[3 * i + 1] = y; w[3 * i + 2] = rng.u() < 0.5 ? 0 : rng.range(-Math.PI / 4, Math.PI / 4);
    }
    stats.multi = (stats.multi || 0) + 1;
    return w;
  }
  if ((moveset === 'v2' || moveset === 'v3') && rng.u() < 0.3) { // additional adjacency-changing moves (v2 only)
    if (rng.u() < 0.5) { // rotate a local cluster (square + neighbours within radius rho) rigidly about its centroid
      const c = rng.int(N), rho = rng.range(1.2, 2.2); const mem = [];
      for (let i = 0; i < N; i++) { const dx = w[3 * i] - w[3 * c], dy = w[3 * i + 1] - w[3 * c + 1]; if (dx * dx + dy * dy <= rho * rho) mem.push(i); }
      let cx = 0, cy = 0; for (const i of mem) { cx += w[3 * i]; cy += w[3 * i + 1]; } cx /= mem.length; cy /= mem.length;
      const phi = rng.u() < 0.3 ? (rng.u() < 0.5 ? 1 : -1) * Math.PI / 4 : rng.range(-0.6, 0.6);
      const co = Math.cos(phi), si = Math.sin(phi);
      for (const i of mem) { const dx = w[3 * i] - cx, dy = w[3 * i + 1] - cy; w[3 * i] = cx + co * dx - si * dy; w[3 * i + 1] = cy + si * dx + co * dy; w[3 * i + 2] += phi; }
      stats.cluster = (stats.cluster || 0) + 1;
    } else { // shift a horizontal or vertical strip of squares
      const horiz = rng.u() < 0.5, a = horiz ? 1 : 0, b = 1 - a; // coordinate index selecting strip, shifted coordinate
      const s0 = rng.range(0, L), wdt = rng.range(0.6, 1.6), sh = rng.range(-0.5, 0.5);
      for (let i = 0; i < N; i++) if (Math.abs(w[3 * i + a] - s0) < wdt / 2) w[3 * i + b] += sh;
      stats.strip = (stats.strip || 0) + 1;
    }
    return w;
  }
  const r = rng.u();
  if (r < 0.35) { // remove worst square, reinsert into largest hole with a fresh random angle
    energy(w, L, null);
    let worst = 0; for (let i = 1; i < N; i++) if (SQV[i] > SQV[worst]) worst = i;
    if (rng.u() < 0.3) worst = rng.int(N); // sometimes a random square instead
    const [x, y] = largestHole(w, L, worst, rng);
    w[3 * worst] = x; w[3 * worst + 1] = y; w[3 * worst + 2] = rng.range(-Math.PI / 4, Math.PI / 4);
    stats.reinsert++;
  } else if (r < 0.55) { // swap two squares' positions (keep their angles) -> changes adjacency
    const i = rng.int(N); let j = rng.int(N - 1); if (j >= i) j++;
    const tx = w[3 * i], ty = w[3 * i + 1]; w[3 * i] = w[3 * j]; w[3 * i + 1] = w[3 * j + 1]; w[3 * j] = tx; w[3 * j + 1] = ty;
    stats.swap++;
  } else if (r < 0.70) { // re-sample one or two angles (signed)
    const k = 1 + rng.int(2);
    for (let t = 0; t < k; t++) { const i = rng.int(N); w[3 * i + 2] = rng.u() < 0.25 ? 0 : rng.range(-Math.PI / 4, Math.PI / 4); }
    stats.reangle++;
  } else { // global jiggle
    const sig = rng.range(0.03, 0.15);
    for (let i = 0; i < N; i++) { w[3 * i] += sig * rng.normal(); w[3 * i + 1] += sig * rng.normal(); w[3 * i + 2] += 2 * sig * rng.normal(); }
    stats.jiggle++;
  }
  return w;
}

// ---------------- tabu (runner v3): avoid re-entering already known basins ----------------
// A configuration is "in a known basin" if, for some container symmetry g, a min-sum assignment
// between its squares and a tabu representative (positions relative to the container centre,
// rescaled to side 4.68) matches at least tabuK squares with cost |dp| + fold(dtheta) < tabuD.
// This is a SEARCH-DIVERSIFICATION choice only (never a geometric claim); it is post-hoc checkable.
let TABU = [];
function foldA(a) { const q = Math.PI / 2; a = a % q; if (a < 0) a += q; return Math.min(a, q - a); }
function hungarian(C) { // min-sum assignment, n x n, returns row->col
  const n = C.length, INF = 1e18, u = new Float64Array(n + 1), v = new Float64Array(n + 1), p = new Int32Array(n + 1), way = new Int32Array(n + 1);
  for (let i = 1; i <= n; i++) {
    p[0] = i; let j0 = 0; const minv = new Float64Array(n + 1).fill(INF), used = new Uint8Array(n + 1);
    do { used[j0] = 1; const i0 = p[j0]; let delta = INF, j1 = 0;
      for (let j = 1; j <= n; j++) if (!used[j]) { const cur = C[i0 - 1][j - 1] - u[i0] - v[j]; if (cur < minv[j]) { minv[j] = cur; way[j] = j0; } if (minv[j] < delta) { delta = minv[j]; j1 = j; } }
      for (let j = 0; j <= n; j++) if (used[j]) { u[p[j]] += delta; v[j] -= delta; } else minv[j] -= delta;
      j0 = j1; } while (p[j0] !== 0);
    do { const j1 = way[j0]; p[j0] = p[j1]; j0 = j1; } while (j0);
  }
  const ans = new Int32Array(n); for (let j = 1; j <= n; j++) ans[p[j] - 1] = j - 1; return ans;
}
function normCfg(z, L) { const a = []; for (let i = 0; i < N; i++) a.push([(z[3 * i] - L / 2) * 4.68 / L, (z[3 * i + 1] - L / 2) * 4.68 / L, z[3 * i + 2]]); return a; }
function tabuMatchCount(A, B) {
  let best = 0;
  for (let s = 0; s < 8; s++) {
    const sw = s & 4, fx = s & 2, fy = s & 1, refl = ((sw ? 1 : 0) + (fx ? 1 : 0) + (fy ? 1 : 0)) % 2 === 1;
    const Bs = B.map(([x, y, t]) => { if (sw) { const q = x; x = y; y = q; } if (fx) x = -x; if (fy) y = -y; return [x, y, refl ? -t : t]; });
    const C = A.map(p => Bs.map(q => Math.hypot(p[0] - q[0], p[1] - q[1]) + foldA(p[2] - q[2])));
    const as = hungarian(C); let cnt = 0; for (let i = 0; i < N; i++) if (C[i][as[i]] < TABU_D) cnt++;
    if (cnt > best) best = cnt;
  }
  return best;
}
let TABU_D = 0.15, TABU_K = 14;
function tabuHit(z, L) { if (!TABU.length) return false; const A = normCfg(z, L); for (const B of TABU) if (tabuMatchCount(A, B) >= TABU_K) return true; return false; }

// ---------------- one start: continuation in L + MBH ----------------
function solveStart(z0, L0, rng, P) {
  const stats = { reinsert: 0, swap: 0, reangle: 0, jiggle: 0, minimizations: 0, accepted_moves: 0, feasible_levels: 0 };
  const ETOL = P.etol;
  let z = new Float64Array(z0), L = L0;
  let r = lbfgs(z, L, P.maxIter, ETOL); stats.minimizations++;
  // runner v5: tabu test applied to EVERY state that could be accepted (initial point, hops, kicks,
  // final re-minimization, continuation levels and their hops). A tabu state gets effective E = +inf.
  const isT = (zc, Lc, E) => { if (!TABU.length || !(E < P.tabuE)) return false; const h = tabuHit(zc, Lc); if (h) stats.tabu_rejects = (stats.tabu_rejects || 0) + 1; return h; };
  if (isT(z, L, r.E)) r = { E: Infinity, iter: r.iter };
  if (P.mode === 'fixed') {
    // deep monotonic basin hopping at the fixed target side L0 (no raising of L);
    // after `stagn` non-improving hops, restart the chain from a big kick of the best point
    let cur = new Float64Array(z), rc = r, stagn = 0; stats.fixed_hops = 0; stats.E_trace = [r.E];
    while (r.E > ETOL && stats.fixed_hops < P.hops) {
      const w = perturb(cur, L, rng, stats, P.moveset); const rw = lbfgs(w, L, P.mbhIter, ETOL); stats.minimizations++; stats.fixed_hops++;
      if (rw.E < rc.E && !isT(w, L, rw.E)) { cur = w; rc = rw; stagn = 0; } else stagn++;
      if (rc.E < r.E) { z = new Float64Array(cur); r = rc; }
      if (stagn >= P.stagn) { cur = perturb(perturb(z, L, rng, stats, P.moveset), L, rng, stats, P.moveset); rc = lbfgs(cur, L, P.mbhIter, ETOL); stats.minimizations++; stagn = 0; stats.kicks = (stats.kicks || 0) + 1;
        if (isT(cur, L, rc.E)) rc = { E: Infinity, iter: rc.iter }; }
      if (stats.fixed_hops % 100 === 0) stats.E_trace.push(r.E);
    }
    if (r.E > ETOL) { // final full-accuracy minimization of the best point before giving up
      const zf = new Float64Array(z); const rr = lbfgs(zf, L, P.maxIter, ETOL);
      if (!isT(zf, L, rr.E) && rr.E < r.E) { z = zf; r = rr; } else if (r.E === Infinity) { r = { E: rr.E, iter: rr.iter }; stats.final_point_tabu = true; }
    }
    stats.fixed_E_final = r.E;
    if (r.E > ETOL || stats.final_point_tabu) return { ok: false, stats, z, L };
  } else {
    // if not feasible at L0, basin hop at L0, and if still failing raise L
    let tries = 0;
    while (r.E > ETOL && tries < 200) {
      const w = perturb(z, L, rng, stats, P.moveset); const rw = lbfgs(w, L, P.maxIter, ETOL); stats.minimizations++;
      if (rw.E < r.E) { z = w; r = rw; }
      tries++; if (tries % 20 === 0) { L += 0.05; }
    }
    if (r.E > ETOL) return { ok: false, stats };
  }
  let bestZ = new Float64Array(z), bestL = L; stats.feasible_levels++;
  let delta = P.delta0;
  while (delta >= P.deltaMin && stats.minimizations < P.maxMin) {
    const Lt = bestL - delta;
    let w = new Float64Array(bestZ); for (let i = 0; i < N; i++) { w[3 * i] *= Lt / bestL; w[3 * i + 1] *= Lt / bestL; }
    let rw = lbfgs(w, Lt, P.maxIter, ETOL); stats.minimizations++;
    if (isT(w, Lt, rw.E)) rw = { E: Infinity, iter: rw.iter };
    let k = 0;
    const K = delta > P.mbhDeltaCut ? P.mbhMoves : P.mbhMovesFine;
    while (rw.E > ETOL && k < K && stats.minimizations < P.maxMin) {
      const w2 = perturb(w, Lt, rng, stats, P.moveset); const r2 = lbfgs(w2, Lt, P.maxIter, ETOL); stats.minimizations++;
      if (r2.E < rw.E && !isT(w2, Lt, r2.E)) { w = w2; rw = r2; stats.accepted_moves++; }
      k++;
    }
    if (rw.E <= ETOL) { bestZ = w; bestL = Lt; stats.feasible_levels++; delta = Math.min(delta * 1.5, P.delta0); }
    else delta *= 0.5;
  }
  return { ok: true, z: bestZ, L: bestL, stats };
}

// polish: bisection with local minimization only (no moves), down to tiny steps
function polish(z0, L0, P) {
  let bestZ = new Float64Array(z0), bestL = L0, delta = P.deltaMin;
  while (delta > 1e-10) {
    const Lt = bestL - delta;
    const w = new Float64Array(bestZ); for (let i = 0; i < N; i++) { w[3 * i] *= Lt / bestL; w[3 * i + 1] *= Lt / bestL; }
    const rw = lbfgs(w, Lt, 20000, P.etolPolish);
    if (rw.E <= P.etolPolish) { bestZ = w; bestL = Lt; } else delta *= 0.5;
  }
  return { z: bestZ, L: bestL };
}

// dilation repair: centres scaled by k about origin, L -> kL; k from residuals (see REPORT)
function dilateRepair(z, L, margin) {
  const r = residuals(z, L);
  const k = Math.max(1, (1 + margin) / (1 + Math.min(r.pair, 0) ), (0.5 + margin) / (0.5 + Math.min(r.wall, 0)));
  const w = new Float64Array(z); for (let i = 0; i < N; i++) { w[3 * i] *= k; w[3 * i + 1] *= k; }
  return { z: w, L: L * k, k };
}

function exportConfig(z, L) {
  const sq = [];
  for (let i = 0; i < N; i++) sq.push({ x: z[3 * i].toPrecision(17), y: z[3 * i + 1].toPrecision(17), theta: wrapAngle(z[3 * i + 2]).toPrecision(17) });
  return { L: L.toPrecision(17), squares: sq };
}

// ---------------- main ----------------
function parseArgs() {
  const a = process.argv.slice(2), o = {};
  for (let k = 0; k < a.length; k++) { if (a[k].startsWith('--')) { const key = a[k].slice(2); if (k + 1 < a.length && !a[k + 1].startsWith('--')) { o[key] = a[k + 1]; k++; } else o[key] = true; } }
  return o;
}
function retainBaseOf(A) { // retention is mandatory on every path
  const rb = A.retainBase || (A.out ? path.join(A.out, 'retained') : null);
  if (!rb || rb === true) { console.error('cons_free_search_ret_v1: retention is mandatory: give --retainBase DIR or --out DIR'); process.exit(2); }
  return rb;
}
// Per-start post-search pipeline: verbatim statements of the original main() plus the lineage retention.
function finishStart(res, P, rec, ctx) {
  const stages = [];
  if (res.ok) {
    let zz = res.z, LL = res.L; rec.L_mbh = LL;
    const rm = residuals(zz, LL);
    stages.push({ stage: 'mbh_end', L: LL, wall: rm.wall, pair: rm.pair, z: new Float64Array(zz) });
    if (LL < P.polishBelow) { const p = polish(zz, LL, P); zz = p.z; LL = p.L; rec.polished = true; }
    const rr = residuals(zz, LL);
    stages.push({ stage: 'numeric', L: LL, wall: rr.wall, pair: rr.pair, z: new Float64Array(zz), extra: { polished: !!rec.polished } });
    const rep = dilateRepair(zz, LL, 0);
    const rr2 = residuals(rep.z, rep.L);
    rec.L_numeric = LL; rec.res_numeric = { wall: rr.wall, pair: rr.pair };
    rec.L_repaired = rep.L; rec.dilation_k = rep.k; rec.res_repaired = { wall: rr2.wall, pair: rr2.pair };
    rec.config = exportConfig(rep.z, rep.L);
    stages.push({ stage: 'repaired', L: rep.L, wall: rr2.wall, pair: rr2.pair, z: new Float64Array(rep.z), extra: { dilation_k: rep.k, export_config: rec.config } });
    if (P.slpBelow > 0 && rep.L < P.slpBelow) { // precise local optimum of this basin (runner v2)
      const sp = polishSLP(rep.z, rep.L, { iters: 300 });
      const rs = slpResiduals(sp.z, sp.L);
      rec.L_slp = sp.L; rec.res_slp = rs; rec.slp_accepted = sp.hist.length; rec.config_slp = exportConfig(sp.z, sp.L);
      stages.push({ stage: 'slp', L: sp.L, wall: rs.wall, pair: rs.pair, z: new Float64Array(sp.z), extra: { slp_accepted: sp.hist.length, export_config: rec.config_slp } });
    }
    if (TABU.length) rec.final_in_tabu_basin = tabuHit(rep.z, rep.L);
    rec.config_numeric_raw = RET.rawConfig(zz, LL);
  } else if (res.z) { // near-feasible record (fixed mode): NOT a packing
    const rr = residuals(res.z, res.L);
    stages.push({ stage: 'target_end', L: res.L, wall: rr.wall, pair: rr.pair, z: new Float64Array(res.z), extra: { E: res.stats.fixed_E_final } });
    const rep = dilateRepair(res.z, res.L, 0);
    rec.near = { L_target: res.L, E: res.stats.fixed_E_final, res: { wall: rr.wall, pair: rr.pair }, L_after_dilation_repair: rep.L, config_infeasible_at_target: exportConfig(res.z, res.L) };
    const rr2 = residuals(rep.z, rep.L);
    stages.push({ stage: 'repaired', L: rep.L, wall: rr2.wall, pair: rr2.pair, z: new Float64Array(rep.z), extra: { dilation_k: rep.k } });
    if (P.slpBelow > 0 && rep.L < P.slpBelow) { // runner v3: the dilation-repaired near point IS a (float) packing; polish it
      const sp = polishSLP(rep.z, rep.L, { iters: 300 });
      rec.near.L_slp_from_repaired = sp.L; rec.near.res_slp = slpResiduals(sp.z, sp.L); rec.near.config_slp_feasible = exportConfig(sp.z, sp.L);
      if (TABU.length) rec.near.slp_in_tabu_basin = tabuHit(sp.z, sp.L);
      stages.push({ stage: 'slp', L: sp.L, wall: rec.near.res_slp.wall, pair: rec.near.res_slp.pair, z: new Float64Array(sp.z) });
    }
  }
  if (stages.length) {
    const a = RET.retainLineage(ctx.retainBase, ctx.label, stages, Object.assign({ runner: 'comparator/cons_free_search_ret_v1.js', version: RET_VERSION }, ctx.meta));
    if (a) rec.retained = a;
  }
  return rec;
}
function retentionControl(A) {
  const retainBase = retainBaseOf(A);
  const inj = JSON.parse(fs.readFileSync(A.retentionControl, 'utf8'));
  const out = A.out; fs.mkdirSync(out, { recursive: true });
  const logPath = path.join(out, 'starts.jsonl');
  for (const c of inj.cases) {
    const P = { etol: 1e-20, etolPolish: 1e-24, maxIter: 3000, delta0: 0.03, deltaMin: 2e-5, mbhMoves: 40, mbhMovesFine: 12, mbhDeltaCut: 1e-3, maxMin: 1500,
      polishBelow: c.production ? 4.76 : -Infinity, mode: 'cont', moveset: 'v1', hops: 2000, mbhIter: 3000, stagn: 150, slpBelow: c.production ? 4.70 : 0, tabuE: 1e-3 };
    const res = { ok: true, z: Float64Array.from(c.z), L: c.L, stats: {} };
    const rec = { runner: RET_VERSION, control: true, case: c.id, production_params: !!c.production };
    finishStart(res, P, rec, { retainBase, label: 'CONTROL_' + c.id, meta: { control: true, case: c.id, injection_file: A.retentionControl } });
    fs.appendFileSync(logPath, JSON.stringify(rec) + '\n');
    console.log('control ' + c.id + ': retained=' + (rec.retained ? rec.retained.cls + ' ' + JSON.stringify(rec.retained.stage_classes) : 'none'));
  }
}
function main() {
  const A = parseArgs();
  if (A.retentionControl) return retentionControl(A);
  const retainBase = retainBaseOf(A); const tag = A.tag || 'CMP';
  const seed = parseInt(A.seed || '1'), family = A.family || 'uniform';
  const starts = parseInt(A.starts || '10'), first = parseInt(A.first || '0');
  const minutes = parseFloat(A.minutes || '1e9');
  const out = A.out || null; const L0 = parseFloat(A.L0 || '4.90');
  const P = { etol: 1e-20, etolPolish: 1e-24, maxIter: parseInt(A.maxIter || '3000'), delta0: parseFloat(A.delta0 || '0.03'), deltaMin: parseFloat(A.deltaMin || '2e-5'),
    mbhMoves: parseInt(A.mbh || '40'), mbhMovesFine: parseInt(A.mbhFine || '12'), mbhDeltaCut: 1e-3, maxMin: parseInt(A.maxMin || '1500'),
    polishBelow: parseFloat(A.polishBelow || '4.76'),
    mode: A.mode || 'cont', moveset: A.moveset || 'v1', hops: parseInt(A.hops || '2000'), mbhIter: parseInt(A.mbhIter || A.maxIter || '3000'),
    stagn: parseInt(A.stagn || '150'), slpBelow: parseFloat(A.slpBelow || '0'), tabuE: parseFloat(A.tabuE || '1e-3') };
  if (A.tabu) { // runner v3
    const reps = JSON.parse(fs.readFileSync(A.tabu, 'utf8'));
    TABU = reps.map(c => { const z = new Float64Array(NV); c.squares.forEach((s, i) => { z[3 * i] = +s.x; z[3 * i + 1] = +s.y; z[3 * i + 2] = +s.theta; }); return normCfg(z, +c.L); });
    TABU_D = parseFloat(A.tabuD || '0.15'); TABU_K = parseInt(A.tabuK || '14');
    P.tabu = { file: A.tabu, n: TABU.length, D: TABU_D, K: TABU_K, E: P.tabuE };
  }
  const t0 = Date.now();
  if (out) fs.mkdirSync(out, { recursive: true });
  const logPath = out ? path.join(out, 'starts.jsonl') : null;
  let best = null; const results = [];
  let done = 0, termination = 'starts_exhausted';
  for (let k = first; k < first + starts; k++) {
    if ((Date.now() - t0) / 60000 > minutes) { termination = 'wall_time_limit'; break; }
    const rng = makeRng(seed, k);
    let z, meta = {};
    if (family === 'uniform') z = startUniform(rng, L0);
    else if (family === 'grid') { const g = startGrid(rng, L0); z = g.z; meta.dims = g.dims; }
    else if (family === 'insert') z = startInsert(rng, L0);
    else if (family === 'tilted') { const t = startTilted(rng, L0); z = t.z; meta.n_tilted_start = t.k; }
    else throw new Error('unknown family');
    const ts = Date.now(); EVALS = 0;
    const res = solveStart(z, L0, rng, P);
    let rec = { start: k, seed, family, meta, ok: res.ok, stats: res.stats };
    finishStart(res, P, rec, { retainBase, label: tag + '_' + family + '_' + seed + '_' + k, meta: { family, seed, start: k } });
    if (res.ok) {
      const key = (r) => (r.L_slp !== undefined ? r.L_slp : r.L_repaired);
      if (!best || key(rec) < key(best)) best = rec;
    }
    rec.evals = EVALS; rec.ms = Date.now() - ts;
    results.push(rec); done++;
    if (logPath) fs.appendFileSync(logPath, JSON.stringify(rec) + '\n');
    if (!A.quiet) console.log(`start ${k} ok=${res.ok} L=${rec.L_repaired ? rec.L_repaired.toFixed(7) : '-'} min=${res.stats.minimizations} ms=${rec.ms} best=${best ? best.L_repaired.toFixed(7) : '-'}`);
  }
  const summary = { seed, family, first, starts_requested: starts, starts_done: done, termination, wall_seconds: (Date.now() - t0) / 1000, params: P, L0,
    best_L_repaired: best ? best.L_repaired : null, best_L_slp: best && best.L_slp !== undefined ? best.L_slp : null, best_start: best ? best.start : null,
    sorted_L: results.filter(r => r.ok).map(r => r.L_repaired).sort((a, b) => a - b) };
  if (out) { fs.writeFileSync(path.join(out, 'summary.json'), JSON.stringify(summary, null, 1) + '\n'); if (best) fs.writeFileSync(path.join(out, 'best.json'), JSON.stringify(best, null, 1) + '\n'); }
  console.log(JSON.stringify({ done, termination, best_L: summary.best_L_repaired, best_start: summary.best_start, secs: summary.wall_seconds, retainBase }));
}
if (require.main === module) main();
module.exports = { energy, residuals, lbfgs, makeRng, normCfg, tabuMatchCount, finishStart };
