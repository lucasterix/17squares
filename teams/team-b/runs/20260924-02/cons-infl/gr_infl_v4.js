'use strict';
// cons-infl: gr_infl_v4.js -- DISCOVERY runner (floating point only; nothing here is a certificate).
//
// Own implementation (written from the paper, no external code) of the search procedures of
//   T. Gensane, P. Ryckelynck, "Improved dense packings of congruent squares in a square",
//   Discrete Comput. Geom. 34 (2005) 97-109, Section 6 (Procedures 1-4) and Props. 1-3.
// The method keeps an ADMISSIBLE configuration of n congruent squares of common side s inside the
// fixed container [0,1]^2 and maximises the common side ("maximal inflation" omega(C)):
//   omega(C) = min( min_{i<j} psi_ij , min_i phi_i ),   unit-square container side  L = 1/omega(C).
//   psi_ij = largest common side for which squares i,j (centres, angles fixed) have disjoint interiors
//          = 2 max(|u_i.d|,|v_i.d|,|u_j.d|,|v_j.d|) / (1 + |cos(t_j-t_i)| + |sin(t_j-t_i)|),
//            d = c_j - c_i, u = (cos t, sin t), v = (-sin t, cos t)  (separating-axis theorem with the
//            four edge normals; the support half-width of a side-s square on each of them is
//            s/2 for its own normals and s(|cos D|+|sin D|)/2 for the other square's normals).
//   phi_i  = largest side for which square i fits: 2 min(x,1-x,y,1-y) / (|cos t|+|sin t|).
// (GR use the half-diagonal c and the container [-1,1]^2; the formulas above are the same quantities
//  for the side s = c*sqrt(2) in [0,1]^2; derived independently in REPORT, section Method.)
//
// Procedures (GR names):
//   RandomWalking(C,Na,eps,s): Na times: pick a random square i, propose centre uniform in
//       B(c_i, posScale*eps) intersected with the container and angle uniform in (t_i-eps, t_i+eps);
//       accept iff the moved square (side s) fits (phi >= s) and psi(moved, j) >= s for all j != i.
//       ("feasible motion": every accepted state is admissible at side s.)
//   BilliardOfSquares(C,eps1,eps2,Na): eps=eps1; s=omega(C); while eps>eps2 { RandomWalking;
//       if omega(C)>s { s=omega(C); eps*=2 } else eps/=2 }      ("inflation")
//   Perturbation(C,eps): move every square as in RandomWalking WITHOUT feasibility test, then
//       s = omega(C)                                           ("shrink")
//   WithPerturbations(C,eps1,eps2,factor,Na): eps=eps1; C0=C; c0=omega(C); while eps>eps2 {
//       Perturbation(C,eps); BilliardOfSquares(C,eps,eps/factor,Na);        ("perturb, reinflate")
//       if omega(C)>c0 { c0=omega(C); C0=C; eps*=2 } else { C=C0; eps/=2 } }
// posScale = 1/2 maps GR's position radius eps in [-1,1]^2 to our container [0,1]^2 exactly.
// Deterministic budgets: caps on RandomWalking calls per Billiard call and on WP cycles (recorded).
//
// Start families: 'uniform' | 'grid' | 'insert' reproduce cons-free's generators (teams/team-b/runs/
// 20260923-01/cons-free/cons_free_search.js @1908b1a, functions startUniform/startGrid/startInsert and
// makeRng, copied verbatim below) at side L0 and are rescaled to the unit container; the same (seed,k)
// gives the same initial configuration as cons-free.  'gr': GR-style random start (centres uniform in
// [0,1]^2, angles uniform in [0,pi/2)).  Any n >= 2 for 'gr'; the cons-free families work for any n too.
//
// Retention (CONSTRUCTION_RULES_v2 section 1): at every retention checkpoint (end of each top-level
// Billiard call, each accepted WP improvement, final state) the unit-scale export is dilation-repaired
// (k>=1, recorded) and classified: float side < U_FLOAT (either raw or repaired) -> FROZEN; float side in
// [U_FLOAT, U_FLOAT+1e-6] or a repaired residual in (-1e-9,0) -> NEAR_U.  Only for n = 17.
//
// Usage: node gr_infl_v4.js --n 17 --seed S --family uniform --starts K [--first k0] --out DIR
//        [--L0 4.90] [--Na 1000] [--bEps1 0.1] [--bEps2 1e-8] [--wpEps1 0.1] [--wpEps2 1e-12]
//        [--factor 1.5] [--maxRW 4000] [--maxWP 1500] [--MU 1e-14] [--protocol full|billiard|wp] [--wpRepeat 1] [--batch ID]
//        node gr_infl_v4.js --protocol wp --from A.jsonl,B.jsonl --topK K --wpSeed S [--rankFirst r0 --rankLast r1] [--sortKey L_billiard|L_final_raw] [--wpRepeat R] --out DIR
//        node gr_infl_v4.js --negative-control --out DIR

