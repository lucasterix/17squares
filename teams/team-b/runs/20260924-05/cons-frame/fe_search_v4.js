'use strict';
// cons-frame FE runner, version fe_search_v4 (DISCOVERY, floats only; nothing here is a certificate).
// v4 = v3 with the RETENTION REPAIR of queue B-20260923-004 rev 8 (non-author check of run 20260924-05, N2/N3); the
// search itself is unchanged and --compat v1|v2|v3 reproduces the search trajectory of fe_search_v1/v2/v3 exactly
// (v1: no core band, v1 angle draws incl. the 25% zero re-angle; v2: lower band only, upper angle limit pi/4; v3 = default);
// checked bit-identical on single recorded starts of each version by tools/replay_regress_v1.py (a replay check, not a
// proof for every start).
//  * retention is MANDATORY on every path (search, pilot, --fixedTest, --retentionControl): --retainBase, default
//    <out>/retained; without --out and --retainBase the runner refuses to start.
//  * lib/retain_v2.js replaces lib/retain_v1.js: each start passes its whole stage lineage
//    mbh_end (search end state) -> numeric (polished; the RAW numeric original BEFORE repair/dilation) -> repaired
//    (dilated) -> slp; every stage is classified, and a retained record holds the raw numeric original ALONGSIDE the
//    repaired/dilated export (17 significant digits, exact binary64 round trip, theta not wrapped).
//  * every start record in starts.jsonl also logs the raw numeric original (config_numeric_raw), retained or not.
//  * the per-start post-search pipeline is the function finishStart(); main() and the --retentionControl mode (synthetic
//    injections, CONSTRUCTION_RULES_v2 negative controls) both call it, so the control exercises the runner's call site.
// v3 header follows.
// cons-frame FE runner, version fe_search_v3 (DISCOVERY, floats only; nothing here is a certificate).
// v3 = v2 + an UPPER core band --coreBandMax (deg, default 45): penalty max(0, fold - bandMax)^2 per core square, and new
// core angles drawn from +-[band, bandMax]. Used only for the pre-registered mid-angle strata (band [10, 34] deg).
// v2 (after pilot 0 of v1, where 50/50 E1-vector starts ended in the 4.7071 structure with AXIS core squares):
// LARGE-ANGLE CORE BAND (labelled restriction of the search, not an exclusion): every core square is kept at folded tilt
// >= --coreBand degrees (default 20) by the penalty sum_core max(0, band - fold(theta))^2 added to the verbatim kernel
// energy; new core angles are drawn from +-[band, 45] deg (never 0). Everything else as v1.
//
// Frame-core search. "Lemma FE" (LEMMA_FE.tex) is used as a SEARCH DEVICE only: a stratum fixes the frame count
// vector (non-corner frame squares per wall m_B, m_R, m_T, m_L and the set of occupied corners); frame squares are
// exactly axis-parallel and wall-flush during the search (one free coordinate along the wall; corner squares fixed);
// the k = 17 - f core squares are free (x, y, theta). Every output is the FULL 17-square configuration; admission is
// decided later, exactly, on that configuration only (tools/exact_admit_v1.py + master verifier).
//
// Energy: the VERBATIM cons-free kernel (energy() exported by comparator/cons_free_search.js, sha256 bd7db178...,
// = 1908b1a cons-free) at fixed L; the gradient is projected onto the free coordinates (mask). E = 0 iff the 17
// ACTUAL unit squares form an admissible packing (no shrinking, no relaxation).
// Continuation in L and monotonic basin hopping follow cons-free solveStart 'cont' mode with the B1 parameters
// (L0 4.90, delta0 0.03, deltaMin 2e-5, mbh 40/12, maxMin 1500, maxIter 3000, etol 1e-20); code adapted from
// cons_free_search.js @1908b1a (Team B), with the frame constraint added.
// Moves (core-only versions of the cons-free v1 moves, plus two frame moves):
//   reinsert (worst core square 70% / random core square 30%, largest hole, fresh angle), swap two core squares,
//   re-angle 1-2 core squares, jiggle (core squares and frame along-wall coordinates),
//   REFRAME (Lemma-FE device: all non-corner frame squares re-placed by the greedy of Lemma FE around the current core,
//   leftmost or rightmost per wall at random; walls where the greedy fails are spread evenly), SLIDE (one frame square
//   to a random position on its wall).
// Evaluation accounting: every call of the energy = 1 evaluation (as cons-free); every REFRAME = 1 overhead evaluation
// (fe_overhead); in-run SLP (verbatim comparator/slp_polish.js, 300 iterations, below --slpBelow) is counted separately
// in slp_calls / slp_ms and converted to evaluation equivalents by the calibration record.
// Retention (CONSTRUCTION_RULES_v2): v4 uses lib/retain_v2.js on the full stage lineage of every start (see above;
// v1-v3 applied lib/retain_v1.js to the repaired and SLP outputs only, and only when --retainBase was given).
//
// usage: node fe_search_v4.js --stratum 2,1,1,2/1111 --family feu|fei --seed S --starts N [--first K] --out DIR
//        [--L0 4.90] [--slpBelow 4.70] [--retainBase DIR (default OUT/retained)] [--tag NAME] [--compat v1|v2|v3]
//        node fe_search_v4.js --retentionControl INJECTIONS.json --out DIR   (synthetic retention controls via finishStart)
//   stratum: non-corner frame counts per wall in the order B,R,T,L, then corner occupation flags LB,BR,RT,TL.
//        node fe_search_v4.js --fixedTest CONFIG.json --L X --stratum S --order JSON --retainBase DIR
//            (numerical control: masked L-BFGS only at side X; start and end states go through retain_v2)

