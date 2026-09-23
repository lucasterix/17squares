'use strict';
// cons-assembly discovery runner (Team B, B-CONS). FLOATING POINT, DISCOVERY ONLY.
// Nothing produced by this program is a certificate; every retained candidate is
// re-validated by validate.py (float, all 68 vertices / 136 pairs) and exported
// to exact rationals checked by inputs/verify_rational_packing.py.
//
// Model: 17 unit squares, centre (x,y), angle t; vertices a + R_t(+-1/2,+-1/2).
// Container [0,L]^2. Wall residual of a square: min(x-h, L-x-h, y-h, L-y-h),
// h=(|cos t|+|sin t|)/2 (= min over its 4 vertices of the 4 wall margins).
// Pair residual (separating-axis gap, touching allowed): with d=a_j-a_i,
//   G_ij = max_{n in {u_i,v_i,u_j,v_j}} |n.d| - 1/2 - (|cos(t_j-t_i)|+|sin(t_j-t_i)|)/2,
// which equals max over the four edge normals of max(min(B)-max(A), min(A)-max(B))
// because both half-widths are the same on all four axes. Nonnegative = feasible.
// Penalty P = sum over walls of max(0,-wall)^2 + sum over pairs of max(0,-G_ij)^2.
// ALL 51 variables are free in every optimisation; families only seed the start.
const fs = require('fs');
const path = require('path');
const SLP = require('./slp.js');   // vertex-level SLP polish for configurations below opt.slpBelow (B2 onward)

const N = Number(process.env.CA_N || 17), D = 3 * N;   // CA_N only for engine calibration on other n (uniform family); all campaigns use 17
const FTOL = 1e-22;            // P < FTOL  =>  every violation < 1e-11
// Optional DECLARED search restriction (B5 only): |fold(theta_i)| <= TCAP enforced by an extra penalty term.
// It is a search choice, not a geometric claim; results are still validated as unrestricted actual packings.
let TCAP = 0;
const cs = new Float64Array(N), sn = new Float64Array(N);
const QP = Math.PI / 2;

function sgn(v) { return v > 0 ? 1 : (v < 0 ? -1 : 0); }
function fold(t) { let r = t - QP * Math.round(t / QP); if (r <= -Math.PI / 4) r += QP; return r; }