const fs = require('fs');
const path = require('path');

const ALGO_VERSION = 'gr_infl_v4 (GR05 procedures 1-4, posScale 1/2, random square choice, caps maxRW/maxWP; export repair margin MU; two-stage protocol; repeated WP --wpRepeat; stage-2 --sortKey; angles kept in [-pi/4,pi/4] = R/(pi/2)Z)';
// v4 change against v3 (DEFECT FIX): v1-v3 stored every orientation as an unreduced real T_i. Because GR's eps doubles
// on every success and is unbounded, proposals T_i + eps*(2u-1) with eps up to ~1e18 left |T_i| ~ 1e10 typically
// (up to 4e18 observed), so later fine angular moves were quantised to ulp(T_i) (~1e-6 rad at 1e10) or lost, and the
// decimal/wrapped angle of the 'config' export differed from the runner's geometry by up to ulp(T_i) (exports were
// dilation-repaired downstream, so exact decisions stayed sound, but the export was not faithful).  v4 stores the
// orientation reduced to [-pi/4, pi/4] via atan2(sin t, cos t) folded by multiples of pi/2 (GR05 parametrise squares
// by theta in R/(pi/2)Z, Section 2-3), using the same cos/sin for the geometry.  Proposal law, feasibility test and
// all procedures are otherwise unchanged.  Loading a v1-v3 record reduces its (possibly huge) angles the same way
// (Math.sin/Math.cos perform exact argument reduction), so the loaded geometry equals the recorded one to ~1e-16.
// v3 changes against v2 (v2 used in smoke/v2_s1, control_run/negctl_v2, campaigns/C1, campaigns/BM1 GR arms; v3 used in campaigns/C1S3, CAL10, CAL11): (a) --wpRepeat R:
// WithPerturbations is called up to R times in sequence on the same configuration (same RNG stream), stopping after
// the first call that does not improve omega (R = 1 is exactly v2); GR05 leave the number of WithPerturbations
// calls on a starting configuration C* unspecified; (b) stage 2 (--protocol wp) may rank its sources by
// --sortKey L_billiard (v2 behaviour, default) or L_final_raw (for chaining a stage on stage-2 outputs).
// With --wpRepeat 1 and the default sort key every trajectory is bit-identical to v2.
// v2 changes against v1 (v1 used only in smoke/): (a) the dilation repair of the unit-scale export uses a
// margin MU = 1e-14 (k = max(1,(1+MU)/(1+g),(1/2+MU)/(1/2+m))) so that float-noise residuals of order -1e-16
// of a configuration that is admissible at its own side do not flood NEAR_U; the side clause of the retention
// rule uses min(raw side, repaired side) and so is unaffected; (b) protocol 'wp' runs WithPerturbations on the
// top-K stored billiard outputs (GR's two-stage protocol, Section 6); (c) default maxWP 1500.
const U_FLOAT = 4.675530093604551; // nearest double to U (U = 4.67553009360455095163...; this double is > U)
const NEAR_BAND = 1e-6;

// ---------------- PRNG: cons-free's makeRng (xoshiro128** seeded by splitmix32), copied verbatim, plus state access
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
  rng.state = () => [a >>> 0, b >>> 0, c >>> 0, d >>> 0];
  return rng;
}