const fs = require('fs');
const path = require('path');
const CF = require('./comparator/cons_free_search.js');
const { polishSLP, residuals: slpResiduals } = require('./comparator/slp_polish.js');
const RET = require('./lib/retain_v2.js');

const N = 17, NV = 3 * N;
const VERSION = 'fe_search_v4';
let COMPAT = 'v3';
const WALLS = ['B', 'R', 'T', 'L'];
const CORNERS = ['LB', 'BR', 'RT', 'TL'];

// ---------------- stratum and frame bookkeeping ----------------
function parseStratum(s) {
  const [a, b] = s.split('/');
  const m = a.split(',').map(x => parseInt(x));
  const c = b.split('').map(x => x === '1');
  const spec = { m: { B: m[0], R: m[1], T: m[2], L: m[3] }, corner: { LB: c[0], BR: c[1], RT: c[2], TL: c[3] }, str: s };
  spec.f = m.reduce((p, q) => p + q, 0) + c.filter(Boolean).length;
  spec.k = N - spec.f;
  return spec;
}
// square roles: indices 0..k-1 core; then corner squares; then wall squares
function buildRoles(spec) {
  const roles = [];
  for (let i = 0; i < spec.k; i++) roles.push({ type: 'core' });
  for (const cn of CORNERS) if (spec.corner[cn]) roles.push({ type: 'corner', cn });
  for (const w of WALLS) for (let j = 0; j < spec.m[w]; j++) roles.push({ type: 'wall', w });
  if (roles.length !== N) throw new Error('stratum does not give 17 squares');
  return roles;
}
function makeMask(roles) {
  const M = new Float64Array(NV);
  roles.forEach((r, i) => {
    if (r.type === 'core') { M[3 * i] = 1; M[3 * i + 1] = 1; M[3 * i + 2] = 1; }
    else if (r.type === 'wall') { if (r.w === 'B' || r.w === 'T') M[3 * i] = 1; else M[3 * i + 1] = 1; }
  });
  return M;
}
function snap(z, L, roles) { // enforce exact frame constraints (flush, axis) at side L
  roles.forEach((r, i) => {
    if (r.type === 'core') return;
    z[3 * i + 2] = 0;
    if (r.type === 'corner') {
      z[3 * i] = (r.cn === 'LB' || r.cn === 'TL') ? 0.5 : L - 0.5;
      z[3 * i + 1] = (r.cn === 'LB' || r.cn === 'BR') ? 0.5 : L - 0.5;
    } else if (r.w === 'B') z[3 * i + 1] = 0.5;
    else if (r.w === 'T') z[3 * i + 1] = L - 0.5;
    else if (r.w === 'L') z[3 * i] = 0.5;
    else z[3 * i] = L - 0.5;
  });
}
// wall-local coordinate u (along the wall, in the direction of the global axis: x for B/T, y for L/R)
function wallRange(spec, w, L) { // allowed range for the LOWER end a of a non-corner square [a, a+1] (global axis)
  // B: corners LB (low x) and BR (high x); T: TL (low x), RT (high x); L: LB (low y), TL (high y); R: BR (low y), RT (high y)
  const lowC = { B: 'LB', T: 'TL', L: 'LB', R: 'BR' }[w], highC = { B: 'BR', T: 'RT', L: 'TL', R: 'RT' }[w];
  return [spec.corner[lowC] ? 1 : 0, spec.corner[highC] ? L - 2 : L - 1];
}