// ---------------- RNG (mulberry32) and seed mixing ----------------
function makeRng(seed) {
  let a = seed >>> 0;
  const f = function () {
    a = (a + 0x6D2B79F5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
  f.uni = (lo, hi) => lo + (hi - lo) * f();
  f.int = (n) => Math.floor(f() * n);
  f.pick = (arr) => arr[Math.floor(f() * arr.length)];
  f.normal = () => { let u = 0, v = 0; while (u === 0) u = f(); v = f(); return Math.sqrt(-2 * Math.log(u)) * Math.cos(2 * Math.PI * v); };
  f.sign = () => (f() < 0.5 ? -1 : 1);
  return f;
}
function mixSeed(seed, idx) {
  let h = (seed ^ Math.imul(idx + 1, 0x9E3779B1)) >>> 0;
  h = Math.imul(h ^ (h >>> 16), 0x85EBCA6B) >>> 0;
  h = Math.imul(h ^ (h >>> 13), 0xC2B2AE35) >>> 0;
  return (h ^ (h >>> 16)) >>> 0;
}

// ---------------- penalty and gradient ----------------
function penalty(z, L, g) {
  let P = 0;
  if (g) g.fill(0);
  for (let i = 0; i < N; i++) { const t = z[3 * i + 2]; cs[i] = Math.cos(t); sn[i] = Math.sin(t); }
  for (let i = 0; i < N; i++) {
    const c = cs[i], s = sn[i];
    const h = 0.5 * (Math.abs(c) + Math.abs(s));
    const dh = 0.5 * (-sgn(c) * s + sgn(s) * c);
    const x = z[3 * i], y = z[3 * i + 1];
    let v;
    v = h - x; if (v > 0) { P += v * v; if (g) { g[3 * i] -= 2 * v; g[3 * i + 2] += 2 * v * dh; } }
    v = x + h - L; if (v > 0) { P += v * v; if (g) { g[3 * i] += 2 * v; g[3 * i + 2] += 2 * v * dh; } }
    v = h - y; if (v > 0) { P += v * v; if (g) { g[3 * i + 1] -= 2 * v; g[3 * i + 2] += 2 * v * dh; } }
    v = y + h - L; if (v > 0) { P += v * v; if (g) { g[3 * i + 1] += 2 * v; g[3 * i + 2] += 2 * v * dh; } }
    if (TCAP > 0) { const r = fold(z[3 * i + 2]); v = Math.abs(r) - TCAP; if (v > 0) { P += v * v; if (g) g[3 * i + 2] += 2 * v * sgn(r); } }
  }
  for (let i = 0; i < N; i++) {
    const xi = z[3 * i], yi = z[3 * i + 1];
    for (let j = i + 1; j < N; j++) {
      const dx = z[3 * j] - xi, dy = z[3 * j + 1] - yi;
      if (dx * dx + dy * dy >= 2) continue;     // circumradii sqrt(2)/2: disjoint
      let best = -1, bk = 0, bp = 0, p, a;
      p = cs[i] * dx + sn[i] * dy; a = Math.abs(p); if (a > best) { best = a; bk = 0; bp = p; }
      p = -sn[i] * dx + cs[i] * dy; a = Math.abs(p); if (a > best) { best = a; bk = 1; bp = p; }
      p = cs[j] * dx + sn[j] * dy; a = Math.abs(p); if (a > best) { best = a; bk = 2; bp = p; }
      p = -sn[j] * dx + cs[j] * dy; a = Math.abs(p); if (a > best) { best = a; bk = 3; bp = p; }
      const dl = z[3 * j + 2] - z[3 * i + 2];
      const cd = Math.cos(dl), sd = Math.sin(dl);
      const pen = 0.5 + 0.5 * (Math.abs(cd) + Math.abs(sd)) - best;
      if (pen <= 0) continue;
      P += pen * pen;
      if (g) {
        const w = 2 * pen;
        const drho = 0.5 * (-sgn(cd) * sd + sgn(sd) * cd);
        let nx, ny, owner;
        if (bk === 0) { nx = cs[i]; ny = sn[i]; owner = i; }
        else if (bk === 1) { nx = -sn[i]; ny = cs[i]; owner = i; }
        else if (bk === 2) { nx = cs[j]; ny = sn[j]; owner = j; }
        else { nx = -sn[j]; ny = cs[j]; owner = j; }
        const sg = sgn(bp);
        g[3 * j] -= w * sg * nx; g[3 * j + 1] -= w * sg * ny;
        g[3 * i] += w * sg * nx; g[3 * i + 1] += w * sg * ny;
        const npd = -ny * dx + nx * dy;          // (dn/dt_owner) . d
        g[3 * owner + 2] -= w * sg * npd;
        g[3 * j + 2] += w * drho; g[3 * i + 2] -= w * drho;
      }
    }
  }
  return P;
}

// per-square share of the penalty (pairs split half/half)
function perSquare(z, L) {
  const out = new Float64Array(N);
  for (let i = 0; i < N; i++) { const t = z[3 * i + 2]; cs[i] = Math.cos(t); sn[i] = Math.sin(t); }
  for (let i = 0; i < N; i++) {
    const h = 0.5 * (Math.abs(cs[i]) + Math.abs(sn[i]));
    const x = z[3 * i], y = z[3 * i + 1];
    for (const v of [h - x, x + h - L, h - y, y + h - L]) if (v > 0) out[i] += v * v;
  }
  for (let i = 0; i < N; i++) for (let j = i + 1; j < N; j++) {
    const pen = -pairGap(z, i, j);
    if (pen > 0) { out[i] += 0.5 * pen * pen; out[j] += 0.5 * pen * pen; }
  }
  return out;
}

function pairGap(z, i, j) {
  const dx = z[3 * j] - z[3 * i], dy = z[3 * j + 1] - z[3 * i + 1];
  const ci = Math.cos(z[3 * i + 2]), si = Math.sin(z[3 * i + 2]);
  const cj = Math.cos(z[3 * j + 2]), sj = Math.sin(z[3 * j + 2]);
  const best = Math.max(Math.abs(ci * dx + si * dy), Math.abs(-si * dx + ci * dy),
    Math.abs(cj * dx + sj * dy), Math.abs(-sj * dx + cj * dy));
  const dl = z[3 * j + 2] - z[3 * i + 2];
  return best - 0.5 - 0.5 * (Math.abs(Math.cos(dl)) + Math.abs(Math.sin(dl)));
}
function wallRes(z, L, i) {
  const t = z[3 * i + 2], h = 0.5 * (Math.abs(Math.cos(t)) + Math.abs(Math.sin(t)));
  const x = z[3 * i], y = z[3 * i + 1];
  return Math.min(x - h, L - x - h, y - h, L - y - h);
}
function residuals(z, L) {
  let mw = Infinity, mp = Infinity;
  for (let i = 0; i < N; i++) mw = Math.min(mw, wallRes(z, L, i));
  for (let i = 0; i < N; i++) for (let j = i + 1; j < N; j++) mp = Math.min(mp, pairGap(z, i, j));
  return { minWall: mw, minPair: mp };
}

// cost of square k alone against the others and the walls (for hole search)
function squareCost(z, L, k) {
  let P = 0;
  const w = wallRes(z, L, k);
  const t = z[3 * k + 2], h = 0.5 * (Math.abs(Math.cos(t)) + Math.abs(Math.sin(t)));
  const x = z[3 * k], y = z[3 * k + 1];
  for (const v of [h - x, x + h - L, h - y, y + h - L]) if (v > 0) P += v * v;
  for (let j = 0; j < N; j++) {
    if (j === k) continue;
    const dx = z[3 * j] - x, dy = z[3 * j + 1] - y;
    if (dx * dx + dy * dy >= 2) continue;
    const pen = -pairGap(z, k, j);
    if (pen > 0) P += pen * pen;
  }
  return P + 0 * w;
}

// ---------------- L-BFGS on the penalty at fixed L ----------------
const G0 = new Float64Array(D), G1 = new Float64Array(D), DIR = new Float64Array(D), ZN = new Float64Array(D);
function dot(a, b) { let s = 0; for (let k = 0; k < D; k++) s += a[k] * b[k]; return s; }
let EVALS = 0;
function minimize(z, L, maxIter, stallRatio) {
  const SR = stallRatio || 0.98;   // stop if P did not drop below SR * (value 30 iterations ago)
  const m = 8;
  const S = [], Y = [], RHO = [];
  const g = G0, gn = G1, d = DIR, zn = ZN;
  let f = penalty(z, L, g); EVALS++;
  if (f < FTOL) return f;
  let fCheck = f;
  const alpha = new Float64Array(m);
  for (let it = 0; it < maxIter; it++) {
    for (let k = 0; k < D; k++) d[k] = -g[k];
    for (let l = S.length - 1; l >= 0; l--) {
      alpha[l] = RHO[l] * dot(S[l], d);
      const yl = Y[l]; for (let k = 0; k < D; k++) d[k] -= alpha[l] * yl[k];
    }
    if (S.length) {
      const l = S.length - 1; const gam = dot(S[l], Y[l]) / dot(Y[l], Y[l]);
      for (let k = 0; k < D; k++) d[k] *= gam;
    } else {
      const gn2 = Math.sqrt(dot(g, g)); const sc = Math.min(0.5, 0.2 / (gn2 + 1e-300));
      for (let k = 0; k < D; k++) d[k] *= sc;
    }
    for (let l = 0; l < S.length; l++) {
      const b = RHO[l] * dot(Y[l], d);
      const sl = S[l]; for (let k = 0; k < D; k++) d[k] += (alpha[l] - b) * sl[k];
    }
    let gd = dot(g, d);
    if (!(gd < 0)) {
      S.length = 0; Y.length = 0; RHO.length = 0;
      const gn2 = Math.sqrt(dot(g, g)); const sc = Math.min(0.5, 0.2 / (gn2 + 1e-300));
      for (let k = 0; k < D; k++) d[k] = -g[k] * sc;
      gd = dot(g, d);
      if (!(gd < 0)) break;
    }
    let a = 1, fn = Infinity, okls = false;
    for (let ls = 0; ls < 40; ls++) {
      for (let k = 0; k < D; k++) zn[k] = z[k] + a * d[k];
      fn = penalty(zn, L, gn); EVALS++;
      if (fn <= f + 1e-4 * a * gd) { okls = true; break; }
      a *= 0.5;
    }
    if (!okls) {
      if (S.length) { S.length = 0; Y.length = 0; RHO.length = 0; continue; }
      break;
    }
    const s = new Float64Array(D), y = new Float64Array(D);
    for (let k = 0; k < D; k++) { s[k] = zn[k] - z[k]; y[k] = gn[k] - g[k]; }
    const sy = dot(s, y);
    if (sy > 1e-300) { S.push(s); Y.push(y); RHO.push(1 / sy); if (S.length > m) { S.shift(); Y.shift(); RHO.shift(); } }
    z.set(zn); g.set(gn); f = fn;
    if (f < FTOL) break;
    if ((it + 1) % 30 === 0) { if (f > SR * fCheck) break; fCheck = f; }
  }
  return f;
}

function scaleTo(z, L, L2) { const r = L2 / L; for (let i = 0; i < N; i++) { z[3 * i] *= r; z[3 * i + 1] *= r; } }

// continuation in L: shrink while the penalty can be driven to (numerically) zero
function compress(z0, L0, opt) {
  let z = Float64Array.from(z0), L = L0;
  let step = opt.step0 || 0.05;
  const minStep = opt.minStep || 1e-6, maxIt = opt.maxIt || 3000;
  const zt = new Float64Array(D);
  while (step > minStep) {
    const Lt = L - step;
    zt.set(z); scaleTo(zt, L, Lt);
    const f = minimize(zt, Lt, maxIt, opt.SR);
    if (f < FTOL) { z.set(zt); L = Lt; step = Math.min(step * 1.6, 0.1); }
    else step *= 0.35;
  }
  return { z, L };
}

// make z feasible at some L >= L (expanding if needed); returns {z,L} or null
function makeFeasible(z, L, tries, grow) {
  z = Float64Array.from(z);
  for (let k = 0; k < tries; k++) {
    const f = minimize(z, L, 4000);
    if (f < FTOL) return { z, L };
    const L2 = L + grow; scaleTo(z, L, L2); L = L2;
  }
  return null;
}

// ---------------- layout helpers for the families ----------------
function lattice(L0, n) { const r = []; for (let i = 0; i < n; i++) r.push(0.5 + i * (L0 - 1) / (n - 1)); return r; }
function clusterCells(shape, k) {
  let cells = [];
  if (shape === 'block') { const a = Math.ceil(Math.sqrt(k)); for (let q = 0; q < a + 1 && cells.length < k; q++) for (let p = 0; p < a && cells.length < k; p++) cells.push([p, q]); }
  else if (shape === 'line') { const a = k <= 4 ? k : Math.ceil(k / 2); for (let q = 0; cells.length < k; q++) for (let p = 0; p < a && cells.length < k; p++) cells.push([p, q]); }
  else if (shape === 'diag') { const st = [[0, 0], [1, 0], [1, 1], [2, 1], [2, 2], [3, 2], [3, 3], [4, 3], [4, 4]]; cells = st.slice(0, k); }
  else { const st = [[0, 0], [1, 0], [0, 1], [2, 0], [0, 2], [1, 1], [3, 0], [0, 3], [2, 1]]; cells = st.slice(0, k); } // 'L'
  let mx = 0, my = 0; for (const c of cells) { mx += c[0]; my += c[1]; } mx /= cells.length; my /= cells.length;
  return cells.map(c => [c[0] - mx, c[1] - my]);
}
function placeCluster(cells, C, th, sp, rng) {
  const c = Math.cos(th), s = Math.sin(th);
  return cells.map(([p, q]) => [C[0] + sp * (c * p - s * q), C[1] + sp * (s * p + c * q), th + 0.01 * rng.normal()]);
}
// choose W axis-parallel squares from candidate slots, farthest from the occupied centres first
function fillAxis(slots, occ, W, rng, extraSlots) {
  const chosen = [];
  const pool = slots.map(s => s.slice());
  const extra = (extraSlots || []).map(s => s.slice());
  const dist = (p) => { let m = Infinity; for (const o of occ.concat(chosen)) m = Math.min(m, Math.hypot(p[0] - o[0], p[1] - o[1])); return m; };
  while (chosen.length < W) {
    let src = pool.length ? pool : extra;
    if (!src.length) { chosen.push([rng.uni(0.5, 4.5), rng.uni(0.5, 4.5), 0]); continue; }
    let bi = 0, bd = -1;
    for (let i = 0; i < src.length; i++) { const dd = dist(src[i]) + 0.05 * rng(); if (dd > bd) { bd = dd; bi = i; } }
    const p = src.splice(bi, 1)[0];
    chosen.push([p[0], p[1], 0.004 * rng.normal()]);
  }
  return chosen;
}
function wallSlots(L0, pattern) {
  const lat = lattice(L0, 4), key = new Set(), out = [];
  const add = (x, y) => { const k = x.toFixed(6) + ',' + y.toFixed(6); if (!key.has(k)) { key.add(k); out.push([x, y]); } };
  for (const w of pattern) for (const u of lat) {
    if (w === 'B') add(u, 0.5); if (w === 'T') add(u, L0 - 0.5);
    if (w === 'L') add(0.5, u); if (w === 'R') add(L0 - 0.5, u);
  }
  return out;
}
function allLattice(L0, n) { const lat = lattice(L0, n), out = []; for (const x of lat) for (const y of lat) out.push([x, y]); return out; }
function toZ(list) { const z = new Float64Array(D); list.forEach((q, i) => { z[3 * i] = q[0]; z[3 * i + 1] = q[1]; z[3 * i + 2] = q[2]; }); return z; }
function interiorRegion(L0, pattern) {
  return [pattern.includes('L') ? 1 : 0, pattern.includes('R') ? L0 - 1 : L0, pattern.includes('B') ? 1 : 0, pattern.includes('T') ? L0 - 1 : L0];
}

// ---------------- families (seed generators; nothing is imposed afterwards) ----------------
const FAMILIES = {
  // A: axis rows/columns along chosen walls + ONE interior tilted cluster of k squares
  wallcluster(rng, idx) {
    const L0 = 5.4, k = 1 + (idx % 9);
    const pattern = rng.pick(['BTLR', 'BTLR', 'BTL', 'BT', 'BL', 'BLR', 'B']);
    const shape = rng.pick(['block', 'line', 'diag', 'L']);
    const th = rng.sign() * rng.uni(0.15, Math.PI / 4);
    const R = interiorRegion(L0, pattern);
    const C = [(R[0] + R[1]) / 2 + rng.uni(-0.25, 0.25) * (R[1] - R[0]) / 2, (R[2] + R[3]) / 2 + rng.uni(-0.25, 0.25) * (R[3] - R[2]) / 2];
    const cl = placeCluster(clusterCells(shape, k), C, th, rng.uni(1.02, 1.2), rng);
    const ax = fillAxis(wallSlots(L0, pattern), cl, 17 - k, rng, allLattice(L0, 4));
    return { z: toZ(cl.concat(ax)), L0, params: { k, pattern, shape, theta: th } };
  },
  // B: staggered rows (4 or 5 rows), per-row tilt / slope / horizontal offset
  stagger(rng, idx) {
    const L0 = 5.4, R = rng() < 0.6 ? 4 : 5;
    const counts = new Array(R).fill(Math.floor(17 / R));
    for (let r = 0; r < 17 - R * Math.floor(17 / R); r++) counts[r]++;
    for (let t = 0; t < 3; t++) { const a = rng.int(R), b = rng.int(R); if (counts[a] > 2 && counts[b] < 6) { counts[a]--; counts[b]++; } }
    for (let i = R - 1; i > 0; i--) { const j = rng.int(i + 1); [counts[i], counts[j]] = [counts[j], counts[i]]; }
    const list = [], rows = [];
    for (let r = 0; r < R; r++) {
      const yr = 0.5 + r * (L0 - 1) / (R - 1);
      const slope = rng() < 0.3 ? rng.uni(-0.12, 0.12) : 0;
      const tilt = rng() < 0.5 ? 0 : rng.uni(-0.6, 0.6);
      const alt = rng() < 0.2;
      const off = rng.uni(-0.4, 0.4), n = counts[r];
      for (let q = 0; q < n; q++) {
        let x = (q + 0.5) * L0 / n + off * 0.5 * L0 / n; x = Math.min(L0 - 0.5, Math.max(0.5, x));
        list.push([x, yr + slope * (x - L0 / 2), (alt && q % 2 ? -tilt : tilt) + 0.004 * rng.normal()]);
      }
      rows.push({ n, slope, tilt, alt, off });
    }
    return { z: toZ(list), L0, params: { R, counts, rows } };
  },
  // C: two tilted clusters with different orientations + axis rows along walls
  twoclusters(rng, idx) {
    const L0 = 5.4, ktot = 3 + (idx % 8), k1 = 1 + rng.int(ktot - 1), k2 = ktot - k1;
    const pattern = rng.pick(['BTLR', 'BTL', 'BL', 'BT']);
    const th1 = rng.sign() * rng.uni(0.2, Math.PI / 4);
    const th2 = rng() < 0.5 ? -th1 + 0.08 * rng.normal() : rng.sign() * rng.uni(0.1, Math.PI / 4);
    const R = interiorRegion(L0, pattern), psi = rng.uni(0, Math.PI), rr = rng.uni(0.6, 1.1);
    const M = [(R[0] + R[1]) / 2, (R[2] + R[3]) / 2];
    const C1 = [M[0] + rr * Math.cos(psi), M[1] + rr * Math.sin(psi)], C2 = [M[0] - rr * Math.cos(psi), M[1] - rr * Math.sin(psi)];
    const cl = placeCluster(clusterCells(rng.pick(['block', 'line']), k1), C1, th1, 1.05, rng)
      .concat(placeCluster(clusterCells(rng.pick(['block', 'line']), k2), C2, th2, 1.05, rng));
    const ax = fillAxis(wallSlots(L0, pattern), cl, 17 - ktot, rng, allLattice(L0, 4));
    return { z: toZ(cl.concat(ax)), L0, params: { k1, k2, pattern, theta1: th1, theta2: th2 } };
  },
  // D: tilted band(s) along the main diagonal, axis squares in the two corner triangles
  diagband(rng, idx) {
    const L0 = 5.4, m = 3 + (idx % 5), two = rng() < 0.3;
    const al = rng.uni(0.35, Math.PI / 4) * (rng() < 0.85 ? 1 : -1), sp = rng.uni(1.0, 1.3);
    const band = [];
    const nb = two ? 2 : 1, per = [Math.ceil(m / nb), m - Math.ceil(m / nb)];
    for (let b = 0; b < nb; b++) {
      const off = two ? (b === 0 ? 0.75 : -0.75) : rng.uni(-0.3, 0.3), mm = per[b] || m;
      for (let p = 0; p < mm; p++) {
        const u = (p - (mm - 1) / 2) * sp / Math.SQRT2;
        band.push([L0 / 2 + u + off / Math.SQRT2, L0 / 2 + u - off / Math.SQRT2, al + 0.01 * rng.normal()]);
      }
    }
    const ax = fillAxis(allLattice(L0, 4), band, 17 - band.length, rng, allLattice(L0, 5));
    return { z: toZ(band.concat(ax)), L0, params: { m: band.length, two, alpha: al, sp } };
  },
  // E: 4x4 grid minus h cells plus (h+1) inserted tilted squares; variant 4x5 lattice minus 3
  gridholes(rng, idx) {
    if (rng() < 0.2) {
      const L0 = 5.6, xs = lattice(L0, 5), ys = lattice(L0, 4), cells = [];
      for (const x of xs) for (const y of ys) cells.push([x, y, 0.004 * rng.normal()]);
      for (let r = 0; r < 3; r++) cells.splice(rng.int(cells.length), 1);
      return { z: toZ(cells), L0, params: { variant: '5x4-minus-3' } };
    }
    const L0 = 5.2, h = 1 + (idx % 4), lat = allLattice(L0, 4), n = 4;
    const idxs = [...Array(16).keys()], removed = [];
    const adjacent = rng() < 0.6;
    if (adjacent) {
      removed.push(rng.int(16));
      while (removed.length < h) {
        const nb = [];
        for (const r of removed) { const a = Math.floor(r / n), b = r % n; for (const [da, db] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const aa = a + da, bb = b + db; if (aa >= 0 && aa < n && bb >= 0 && bb < n && !removed.includes(aa * n + bb) && !nb.includes(aa * n + bb)) nb.push(aa * n + bb); } }
        removed.push(rng.pick(nb));
      }
    } else { while (removed.length < h) { const r = rng.int(16); if (!removed.includes(r)) removed.push(r); } }
    const keep = idxs.filter(i => !removed.includes(i)).map(i => [lat[i][0], lat[i][1], 0.004 * rng.normal()]);
    let cx = 0, cy = 0; for (const r of removed) { cx += lat[r][0]; cy += lat[r][1]; } cx /= h; cy /= h;
    const th = rng.sign() * rng.uni(0.2, Math.PI / 4);
    const ins = placeCluster(clusterCells(rng.pick(['block', 'line', 'diag']), h + 1), [cx, cy], th, 1.0, rng);
    return { z: toZ(ins.concat(keep)), L0, params: { h, adjacent, removed, theta: th } };
  },
  // F: rigid blocks (2x2, 2x3, 3x3, 1x3 or two 2x2) rotated as a unit + axis squares
  blocks(rng, idx) {
    const L0 = 5.4;
    const shp = ['2x2', '2x3', '3x3', '1x3', '2x2+2x2', '3x2+2x2'][idx % 6];
    const posKind = rng.pick(['centre', 'corner', 'edge']);
    const mk = (a, b, C, th) => { const cells = []; for (let p = 0; p < a; p++) for (let q = 0; q < b; q++) cells.push([p - (a - 1) / 2, q - (b - 1) / 2]); return placeCluster(cells, C, th, 1.02, rng); };
    const th = rng.sign() * rng.uni(0.08, Math.PI / 4);
    const posC = (kind, sz) => {
      if (kind === 'centre') return [L0 / 2 + rng.uni(-0.3, 0.3), L0 / 2 + rng.uni(-0.3, 0.3)];
      if (kind === 'corner') { const e = 0.5 + sz * 0.75; return [rng() < 0.5 ? e : L0 - e, rng() < 0.5 ? e : L0 - e]; }
      const e = 0.5 + sz * 0.75; return rng() < 0.5 ? [rng() < 0.5 ? e : L0 - e, L0 / 2] : [L0 / 2, rng() < 0.5 ? e : L0 - e];
    };
    let bl;
    if (shp.includes('+')) {
      const [s1, s2] = shp.split('+').map(s => s.split('x').map(Number));
      const th2 = rng() < 0.5 ? -th : rng.sign() * rng.uni(0.08, Math.PI / 4);
      const c1 = [1.6, 1.6], c2 = [L0 - 1.6, L0 - 1.6];
      if (rng() < 0.5) { c1[1] = L0 - 1.6; c2[1] = 1.6; }
      bl = mk(s1[0], s1[1], c1, th).concat(mk(s2[0], s2[1], c2, th2));
    } else {
      const [a, b] = shp.split('x').map(Number);
      bl = mk(a, b, posC(posKind, Math.max(a, b) / 2), th);
    }
    const ax = fillAxis(allLattice(L0, 4), bl, 17 - bl.length, rng, allLattice(L0, 5));
    return { z: toZ(bl.concat(ax)), L0, params: { shape: shp, posKind, theta: th } };
  },
  // G: CONTROL, uniform random centres and signed angles (not a structured family)
  uniform(rng, idx) {
    const L0 = 5.4, list = [];
    for (let i = 0; i < N; i++) list.push([rng.uni(0.7, L0 - 0.7), rng.uni(0.7, L0 - 0.7), rng.uni(-Math.PI / 4, Math.PI / 4)]);
    return { z: toZ(list), L0, params: {} };
  },
};

// ---------------- adjacency-changing moves ----------------
function findHole(z, L, k, rng) {
  const cands = [];
  for (let s = 0; s < 300; s++) {
    const t = rng() < 0.35 ? 0 : (rng() < 0.3 ? Math.PI / 4 : rng.uni(-Math.PI / 4, Math.PI / 4));
    const h = 0.5 * (Math.abs(Math.cos(t)) + Math.abs(Math.sin(t)));
    z[3 * k] = rng.uni(h, L - h); z[3 * k + 1] = rng.uni(h, L - h); z[3 * k + 2] = t;
    cands.push([squareCost(z, L, k), z[3 * k], z[3 * k + 1], t]);
  }
  cands.sort((a, b) => a[0] - b[0]);
  let best = cands[0];
  // local pattern refinement of the best few (only square k moves)
  for (const c of cands.slice(0, 4)) {
    let cur = c.slice(), stp = 0.15;
    while (stp > 0.004) {
      let imp = false;
      for (const [dx, dy, dt] of [[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1]]) {
        z[3 * k] = cur[1] + dx * stp; z[3 * k + 1] = cur[2] + dy * stp; z[3 * k + 2] = cur[3] + dt * stp;
        const f = squareCost(z, L, k);
        if (f < cur[0]) { cur = [f, z[3 * k], z[3 * k + 1], z[3 * k + 2]]; imp = true; }
      }
      if (!imp) stp *= 0.5;
    }
    if (cur[0] < best[0]) best = cur;
  }
  z[3 * k] = best[1]; z[3 * k + 1] = best[2]; z[3 * k + 2] = best[3];
}
const MOVES = ['swapAngle', 'reinsertWorst', 'relocate', 'rotateCluster', 'flipSign', 'jiggle', 'resampleAngle', 'swapNeighbours', 'regionReseed'];
const MOVE_W = [0.12, 0.2, 0.12, 0.14, 0.07, 0.08, 0.1, 0.08, 0.09];
function pickMove(rng) { let u = rng(), a = 0; for (let i = 0; i < MOVES.length; i++) { a += MOVE_W[i]; if (u < a) return MOVES[i]; } return MOVES[0]; }
function applyMove(type, z0, L, rng) {
  const z = Float64Array.from(z0);
  const tilted = [], axis = [];
  for (let i = 0; i < N; i++) (Math.abs(fold(z[3 * i + 2])) > 0.05 ? tilted : axis).push(i);
  if (type === 'swapAngle') {
    // exchange the orientations of a tilted and an axis-parallel square (moves the tilt elsewhere)
    let i, j;
    if (tilted.length && axis.length) { i = rng.pick(tilted); j = rng.pick(axis); } else { i = rng.int(N); j = (i + 1 + rng.int(N - 1)) % N; }
    const t = z[3 * i + 2]; z[3 * i + 2] = z[3 * j + 2]; z[3 * j + 2] = t;
  } else if (type === 'reinsertWorst' || type === 'relocate') {
    let k;
    if (type === 'reinsertWorst') {
      // worst = largest penalty share; if z0 is feasible, measure it in a 0.5% squeezed container
      let zs = Float64Array.from(z0), Ls = L;
      if (penalty(zs, L, null) < FTOL) { Ls = L * 0.995; scaleTo(zs, L, Ls); minimize(zs, Ls, 300); }
      const ps = perSquare(zs, Ls); const order = [...Array(N).keys()].sort((a, b) => ps[b] - ps[a]);
      k = ps[order[0]] > 0 ? order[rng.int(3)] : rng.int(N);
    } else k = rng.int(N);
    z[3 * k] = -100; z[3 * k + 1] = -100;           // remove k while searching for a hole
    findHole(z, L, k, rng);
  } else if (type === 'rotateCluster') {
    const i = rng.int(N), sz = 2 + rng.int(4);
    const ds = [...Array(N).keys()].map(j => [Math.hypot(z[3 * j] - z[3 * i], z[3 * j + 1] - z[3 * i + 1]), j]).sort((a, b) => a[0] - b[0]);
    const mem = ds.filter(d => d[0] < 1.9).slice(0, sz).map(d => d[1]);
    let cx = 0, cy = 0; for (const j of mem) { cx += z[3 * j]; cy += z[3 * j + 1]; } cx /= mem.length; cy /= mem.length;
    const a = rng.sign() * rng.uni(0.05, 0.5), c = Math.cos(a), s = Math.sin(a);
    for (const j of mem) { const dx = z[3 * j] - cx, dy = z[3 * j + 1] - cy; z[3 * j] = cx + c * dx - s * dy; z[3 * j + 1] = cy + s * dx + c * dy; z[3 * j + 2] += a; }
  } else if (type === 'flipSign') {
    const i = tilted.length ? rng.pick(tilted) : rng.int(N);
    const ds = [...Array(N).keys()].filter(j => Math.hypot(z[3 * j] - z[3 * i], z[3 * j + 1] - z[3 * i + 1]) < 1.6 && Math.abs(fold(z[3 * j + 2])) > 0.05);
    const mem = rng() < 0.5 ? [i] : (ds.length ? ds : [i]);
    for (const j of mem) z[3 * j + 2] = -fold(z[3 * j + 2]);
  } else if (type === 'jiggle') {
    for (let i = 0; i < N; i++) { z[3 * i] += 0.08 * rng.normal(); z[3 * i + 1] += 0.08 * rng.normal(); z[3 * i + 2] += 0.08 * rng.normal(); }
  } else if (type === 'resampleAngle') {
    const i = rng.int(N); z[3 * i + 2] = rng() < 0.4 ? 0 : rng.uni(-Math.PI / 4, Math.PI / 4);
  } else if (type === 'regionReseed') {
    // re-randomise every square in a disc of radius 1.2-1.8 (positions jittered, angles resampled)
    const cx = rng.uni(0.5, L - 0.5), cy = rng.uni(0.5, L - 0.5), rad = rng.uni(1.2, 1.8);
    for (let j = 0; j < N; j++) if (Math.hypot(z[3 * j] - cx, z[3 * j + 1] - cy) < rad) {
      z[3 * j] += 0.3 * rng.normal(); z[3 * j + 1] += 0.3 * rng.normal(); z[3 * j + 2] = rng() < 0.3 ? 0 : rng.uni(-Math.PI / 4, Math.PI / 4);
    }
  } else if (type === 'shake') {
    // displace the most stressed squares and their neighbours (energy mode)
    const ps = perSquare(z, L); const order = [...Array(N).keys()].sort((a, b) => ps[b] - ps[a]);
    const c0 = order[rng.int(3)];
    for (let j = 0; j < N; j++) if (Math.hypot(z[3 * j] - z[3 * c0], z[3 * j + 1] - z[3 * c0 + 1]) < 1.6) {
      z[3 * j] += 0.15 * rng.normal(); z[3 * j + 1] += 0.15 * rng.normal(); z[3 * j + 2] += 0.12 * rng.normal();
    }
  } else if (type === 'swapNeighbours') {
    // exchange the centres of two nearby squares with different orientations (changes who touches whom)
    const i = rng.int(N);
    const ds = [...Array(N).keys()].filter(j => j !== i && Math.hypot(z[3 * j] - z[3 * i], z[3 * j + 1] - z[3 * i + 1]) < 1.8);
    if (ds.length) { const j = rng.pick(ds); for (let c = 0; c < 2; c++) { const t = z[3 * i + c]; z[3 * i + c] = z[3 * j + c]; z[3 * j + c] = t; } }
  }
  return z;
}

// ---------------- one start: seed -> compress -> basin hopping -> polish ----------------
function runStart(family, seed, idx, opt) {
  const rng = makeRng(seed);
  const t0 = Date.now(); EVALS = 0;
  const init = FAMILIES[family](rng, idx);
  const f0 = makeFeasible(init.z, init.L0, 10, 0.2);
  if (!f0) return { idx, seed, family, params: init.params, fail: 'no feasible start' };
  let cur = compress(f0.z, f0.L, { step0: 0.05 });
  const Linit = cur.L;
  let best = { z: Float64Array.from(cur.z), L: cur.L };
  const stats = {}; for (const m of MOVES) stats[m] = [0, 0, 0]; // tried, improved best, failed
  let since = 0, mv = 0;
  for (mv = 0; mv < opt.maxMoves && since < opt.patience; mv++) {
    const type = pickMove(rng); stats[type][0]++;
    const z2 = applyMove(type, cur.z, cur.L, rng);
    const Lr = cur.L + rng.uni(0.01, 0.06);
    scaleTo(z2, cur.L, Lr);
    const fz = makeFeasible(z2, Lr, 3, 0.08);
    if (!fz) { stats[type][2]++; since++; continue; }
    const res = compress(fz.z, fz.L, { step0: 0.02 });
    if (res.L < best.L - 1e-8) { best = { z: Float64Array.from(res.z), L: res.L }; since = 0; stats[type][1]++; } else since++;
    const T = opt.T0 * (1 - mv / opt.maxMoves);
    if (res.L < cur.L || rng() < Math.exp(-(res.L - cur.L) / Math.max(T, 1e-12))) cur = res;
    if (since > 0 && since % 15 === 0) cur = { z: Float64Array.from(best.z), L: best.L }; // restart from best
  }
  let pol = compress(best.z, best.L, { step0: 1e-4, minStep: 1e-9, maxIt: 20000, SR: 0.9999 });
  let Lpen = pol.L;
  if (opt.slpBelow && pol.L < opt.slpBelow) { const sp = SLP.slp(pol.z, pol.L, false); if (sp.L < pol.L) pol = { z: sp.z, L: sp.L }; }
  const r = residuals(pol.z, pol.L);
  return { idx, seed, family, params: init.params, L_init: Linit, L_penalty_polish: Lpen, L_best: pol.L, moves: mv, stats, minWall: r.minWall, minPair: r.minPair, ms: Date.now() - t0, evals: EVALS, z: Array.from(pol.z) };
}

// ---------------- energy mode: basin hopping on the overlap energy at a FIXED target side ----------------
// The seed is scaled to the target side Lt < 4+1/sqrt(2) and the penalty P is minimised; adjacency-changing
// moves are accepted by a Metropolis rule on ln P.  Reaching P < FTOL means a numerically feasible packing
// at Lt; it is then compressed further and the target is lowered (ladder, up to opt.stages stages).
const MOVES_E = ['swapAngle', 'reinsertWorst', 'relocate', 'rotateCluster', 'flipSign', 'shake', 'resampleAngle', 'swapNeighbours', 'jiggle'];
const MOVE_EW = [0.12, 0.2, 0.1, 0.12, 0.07, 0.17, 0.08, 0.08, 0.06];
function pickMoveE(rng) { let u = rng(), a = 0; for (let i = 0; i < MOVES_E.length; i++) { a += MOVE_EW[i]; if (u < a) return MOVES_E[i]; } return MOVES_E[0]; }
function energyStage(z0, Lt, rng, opt, stats) {
  let z = Float64Array.from(z0);
  let E = minimize(z, Lt, 5000, opt.SRe);
  let best = { z: Float64Array.from(z), E }, since = 0, mv = 0;
  for (mv = 0; mv < opt.maxMoves && best.E >= FTOL && since < opt.patience; mv++) {
    const type = pickMoveE(rng); stats[type][0]++;
    const z2 = applyMove(type, z, Lt, rng);
    const E2 = minimize(z2, Lt, 5000, opt.SRe);
    if (E2 < best.E * (1 - 1e-6)) { best = { z: Float64Array.from(z2), E: E2 }; since = 0; stats[type][1]++; } else since++;
    const dE = opt.Eacc === 'lin' ? (E2 - E) / opt.Te : (Math.log(E2 + 1e-300) - Math.log(E + 1e-300)) / opt.Te;
    if (E2 < E || rng() < Math.exp(-dE)) { z = z2; E = E2; }
    if (since > 0 && since % 40 === 0) { z = Float64Array.from(best.z); E = best.E; }
  }
  return { best, moves: mv };
}
function runStartEnergy(family, seed, idx, opt) {
  const rng = makeRng(seed);
  const t0 = Date.now(); EVALS = 0;
  const init = FAMILIES[family](rng, idx);
  const z = Float64Array.from(init.z); scaleTo(z, init.L0, opt.Lt);
  const stats = {}; for (const m of MOVES_E) stats[m] = [0, 0, 0];
  const stages = [];
  let st = energyStage(z, opt.Lt, rng, opt, stats), Lt = opt.Lt;
  stages.push({ Lt, moves: st.moves, bestE: st.best.E });
  if (st.best.E >= FTOL) {
    const r0 = residuals(st.best.z, Lt);
    return { idx, seed, family, params: init.params, mode: 'energy', success: false, stages, stats, Lt, E: st.best.E, minWall: r0.minWall, minPair: r0.minPair, ms: Date.now() - t0, evals: EVALS, z: Array.from(st.best.z) };
  }
  let cur = compress(st.best.z, Lt, { step0: 0.004 });
  const slpCur = (c) => { if (opt.slpLadder && opt.slpBelow && c.L < opt.slpBelow) { const sp = SLP.slp(c.z, c.L, false); if (sp.L < c.L) return { z: sp.z, L: sp.L }; } return c; };
  cur = slpCur(cur);   // B5 onward (--slpLadder): ladder starts from the SLP local optimum, not the penalty jam
  for (let s = 1; s < opt.stages; s++) {
    const Lt2 = cur.L - opt.ladder; const z2 = Float64Array.from(cur.z); scaleTo(z2, cur.L, Lt2);
    const st2 = energyStage(z2, Lt2, rng, opt, stats);
    stages.push({ Lt: Lt2, moves: st2.moves, bestE: st2.best.E });
    if (st2.best.E >= FTOL) break;
    cur = slpCur(compress(st2.best.z, Lt2, { step0: 0.004 }));
  }
  let pol = compress(cur.z, cur.L, { step0: 1e-4, minStep: 1e-9, maxIt: 20000, SR: 0.9999 });
  const Lpen = pol.L;
  if (opt.slpBelow && pol.L < opt.slpBelow) { const sp = SLP.slp(pol.z, pol.L, false); if (sp.L < pol.L) pol = { z: sp.z, L: sp.L }; }
  const r = residuals(pol.z, pol.L);
  return { idx, seed, family, params: init.params, mode: 'energy', success: true, stages, L_init: stages[0].Lt, L_penalty_polish: Lpen, L_best: pol.L, moves: stages.reduce((a, b) => a + b.moves, 0), stats, minWall: r.minWall, minPair: r.minPair, ms: Date.now() - t0, evals: EVALS, z: Array.from(pol.z) };
}

function exportConfig(z, L) {
  return { L: L.toPrecision(17), squares: [...Array(N).keys()].map(i => ({ x: z[3 * i].toPrecision(17), y: z[3 * i + 1].toPrecision(17), theta: z[3 * i + 2].toPrecision(17) })) };
}

// ---------------- CLI ----------------
function parseArgs(argv) { const a = {}; for (let i = 2; i < argv.length; i++) { if (argv[i].startsWith('--')) { const k = argv[i].slice(2); const v = (i + 1 < argv.length && !argv[i + 1].startsWith('--')) ? argv[++i] : true; a[k] = v; } } return a; }
function main() {
  const a = parseArgs(process.argv);
  TCAP = Number(a.tiltCapDeg || 0) * Math.PI / 180;
  if (a.selftest) return selftest();
  if (a.refine) return refine(a);
  const family = a.family, seed = Number(a.seed || 1), out = a.out;
  if (!FAMILIES[family] || !out) { console.error('usage: node assembly.js --family F --seed S --out DIR [--time SEC] [--starts N] [--start-index I] [--moves M] [--patience P]'); process.exit(2); }
  const mode = a.mode || 'compress';
  TCAP = Number(a.tiltCapDeg || 0) * Math.PI / 180;
  const opt = { maxMoves: Number(a.moves || 60), patience: Number(a.patience || 25), T0: Number(a.T0 || 0.004),
    Lt: Number(a.Lt || 4.70), Te: Number(a.Te || 0.3), stages: Number(a.stages || 3), ladder: Number(a.ladder || 0.004), SRe: Number(a.SRe || 0.999), Eacc: a.Eacc || 'log', slpBelow: Number(a.slpBelow || 0), tiltCapDeg: Number(a.tiltCapDeg || 0), slpLadder: !!a.slpLadder };
  const tLimit = Number(a.time || 1e9) * 1000, nStarts = Number(a.starts || 1e9), i0 = Number(a['start-index'] || 0);
  fs.mkdirSync(out, { recursive: true });
  const resF = path.join(out, 'results.jsonl');
  const t0 = Date.now(); let top = [], near = [], done = 0, fails = 0, idx = i0;
  const writeSummary = (term) => {
    const s = { runner: 'teams/team-b/runs/20260923-01/cons-assembly/assembly.js', mode, family, base_seed: seed, start_index_first: i0, starts_completed: done, starts_failed: fails, start_index_next: idx,
      options: opt, time_limit_s: tLimit / 1000, wall_s: (Date.now() - t0) / 1000, termination: term, node: process.version,
      best_L: top.length ? top[0].L_best : null, top: top.map(r => ({ idx: r.idx, seed: r.seed, params: r.params, L_init: r.L_init, L_best: r.L_best, minWall: r.minWall, minPair: r.minPair, config: exportConfig(Float64Array.from(r.z), r.L_best) })),
      near_feasible_at_target: near.map(r => ({ idx: r.idx, seed: r.seed, params: r.params, Lt: r.Lt, energy: r.E, minWall: r.minWall, minPair: r.minPair, note: 'INFEASIBLE (negative residuals) at Lt; near-feasible record only', config: exportConfig(Float64Array.from(r.z), r.Lt) })) };
    fs.writeFileSync(path.join(out, 'summary.json'), JSON.stringify(s, null, 1) + '\n');
  };
  while (Date.now() - t0 < tLimit && done + fails < nStarts) {
    const sd = mixSeed(seed, idx);
    const r = mode === 'energy' ? runStartEnergy(family, sd, idx, opt) : runStart(family, sd, idx, opt);
    idx++;
    if (r.fail || r.success === false) {
      fails++; const line0 = Object.assign({}, r); delete line0.z; fs.appendFileSync(resF, JSON.stringify(line0) + '\n');
      if (r.z) { near.push(r); near.sort((x, y) => x.E - y.E); near = near.slice(0, 6); }
      continue;
    }
    done++;
    const line = Object.assign({}, r); delete line.z;
    fs.appendFileSync(resF, JSON.stringify(line) + '\n');
    top.push(r); top.sort((x, y) => x.L_best - y.L_best); top = top.slice(0, 12);
    if (done % 5 === 0) writeSummary('running');
  }
  writeSummary(done + fails >= nStarts ? 'start budget reached' : 'wall-time budget reached');
  console.log(JSON.stringify({ family, done, fails, best: top.length ? top[0].L_best : null, wall_s: (Date.now() - t0) / 1000 }));
}

// refine: long basin hopping from given configurations (pool refinement batch)
function refine(a) {
  const src = JSON.parse(fs.readFileSync(a.refine, 'utf8'));
  const seed = Number(a.seed || 7), out = a.out, tLimit = Number(a.time || 600) * 1000;
  const opt = { maxMoves: Number(a.moves || 400), patience: Number(a.patience || 120), T0: Number(a.T0 || 0.003) };
  fs.mkdirSync(out, { recursive: true });
  const t0 = Date.now(), results = [];
  const list = src.candidates;
  for (let c = 0; c < list.length && Date.now() - t0 < tLimit; c++) {
    const cfg = list[c].config; let L = Number(cfg.L);
    const z = new Float64Array(D); cfg.squares.forEach((q, i) => { z[3 * i] = Number(q.x); z[3 * i + 1] = Number(q.y); z[3 * i + 2] = Number(q.theta); });
    const rng = makeRng(mixSeed(seed, c));
    const f0 = makeFeasible(z, L, 5, 0.01); if (!f0) { results.push({ id: list[c].id, fail: true }); continue; }
    let cur = compress(f0.z, f0.L, { step0: 1e-3 }), best = { z: Float64Array.from(cur.z), L: cur.L };
    const Lstart = cur.L; let since = 0, mv = 0; const stats = {}; for (const m of MOVES) stats[m] = [0, 0, 0];
    for (mv = 0; mv < opt.maxMoves && since < opt.patience && Date.now() - t0 < tLimit; mv++) {
      const type = pickMove(rng); stats[type][0]++;
      const z2 = applyMove(type, cur.z, cur.L, rng);
      const Lr = cur.L + rng.uni(0.005, 0.04); scaleTo(z2, cur.L, Lr);
      const fz = makeFeasible(z2, Lr, 3, 0.08); if (!fz) { stats[type][2]++; since++; continue; }
      const res = compress(fz.z, fz.L, { step0: 0.02 });
      if (res.L < best.L - 1e-8) { best = { z: Float64Array.from(res.z), L: res.L }; since = 0; stats[type][1]++; } else since++;
      const T = opt.T0 * (1 - mv / opt.maxMoves);
      if (res.L < cur.L || rng() < Math.exp(-(res.L - cur.L) / Math.max(T, 1e-12))) cur = res;
      if (since > 0 && since % 20 === 0) cur = { z: Float64Array.from(best.z), L: best.L };
    }
    const pol = compress(best.z, best.L, { step0: 1e-4, minStep: 1e-9, maxIt: 20000, SR: 0.9999 });
    const r = residuals(pol.z, pol.L);
    results.push({ id: list[c].id, L_start: Lstart, L_best: pol.L, moves: mv, stats, minWall: r.minWall, minPair: r.minPair, config: exportConfig(pol.z, pol.L) });
    fs.writeFileSync(path.join(out, 'refine_results.json'), JSON.stringify({ runner: 'assembly.js --refine', source: a.refine, seed, options: opt, wall_s: (Date.now() - t0) / 1000, results }, null, 1) + '\n');
  }
  console.log(JSON.stringify(results.map(r => [r.id, r.L_start, r.L_best])));
}

// selftest: finite-difference gradient check + a known packing (4x4 grid at L=4 is feasible, not at 3.99)
function selftest() {
  const rng = makeRng(12345); let worst = 0;
  for (let trial = 0; trial < 200; trial++) {
    const z = new Float64Array(D); for (let i = 0; i < N; i++) { z[3 * i] = rng.uni(0, 4.6); z[3 * i + 1] = rng.uni(0, 4.6); z[3 * i + 2] = rng.uni(-2, 2); }
    const g = new Float64Array(D); const f = penalty(z, 4.6, g);
    for (let k = 0; k < D; k++) {
      const e = 1e-7, zp = Float64Array.from(z), zm = Float64Array.from(z); zp[k] += e; zm[k] -= e;
      const fd = (penalty(zp, 4.6, null) - penalty(zm, 4.6, null)) / (2 * e);
      worst = Math.max(worst, Math.abs(fd - g[k]) / (1 + Math.abs(fd)));
    }
  }
  const z = new Float64Array(D); for (let i = 0; i < 16; i++) { z[3 * i] = 0.5 + (i % 4); z[3 * i + 1] = 0.5 + Math.floor(i / 4); }
  z[48] = 100; z[49] = 100; // square 16 outside: only pairs/walls of the first 16 matter for this check
  let P4 = 0; { const zz = Float64Array.from(z); P4 = penalty(zz, 4, null); }
  const r = residuals(z, 4);
  // two squares rotated 45 deg touching corner-to-edge: gap must be exactly 0
  const q = new Float64Array(D); for (let i = 0; i < N; i++) { q[3 * i] = 10 * i + 100; q[3 * i + 1] = 100; }
  q[0] = 0; q[1] = 0; q[2] = 0; q[3] = 0.5 + Math.SQRT1_2; q[4] = 0; q[5] = Math.PI / 4;
  const gap45 = pairGap(q, 0, 1);
  console.log(JSON.stringify({ gradient_max_rel_err: worst, grid16_penalty_walls_note: 'square 16 parked outside -> only its wall terms', grid16_minPairAmongFirst16: (() => { let m = Infinity; for (let i = 0; i < 16; i++) for (let j = i + 1; j < 16; j++) m = Math.min(m, pairGap(z, i, j)); return m; })(), gap_45deg_corner_touch: gap45 }));
}

main();