// ---------------- cons-free start generators (verbatim logic; N replaced by n) ----------------
function startUniform(rng, L, n) {
  const z = new Float64Array(3 * n);
  for (let i = 0; i < n; i++) { z[3 * i] = rng.range(0.5, L - 0.5); z[3 * i + 1] = rng.range(0.5, L - 0.5); z[3 * i + 2] = rng.range(-Math.PI / 4, Math.PI / 4); }
  return z;
}
function startGrid(rng, L, n) {
  const dims = [[4, 5], [5, 4], [5, 5], [4, 6], [6, 4], [5, 6], [6, 5], [6, 6]];
  const [r, c] = dims[rng.int(dims.length)];
  const cells = []; for (let a = 0; a < r; a++) for (let b = 0; b < c; b++) cells.push([a, b]);
  for (let k = cells.length - 1; k > 0; k--) { const m = rng.int(k + 1); const t = cells[k]; cells[k] = cells[m]; cells[m] = t; }
  const z = new Float64Array(3 * n); const hx = L / c, hy = L / r;
  for (let i = 0; i < n; i++) {
    const [a, b] = cells[i];
    z[3 * i] = (b + 0.5 + rng.range(-0.35, 0.35)) * hx; z[3 * i + 1] = (a + 0.5 + rng.range(-0.35, 0.35)) * hy;
    z[3 * i + 2] = rng.range(-Math.PI / 4, Math.PI / 4);
  }
  return { z, dims: [r, c] };
}
function sqDistCF(px, py, z, i) {
  const c = Math.cos(z[3 * i + 2]), s = Math.sin(z[3 * i + 2]);
  const dx = px - z[3 * i], dy = py - z[3 * i + 1];
  const qx = Math.abs(c * dx + s * dy), qy = Math.abs(-s * dx + c * dy);
  const ex = qx - 0.5, ey = qy - 0.5;
  if (ex <= 0 && ey <= 0) return Math.max(ex, ey);
  const ax = Math.max(ex, 0), ay = Math.max(ey, 0); return Math.sqrt(ax * ax + ay * ay);
}
function largestHoleCF(z, L, exclude, rng, nplaced, n) {
  const GN = 36; let best = -Infinity, bx = L / 2, by = L / 2;
  const np = nplaced === undefined ? n : nplaced;
  for (let a = 0; a < GN; a++) for (let b = 0; b < GN; b++) {
    const px = (a + rng.u()) * L / GN, py = (b + rng.u()) * L / GN;
    let cl = Math.min(px, py, L - px, L - py);
    for (let i = 0; i < np && cl > best; i++) { if (i === exclude) continue; const d = sqDistCF(px, py, z, i); if (d < cl) cl = d; }
    if (cl > best) { best = cl; bx = px; by = py; }
  }
  return [bx, by, best];
}
function startInsert(rng, L, n) {
  const z = new Float64Array(3 * n);
  for (let i = 0; i < n; i++) {
    const [x, y] = largestHoleCF(z, L, -1, rng, i, n);
    z[3 * i] = x; z[3 * i + 1] = y; z[3 * i + 2] = rng.range(-Math.PI / 4, Math.PI / 4);
  }
  return z;
}

// ---------------- state (container [0,1]^2, common side S) ----------------
let n = 17;
let X, Y, T, CO, SI;           // current configuration
let BX, BY, BT, BCO, BSI;      // backup (C0 of WithPerturbations)
function alloc(nn) {
  n = nn;
  X = new Float64Array(n); Y = new Float64Array(n); T = new Float64Array(n); CO = new Float64Array(n); SI = new Float64Array(n);
  BX = new Float64Array(n); BY = new Float64Array(n); BT = new Float64Array(n); BCO = new Float64Array(n); BSI = new Float64Array(n);
}
function saveTo() { BX.set(X); BY.set(Y); BT.set(T); BCO.set(CO); BSI.set(SI); }
function restoreFrom() { X.set(BX); Y.set(BY); T.set(BT); CO.set(BCO); SI.set(BSI); }
const HALFPI = Math.PI / 2;
function foldCS(c, s) { const a = Math.atan2(s, c); return a - HALFPI * Math.round(a / HALFPI); } // v4: angle in [-pi/4, pi/4]
function setSquare(i, x, y, t) { const c = Math.cos(t), s = Math.sin(t); X[i] = x; Y[i] = y; T[i] = foldCS(c, s); CO[i] = c; SI[i] = s; }

function psiPair(xi, yi, ci, si, j) { // largest common side with disjoint interiors
  const dx = X[j] - xi, dy = Y[j] - yi, cj = CO[j], sj = SI[j];
  const cd = Math.abs(ci * cj + si * sj), sd = Math.abs(ci * sj - si * cj);
  const m = Math.max(Math.abs(ci * dx + si * dy), Math.abs(-si * dx + ci * dy), Math.abs(cj * dx + sj * dy), Math.abs(-sj * dx + cj * dy));
  return 2 * m / (1 + cd + sd);
}
function phiSq(x, y, c, s) { return 2 * Math.min(x, 1 - x, y, 1 - y) / (Math.abs(c) + Math.abs(s)); }
function omega() {
  let w = Infinity;
  for (let i = 0; i < n; i++) { const p = phiSq(X[i], Y[i], CO[i], SI[i]); if (p < w) w = p; }
  for (let i = 0; i < n; i++) for (let j = i + 1; j < n; j++) { const p = psiPair(X[i], Y[i], CO[i], SI[i], j); if (p < w) w = p; }
  return w;
}
// feasibility of the proposed square (x,y,t) in slot i at side s
function feasibleMove(i, x, y, c, s, size) {
  if (phiSq(x, y, c, s) < size) return false;
  const lim = 2 * size * size; // |d| >= sqrt(2) size: circumdiscs (radius size/sqrt2) disjoint -> fine
  for (let j = 0; j < n; j++) {
    if (j === i) continue;
    const dx = X[j] - x, dy = Y[j] - y;
    if (dx * dx + dy * dy >= lim) continue;
    if (psiPair(x, y, c, s, j) < size) return false;
  }
  return true;
}
function sampleCentre(rng, x0, y0, r) { // uniform in B((x0,y0), r) intersected with [0,1]^2 (rejection from the clipped box)
  const xl = Math.max(0, x0 - r), xh = Math.min(1, x0 + r), yl = Math.max(0, y0 - r), yh = Math.min(1, y0 + r);
  for (let tries = 0; tries < 1000; tries++) {
    const x = xl + (xh - xl) * rng.u(), y = yl + (yh - yl) * rng.u();
    const dx = x - x0, dy = y - y0; if (dx * dx + dy * dy <= r * r) return [x, y];
  }
  return [x0, y0];
}