// ---------------- geometry helpers (floats) ----------------
function vertsOf(z, i) {
  const x = z[3 * i], y = z[3 * i + 1], c = Math.cos(z[3 * i + 2]), s = Math.sin(z[3 * i + 2]);
  return [[x - 0.5 * c + 0.5 * s, y - 0.5 * s - 0.5 * c], [x + 0.5 * c + 0.5 * s, y + 0.5 * s - 0.5 * c], [x + 0.5 * c - 0.5 * s, y + 0.5 * s + 0.5 * c], [x - 0.5 * c - 0.5 * s, y - 0.5 * s + 0.5 * c]];
}
// intrusion of square i into the open depth-1 strip of wall w, as an interval of the GLOBAL along-wall coordinate
function intrusion(z, i, w, L) {
  const P = vertsOf(z, i).map(([x, y]) => w === 'B' ? [x, y] : w === 'T' ? [x, L - y] : w === 'L' ? [y, x] : [y, L - x]); // [u, depth]
  let vmin = Infinity, vmax = -Infinity; for (const p of P) { vmin = Math.min(vmin, p[1]); vmax = Math.max(vmax, p[1]); }
  if (!(vmin < 1 - 1e-12 && vmax > 1e-12)) return null;
  const clip = (Q, lev, upper) => { const out = []; for (let k = 0; k < Q.length; k++) { const a = Q[k], b = Q[(k + 1) % Q.length];
    const ia = upper ? a[1] <= lev : a[1] >= lev, ib = upper ? b[1] <= lev : b[1] >= lev; if (ia) out.push(a);
    if (ia !== ib) { const t = (lev - a[1]) / (b[1] - a[1]); out.push([a[0] + t * (b[0] - a[0]), lev]); } } return out; };
  const Q = clip(clip(P, 1, true), 0, false); if (!Q.length) return null;
  let lo = Infinity, hi = -Infinity; for (const q of Q) { lo = Math.min(lo, q[0]); hi = Math.max(hi, q[0]); }
  return hi - lo > 1e-12 ? [lo, hi] : null;
}
function freeSegs(ints, s, e) { // closed set of a in [s, e] with (a, a+1) disjoint from every open (lo, hi)
  let segs = e >= s ? [[s, e]] : [];
  for (const [lo, hi] of ints) { const a0 = lo - 1, a1 = hi; const nw = [];
    for (const [p, q] of segs) { if (a1 <= p || a0 >= q) { nw.push([p, q]); continue; } if (p <= a0) nw.push([p, a0]); if (a1 <= q) nw.push([a1, q]); }
    segs = nw; }
  return segs.sort((a, b) => a[0] - b[0]);
}
function greedy(segs, n, fromRight) { // leftmost (or rightmost) greedy placement of n unit intervals; null if impossible
  const out = [];
  if (!fromRight) { let cur = -Infinity; for (let t = 0; t < n; t++) { let ok = false; for (const [p, q] of segs) { const a = Math.max(p, cur); if (a <= q) { out.push(a); cur = a + 1; ok = true; break; } } if (!ok) return null; } return out; }
  let cur = Infinity; for (let t = 0; t < n; t++) { let ok = false; for (let k = segs.length - 1; k >= 0; k--) { const [p, q] = segs[k]; const a = Math.min(q, cur); if (a >= p) { out.push(a); cur = a - 1; ok = true; break; } } if (!ok) return null; }
  return out.reverse();
}
let FE_OVERHEAD = 0;
function reframe(z, L, roles, spec, rng) { // Lemma-FE device (floats): re-place the non-corner frame squares
  FE_OVERHEAD++;
  const core = []; roles.forEach((r, i) => { if (r.type === 'core') core.push(i); });
  let ok = true;
  for (const w of WALLS) {
    const idx = []; roles.forEach((r, i) => { if (r.type === 'wall' && r.w === w) idx.push(i); });
    if (!idx.length) continue;
    const ints = []; for (const i of core) { const I = intrusion(z, i, w, L); if (I) ints.push(I); }
    const [s, e] = wallRange(spec, w, L);
    let pos = greedy(freeSegs(ints, s, e), idx.length, rng.u() < 0.5);
    if (!pos) { ok = false; const n = idx.length; pos = []; for (let t = 0; t < n; t++) pos.push(s + (e - s) * (n === 1 ? rng.u() : t / (n - 1))); }
    idx.forEach((i, t) => { if (w === 'B' || w === 'T') z[3 * i] = pos[t] + 0.5; else z[3 * i + 1] = pos[t] + 0.5; });
  }
  snap(z, L, roles);
  return ok;
}
function sqDist(px, py, z, i) {
  const c = Math.cos(z[3 * i + 2]), s = Math.sin(z[3 * i + 2]);
  const dx = px - z[3 * i], dy = py - z[3 * i + 1];
  const qx = Math.abs(c * dx + s * dy), qy = Math.abs(-s * dx + c * dy);
  const ex = qx - 0.5, ey = qy - 0.5;
  if (ex <= 0 && ey <= 0) return Math.max(ex, ey);
  const ax = Math.max(ex, 0), ay = Math.max(ey, 0); return Math.sqrt(ax * ax + ay * ay);
}
function largestHole(z, L, skip, rng) { // skip: Set of indices ignored
  const GN = 36; let best = -Infinity, bx = L / 2, by = L / 2;
  for (let a = 0; a < GN; a++) for (let b = 0; b < GN; b++) {
    const px = (a + rng.u()) * L / GN, py = (b + rng.u()) * L / GN;
    let cl = Math.min(px, py, L - px, L - py);
    for (let i = 0; i < N && cl > best; i++) { if (skip.has(i)) continue; const d = sqDist(px, py, z, i); if (d < cl) cl = d; }
    if (cl > best) { best = cl; bx = px; by = py; }
  }
  return [bx, by, best];
}
function pairOverlapSum(z, L, roles) { // per-square violation (heuristic for the 'worst square' choice only)
  const V = []; for (let i = 0; i < N; i++) V.push(vertsOf(z, i));
  const S = new Float64Array(N);
  for (let i = 0; i < N; i++) { for (const [x, y] of V[i]) S[i] += Math.max(0, -x) + Math.max(0, x - L) + Math.max(0, -y) + Math.max(0, y - L); }
  for (let i = 0; i < N; i++) for (let j = i + 1; j < N; j++) {
    const dx = z[3 * j] - z[3 * i], dy = z[3 * j + 1] - z[3 * i + 1]; if (dx * dx + dy * dy >= 2) continue;
    let best = Infinity;
    for (const k of [i, j]) { const c = Math.cos(z[3 * k + 2]), s = Math.sin(z[3 * k + 2]);
      for (const [nx, ny] of [[c, s], [-s, c]]) { let a0 = Infinity, a1 = -Infinity, b0 = Infinity, b1 = -Infinity;
        for (const [x, y] of V[i]) { const p = nx * x + ny * y; a0 = Math.min(a0, p); a1 = Math.max(a1, p); }
        for (const [x, y] of V[j]) { const p = nx * x + ny * y; b0 = Math.min(b0, p); b1 = Math.max(b1, p); }
        best = Math.min(best, Math.min(a1 - b0, b1 - a0)); } }
    if (best > 0) { S[i] += best; S[j] += best; }
  }
  return S;
}