const P = { Na: 1000, bEps1: 0.1, bEps2: 1e-8, wpEps1: 0.1, wpEps2: 1e-12, factor: 1.5, maxRW: 4000, maxWP: 1500, posScale: 0.5, protocol: 'full', MU: 1e-14, wpRepeat: 1, sortKey: 'L_billiard' };
const CNT = { rw_calls: 0, moves: 0, accepted: 0, wp_cycles: 0, wp_accepts: 0, rw_cap_hits: 0 };

function randomWalking(rng, Na, eps, size) {
  CNT.rw_calls++;
  const r = P.posScale * eps;
  for (let k = 0; k < Na; k++) {
    const i = rng.int(n);
    const [x, y] = sampleCentre(rng, X[i], Y[i], r);
    const t = T[i] + eps * (2 * rng.u() - 1);
    const c = Math.cos(t), s = Math.sin(t);
    CNT.moves++;
    if (feasibleMove(i, x, y, c, s, size)) { X[i] = x; Y[i] = y; T[i] = foldCS(c, s); CO[i] = c; SI[i] = s; CNT.accepted++; }
  }
}
function billiard(rng, eps1, eps2, Na) {
  let eps = eps1, s = omega(), calls = 0;
  while (eps > eps2) {
    if (calls >= P.maxRW) { CNT.rw_cap_hits++; break; }
    randomWalking(rng, Na, eps, s); calls++;
    const w = omega();
    if (w > s) { s = w; eps *= 2; } else eps /= 2;
  }
  return { s, calls, eps_end: eps };
}
function perturbation(rng, eps) {
  const r = P.posScale * eps;
  for (let i = 0; i < n; i++) {
    const [x, y] = sampleCentre(rng, X[i], Y[i], r);
    setSquare(i, x, y, T[i] + eps * (2 * rng.u() - 1));
  }
  return omega();
}
function withPerturbations(rng, eps1, eps2, factor, Na, onImprove) {
  let eps = eps1; saveTo(); let c0 = omega(); let cycles = 0, accepts = 0, capHit = false;
  while (eps > eps2) {
    if (cycles >= P.maxWP) { capHit = true; break; }
    perturbation(rng, eps);
    billiard(rng, eps, eps / factor, Na);
    cycles++; CNT.wp_cycles++;
    const w = omega();
    if (w > c0) { c0 = w; saveTo(); eps *= 2; accepts++; CNT.wp_accepts++; if (onImprove) onImprove(c0, cycles); }
    else { restoreFrom(); eps /= 2; }
  }
  restoreFrom();
  return { s: c0, cycles, accepts, capHit, eps_end: eps };
}
function withPerturbationsRepeated(rng, onImprove) { // v3: up to P.wpRepeat calls, stop after the first non-improving call
  const calls = []; let tot = { cycles: 0, accepts: 0, capHit: false, eps_end: null, s: omega() };
  for (let r = 0; r < P.wpRepeat; r++) {
    const before = omega();
    const wp = withPerturbations(rng, P.wpEps1, P.wpEps2, P.factor, P.Na, onImprove);
    calls.push({ call: r, omega_before: before, omega_after: wp.s, cycles: wp.cycles, accepts: wp.accepts, cap_hit: wp.capHit });
    tot.cycles += wp.cycles; tot.accepts += wp.accepts; tot.capHit = tot.capHit || wp.capHit; tot.eps_end = wp.eps_end; tot.s = wp.s;
    if (!(wp.s > before)) break;
  }
  tot.calls = calls;
  return tot;
}

// ---------------- unit-scale export, residuals, dilation repair (own implementation) ----------------
const CORNERS = [[-0.5, -0.5], [0.5, -0.5], [0.5, 0.5], [-0.5, 0.5]];
function unitConfig(size) { // centres /size, L = 1/size, angles as is
  const z = new Float64Array(3 * n);
  for (let i = 0; i < n; i++) { z[3 * i] = X[i] / size; z[3 * i + 1] = Y[i] / size; z[3 * i + 2] = T[i]; }
  return { z, L: 1 / size };
}
function residualsUnit(z, L) {
  const V = [];
  let wall = Infinity;
  for (let i = 0; i < n; i++) {
    const c = Math.cos(z[3 * i + 2]), s = Math.sin(z[3 * i + 2]);
    const vs = CORNERS.map(([a, b]) => [z[3 * i] + c * a - s * b, z[3 * i + 1] + s * a + c * b]);
    for (const [vx, vy] of vs) { const m = Math.min(vx, vy, L - vx, L - vy); if (m < wall) wall = m; }
    V.push({ vs, ax: [[c, s], [-s, c]] });
  }
  let pair = Infinity, worst = null;
  for (let i = 0; i < n; i++) for (let j = i + 1; j < n; j++) {
    let g = -Infinity;
    for (const ax of [V[i].ax[0], V[i].ax[1], V[j].ax[0], V[j].ax[1]]) {
      let minA = Infinity, maxA = -Infinity, minB = Infinity, maxB = -Infinity;
      for (const [vx, vy] of V[i].vs) { const p = ax[0] * vx + ax[1] * vy; if (p < minA) minA = p; if (p > maxA) maxA = p; }
      for (const [vx, vy] of V[j].vs) { const p = ax[0] * vx + ax[1] * vy; if (p < minB) minB = p; if (p > maxB) maxB = p; }
      const gg = Math.max(minB - maxA, minA - maxB); if (gg > g) g = gg;
    }
    if (g < pair) { pair = g; worst = [i, j]; }
  }
  return { wall, pair, worstPair: worst };
}
function dilate(z, L) { // centres and L scaled by k >= 1: gap' >= k gap + (k-1), wall' >= k m + (k-1)/2
  const r = residualsUnit(z, L); const MU = P.MU;
  const k = Math.max(1, (1 + MU) / (1 + Math.min(r.pair, MU)), (0.5 + MU) / (0.5 + Math.min(r.wall, MU)));
  const w = new Float64Array(z); for (let i = 0; i < n; i++) { w[3 * i] *= k; w[3 * i + 1] *= k; }
  return { z: w, L: L * k, k, res_before: r, res_after: residualsUnit(w, L * k) };
}
function wrapAngle(t) { const q = Math.PI / 2; return t - q * Math.floor((t + Math.PI / 4) / q); }
function exportCfg(z, L) {
  const sq = []; for (let i = 0; i < n; i++) sq.push({ x: z[3 * i].toPrecision(17), y: z[3 * i + 1].toPrecision(17), theta: wrapAngle(z[3 * i + 2]).toPrecision(17) });
  return { L: L.toPrecision(17), squares: sq };
}
function rawCfg(size) { // container [0,1]^2, common side `size` (numeric original, all digits)
  const sq = []; for (let i = 0; i < n; i++) sq.push({ x: X[i].toPrecision(17), y: Y[i].toPrecision(17), theta: T[i].toPrecision(17) });
  return { container: 1, side: size.toPrecision(17), squares: sq };
}

// ---------------- retention (n = 17 only) ----------------
let RET = null; // { frozenPath, nearPath, batch, runnerSha, meta }
function classify(Lraw, Lrep, resRep) {
  const Lmin = Math.min(Lraw, Lrep);
  if (Lmin < U_FLOAT) return 'FROZEN';
  if ((Lmin >= U_FLOAT && Lmin <= U_FLOAT + NEAR_BAND) || (resRep.wall < 0 && resRep.wall > -1e-9) || (resRep.pair < 0 && resRep.pair > -1e-9)) return 'NEAR_U';
  return null;
}
function retainCheck(ctx, size, where) {
  if (!RET || n !== 17) return null;
  const u = unitConfig(size); const d = dilate(u.z, u.L);
  const cls = classify(u.L, d.L, d.res_after);
  if (!cls) return null;
  const rec = { class: cls, where, batch: RET.batch, algo: ALGO_VERSION, runner_sha256: RET.runnerSha, source_commit: RET.sourceCommit,
    seed: ctx.seed, family: ctx.family, start: ctx.k, rng_state_at_start: ctx.rngState0, counters: Object.assign({}, CNT),
    L_raw: u.L, L_raw_str: u.L.toPrecision(17), L_raw_minus_Ufloat: u.L - U_FLOAT, res_raw_unit: d.res_before,
    L_repaired: d.L, dilation_k: d.k, res_repaired: d.res_after, raw_container1: rawCfg(size), config_unit_repaired: exportCfg(d.z, d.L) };
  fs.appendFileSync(cls === 'FROZEN' ? RET.frozenPath : RET.nearPath, JSON.stringify(rec) + '\n');
  if (cls === 'FROZEN') console.log('*** FROZEN: apparent improvement L=' + u.L.toPrecision(17) + ' start ' + ctx.k);
  return cls;
}