// ---------------- masked L-BFGS (adapted from cons-free lbfgs @1908b1a; mask added) ----------------
const M = 8;
const Sm = [], Ym = [], RHO = new Float64Array(M), ALPHA = new Float64Array(M);
for (let k = 0; k < M; k++) { Sm.push(new Float64Array(NV)); Ym.push(new Float64Array(NV)); }
const G = new Float64Array(NV), G2 = new Float64Array(NV), D = new Float64Array(NV), Z2 = new Float64Array(NV);
let EVALS = 0, MASK = null, BAND = 20 * Math.PI / 180, BANDMAX = Math.PI / 4, COREIDX = [];
const QP = Math.PI / 2;
function energyM(z, L, g) {
  let E = CF.energy(z, L, g); EVALS++;
  if (COMPAT !== 'v1') {
    for (const i of COREIDX) { // large-angle core band penalty (v2: lower bound only; v3: lower and upper bound)
      const t = z[3 * i + 2], d = t - QP * Math.round(t / QP), f = Math.abs(d);
      if (f < BAND) { const p = BAND - f; E += p * p; if (g) g[3 * i + 2] += -2 * p * (d >= 0 ? 1 : -1); }
      else if (COMPAT === 'v3' && f > BANDMAX) { const p = f - BANDMAX; E += p * p; if (g) g[3 * i + 2] += 2 * p * (d >= 0 ? 1 : -1); }
    }
  }
  if (g) for (let k = 0; k < NV; k++) g[k] *= MASK[k];
  return E;
}
function bandAngle(rng) { return (rng.u() < 0.5 ? -1 : 1) * rng.range(BAND, COMPAT === 'v2' ? Math.PI / 4 : BANDMAX); }
function newAngle(rng) { return COMPAT === 'v1' ? rng.range(-Math.PI / 4, Math.PI / 4) : bandAngle(rng); } // start / reinsert draws
function reAngle(rng) { return COMPAT === 'v1' ? (rng.u() < 0.25 ? 0 : rng.range(-Math.PI / 4, Math.PI / 4)) : bandAngle(rng); } // re-angle move
function lbfgs(z, L, maxIter, Etol) {
  let E = energyM(z, L, G);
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
      En = energyM(Z2, L, G2);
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

// ---------------- starts (E1-independent) ----------------
function startFEU(rng, L, roles, spec) { // core uniform in the container, random angles; frame by the Lemma-FE device
  const z = new Float64Array(NV);
  roles.forEach((r, i) => { if (r.type === 'core') { z[3 * i] = rng.range(0.5, L - 0.5); z[3 * i + 1] = rng.range(0.5, L - 0.5); z[3 * i + 2] = newAngle(rng); } });
  snap(z, L, roles);
  reframe(z, L, roles, spec, rng);
  return z;
}
function startFEI(rng, L, roles, spec) { // frame first (random non-overlapping wall positions), then core by largest-hole insertion
  const z = new Float64Array(NV);
  for (const w of WALLS) {
    const idx = []; roles.forEach((r, i) => { if (r.type === 'wall' && r.w === w) idx.push(i); });
    const n = idx.length; if (!n) continue;
    const [s, e] = wallRange(spec, w, L);
    const room = Math.max(0, e - s - (n - 1));
    const u = []; for (let t = 0; t < n; t++) u.push(rng.u() * room); u.sort((a, b) => a - b);
    idx.forEach((i, t) => { const a = s + u[t] + t; if (w === 'B' || w === 'T') z[3 * i] = a + 0.5; else z[3 * i + 1] = a + 0.5; });
  }
  snap(z, L, roles);
  const skip = new Set(); roles.forEach((r, i) => { if (r.type === 'core') { skip.add(i); z[3 * i] = -100 - 10 * i; z[3 * i + 1] = -100; } });
  roles.forEach((r, i) => {
    if (r.type !== 'core') return;
    const [x, y] = largestHole(z, L, skip, rng);
    z[3 * i] = x; z[3 * i + 1] = y; z[3 * i + 2] = newAngle(rng); skip.delete(i);
  });
  return z;
}

// ---------------- moves ----------------
function perturbFE(z, L, rng, stats, roles, spec) {
  const w = new Float64Array(z);
  const core = []; roles.forEach((r, i) => { if (r.type === 'core') core.push(i); });
  const walls = []; roles.forEach((r, i) => { if (r.type === 'wall') walls.push(i); });
  const r = rng.u();
  if (r < 0.30) {
    const S = pairOverlapSum(w, L, roles);
    let worst = core[0]; for (const i of core) if (S[i] > S[worst]) worst = i;
    if (rng.u() < 0.3) worst = core[rng.int(core.length)];
    const skip = new Set([worst]);
    const [x, y] = largestHole(w, L, skip, rng);
    w[3 * worst] = x; w[3 * worst + 1] = y; w[3 * worst + 2] = newAngle(rng);
    stats.reinsert++;
  } else if (r < 0.45 && core.length >= 2) {
    const ia = rng.int(core.length); let ib = rng.int(core.length - 1); if (ib >= ia) ib++;
    const a = core[ia], b = core[ib];
    const tx = w[3 * a], ty = w[3 * a + 1]; w[3 * a] = w[3 * b]; w[3 * a + 1] = w[3 * b + 1]; w[3 * b] = tx; w[3 * b + 1] = ty;
    stats.swap++;
  } else if (r < 0.60) {
    const k = 1 + rng.int(2);
    for (let t = 0; t < k; t++) { const i = core[rng.int(core.length)]; w[3 * i + 2] = reAngle(rng); }
    stats.reangle++;
  } else if (r < 0.75) {
    const sig = rng.range(0.03, 0.15);
    for (const i of core) { w[3 * i] += sig * rng.normal(); w[3 * i + 1] += sig * rng.normal(); w[3 * i + 2] += 2 * sig * rng.normal(); }
    for (const i of walls) { const ro = roles[i]; if (ro.w === 'B' || ro.w === 'T') w[3 * i] += sig * rng.normal(); else w[3 * i + 1] += sig * rng.normal(); }
    stats.jiggle++;
  } else if (r < 0.90 || !walls.length) {
    reframe(w, L, roles, spec, rng);
    stats.reframe++;
  } else {
    const i = walls[rng.int(walls.length)], ro = roles[i];
    const [s, e] = wallRange(spec, ro.w, L); const a = rng.range(s, e);
    if (ro.w === 'B' || ro.w === 'T') w[3 * i] = a + 0.5; else w[3 * i + 1] = a + 0.5;
    stats.slide++;
  }
  snap(w, L, roles);
  return w;
}

// ---------------- one start: continuation in L + MBH (cons-free 'cont' mode, B1 parameters) ----------------
function solveStart(z0, L0, rng, P, roles, spec) {
  const stats = { reinsert: 0, swap: 0, reangle: 0, jiggle: 0, reframe: 0, slide: 0, minimizations: 0, accepted_moves: 0, feasible_levels: 0 };
  const ETOL = P.etol;
  let z = new Float64Array(z0), L = L0;
  snap(z, L, roles);
  let r = lbfgs(z, L, P.maxIter, ETOL); stats.minimizations++;
  let tries = 0;
  while (r.E > ETOL && tries < 200) {
    const w = perturbFE(z, L, rng, stats, roles, spec); const rw = lbfgs(w, L, P.maxIter, ETOL); stats.minimizations++;
    if (rw.E < r.E) { z = w; r = rw; }
    tries++; if (tries % 20 === 0) { const Ln = L + 0.05; for (let i = 0; i < N; i++) { z[3 * i] *= Ln / L; z[3 * i + 1] *= Ln / L; } L = Ln; snap(z, L, roles); r = lbfgs(z, L, P.maxIter, ETOL); stats.minimizations++; }
  }
  if (r.E > ETOL) return { ok: false, stats };
  let bestZ = new Float64Array(z), bestL = L; stats.feasible_levels++;
  let delta = P.delta0;
  while (delta >= P.deltaMin && stats.minimizations < P.maxMin) {
    const Lt = bestL - delta;
    let w = new Float64Array(bestZ); for (let i = 0; i < N; i++) { w[3 * i] *= Lt / bestL; w[3 * i + 1] *= Lt / bestL; }
    snap(w, Lt, roles);
    let rw = lbfgs(w, Lt, P.maxIter, ETOL); stats.minimizations++;
    let k = 0;
    const K = delta > P.mbhDeltaCut ? P.mbhMoves : P.mbhMovesFine;
    while (rw.E > ETOL && k < K && stats.minimizations < P.maxMin) {
      const w2 = perturbFE(w, Lt, rng, stats, roles, spec); const r2 = lbfgs(w2, Lt, P.maxIter, ETOL); stats.minimizations++;
      if (r2.E < rw.E) { w = w2; rw = r2; stats.accepted_moves++; }
      k++;
    }
    if (rw.E <= ETOL) { bestZ = w; bestL = Lt; stats.feasible_levels++; delta = Math.min(delta * 1.5, P.delta0); }
    else delta *= 0.5;
  }
  return { ok: true, z: bestZ, L: bestL, stats };
}
function polish(z0, L0, P, roles) { // bisection with masked local minimization only
  let bestZ = new Float64Array(z0), bestL = L0, delta = P.deltaMin;
  while (delta > 1e-10) {
    const Lt = bestL - delta;
    const w = new Float64Array(bestZ); for (let i = 0; i < N; i++) { w[3 * i] *= Lt / bestL; w[3 * i + 1] *= Lt / bestL; }
    snap(w, Lt, roles);
    const rw = lbfgs(w, Lt, 20000, P.etolPolish);
    if (rw.E <= P.etolPolish) { bestZ = w; bestL = Lt; } else delta *= 0.5;
  }
  return { z: bestZ, L: bestL };
}
function dilateRepair(z, L, margin) { // as cons-free
  const r = CF.residuals(z, L);
  const k = Math.max(1, (1 + margin) / (1 + Math.min(r.pair, 0)), (0.5 + margin) / (0.5 + Math.min(r.wall, 0)));
  const w = new Float64Array(z); for (let i = 0; i < N; i++) { w[3 * i] *= k; w[3 * i + 1] *= k; }
  return { z: w, L: L * k, k };
}
function wrapAngle(t) { const q = Math.PI / 2; return t - q * Math.floor((t + Math.PI / 4) / q); }
function exportConfig(z, L) {
  const sq = []; for (let i = 0; i < N; i++) sq.push({ x: z[3 * i].toPrecision(17), y: z[3 * i + 1].toPrecision(17), theta: wrapAngle(z[3 * i + 2]).toPrecision(17) });
  return { L: L.toPrecision(17), squares: sq };
}

function parseArgs() {
  const a = process.argv.slice(2), o = {};
  for (let k = 0; k < a.length; k++) { if (a[k].startsWith('--')) { const key = a[k].slice(2); if (k + 1 < a.length && !a[k + 1].startsWith('--')) { o[key] = a[k + 1]; k++; } else o[key] = true; } }
  return o;
}
function retainBaseOf(A) { // retention is mandatory on every path
  const rb = A.retainBase || (A.out ? path.join(A.out, 'retained') : null);
  if (!rb || rb === true) { console.error('fe_search_v4: retention is mandatory: give --retainBase DIR or --out DIR'); process.exit(2); }
  return rb;
}
function setup(A) { // stratum, mask, core band, compat (shared by every path)
  COMPAT = A.compat || 'v3';
  if (!['v1', 'v2', 'v3'].includes(COMPAT)) throw new Error('unknown --compat ' + COMPAT);
  const spec = parseStratum(A.stratum || '2,1,1,2/1111');
  const roles = buildRoles(spec); MASK = makeMask(roles);
  BAND = parseFloat(A.coreBand || '20') * Math.PI / 180; BANDMAX = parseFloat(A.coreBandMax || '45') * Math.PI / 180;
  COREIDX = []; roles.forEach((r, i) => { if (r.type === 'core') COREIDX.push(i); });
  return { spec, roles };
}
function fixedTest(A) { // numerical control: masked minimization at a fixed side from a given configuration
  const retainBase = retainBaseOf(A);
  const d = JSON.parse(fs.readFileSync(A.fixedTest, 'utf8')); const cfg = d.config || d;
  const { spec, roles } = setup(A);
  const order = JSON.parse(A.order); // archive index for each role slot
  const L = parseFloat(A.L), L0 = parseFloat(cfg.L);
  const z = new Float64Array(NV);
  order.forEach((j, i) => { const s = cfg.squares[j]; z[3 * i] = parseFloat(s.x) * L / L0; z[3 * i + 1] = parseFloat(s.y) * L / L0; z[3 * i + 2] = s.theta !== undefined ? parseFloat(s.theta) : Math.atan2(parseFloat(s.sin), parseFloat(s.cos)); });
  snap(z, L, roles);
  const z0 = new Float64Array(z); const r0 = CF.residuals(z0, L);
  const E0 = CF.energy(z, L, null);
  const r = lbfgs(z, L, 20000, 1e-26);
  const res = CF.residuals(z, L);
  const label = (A.tag || 'FIXEDTEST') + '_L' + String(A.L).split('').filter(ch => /[0-9A-Za-z.+-]/.test(ch)).join('');
  const ret = RET.retainLineage(retainBase, label, [
    { stage: 'fixed_test_start', L, wall: r0.wall, pair: r0.pair, z: z0, extra: { E: E0 } },
    { stage: 'fixed_test_end', L, wall: res.wall, pair: res.pair, z, extra: { E: r.E, iters: r.iter } }],
    { runner: 'fe_search_v4.js', version: VERSION, compat: COMPAT, path: 'fixedTest', source: A.fixedTest, stratum: spec.str, note: 'numerical control state, not a search output' });
  console.log(JSON.stringify({ L, E_start: E0, E_end: r.E, iters: r.iter, res, retained: ret }));
}
function exportRaw(z, L) { return RET.rawConfig(z, L); }
// The complete post-search pipeline of one start (polish, raw numeric original, dilation repair, SLP, retention).
// main() and the --retentionControl mode both call this function; `res` is the solveStart result {ok, z, L}.
function finishStart(res, P, roles, ctx, rec) {
  let slpMs = 0, slpCalls = 0;
  let zz = res.z, LL = res.L; rec.L_mbh = LL;
  const stages = [];
  const rm = CF.residuals(zz, LL);
  stages.push({ stage: 'mbh_end', L: LL, wall: rm.wall, pair: rm.pair, z: new Float64Array(zz) });
  if (LL < P.polishBelow) { const p = polish(zz, LL, P, roles); zz = p.z; LL = p.L; rec.polished = true; }
  const rr = CF.residuals(zz, LL);
  stages.push({ stage: 'numeric', L: LL, wall: rr.wall, pair: rr.pair, z: new Float64Array(zz), extra: { polished: !!rec.polished } });
  const rep = dilateRepair(zz, LL, 0);
  const rr2 = CF.residuals(rep.z, rep.L);
  rec.L_numeric = LL; rec.res_numeric = { wall: rr.wall, pair: rr.pair };
  rec.L_repaired = rep.L; rec.dilation_k = rep.k; rec.res_repaired = { wall: rr2.wall, pair: rr2.pair };
  rec.config = exportConfig(rep.z, rep.L);
  rec.config_numeric_raw = exportRaw(zz, LL);
  stages.push({ stage: 'repaired', L: rep.L, wall: rr2.wall, pair: rr2.pair, z: new Float64Array(rep.z), extra: { dilation_k: rep.k, export_config: rec.config } });
  if (rep.L < P.slpBelow) {
    const t1 = Date.now();
    const sp = polishSLP(rep.z, rep.L, { iters: 300 }); slpCalls++;
    slpMs += Date.now() - t1;
    const rs = slpResiduals(sp.z, sp.L);
    rec.L_slp = sp.L; rec.res_slp = rs; rec.slp_accepted = sp.hist.length; rec.config_slp = exportConfig(sp.z, sp.L);
    stages.push({ stage: 'slp', L: sp.L, wall: rs.wall, pair: rs.pair, z: new Float64Array(sp.z), extra: { slp_accepted: sp.hist.length, export_config: rec.config_slp } });
  }
  const meta = Object.assign({ runner: 'fe_search_v4.js', version: VERSION, compat: COMPAT }, ctx.meta);
  const a = RET.retainLineage(ctx.retainBase, ctx.label, stages, meta);
  if (a) rec.retained = a;
  rec.slp_calls = slpCalls; rec.slp_ms = slpMs;
  return rec;
}
function retentionControl(A) { // CONSTRUCTION_RULES_v2 negative controls through the runner's own call site
  const retainBase = retainBaseOf(A);
  const { spec, roles } = setup(A);
  const inj = JSON.parse(fs.readFileSync(A.retentionControl, 'utf8'));
  const out = A.out; fs.mkdirSync(out, { recursive: true });
  const logPath = path.join(out, 'starts.jsonl');
  for (const c of inj.cases) {
    const P = { etol: 1e-20, etolPolish: 1e-24, maxIter: 3000, delta0: 0.03, deltaMin: 2e-5, mbhMoves: 40, mbhMovesFine: 12, mbhDeltaCut: 1e-3, maxMin: 1500,
      polishBelow: c.production ? 4.76 : -Infinity, slpBelow: c.production ? 4.70 : -Infinity };
    const res = { ok: true, z: Float64Array.from(c.z), L: c.L, stats: {} };
    const rec = { version: VERSION, compat: COMPAT, control: true, case: c.id, production_params: !!c.production, stratum: spec.str };
    finishStart(res, P, roles, { retainBase, label: 'CONTROL_' + c.id, meta: { control: true, case: c.id, injection_file: A.retentionControl } }, rec);
    fs.appendFileSync(logPath, JSON.stringify(rec) + '\n');
    console.log('control ' + c.id + ': retained=' + (rec.retained ? rec.retained.cls + ' ' + JSON.stringify(rec.retained.stage_classes) : 'none'));
  }
}
function main() {
  const A = parseArgs();
  if (A.fixedTest) return fixedTest(A);
  if (A.retentionControl) return retentionControl(A);
  const retainBase = retainBaseOf(A);
  const { spec, roles } = setup(A);
  const seed = parseInt(A.seed || '1'), family = A.family || 'feu';
  const starts = parseInt(A.starts || '10'), first = parseInt(A.first || '0');
  const out = A.out || null; const L0 = parseFloat(A.L0 || '4.90');
  const tag = A.tag || 'FE';
  const P = { etol: 1e-20, etolPolish: 1e-24, maxIter: 3000, delta0: 0.03, deltaMin: 2e-5, mbhMoves: 40, mbhMovesFine: 12, mbhDeltaCut: 1e-3, maxMin: parseInt(A.maxMin || '1500'),
    polishBelow: 4.76, slpBelow: parseFloat(A.slpBelow || '4.70') };
  const t0 = Date.now();
  if (out) fs.mkdirSync(out, { recursive: true });
  const logPath = out ? path.join(out, 'starts.jsonl') : null;
  for (let k = first; k < first + starts; k++) {
    const rng = CF.makeRng(seed, k);
    const z = family === 'feu' ? startFEU(rng, L0, roles, spec) : startFEI(rng, L0, roles, spec);
    const ts = Date.now(); EVALS = 0; FE_OVERHEAD = 0;
    const res = solveStart(z, L0, rng, P, roles, spec);
    const rec = { version: VERSION, compat: COMPAT, core_band_deg: COMPAT === 'v1' ? null : BAND * 180 / Math.PI,
      core_band_max_deg: COMPAT === 'v3' ? BANDMAX * 180 / Math.PI : (COMPAT === 'v2' ? 45 : null),
      stratum: spec.str, f: spec.f, k_core: spec.k, start: k, seed, family, ok: res.ok, stats: res.stats };
    rec.slp_calls = 0; rec.slp_ms = 0;
    if (res.ok) {
      const lab = tag + '_' + spec.str.split('').filter(ch => ch !== ',' && ch !== '/').join('') + '_' + family + '_' + seed + '_' + k;
      const meta = { stratum: spec.str, family, seed, start: k, uses_E1_geometry: A.usesE1 || 'count vector only (see campaign record)' };
      finishStart(res, P, roles, { retainBase, label: lab, meta }, rec);
    }
    rec.evals = EVALS; rec.fe_overhead = FE_OVERHEAD; rec.ms = Date.now() - ts;
    if (logPath) fs.appendFileSync(logPath, JSON.stringify(rec) + '\n');
    if (!A.quiet) console.log('start ' + k + ' ok=' + res.ok + ' L=' + (rec.L_slp !== undefined ? rec.L_slp.toFixed(9) : (rec.L_repaired ? rec.L_repaired.toFixed(7) : '-')) + ' evals=' + EVALS + ' ms=' + rec.ms + ' retained=' + (rec.retained ? rec.retained.cls : '-'));
  }
  console.log(JSON.stringify({ done: starts, secs: (Date.now() - t0) / 1000, retainBase }));
}
if (require.main === module) main();
module.exports = { parseStratum, buildRoles, intrusion, freeSegs, greedy, finishStart, setup, VERSION };