// ---------------- stage 2 (protocol 'wp'): WithPerturbations on a stored billiard output ----------------
function runWPFromRecord(src, wpSeed, rank) {
  const rng = makeRng(wpSeed, rank);
  const sq = src.raw_container1.squares;
  for (let i = 0; i < n; i++) setSquare(i, +sq[i].x, +sq[i].y, +sq[i].theta);
  for (const key of Object.keys(CNT)) CNT[key] = 0;
  const ctx = { seed: 'wp' + wpSeed + '/src' + src.seed, family: src.family, k: src.start, rngState0: rng.state() };
  const t0 = Date.now(); const w0 = omega(); const retained = [];
  const wp = withPerturbationsRepeated(rng, (c0, cyc) => { const r = retainCheck(ctx, c0, 'wp_improvement_cycle_' + cyc); if (r) retained.push(r); });
  const sFinal = omega();
  const u = unitConfig(sFinal); const d = dilate(u.z, u.L);
  const rf = retainCheck(ctx, sFinal, 'final'); if (rf) retained.push(rf);
  return { stage: 'wp', rank, wp_seed: wpSeed, src_seed: src.seed, src_family: src.family, start: src.start, n, rng_state_at_start: ctx.rngState0, rng_state_at_end: rng.state(),
    L_billiard: src.L_billiard, src_L_final_raw: src.L_final_raw, L_start_wp: 1 / w0, wp: { cycles: wp.cycles, accepts: wp.accepts, cap_hit: wp.capHit, eps_end: wp.eps_end, calls: wp.calls },
    counters: Object.assign({}, CNT), ms: Date.now() - t0, src_ms: src.ms,
    L_final_raw: u.L, L_final_raw_str: u.L.toPrecision(17), res_raw_unit: d.res_before,
    L_repaired: d.L, dilation_k: d.k, res_repaired: d.res_after, retained, raw_container1: rawCfg(sFinal), config: exportCfg(d.z, d.L) };
}

// ---------------- one start ----------------
function initFromZ(z, Lz) { for (let i = 0; i < n; i++) setSquare(i, z[3 * i] / Lz, z[3 * i + 1] / Lz, z[3 * i + 2]); }
function runStart(seed, family, k, L0) {
  const rng = makeRng(seed, k);
  let meta = {};
  if (family === 'uniform') initFromZ(startUniform(rng, L0, n), L0);
  else if (family === 'grid') { const g = startGrid(rng, L0, n); meta.dims = g.dims; initFromZ(g.z, L0); }
  else if (family === 'insert') initFromZ(startInsert(rng, L0, n), L0);
  else if (family === 'gr') { for (let i = 0; i < n; i++) setSquare(i, rng.u(), rng.u(), rng.u() * Math.PI / 2); }
  else throw new Error('unknown family ' + family);
  for (const key of Object.keys(CNT)) CNT[key] = 0;
  const ctx = { seed, family, k, rngState0: rng.state() };
  const t0 = Date.now();
  const w0 = omega();
  const retained = [];
  const b = billiard(rng, P.bEps1, P.bEps2, P.Na);
  const rb = retainCheck(ctx, b.s, 'after_billiard'); if (rb) retained.push(rb);
  const L_billiard = 1 / b.s;
  let wp = null;
  if (P.protocol === 'full') {
    wp = withPerturbationsRepeated(rng, (c0, cyc) => { const r = retainCheck(ctx, c0, 'wp_improvement_cycle_' + cyc); if (r) retained.push(r); });
  }
  const sFinal = omega(); // == wp.s (restored C0) or b.s
  const u = unitConfig(sFinal); const d = dilate(u.z, u.L);
  const rf = retainCheck(ctx, sFinal, 'final'); if (rf) retained.push(rf);
  return { start: k, seed, family, n, meta, rng_state_at_start: ctx.rngState0, rng_state_at_end: rng.state(),
    omega0: w0, L_start: 1 / w0, L_billiard, billiard_calls: b.calls, billiard_eps_end: b.eps_end,
    wp: wp ? { cycles: wp.cycles, accepts: wp.accepts, cap_hit: wp.capHit, eps_end: wp.eps_end, calls: wp.calls } : null,
    counters: Object.assign({}, CNT), ms: Date.now() - t0,
    L_final_raw: u.L, L_final_raw_str: u.L.toPrecision(17), res_raw_unit: d.res_before,
    L_repaired: d.L, dilation_k: d.k, res_repaired: d.res_after,
    retained, raw_container1: rawCfg(sFinal), config: exportCfg(d.z, d.L) };
}

// ---------------- negative control of the retention path ----------------
function negativeControl(out) {
  // synthetic record: 17 axis-parallel squares on a 4-column grid with common side 1/target. It is NOT a packing
  // (the fifth row overflows the container: wall residual about -0.07 in unit scale); only the side
  // classification of the retention path is exercised, as CONSTRUCTION_RULES_v2 section 1 requires.
  fs.mkdirSync(out, { recursive: true });
  const res = [];
  for (const [name, target] of [['U_minus_1e-12', U_FLOAT - 1e-12], ['U_plus_5e-7', U_FLOAT + 5e-7], ['U_plus_2e-6_not_retained', U_FLOAT + 2e-6]]) {
    alloc(17);
    const size = 1 / target;
    for (let i = 0; i < 17; i++) setSquare(i, size * (0.5 + (i % 4)), size * (0.5 + Math.floor(i / 4)), 0);
    const fz = path.join(out, 'FROZEN_negative_control.jsonl'), nu = path.join(out, 'NEAR_U_negative_control.jsonl');
    RET = { frozenPath: fz, nearPath: nu, batch: 'NEGATIVE_CONTROL', runnerSha: sha256File(__filename), sourceCommit: 'n/a' };
    const cls = retainCheck({ seed: 0, family: 'synthetic', k: name, rngState0: null }, size, 'negative_control');
    res.push({ name, target_float_side: target, L_raw: 1 / size, class: cls });
  }
  const ok = res[0].class === 'FROZEN' && res[1].class === 'NEAR_U' && res[2].class === null;
  const rep = { algo: ALGO_VERSION, runner_sha256: sha256File(__filename), U_FLOAT, NEAR_BAND, results: res, pass: ok };
  fs.writeFileSync(path.join(out, 'negative_control_result.json'), JSON.stringify(rep, null, 1) + '\n');
  console.log(JSON.stringify(rep));
}

function sha256File(p) { return require('crypto').createHash('sha256').update(fs.readFileSync(p)).digest('hex'); }
function parseArgs() {
  const a = process.argv.slice(2), o = {};
  for (let k = 0; k < a.length; k++) { if (a[k].startsWith('--')) { const key = a[k].slice(2); if (k + 1 < a.length && !a[k + 1].startsWith('--')) { o[key] = a[k + 1]; k++; } else o[key] = true; } }
  return o;
}
function main() {
  const A = parseArgs();
  if (A['negative-control']) { negativeControl(A.out || 'control_run/negctl'); return; }
  alloc(parseInt(A.n || '17'));
  const seed = parseInt(A.seed || '1'), family = A.family || 'uniform', starts = parseInt(A.starts || '1'), first = parseInt(A.first || '0');
  const L0 = parseFloat(A.L0 || '4.90');
  for (const key of ['Na', 'maxRW', 'maxWP', 'wpRepeat']) if (A[key]) P[key] = parseInt(A[key]);
  if (A.sortKey) { if (!['L_billiard', 'L_final_raw'].includes(A.sortKey)) throw new Error('bad sortKey'); P.sortKey = A.sortKey; }
  for (const key of ['bEps1', 'bEps2', 'wpEps1', 'wpEps2', 'factor', 'posScale', 'MU']) if (A[key]) P[key] = parseFloat(A[key]);
  if (A.protocol) P.protocol = A.protocol;
  const out = A.out || null; const batch = A.batch || 'adhoc';
  if (out) fs.mkdirSync(out, { recursive: true });
  const runnerSha = sha256File(__filename);
  if (out && n === 17) {
    const root = A.retainRoot || '.';
    fs.mkdirSync(path.join(root, 'FROZEN'), { recursive: true }); fs.mkdirSync(path.join(root, 'NEAR_U'), { recursive: true });
    const tag = P.protocol === 'wp' ? batch + '_wp_s' + (A.wpSeed || '1') + '_r' + (A.rankFirst || '0') : batch + '_n' + n + '_' + family + '_s' + seed + '_f' + first;
    RET = { frozenPath: path.join(root, 'FROZEN', tag + '.jsonl'), nearPath: path.join(root, 'NEAR_U', tag + '.jsonl'), batch, runnerSha, sourceCommit: A.sourceCommit || 'unknown' };
  }
  const logPath = out ? path.join(out, 'starts.jsonl') : null;
  const t0 = Date.now(); const Ls = [];
  if (P.protocol === 'wp') { // stage 2: --from F1,F2,... --topK K --wpSeed S  (sources sorted by L_billiard, ties by file order)
    const files = String(A.from).split(','); const srcs = []; const hashes = {};
    for (const f of files) { hashes[f] = sha256File(f); for (const l of fs.readFileSync(f, 'utf8').split('\n')) if (l.trim()) srcs.push(JSON.parse(l)); }
    const order = srcs.map((r, idx) => [r[P.sortKey], idx]).sort((a, b) => a[0] - b[0] || a[1] - b[1]).map(x => x[1]);
    const K = Math.min(parseInt(A.topK || '10'), srcs.length), wpSeed = parseInt(A.wpSeed || '1');
    const rFirst = parseInt(A.rankFirst || '0'), rLast = Math.min(K, parseInt(A.rankLast || String(K)));
    if (out) fs.writeFileSync(path.join(out, 'stage2_sources.json'), JSON.stringify({ files: hashes, topK: K, wpSeed, rankFirst: rFirst, rankLast: rLast, sortKey: P.sortKey, selected: order.slice(0, K).map(i => ({ seed: srcs[i].seed, src_seed: srcs[i].src_seed, family: srcs[i].family, start: srcs[i].start, rank_in_source: srcs[i].rank, L_billiard: srcs[i].L_billiard, L_final_raw: srcs[i].L_final_raw })) }, null, 1) + '\n');
    for (let rank = rFirst; rank < rLast; rank++) {
      const rec = runWPFromRecord(srcs[order[rank]], wpSeed, rank);
      Ls.push(rec.L_repaired);
      if (logPath) fs.appendFileSync(logPath, JSON.stringify(rec) + '\n');
      if (!A.quiet) console.log(`rank ${rank} src ${rec.src_family}/${rec.src_seed}/${rec.start} L_billiard=${rec.L_billiard.toFixed(9)} L_final=${rec.L_final_raw.toPrecision(16)} wp=${rec.wp.cycles}/${rec.wp.accepts}${rec.wp.cap_hit ? 'CAP' : ''} ms=${rec.ms}`);
    }
    const summary = { algo: ALGO_VERSION, runner_sha256: runnerSha, n, protocol: 'wp', params: P, wall_seconds: (Date.now() - t0) / 1000, termination: 'ranks_exhausted', sorted_L_repaired: Ls.slice().sort((a, b) => a - b) };
    if (out) fs.writeFileSync(path.join(out, 'summary.json'), JSON.stringify(summary, null, 1) + '\n');
    console.log(JSON.stringify({ n, protocol: 'wp', done: Ls.length, best: summary.sorted_L_repaired[0], secs: summary.wall_seconds }));
    return;
  }
  for (let k = first; k < first + starts; k++) {
    const rec = runStart(seed, family, k, L0);
    Ls.push(rec.L_repaired);
    if (logPath) fs.appendFileSync(logPath, JSON.stringify(rec) + '\n');
    if (!A.quiet) console.log(`start ${k} L_billiard=${rec.L_billiard.toFixed(9)} L_final=${rec.L_final_raw.toPrecision(16)} rw=${rec.counters.rw_calls} wp=${rec.wp ? rec.wp.cycles + '/' + rec.wp.accepts + (rec.wp.cap_hit ? 'CAP' : '') : '-'} capRW=${rec.counters.rw_cap_hits} ms=${rec.ms}`);
  }
  const summary = { algo: ALGO_VERSION, runner_sha256: runnerSha, n, seed, family, first, starts, L0, params: P, wall_seconds: (Date.now() - t0) / 1000,
    termination: 'starts_exhausted (deterministic per-start budgets)', sorted_L_repaired: Ls.slice().sort((a, b) => a - b) };
  if (out) fs.writeFileSync(path.join(out, 'summary.json'), JSON.stringify(summary, null, 1) + '\n');
  console.log(JSON.stringify({ n, seed, family, starts, best: summary.sorted_L_repaired[0], secs: summary.wall_seconds }));
}
if (require.main === module) main();
module.exports = { makeRng, startUniform, startGrid, startInsert, residualsUnit, dilate, U_FLOAT };
