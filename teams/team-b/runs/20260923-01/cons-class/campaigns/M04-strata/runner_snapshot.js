'use strict';
// cons-class: DISCOVERY runner (floating point only; nothing here is a certificate).
//
// VERSION 2 (runner/class_search_v2.js; CONSTRUCTION_RULES_v2 of run 20260923-02). Created as a NEW file
// from runner/class_search.js at sha256 2e92c8589fe6de20c20795d3ea7898071cea624eb0f2f3936fcb1cb825028f32
// (the version used by batch M02; v1 is never edited again). Changes, none of which alters the search
// trajectory of a v1 family (checked by bit-identical replays, logs/v2_replay_check.json):
//   (a) RETENTION PATH (no tolerance gate): after every stage (prefix, mbh, near, bisect, repaired, slp,
//       caphom phases) the float side L is classified EXACTLY in binary against U:
//         L <= U_LO = 4.67553009360455 (largest double < U)              -> FROZEN/  (apparent improvement,
//                                                                            whatever the residuals)
//         U_HI <= L <= U + 1e-6 (U_HI = 4.675530093604551, smallest double > U) -> NEAR_U/
//         a residual (wall or pair) in (-1e-9, 0) and L <= U + 1e-3        -> NEAR_U/  (residual window)
//       (U_LO/U_HI were decided by the master verifier's Sturm comparison, logs/u_bracket_v2.json).
//       Retained files hold the numeric original (all 17 digits + raw phi vector), residuals, stage, seed,
//       start, RNG initial state, runner sha256, algorithm version, batch and source commit; opened with
//       flag 'wx' (never overwritten). Every stage's L and residuals are also logged in starts.jsonl.
//   (b) per-square caps CAPV[i] (= TCAP for all squares except inside family 'caphom').
//   (c) family 'caphom' (cap homotopy, demotion curves): from a seed configuration, the designated caps of
//       the demoted squares decrease from their current tilt to TCAP in K phases; each phase is a local
//       class run at the current caps; the curve (phase, cap, L) is logged. Intermediate phases are NOT
//       class-tau packings (their caps exceed TCAP) but are actual packings and pass the retention path.
//   (d) deterministic budgets: --starts K fixes the work; --minutes is only a safety cap and a batch that
//       hits it is labelled 'wall_time_limit' (wall-clock experiment; prefix-reproducible only).
//   (e) command 'negcontrol' (synthetic records at U - 1e-12, U + 5e-7, U + 2e-6, residual window).
//
// Class-constrained search for admissible packings of 17 unit squares in [0,L]^2 inside
//   N(n,tau) = { packings in which n DESIGNATED squares have width |cos t|+|sin t| <= tau },
// the other 17-n squares having completely free signed angles. The class is enforced BY
// PARAMETRISATION in every stage:
//   * local minimiser, moves, starts: designated-narrow square i stores phi_i and uses
//       theta_i = TCAP * sin(phi_i)            (so |theta_i| <= TCAP always)
//     free square j stores theta_j directly (no bound of any kind);
//   * SLP polish: the same set |theta_i| <= TCAP is imposed as hard LP bounds on every step and
//     every accepted iterate is re-checked (no uncapped polish; the cons-assembly B5 defect of
//     polishing a capped class without its cap is NOT repeated);
//   * export: narrow half-angle tangents are rounded TOWARD ZERO and the width is re-checked
//     exactly in Python (exact_class.py).
//   TCAP = t_tau - 1e-9 rad, where t_tau = asin(tau/sqrt2) - pi/4 is the tilt with width tau.
// Label-swap moves change WHICH squares are designated (count n kept), so adjacency is free.
//
// Adapted with attribution from teams/team-b/runs/20260923-01/cons-free/cons_free_search.js
// and cons-free/slp_polish.js (worker cons-free: SAT penetration penalty, L-BFGS, continuation
// in L, monotonic basin hopping, dilation repair, SLP polish) and from the sin-parametrised
// narrow squares of teams/team-b/runs/20260923-01/h16/discovery/h16search.js (worker h16).
//
// Penalty at fixed L: E = sum_pairs pen^2 + sum_vertices,walls viol^2 with pen = SAT
// penetration depth of the two ACTUAL unit squares on their 4 edge normals (0 iff interiors
// disjoint). No shrinking and no relaxation: E = 0 iff the configuration is admissible.
// Residual convention (records): wall = min over 68 vertices of min(x,y,L-x,L-y); pair = min over
// 136 pairs of max over the 4 edge normals of max(minB-maxA, minA-maxB); nonnegative = feasible.
//
// Usage: node class_search.js search --n N --tau W|M|<decimal> --family F --seed S --starts K
//          [--first k] [--minutes m] [--out DIR] [--L0 4.90] [--mode cont|fixed|local]
//          [--moveset v1|v2|v3|local] [--noswap] [--seedcfg FILE --demote i,j,...] [--slpBelow 4.72]
//        node class_search.js smoke

const fs = require('fs');
const path = require('path');
const crypto = require('crypto');
const ALGO_VERSION = 'cons-class class_search_v2 (v1 search algorithm of sha256 2e92c858... + retention path + per-square caps + caphom + negcontrol)';
const SELF_SHA256 = crypto.createHash('sha256').update(fs.readFileSync(__filename)).digest('hex');
// exact binary bracket of U (decided by Sturm comparison in inputs/verify_rational_packing.py)
const U_LO = 4.67553009360455, U_HI = 4.675530093604551;
const NEAR_HI = 4.675531093604551;   // >= U + 1e-6 (generous by < 1 ulp)
const RES_HI = 4.676530093604551;    // >= U + 1e-3
const RET = { root: null, batch: 'unbatched', commit: 'unknown', seed: null, start: null, family: null, rng0: null, files: [] };

const N = 17, NV = 3 * N;
const CORNERS = [[-0.5, -0.5], [0.5, -0.5], [0.5, 0.5], [-0.5, 0.5]];
const W_TAU = 2289 / 2000, M_TAU = 5479 / 5000;
const tOf = (tau) => Math.asin(tau / Math.SQRT2) - Math.PI / 4;
const tW = tOf(W_TAU), tM = tOf(M_TAU);
let TAU = W_TAU, TTAU = tW, TCAP = tW - 1e-9;
// v2: per-square caps CAPV[i] (all equal to TCAP except inside the cap-homotopy family 'caphom').
const CAPV = new Float64Array(17).fill(TCAP);
function setTau(tau) { TAU = tau; TTAU = tOf(tau); TCAP = TTAU - 1e-9; CAPV.fill(TCAP); }

// ---------------- PRNG (xoshiro128**, seeded by splitmix32; as cons-free) ----------------
function makeRng(seedA, seedB) {
  let h = (seedA * 0x9E3779B1 + seedB * 0x85EBCA77 + 0x165667B1) >>> 0;
  function sm() { h = (h + 0x9E3779B9) >>> 0; let z = h; z = Math.imul(z ^ (z >>> 16), 0x85EBCA6B) >>> 0; z = Math.imul(z ^ (z >>> 13), 0xC2B2AE35) >>> 0; return (z ^ (z >>> 16)) >>> 0; }
  let a = sm(), b = sm(), c = sm(), d = sm();
  function next() {
    const t = b << 9; let r = Math.imul(b, 5); r = Math.imul((r << 7) | (r >>> 25), 9);
    c ^= a; d ^= b; b ^= c; a ^= d; c ^= t; d = (d << 11) | (d >>> 21);
    return (r >>> 0) / 4294967296;
  }
  const rng = { u: next, state0: [a >>> 0, b >>> 0, c >>> 0, d >>> 0] };
  rng.range = (lo, hi) => lo + (hi - lo) * next();
  rng.int = (n) => Math.floor(next() * n);
  rng.normal = () => { let u = 0, v = 0; while (u === 0) u = next(); v = next(); return Math.sqrt(-2 * Math.log(u)) * Math.cos(2 * Math.PI * v); };
  rng.shuffle = (arr) => { for (let k = arr.length - 1; k > 0; k--) { const m = Math.floor(next() * (k + 1)); const t = arr[k]; arr[k] = arr[m]; arr[m] = t; } return arr; };
  return rng;
}

// ---------------- angles and the class parametrisation ----------------
function fold(t) { const q = Math.PI / 2; return t - q * Math.floor((t + Math.PI / 4) / q); } // [-pi/4, pi/4)
function thetaOf(z, mask, i) { return mask[i] ? CAPV[i] * Math.sin(z[3 * i + 2]) : z[3 * i + 2]; }
function setTheta(z, mask, i, theta) {
  if (mask[i]) { let r = fold(theta) / CAPV[i]; if (r > 0.995) r = 0.995; if (r < -0.995) r = -0.995; z[3 * i + 2] = Math.asin(r); }
  else z[3 * i + 2] = theta;
}
function toTheta(z, mask) { const t = Float64Array.from(z); for (let i = 0; i < N; i++) t[3 * i + 2] = thetaOf(z, mask, i); return t; }
function fromTheta(t, mask) { // exact inverse on the class (|theta| <= TCAP for narrow)
  const z = Float64Array.from(t);
  for (let i = 0; i < N; i++) if (mask[i]) { let r = t[3 * i + 2] / CAPV[i]; if (r > 1) r = 1; if (r < -1) r = -1; z[3 * i + 2] = Math.asin(r); }
  return z;
}
function widthOf(theta) { return Math.abs(Math.cos(theta)) + Math.abs(Math.sin(theta)); }

// ---------------- geometry workspace ----------------
const VX = new Float64Array(N * 4), VY = new Float64Array(N * 4);
const CS = new Float64Array(N), SN = new Float64Array(N), TH = new Float64Array(N);
function computeVerts(z, mask) {
  for (let i = 0; i < N; i++) {
    const x = z[3 * i], y = z[3 * i + 1], t = thetaOf(z, mask, i);
    TH[i] = t; const c = Math.cos(t), s = Math.sin(t); CS[i] = c; SN[i] = s;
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
function pairGapCur(i, j) {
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
function residuals(z, mask, L) {
  computeVerts(z, mask);
  let wmin = Infinity, pmin = Infinity, pw = null;
  for (let q = 0; q < 4 * N; q++) { const m = Math.min(VX[q], VY[q], L - VX[q], L - VY[q]); if (m < wmin) wmin = m; }
  for (let i = 0; i < N; i++) for (let j = i + 1; j < N; j++) { const g = pairGapCur(i, j); if (g < pmin) { pmin = g; pw = [i, j]; } }
  return { wall: wmin, pair: pmin, worstPair: pw };
}

// ---------------- v2 retention path (no tolerance gate) ----------------
function retentionKind(L, wall, pair) {
  if (L <= U_LO) return 'FROZEN';
  if (L <= NEAR_HI) return 'NEAR_U';
  const inWin = (v) => v < 0 && v > -1e-9;
  if ((inWin(wall) || inWin(pair)) && L <= RES_HI) return 'NEAR_U';
  return null;
}
// Classifies a stage configuration; writes it (never overwriting) when retained; returns a compact log entry.
function retain(stage, z, mask, L, extra) {
  const r = residuals(z, mask, L);
  const kind = retentionKind(L, r.wall, r.pair);
  const entry = { stage, L, wall: r.wall, pair: r.pair, kind };
  if (!kind) return entry;
  const root = RET.root || process.cwd();
  const dir = path.join(root, kind); fs.mkdirSync(dir, { recursive: true });
  const phi = []; for (let k = 0; k < NV; k++) phi.push(z[k].toPrecision(17));
  const capv = []; for (let i = 0; i < N; i++) capv.push(CAPV[i].toPrecision(17));
  const rec = { retention_kind: kind, stage, L_float: L.toPrecision(17), L_number: L, residuals: { wall: r.wall, pair: r.pair, worst_pair: r.worstPair },
    rule: 'CONSTRUCTION_RULES_v2 s.1: FROZEN iff L <= U_LO (double < U); NEAR_U iff U_HI <= L <= U+1e-6, or a residual in (-1e-9,0) with L <= U+1e-3',
    config: exportConfig(z, mask, L), raw_phi_vector: phi, mask: Array.from(mask), capv,
    class_info: classInfo(z, mask), batch: RET.batch, seed: RET.seed, start: RET.start, family: RET.family, rng_init: RET.rng0,
    runner_sha256: SELF_SHA256, runner_file: path.basename(__filename), algo_version: ALGO_VERSION, source_commit: RET.commit,
    written_utc: new Date().toISOString(), extra: extra || null,
    note: 'Numeric original (discovery floats). Never overwritten. Exact decision only by a separate rational reconstruction + master verifier + independent exact check.' };
  let base = `${RET.batch}__s${RET.seed}_k${RET.start}_${stage}`.replace(/[^A-Za-z0-9_.-]/g, '_'), file = path.join(dir, base + '.json'), t = 1;
  for (;;) { try { fs.writeFileSync(file, JSON.stringify(rec, null, 1) + '\n', { flag: 'wx' }); break; } catch (e) { if (e.code !== 'EEXIST') throw e; t++; file = path.join(dir, `${base}_${t}.json`); } }
  entry.file = path.relative(root, file).split(path.sep).join('/'); RET.files.push(entry.file);
  if (kind === 'FROZEN') console.error(`*** RETAINED APPARENT IMPROVEMENT (float side ${L.toPrecision(17)} < U): ${file}`);
  return entry;
}

const SQV = new Float64Array(N);
function energy(z, mask, L, g) {
  computeVerts(z, mask);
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
        g[3 * i + 2] += gx * (-ry) + gy * rx; // d/dtheta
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
  if (g) for (let i = 0; i < N; i++) if (mask[i]) g[3 * i + 2] *= CAPV[i] * Math.cos(z[3 * i + 2]); // chain rule theta = TCAP sin(phi)
  return E;
}

// ---------------- L-BFGS (as cons-free) ----------------
const MM = 8;
const Sm = [], Ym = [], RHO = new Float64Array(MM), ALPHA = new Float64Array(MM);
for (let k = 0; k < MM; k++) { Sm.push(new Float64Array(NV)); Ym.push(new Float64Array(NV)); }
const G = new Float64Array(NV), G2 = new Float64Array(NV), D = new Float64Array(NV), Z2 = new Float64Array(NV);
let EVALS = 0;
function lbfgs(z, mask, L, maxIter, Etol) {
  let E = energy(z, mask, L, G); EVALS++;
  let mcount = 0, mhead = 0, iter = 0, stall = 0;
  while (iter < maxIter && E > Etol) {
    iter++;
    for (let k = 0; k < NV; k++) D[k] = -G[k];
    let idx = mhead;
    for (let t = 0; t < mcount; t++) {
      idx = (idx - 1 + MM) % MM;
      let a = 0; const s = Sm[idx]; for (let k = 0; k < NV; k++) a += s[k] * D[k];
      a *= RHO[idx]; ALPHA[idx] = a; const y = Ym[idx]; for (let k = 0; k < NV; k++) D[k] -= a * y[k];
    }
    if (mcount > 0) {
      const last = (mhead - 1 + MM) % MM; let sy = 0, yy = 0;
      for (let k = 0; k < NV; k++) { sy += Sm[last][k] * Ym[last][k]; yy += Ym[last][k] * Ym[last][k]; }
      const gam = sy / yy; for (let k = 0; k < NV; k++) D[k] *= gam;
    } else {
      let gn = 0; for (let k = 0; k < NV; k++) gn += G[k] * G[k]; gn = Math.sqrt(gn);
      const sc = Math.min(1, 0.05 / (gn + 1e-300)); for (let k = 0; k < NV; k++) D[k] *= sc;
    }
    for (let t = 0; t < mcount; t++) {
      const y = Ym[idx]; let b = 0; for (let k = 0; k < NV; k++) b += y[k] * D[k]; b *= RHO[idx];
      const s = Sm[idx]; const a = ALPHA[idx]; for (let k = 0; k < NV; k++) D[k] += (a - b) * s[k];
      idx = (idx + 1) % MM;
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
      En = energy(Z2, mask, L, G2); EVALS++;
      if (En <= E + 1e-4 * step * gd) { ok = true; break; }
      step *= 0.5;
    }
    if (!ok) { if (mcount === 0) break; mcount = 0; continue; }
    for (let k = 0; k < NV; k++) { Sm[mhead][k] = Z2[k] - z[k]; Ym[mhead][k] = G2[k] - G[k]; }
    let sy = 0; for (let k = 0; k < NV; k++) sy += Sm[mhead][k] * Ym[mhead][k];
    if (sy > 1e-300) { RHO[mhead] = 1 / sy; mhead = (mhead + 1) % MM; if (mcount < MM) mcount++; }
    const rel = (E - En) / (E + 1e-300);
    z.set(Z2); G.set(G2);
    if (rel < 1e-10) { stall++; if (stall > 30) { E = En; break; } } else stall = 0;
    E = En;
  }
  return { E, iter };
}

// ---------------- starts (every start returns {z, mask, meta}; class holds by construction) ----------------
function randomMask(rng, n) { const idx = rng.shuffle([...Array(N).keys()]); const m = new Uint8Array(N); for (let a = 0; a < n; a++) m[idx[a]] = 1; return m; }
function randNarrowPhi(rng) { return rng.range(-Math.PI / 2, Math.PI / 2); }
function sqDist(px, py, z, mask, i) {
  const t = thetaOf(z, mask, i); const c = Math.cos(t), s = Math.sin(t);
  const dx = px - z[3 * i], dy = py - z[3 * i + 1];
  const qx = Math.abs(c * dx + s * dy), qy = Math.abs(-s * dx + c * dy);
  const ex = qx - 0.5, ey = qy - 0.5;
  if (ex <= 0 && ey <= 0) return Math.max(ex, ey);
  const ax = Math.max(ex, 0), ay = Math.max(ey, 0); return Math.sqrt(ax * ax + ay * ay);
}
function largestHole(z, mask, L, exclude, rng, placed) {
  const GN = 36; let best = -Infinity, bx = L / 2, by = L / 2;
  for (let a = 0; a < GN; a++) for (let b = 0; b < GN; b++) {
    const px = (a + rng.u()) * L / GN, py = (b + rng.u()) * L / GN;
    let cl = Math.min(px, py, L - px, L - py);
    for (let i = 0; i < N && cl > best; i++) { if (i === exclude || (placed && !placed[i])) continue; const d = sqDist(px, py, z, mask, i); if (d < cl) cl = d; }
    if (cl > best) { best = cl; bx = px; by = py; }
  }
  return [bx, by, best];
}
// uniform: centres i.i.d. uniform; free angles uniform in [-pi/4,pi/4); narrow phi uniform.
function startUniform(rng, L, n) {
  const mask = randomMask(rng, n), z = new Float64Array(NV);
  for (let i = 0; i < N; i++) { z[3 * i] = rng.range(0.5, L - 0.5); z[3 * i + 1] = rng.range(0.5, L - 0.5); z[3 * i + 2] = mask[i] ? randNarrowPhi(rng) : rng.range(-Math.PI / 4, Math.PI / 4); }
  return { z, mask, meta: {} };
}
// ringfree: centres i.i.d. uniform, EVERY square (free or narrow) starts with |theta| <= TCAP:
// no tilted ring/band/cluster is seeded; any large tilt must be created by the optimiser.
function startRingfree(rng, L, n) {
  const mask = randomMask(rng, n), z = new Float64Array(NV);
  for (let i = 0; i < N; i++) { z[3 * i] = rng.range(0.5, L - 0.5); z[3 * i + 1] = rng.range(0.5, L - 0.5); if (mask[i]) z[3 * i + 2] = randNarrowPhi(rng); else z[3 * i + 2] = rng.range(-TCAP, TCAP); }
  return { z, mask, meta: {} };
}
// insert: sequential largest-hole insertion (as cons-free) with class-respecting random angles.
function startInsert(rng, L, n) {
  const mask = randomMask(rng, n), z = new Float64Array(NV), placed = new Uint8Array(N);
  for (let i = 0; i < N; i++) {
    z[3 * i + 2] = mask[i] ? randNarrowPhi(rng) : rng.range(-Math.PI / 4, Math.PI / 4);
    const [x, y] = largestHole(z, mask, L, i, rng, placed); z[3 * i] = x; z[3 * i + 1] = y; placed[i] = 1;
  }
  return { z, mask, meta: {} };
}
// framecore: axis frame (the n narrow squares on the outer ring of a jittered k x k grid, k = 4 or 5,
// surplus narrow squares at random interior points) + tilted core of the 17-n free squares on a
// rotated unit lattice at ONE free common angle alpha ~ U[15,45] deg (random sign) about a random centre.
function startFramecore(rng, L, n) {
  const mask = new Uint8Array(N); for (let i = 0; i < n; i++) mask[i] = 1; // squares 0..n-1 narrow
  const z = new Float64Array(NV);
  const k = rng.u() < 0.5 ? 4 : 5, h = (L - 1) / (k - 1);
  const ring = []; for (let a = 0; a < k; a++) for (let b = 0; b < k; b++) if (a === 0 || b === 0 || a === k - 1 || b === k - 1) ring.push([0.5 + b * h, 0.5 + a * h]);
  rng.shuffle(ring);
  for (let i = 0; i < n; i++) {
    if (i < ring.length) { z[3 * i] = ring[i][0] + rng.range(-0.05, 0.05); z[3 * i + 1] = ring[i][1] + rng.range(-0.05, 0.05); }
    else { z[3 * i] = rng.range(1.2, L - 1.2); z[3 * i + 1] = rng.range(1.2, L - 1.2); }
    z[3 * i + 2] = Math.asin(rng.range(-0.3, 0.3));
  }
  const m = N - n, alpha = (rng.u() < 0.5 ? -1 : 1) * rng.range(15, 45) * Math.PI / 180, ca = Math.cos(alpha), sa = Math.sin(alpha);
  const cx = L / 2 + rng.range(-0.3, 0.3), cy = L / 2 + rng.range(-0.3, 0.3), sp = rng.range(1.0, 1.15);
  const cells = []; for (let a = -2; a <= 2; a++) for (let b = -2; b <= 2; b++) cells.push([a, b, a * a + b * b + 1e-3 * rng.u()]);
  cells.sort((p, q) => p[2] - q[2]);
  const off = [rng.range(-0.5, 0.5), rng.range(-0.5, 0.5)];
  for (let t = 0; t < m; t++) {
    const i = n + t, [a, b] = cells[t]; const u = (a + off[0]) * sp, v = (b + off[1]) * sp;
    z[3 * i] = cx + ca * u - sa * v; z[3 * i + 1] = cy + sa * u + ca * v; z[3 * i + 2] = alpha + rng.range(-0.03, 0.03);
  }
  return { z, mask, meta: { k, alpha_deg: alpha * 180 / Math.PI } };
}
// rowsband: shifted rows (r = 4 or 5 rows, 5 slots each, random row shifts) with a diagonal band:
// the 17-n free squares take the slots nearest a random diagonal/antidiagonal line, at a common
// angle alpha ~ U[20,45] deg (jitter 2 deg); narrow squares take the remaining nearest slots.
function startRowsband(rng, L, n) {
  const r = rng.u() < 0.5 ? 4 : 5, cpr = 5, slots = [];
  for (let a = 0; a < r; a++) { const sh = rng.range(-0.4, 0.4); for (let b = 0; b < cpr; b++) slots.push([(b + 0.5) * L / cpr + sh, (a + 0.5) * L / r]); }
  const anti = rng.u() < 0.5, c0 = rng.range(-0.8, 0.8);
  const dline = ([x, y]) => Math.abs((anti ? (L - x) : x) - y - c0) / Math.SQRT2;
  const idx = [...slots.keys()].sort((p, q) => dline(slots[p]) - dline(slots[q]));
  const m = N - n, band = idx.slice(0, m), rest = idx.slice(m);
  rng.shuffle(rest);
  const mask = new Uint8Array(N); for (let i = 0; i < n; i++) mask[i] = 1;
  const z = new Float64Array(NV);
  const alpha = (anti ? -1 : 1) * rng.range(20, 45) * Math.PI / 180;
  for (let i = 0; i < n; i++) { const s = slots[rest[i]]; z[3 * i] = Math.min(L - 0.5, Math.max(0.5, s[0])); z[3 * i + 1] = s[1]; z[3 * i + 2] = Math.asin(rng.range(-0.3, 0.3)); }
  for (let t = 0; t < m; t++) { const i = n + t, s = slots[band[t]]; z[3 * i] = Math.min(L - 0.5, Math.max(0.5, s[0])); z[3 * i + 1] = s[1]; z[3 * i + 2] = alpha + rng.range(-2, 2) * Math.PI / 180; }
  return { z, mask, meta: { rows: r, anti, alpha_deg: alpha * 180 / Math.PI } };
}
// gapcross: 4x4 axis grid with 1-2 gap columns and 1-2 gap rows (random widths 0.3-0.8, random
// positions); n narrow squares take grid cells (random subset if n < 16; for n = 16/17 extra
// narrow squares go into gaps); the 17-n free squares sit at gap crossings (+-0.15 jitter)
// with angle 45 deg +- U[0,20] deg.
function startGapcross(rng, L, n) {
  const gcol = 1 + rng.int(2), grow = 1 + rng.int(2);
  const mk = (ng) => { // column lefts with ng gaps inserted before random indices 1..3
    const gaps = new Float64Array(5); const pos = rng.shuffle([1, 2, 3]).slice(0, ng); let free = L - 4; const wv = [];
    for (let t = 0; t < ng; t++) wv.push(rng.range(0.3, 0.8));
    const s = wv.reduce((a, b) => a + b, 0); const sc = s > free ? free / s : 1;
    pos.forEach((p, t) => { gaps[p] = wv[t] * sc; });
    const left = [], gapc = []; let x = (free - s * sc) * rng.u();
    for (let b = 0; b < 4; b++) { if (gaps[b] > 0) { gapc.push(x + gaps[b] / 2); x += gaps[b]; } left.push(x); x += 1; }
    return { left, gapc };
  };
  const cx = mk(gcol), cy = mk(grow);
  const cells = []; for (let a = 0; a < 4; a++) for (let b = 0; b < 4; b++) cells.push([cx.left[b] + 0.5, cy.left[a] + 0.5]);
  rng.shuffle(cells);
  const cross = []; for (const gx of cx.gapc) for (const gy of cy.gapc) cross.push([gx, gy]);
  const mask = new Uint8Array(N); for (let i = 0; i < n; i++) mask[i] = 1;
  const z = new Float64Array(NV);
  for (let i = 0; i < n; i++) {
    if (i < 16) { z[3 * i] = cells[i][0]; z[3 * i + 1] = cells[i][1]; }
    else { const c = cross[rng.int(cross.length)]; z[3 * i] = c[0] + rng.range(-0.5, 0.5); z[3 * i + 1] = c[1] + rng.range(-0.5, 0.5); }
    z[3 * i + 2] = Math.asin(rng.range(-0.3, 0.3));
  }
  for (let t = 0; t < N - n; t++) {
    const i = n + t; const c = cross[t % cross.length]; const extra = t >= cross.length;
    z[3 * i] = c[0] + rng.range(-0.15, 0.15) + (extra ? rng.range(-0.8, 0.8) : 0); z[3 * i + 1] = c[1] + rng.range(-0.15, 0.15) + (extra ? rng.range(-0.8, 0.8) : 0);
    z[3 * i + 2] = (rng.u() < 0.5 ? -1 : 1) * (Math.PI / 4 - rng.range(0, 20) * Math.PI / 180);
  }
  // the 16 grid cells not used by narrow squares stay empty (their room is the class slack)
  return { z, mask, meta: { gap_cols: gcol, gap_rows: grow } };
}
// seed configuration (demotion): designated narrow = squares already of width <= tau (folded |theta| <= TTAU - 1e-7)
// plus the listed demoted squares (their angle is clamped into the cap); positions unchanged; L0 = seed L.
function loadSeed(file) {
  const d = JSON.parse(fs.readFileSync(file, 'utf8')); const c = d.config || d;
  const z = new Float64Array(NV);
  c.squares.forEach((s, i) => {
    z[3 * i] = frac(s.x); z[3 * i + 1] = frac(s.y);
    z[3 * i + 2] = (s.theta !== undefined) ? +s.theta : Math.atan2(frac(s.sin), frac(s.cos));
  });
  return { z, L: frac(c.L) };
}
function frac(v) { if (typeof v === 'number') return v; const s = String(v); if (s.includes('/')) { const [p, q] = s.split('/'); return Number(BigInt(p) * 10n ** 18n / BigInt(q)) / 1e18; } return +s; }
function startSeed(seed, demote, rng, jitter) {
  const mask = new Uint8Array(N), z = Float64Array.from(seed.z);
  for (let i = 0; i < N; i++) { const t = fold(seed.z[3 * i + 2]); if (Math.abs(t) <= TTAU - 1e-7 || demote.includes(i)) mask[i] = 1; }
  for (let i = 0; i < N; i++) {
    const t = fold(seed.z[3 * i + 2]);
    if (mask[i]) setTheta(z, mask, i, t); else z[3 * i + 2] = t; // demoted squares enter at 0.995*TCAP (off the phi = +-pi/2 stationary point)
    if (jitter) { z[3 * i] += jitter * rng.normal(); z[3 * i + 1] += jitter * rng.normal(); }
  }
  return { z, mask, meta: { demoted: demote } };
}

function runFamily(fam, rng, L0, n, k) {
  if (fam === 'uniform') return startUniform(rng, L0, n);
  if (fam === 'ringfree') return startRingfree(rng, L0, n);
  if (fam === 'insert') return startInsert(rng, L0, n);
  if (fam === 'framecore') return startFramecore(rng, L0, n);
  if (fam === 'rowsband') return startRowsband(rng, L0, n);
  if (fam === 'gapcross') return startGapcross(rng, L0, n);
  throw new Error('mix: unsupported family ' + fam);
}
// freeprefix:<base>: START GENERATOR (labelled; not a class stage). Runs the unconstrained dynamics (all 17
// squares free; same continuation + MBH) from a <base> start (uniform|insert|ringfree) at L0 until the first
// feasible level <= Lswitch, then PROJECTS into the class: the n squares with the smallest folded |theta| are
// designated narrow and their angles are clamped into the cap (setTheta). All class stages that follow
// (continuation, MBH, bisection polish, SLP, export) are in the class by parametrisation.
function startFreePrefix(rng, L, n, base, Lswitch, P) {
  const b = base === 'insert' ? startInsert(rng, L, 0) : (base === 'ringfree' ? startRingfree(rng, L, 0) : startUniform(rng, L, 0));
  const free = new Uint8Array(N);
  const r = solveStart(b.z, free, L, rng, Object.assign({}, P, { stopBelow: Lswitch, mode: 'cont', noswap: true }));
  if (!r.ok) { const s = startUniform(rng, L, n); s.meta = { prefix_failed: true, base }; return s; }
  const retPrefix = retain('prefix', r.z, free, r.L, { note: 'free-prefix output: ALL 17 squares free (not a class packing)', base, Lswitch }); // v2
  const f = []; for (let i = 0; i < N; i++) f.push([Math.abs(fold(r.z[3 * i + 2])), i]);
  f.sort((p, q) => p[0] - q[0]);
  const mask = new Uint8Array(N); for (let a = 0; a < n; a++) mask[f[a][1]] = 1;
  const z = Float64Array.from(r.z); const clamped = [];
  for (let i = 0; i < N; i++) { const t = fold(r.z[3 * i + 2]); if (mask[i]) { if (Math.abs(t) > TCAP) clamped.push(i); setTheta(z, mask, i, t); } else z[3 * i + 2] = t; }
  const wideBefore = f.filter(p => p[0] > TTAU).length;
  return { z, mask, L0override: r.L, meta: { base, Lswitch, L_prefix: r.L, prefix_minimizations: r.stats.minimizations, wide_before_projection: wideBefore, clamped_at_projection: clamped, retain_prefix: retPrefix } };
}

// ---------------- moves (class-preserving) ----------------
function perturb(z, mask, L, rng, stats, P) {
  const w = new Float64Array(z); const mk = Uint8Array.from(mask); const moveset = P.moveset;
  const newAngle = (i) => { if (mk[i]) w[3 * i + 2] = randNarrowPhi(rng); else w[3 * i + 2] = rng.u() < 0.25 ? 0 : rng.range(-Math.PI / 4, Math.PI / 4); };
  const nNar = mk.reduce((a, b) => a + b, 0);
  if (!P.noswap && nNar > 0 && nNar < N && rng.u() < P.pswap) { // LABEL SWAP: narrow i -> free, free j -> narrow
    const nar = [], fre = []; for (let i = 0; i < N; i++) (mk[i] ? nar : fre).push(i);
    // prefer the narrow square nearest its cap and the free square nearest axis-parallel
    const i = rng.u() < 0.6 ? nar.reduce((a, b) => Math.abs(thetaOf(w, mk, b)) > Math.abs(thetaOf(w, mk, a)) ? b : a) : nar[rng.int(nar.length)];
    const j = rng.u() < 0.6 ? fre.reduce((a, b) => Math.abs(fold(w[3 * b + 2])) < Math.abs(fold(w[3 * a + 2])) ? b : a) : fre[rng.int(fre.length)];
    const ti = thetaOf(w, mk, i), tj = fold(w[3 * j + 2]);
    mk[i] = 0; w[3 * i + 2] = ti; mk[j] = 1; setTheta(w, mk, j, tj);
    if (rng.u() < 0.5) w[3 * i + 2] += (rng.u() < 0.5 ? -1 : 1) * rng.range(0, 0.35); // let the released square tilt
    stats.labelswap = (stats.labelswap || 0) + 1;
    return { w, mask: mk };
  }
  if (moveset === 'local') { // small moves only (demotion local runs)
    if (rng.u() < 0.5) { const sig = rng.range(0.005, 0.04); for (let i = 0; i < N; i++) { w[3 * i] += sig * rng.normal(); w[3 * i + 1] += sig * rng.normal(); setTheta(w, mk, i, thetaOf(w, mk, i) + sig * rng.normal()); } stats.jiggle = (stats.jiggle || 0) + 1; }
    else { const i = rng.int(N); setTheta(w, mk, i, thetaOf(w, mk, i) + rng.range(-0.15, 0.15)); stats.reangle = (stats.reangle || 0) + 1; }
    return { w, mask: mk };
  }
  if (moveset === 'v3' && rng.u() < 0.2) {
    energy(w, mk, L, null);
    const order = [...Array(N).keys()].sort((a, b) => SQV[b] - SQV[a]);
    const k = 2 + rng.int(3), chosen = [];
    for (let t = 0; chosen.length < k && t < N; t++) { const i = rng.u() < 0.35 ? rng.int(N) : order[t]; if (!chosen.includes(i)) chosen.push(i); }
    for (const i of chosen) { w[3 * i] = -100 - 10 * i; w[3 * i + 1] = -100; }
    for (const i of chosen) { newAngle(i); const [x, y] = largestHole(w, mk, L, i, rng, null); w[3 * i] = x; w[3 * i + 1] = y; }
    stats.multi = (stats.multi || 0) + 1;
    return { w, mask: mk };
  }
  if ((moveset === 'v2' || moveset === 'v3') && rng.u() < 0.3) {
    if (rng.u() < 0.5) { // rigid rotation of a local cluster (narrow members clamped into the class)
      const c = rng.int(N), rho = rng.range(1.2, 2.2); const mem = [];
      for (let i = 0; i < N; i++) { const dx = w[3 * i] - w[3 * c], dy = w[3 * i + 1] - w[3 * c + 1]; if (dx * dx + dy * dy <= rho * rho) mem.push(i); }
      let cx = 0, cy = 0; for (const i of mem) { cx += w[3 * i]; cy += w[3 * i + 1]; } cx /= mem.length; cy /= mem.length;
      const phi = rng.u() < 0.3 ? (rng.u() < 0.5 ? 1 : -1) * Math.PI / 4 : rng.range(-0.6, 0.6);
      const co = Math.cos(phi), si = Math.sin(phi);
      for (const i of mem) { const dx = w[3 * i] - cx, dy = w[3 * i + 1] - cy; const t = thetaOf(w, mk, i); w[3 * i] = cx + co * dx - si * dy; w[3 * i + 1] = cy + si * dx + co * dy; setTheta(w, mk, i, t + phi); }
      stats.cluster = (stats.cluster || 0) + 1;
    } else {
      const horiz = rng.u() < 0.5, a = horiz ? 1 : 0, b = 1 - a;
      const s0 = rng.range(0, L), wdt = rng.range(0.6, 1.6), sh = rng.range(-0.5, 0.5);
      for (let i = 0; i < N; i++) if (Math.abs(w[3 * i + a] - s0) < wdt / 2) w[3 * i + b] += sh;
      stats.strip = (stats.strip || 0) + 1;
    }
    return { w, mask: mk };
  }
  const r = rng.u();
  if (r < 0.35) {
    energy(w, mk, L, null);
    let worst = 0; for (let i = 1; i < N; i++) if (SQV[i] > SQV[worst]) worst = i;
    if (rng.u() < 0.3) worst = rng.int(N);
    newAngle(worst);
    const [x, y] = largestHole(w, mk, L, worst, rng, null);
    w[3 * worst] = x; w[3 * worst + 1] = y;
    stats.reinsert = (stats.reinsert || 0) + 1;
  } else if (r < 0.55) {
    const i = rng.int(N); let j = rng.int(N - 1); if (j >= i) j++;
    const tx = w[3 * i], ty = w[3 * i + 1]; w[3 * i] = w[3 * j]; w[3 * i + 1] = w[3 * j + 1]; w[3 * j] = tx; w[3 * j + 1] = ty;
    stats.swap = (stats.swap || 0) + 1;
  } else if (r < 0.70) {
    const k = 1 + rng.int(2);
    for (let t = 0; t < k; t++) newAngle(rng.int(N));
    stats.reangle = (stats.reangle || 0) + 1;
  } else {
    const sig = rng.range(0.03, 0.15);
    for (let i = 0; i < N; i++) { w[3 * i] += sig * rng.normal(); w[3 * i + 1] += sig * rng.normal(); w[3 * i + 2] += 2 * sig * rng.normal(); }
    stats.jiggle = (stats.jiggle || 0) + 1;
  }
  return { w, mask: mk };
}

// ---------------- dilation repair (as cons-free; angles unchanged, class kept) ----------------
function dilateRepair(z, mask, L, margin) {
  const r = residuals(z, mask, L);
  const k = Math.max(1, (1 + margin) / (1 + Math.min(r.pair, 0)), (0.5 + margin) / (0.5 + Math.min(r.wall, 0))) * (1 + 4e-16);
  const w = new Float64Array(z); for (let i = 0; i < N; i++) { w[3 * i] *= k; w[3 * i + 1] *= k; }
  return { z: w, L: L * k, k };
}

// ---------------- one start ----------------
function solveStart(z0, mask0, L0, rng, P) {
  const stats = { minimizations: 0, accepted_moves: 0, feasible_levels: 0 };
  const ETOL = P.etol;
  let z = new Float64Array(z0), mask = Uint8Array.from(mask0), L = L0;
  let r = lbfgs(z, mask, L, P.maxIter, ETOL); stats.minimizations++;
  if (P.mode === 'local') { // demotion local run: repair to feasibility by dilation, then continue downward
    if (r.E > ETOL) { const rep = dilateRepair(z, mask, L, 1e-9); z = rep.z; L = rep.L; stats.local_repair_k = rep.k; r = lbfgs(z, mask, L, P.maxIter, ETOL); }
    if (r.E > ETOL) return { ok: false, stats };
  } else if (P.mode === 'fixed') {
    let cur = new Float64Array(z), cmask = Uint8Array.from(mask), rc = r, stagn = 0; stats.fixed_hops = 0;
    while (r.E > ETOL && stats.fixed_hops < P.hops) {
      const pw = perturb(cur, cmask, L, rng, stats, P); const rw = lbfgs(pw.w, pw.mask, L, P.mbhIter, ETOL); stats.minimizations++; stats.fixed_hops++;
      if (rw.E < rc.E) { cur = pw.w; cmask = pw.mask; rc = rw; stagn = 0; } else stagn++;
      if (rc.E < r.E) { z = new Float64Array(cur); mask = Uint8Array.from(cmask); r = rc; }
      if (stagn >= P.stagn) { const p1 = perturb(z, mask, L, rng, stats, P); const p2 = perturb(p1.w, p1.mask, L, rng, stats, P); cur = p2.w; cmask = p2.mask; rc = lbfgs(cur, cmask, L, P.mbhIter, ETOL); stats.minimizations++; stagn = 0; stats.kicks = (stats.kicks || 0) + 1; }
    }
    stats.fixed_E_final = r.E;
    if (r.E > ETOL) return { ok: false, stats, z, mask, L };
  } else {
    let tries = 0;
    while (r.E > ETOL && tries < 200) {
      const pw = perturb(z, mask, L, rng, stats, P); const rw = lbfgs(pw.w, pw.mask, L, P.maxIter, ETOL); stats.minimizations++;
      if (rw.E < r.E) { z = pw.w; mask = pw.mask; r = rw; }
      tries++; if (tries % 20 === 0) L += 0.05;
    }
    if (r.E > ETOL) return { ok: false, stats };
  }
  let bestZ = new Float64Array(z), bestM = Uint8Array.from(mask), bestL = L; stats.feasible_levels++;
  let delta = P.delta0;
  while (delta >= P.deltaMin && stats.minimizations < P.maxMin) {
    if (P.stopBelow && bestL <= P.stopBelow) { stats.stopped_at_switch = true; break; } // free-prefix start generator only
    const Lt = bestL - delta;
    let w = new Float64Array(bestZ), wm = Uint8Array.from(bestM); for (let i = 0; i < N; i++) { w[3 * i] *= Lt / bestL; w[3 * i + 1] *= Lt / bestL; }
    let rw = lbfgs(w, wm, Lt, P.maxIter, ETOL); stats.minimizations++;
    let k = 0; const K = delta > P.mbhDeltaCut ? P.mbhMoves : P.mbhMovesFine;
    while (rw.E > ETOL && k < K && stats.minimizations < P.maxMin) {
      const pw = perturb(w, wm, Lt, rng, stats, P); const r2 = lbfgs(pw.w, pw.mask, Lt, P.maxIter, ETOL); stats.minimizations++;
      if (r2.E < rw.E) { w = pw.w; wm = pw.mask; rw = r2; stats.accepted_moves++; }
      k++;
    }
    if (rw.E <= ETOL) { bestZ = w; bestM = wm; bestL = Lt; stats.feasible_levels++; delta = Math.min(delta * 1.5, P.delta0); }
    else delta *= 0.5;
  }
  return { ok: true, z: bestZ, mask: bestM, L: bestL, stats };
}
function polishBisect(z0, mask, L0, P) {
  let bestZ = new Float64Array(z0), bestL = L0, delta = P.deltaMin;
  while (delta > 1e-10) {
    const Lt = bestL - delta;
    const w = new Float64Array(bestZ); for (let i = 0; i < N; i++) { w[3 * i] *= Lt / bestL; w[3 * i + 1] *= Lt / bestL; }
    const rw = lbfgs(w, mask, Lt, 20000, P.etolPolish);
    if (rw.E <= P.etolPolish) { bestZ = w; bestL = Lt; } else delta *= 0.5;
  }
  return { z: bestZ, L: bestL };
}

// ---------------- v2: cap homotopy (family 'caphom'; demotion curves) ----------------
// Designated = seed squares with folded |theta| <= TTAU - 1e-7, plus the demoted set D (fixed; no label swaps).
// Phase 0: CAPV[i] = |theta_i| / 0.99 for i in D (theta preserved exactly, r = 0.99), TCAP for the others.
// Phases s = 1..K: common cap g_s decreasing linearly from max_i CAPV[i] to TCAP; CAPV[i] = min(c0_i, g_s);
// when tau = M the extra phase g = tW - 1e-9 is inserted (that phase is a class-N(n, W) configuration).
// Each phase: the D angles are re-expressed under the new caps (setTheta; clamped to 0.995*cap if outside),
// then a LOCAL run (solveStart mode 'local': L-BFGS, dilation repair if infeasible, downward continuation with
// local MBH moves) with deterministic budget maxMin = chMaxMin, delta0 = chDelta0. Retention after each phase.
function caphomSolve(seed, D, rng, P, jitter) {
  const mask = new Uint8Array(N), z = Float64Array.from(seed.z);
  CAPV.fill(TCAP);
  for (let i = 0; i < N; i++) { const t = fold(seed.z[3 * i + 2]); if (Math.abs(t) <= TTAU - 1e-7 || D.includes(i)) mask[i] = 1; }
  const c0 = {}; for (const i of D) { c0[i] = Math.abs(fold(seed.z[3 * i + 2])) / 0.99; CAPV[i] = Math.max(c0[i], TCAP); }
  for (let i = 0; i < N; i++) {
    const t = fold(seed.z[3 * i + 2]);
    if (mask[i]) setTheta(z, mask, i, t); else z[3 * i + 2] = t;
    if (jitter) { z[3 * i] += jitter * rng.normal(); z[3 * i + 1] += jitter * rng.normal(); }
  }
  const Pl = Object.assign({}, P, { mode: 'local', moveset: 'local', noswap: true, maxMin: P.chMaxMin, delta0: P.chDelta0 });
  const gmax = Math.max(...D.map(i => CAPV[i])), K = P.chK;
  const gs = []; for (let s = 1; s <= K; s++) gs.push(s === K ? TCAP : gmax + (TCAP - gmax) * s / K);
  const tWcap = tW - 1e-9;
  if (TCAP < tWcap - 1e-12 && tWcap < gmax) { gs.push(tWcap); gs.sort((a, b) => b - a); }
  const stats = { minimizations: 0, phases: 0 }, curve = [];
  const point = (label, g, r) => {
    const ci = classInfo(r.z, mask); const ent = retain('caphom_' + label, r.z, mask, r.L, { caps_deg: D.map(i => CAPV[i] * 180 / Math.PI) });
    const pt = { phase: label, cap_deg: g * 180 / Math.PI, L: r.L, wide_W: ci.wide_count_W, wide_M: ci.wide_count_M, cap_active: ci.cap_active, retention: ent.kind, wall: ent.wall, pair: ent.pair };
    if (Math.abs(g - tWcap) < 1e-15 && TCAP < tWcap) pt.W_point_config = exportConfig(r.z, mask, r.L); // an N(n, W) configuration (caps <= tW - 1e-9)
    curve.push(pt);
  };
  let r = solveStart(z, mask, seed.L, rng, Pl); stats.minimizations += r.stats.minimizations; stats.phases++;
  if (!r.ok) return { ok: false, stats, curve, mask };
  point('p0', gmax, r);
  let zc = r.z, Lc = r.L;
  for (let s = 0; s < gs.length; s++) {
    const g = gs[s];
    for (const i of D) { const t = thetaOf(zc, mask, i); CAPV[i] = Math.max(Math.min(c0[i], g), TCAP); setTheta(zc, mask, i, t); }
    r = solveStart(zc, mask, Lc, rng, Pl); stats.minimizations += r.stats.minimizations; stats.phases++;
    if (!r.ok) return { ok: false, stats, curve, mask };
    zc = r.z; Lc = r.L; point('p' + (s + 1), g, r);
  }
  for (const i of D) if (CAPV[i] !== TCAP) throw new Error('caphom: final caps must equal TCAP');
  return { ok: true, z: zc, mask, L: Lc, stats, curve };
}

// ---------------- SLP polish with HARD class bounds (theta representation) ----------------
// Adapted from cons-free/slp_polish.js. Variables: t (51: x, y, theta) + dL. Narrow squares get the
// rows  d_theta_i <= TCAP - theta_i  and  -d_theta_i <= TCAP + theta_i  in every LP; after each step
// narrow thetas are clamped into [-TCAP, TCAP] BEFORE the dilation repair and the class is re-checked.
function vertsT(t) { const V = []; for (let i = 0; i < N; i++) { const x = t[3 * i], y = t[3 * i + 1], c = Math.cos(t[3 * i + 2]), s = Math.sin(t[3 * i + 2]); V.push(CORNERS.map(([a, b]) => [x + c * a - s * b, y + s * a + c * b])); } return V; }
function axesOfT(t, k) { const c = Math.cos(t[3 * k + 2]), s = Math.sin(t[3 * k + 2]); return [[c, s], [-s, c]]; }
function bestAxisT(t, V, i, j) {
  let best = null;
  for (const k of [i, j]) { const ax = axesOfT(t, k); for (let a = 0; a < 2; a++) { const n = ax[a];
    const pa = V[i].map(p => n[0] * p[0] + n[1] * p[1]), pb = V[j].map(p => n[0] * p[0] + n[1] * p[1]);
    const g1 = Math.min(...pb) - Math.max(...pa), g2 = Math.min(...pa) - Math.max(...pb);
    const g = Math.max(g1, g2), sign = g1 >= g2 ? 1 : -1;
    if (!best || g > best.gap) best = { gap: g, owner: k, axis: a, sign }; } }
  return best;
}
function residualsT(t, L) { const V = vertsT(t); let wall = Infinity, pair = Infinity; for (const P of V) for (const [x, y] of P) wall = Math.min(wall, x, y, L - x, L - y); for (let i = 0; i < N; i++) for (let j = i + 1; j < N; j++) pair = Math.min(pair, bestAxisT(t, V, i, j).gap); return { wall, pair }; }
function classOK(t, mask) { for (let i = 0; i < N; i++) if (mask[i] && !(Math.abs(t[3 * i + 2]) <= CAPV[i])) return false; return true; }
function clampClass(t, mask) { for (let i = 0; i < N; i++) if (mask[i]) { if (t[3 * i + 2] > CAPV[i]) t[3 * i + 2] = CAPV[i]; if (t[3 * i + 2] < -CAPV[i]) t[3 * i + 2] = -CAPV[i]; } }
function repairT(t, L) {
  const r = residualsT(t, L);
  if (!(r.pair > -0.25) || !(r.wall > -0.1) || !(L > 0)) return null;
  const k = Math.max(1, 1 / (1 + Math.min(r.pair, 0)), 0.5 / (0.5 + Math.min(r.wall, 0))) * (1 + 4e-16);
  const w = Float64Array.from(t); for (let i = 0; i < N; i++) { w[3 * i] *= k; w[3 * i + 1] *= k; }
  return { t: w, L: L * k, k };
}
function simplex(A, b, c, maxPiv) {
  const m = A.length, n = c.length, W = n + m + 1;
  const T = []; for (let r = 0; r < m; r++) { const row = new Float64Array(W); for (let j = 0; j < n; j++) row[j] = A[r][j]; row[n + r] = 1; row[W - 1] = Math.max(0, b[r]); T.push(row); }
  const obj = new Float64Array(W); for (let j = 0; j < n; j++) obj[j] = c[j];
  const basis = []; for (let r = 0; r < m; r++) basis.push(n + r);
  const EPS = 1e-10, PTOL = 1e-9; let piv = 0, degen = 0, bland = false;
  while (piv < maxPiv) {
    let e = -1;
    if (bland) { for (let j = 0; j < W - 1; j++) if (obj[j] < -EPS) { e = j; break; } }
    else { let mn = -EPS; for (let j = 0; j < W - 1; j++) if (obj[j] < mn) { mn = obj[j]; e = j; } }
    if (e < 0) break;
    let lr = -1, best = Infinity;
    for (let r = 0; r < m; r++) { const a = T[r][e]; if (a > PTOL) { const q = T[r][W - 1] / a;
      if (q < best - 1e-13) { best = q; lr = r; }
      else if (Math.abs(q - best) <= 1e-13) { if (bland ? basis[r] < basis[lr] : a > T[lr][e]) { best = q; lr = r; } } } }
    if (best <= 1e-13) { if (++degen > 60) bland = true; } else degen = 0;
    if (lr < 0) return null;
    const pr = T[lr], pv = pr[e]; for (let j = 0; j < W; j++) pr[j] /= pv;
    for (let r = 0; r < m; r++) if (r !== lr) { const f = T[r][e]; if (f !== 0) { const row = T[r]; for (let j = 0; j < W; j++) row[j] -= f * pr[j]; } }
    const f = obj[e]; if (f !== 0) for (let j = 0; j < W; j++) obj[j] -= f * pr[j];
    basis[lr] = e; piv++;
  }
  const x = new Float64Array(n); for (let r = 0; r < m; r++) if (basis[r] < n) x[basis[r]] = T[r][W - 1];
  return { x, piv };
}
function slpStep(t, mask, L, rho, cut) {
  const V = vertsT(t); const NVAR = 3 * N + 1; const rows = [], rhs = [];
  const addRow = (coef, bnd) => { rows.push(coef); rhs.push(bnd); };
  for (let i = 0; i < N; i++) for (let v = 0; v < 4; v++) {
    const [px, py] = V[i][v], rx = px - t[3 * i], ry = py - t[3 * i + 1]; const jx = -ry, jy = rx;
    if (px < cut) { const c = new Float64Array(NVAR); c[3 * i] = -1; c[3 * i + 2] = -jx; addRow(c, px); }
    if (L - px < cut) { const c = new Float64Array(NVAR); c[3 * i] = 1; c[3 * i + 2] = jx; c[3 * N] = -1; addRow(c, L - px); }
    if (py < cut) { const c = new Float64Array(NVAR); c[3 * i + 1] = -1; c[3 * i + 2] = -jy; addRow(c, py); }
    if (L - py < cut) { const c = new Float64Array(NVAR); c[3 * i + 1] = 1; c[3 * i + 2] = jy; c[3 * N] = -1; addRow(c, L - py); }
  }
  for (let i = 0; i < N; i++) if (mask[i]) { // HARD class rows
    const c1 = new Float64Array(NVAR); c1[3 * i + 2] = 1; addRow(c1, CAPV[i] - t[3 * i + 2]);
    const c2 = new Float64Array(NVAR); c2[3 * i + 2] = -1; addRow(c2, CAPV[i] + t[3 * i + 2]);
  }
  for (let i = 0; i < N; i++) for (let j = i + 1; j < N; j++) {
    const dx = t[3 * j] - t[3 * i], dy = t[3 * j + 1] - t[3 * i + 1];
    if (dx * dx + dy * dy > (Math.SQRT2 + cut) ** 2) continue;
    const ba = bestAxisT(t, V, i, j); if (ba.gap > cut) continue;
    const n = axesOfT(t, ba.owner)[ba.axis], m = [ba.sign * n[0], ba.sign * n[1]], Jm = [-m[1], m[0]];
    const pa = V[i].map(p => m[0] * p[0] + m[1] * p[1]), pb = V[j].map(p => m[0] * p[0] + m[1] * p[1]);
    const maxA = Math.max(...pa), minB = Math.min(...pb), tol = 0.05 + 6 * rho;
    for (let v = 0; v < 4; v++) { if (pa[v] < maxA - tol) continue;
      for (let w = 0; w < 4; w++) { if (pb[w] > minB + tol) continue;
        const Pi = V[i][v], Pj = V[j][w]; const f = pb[w] - pa[v]; const g = new Float64Array(NVAR);
        g[3 * j] += m[0]; g[3 * j + 1] += m[1]; g[3 * i] -= m[0]; g[3 * i + 1] -= m[1];
        const rjx = Pj[0] - t[3 * j], rjy = Pj[1] - t[3 * j + 1], rix = Pi[0] - t[3 * i], riy = Pi[1] - t[3 * i + 1];
        g[3 * j + 2] += m[0] * (-rjy) + m[1] * rjx; g[3 * i + 2] -= m[0] * (-riy) + m[1] * rix;
        g[3 * ba.owner + 2] += Jm[0] * (Pj[0] - Pi[0]) + Jm[1] * (Pj[1] - Pi[1]);
        const c = new Float64Array(NVAR); for (let k = 0; k < NVAR; k++) c[k] = -g[k]; addRow(c, f);
      } }
  }
  const A = [], b = [];
  for (let r = 0; r < rows.length; r++) {
    let s1 = 0; for (let k = 0; k < NVAR; k++) s1 += Math.abs(rows[r][k]);
    if (rhs[r] >= rho * s1) continue;
    const row = new Float64Array(2 * NVAR); for (let k = 0; k < NVAR; k++) { row[k] = rows[r][k]; row[NVAR + k] = -rows[r][k]; }
    A.push(row); b.push(rhs[r] / rho);
  }
  for (let k = 0; k < 2 * NVAR; k++) { const row = new Float64Array(2 * NVAR); row[k] = 1; A.push(row); b.push(1); }
  const cvec = new Float64Array(2 * NVAR); cvec[3 * N] = 1; cvec[NVAR + 3 * N] = -1;
  const sol = simplex(A, b, cvec, 20000); if (!sol) return null;
  const d = new Float64Array(NVAR); for (let k = 0; k < NVAR; k++) d[k] = rho * (sol.x[k] - sol.x[NVAR + k]);
  for (let k = 0; k < NVAR; k++) if (!(Math.abs(d[k]) <= rho * (1 + 1e-9))) return null;
  for (let r = 0; r < rows.length; r++) { let s = 0; for (let k = 0; k < NVAR; k++) s += rows[r][k] * d[k]; if (!(s <= rhs[r] + 1e-9 * rho)) return null; }
  return { d };
}
function polishSLP(z0, mask, L0, opts) { // input/output in the phi representation
  let t = toTheta(z0, mask), L = L0; clampClass(t, mask);
  const rep0 = repairT(t, L); if (!rep0) return { z: z0, L: L0, acc: 0, failed: 'input far from feasible' };
  t = rep0.t; L = rep0.L;
  let rho = opts.rho0 || 2e-3, acc = 0;
  for (let it = 0; it < (opts.iters || 200) && rho > 1e-13; it++) {
    const st = slpStep(t, mask, L, rho, Math.max(0.02, 10 * rho)); if (!st) { rho /= 4; continue; }
    const tn = Float64Array.from(t); for (let k = 0; k < 3 * N; k++) tn[k] += st.d[k];
    clampClass(tn, mask);
    const rp = repairT(tn, L + st.d[3 * N]);
    let good = false;
    if (rp && rp.L < L - 1e-15 && rp.L > 0.9 * L && classOK(rp.t, mask)) { const rr = residualsT(rp.t, rp.L); good = rr.wall >= -1e-14 && rr.pair >= -1e-14; }
    if (good) { t = rp.t; L = rp.L; acc++; rho = Math.min(rho * 2, 0.02); } else rho /= 4;
  }
  if (!classOK(t, mask)) throw new Error('class violated after SLP (must not happen)');
  return { z: fromTheta(t, mask), L, acc };
}

// ---------------- export and record helpers ----------------
function classInfo(z, mask) {
  const th = []; for (let i = 0; i < N; i++) th.push(thetaOf(z, mask, i));
  const f = th.map((t, i) => mask[i] ? t : fold(t));
  const wideW = f.filter(t => Math.abs(t) > tW).length, wideM = f.filter(t => Math.abs(t) > tM).length;
  const capActive = []; for (let i = 0; i < N; i++) if (mask[i] && Math.abs(f[i]) >= CAPV[i] - 1e-7) capActive.push(i);
  const nNarrow = mask.reduce((a, b) => a + b, 0);
  const maxNarrowWidth = Math.max(...f.filter((t, i) => mask[i]).map(widthOf), 0);
  return { wide_count_W: wideW, wide_count_M: wideM, cap_active: capActive, n_designated: nNarrow, max_designated_width: maxNarrowWidth,
    tilts_deg_folded: f.map(t => +(t * 180 / Math.PI).toFixed(4)) };
}
function exportConfig(z, mask, L) {
  const sq = [];
  for (let i = 0; i < N; i++) { const t = thetaOf(z, mask, i); sq.push({ x: z[3 * i].toPrecision(17), y: z[3 * i + 1].toPrecision(17), theta: (mask[i] ? t : fold(t)).toPrecision(17), narrow: !!mask[i] }); }
  return { L: L.toPrecision(17), tau: String(TAU), tcap: TCAP.toPrecision(17), squares: sq };
}
function loadConfig(file) { // exported config (theta + narrow) -> {z (phi repr), mask, L}
  const d = JSON.parse(fs.readFileSync(file, 'utf8')); const c = d.config_slp || d.config || d;
  const mask = new Uint8Array(N), t = new Float64Array(NV);
  c.squares.forEach((s, i) => { mask[i] = s.narrow ? 1 : 0; t[3 * i] = +s.x; t[3 * i + 1] = +s.y; t[3 * i + 2] = +s.theta; });
  return { z: fromTheta(t, mask), mask, L: +c.L };
}

// ---------------- main ----------------
function parseArgs(a) {
  const o = { _: [] };
  for (let k = 0; k < a.length; k++) { if (a[k].startsWith('--')) { const key = a[k].slice(2); if (k + 1 < a.length && !a[k + 1].startsWith('--')) { o[key] = a[k + 1]; k++; } else o[key] = true; } else o._.push(a[k]); }
  return o;
}
function out0(A) { return !!A.out; }
function tauFrom(s) { if (s === 'W' || s === undefined) return W_TAU; if (s === 'M') return M_TAU; if (s.includes('deg')) { const d = parseFloat(s) * Math.PI / 180; return Math.cos(d) + Math.sin(d); } return parseFloat(s); }

function search(A) {
  setTau(tauFrom(A.tau));
  const n = parseInt(A.n || '10'), seed = parseInt(A.seed || '1'), family = A.family || 'uniform';
  const starts = parseInt(A.starts || '10'), first = parseInt(A.first || '0'), minutes = parseFloat(A.minutes || '1e9');
  const out = A.out || null; let L0 = parseFloat(A.L0 || '4.90');
  const P = { etol: 1e-20, etolPolish: 1e-24, maxIter: parseInt(A.maxIter || '3000'), delta0: parseFloat(A.delta0 || '0.03'), deltaMin: parseFloat(A.deltaMin || '2e-5'),
    mbhMoves: parseInt(A.mbh || '40'), mbhMovesFine: parseInt(A.mbhFine || '12'), mbhDeltaCut: 1e-3, maxMin: parseInt(A.maxMin || '1500'),
    polishBelow: parseFloat(A.polishBelow || '4.76'), mode: A.mode || 'cont', moveset: A.moveset || 'v1', hops: parseInt(A.hops || '2000'),
    mbhIter: parseInt(A.mbhIter || A.maxIter || '3000'), stagn: parseInt(A.stagn || '150'), slpBelow: parseFloat(A.slpBelow || '4.72'),
    slpIters: parseInt(A.slpIters || '400'), noswap: !!A.noswap, pswap: parseFloat(A.pswap || '0.12'),
    chK: parseInt(A.chK || '16'), chMaxMin: parseInt(A.chMaxMin || '250'), chDelta0: parseFloat(A.chDelta0 || '0.01') };
  RET.root = A.retainRoot ? path.resolve(A.retainRoot) : process.cwd(); RET.batch = A.batch || (out0(A) ? path.basename(A.out) : 'nobatch'); RET.commit = A.commit || 'unknown'; RET.files = [];
  let seedCfg = null, demote = [], demoteSets = null; const perSet = parseInt(A.perSet || '2');
  if (A.demoteSets) demoteSets = String(A.demoteSets).split(';').map(t => t.split(',').filter(x => x !== '').map(Number));
  if (A.seedcfg) { seedCfg = loadSeed(A.seedcfg); demote = String(A.demote || '').split(',').filter(s => s !== '').map(Number); if (!A.L0) L0 = seedCfg.L; }
  const t0 = Date.now();
  if (out) fs.mkdirSync(out, { recursive: true });
  const logPath = out ? path.join(out, 'starts.jsonl') : null;
  let best = null, done = 0, termination = 'starts_exhausted', rec0L0 = L0;
  for (let k = first; k < first + starts; k++) {
    if ((Date.now() - t0) / 60000 > minutes) { termination = 'wall_time_limit'; break; }
    const rng = makeRng(seed, k);
    RET.seed = seed; RET.start = k; RET.rng0 = { seedA: seed, seedB: k, xoshiro_state0: rng.state0 };
    let st;
    // mix:<f1>,<f2>,...: start k uses family f[k mod len] (lets one process cover several start families)
    const fam = family.startsWith('mix:') ? family.slice(4).split(',')[k % family.slice(4).split(',').length] : family;
    RET.family = fam; CAPV.fill(TCAP);
    if (fam !== family) { const r = runFamily(fam, rng, L0, n, k); st = r; }
    else if (family === 'uniform') st = startUniform(rng, L0, n);
    else if (family === 'ringfree') st = startRingfree(rng, L0, n);
    else if (family === 'insert') st = startInsert(rng, L0, n);
    else if (family === 'framecore') st = startFramecore(rng, L0, n);
    else if (family === 'rowsband') st = startRowsband(rng, L0, n);
    else if (family === 'gapcross') st = startGapcross(rng, L0, n);
    else if (family === 'seed' && A.demoteRandom) { // class search from a demotion start: j = n - (#narrow in seed) random wide squares demoted
      const wideIdx = []; for (let i = 0; i < N; i++) if (Math.abs(fold(seedCfg.z[3 * i + 2])) > TTAU - 1e-7) wideIdx.push(i);
      const j = n - (N - wideIdx.length); if (j < 0 || j > wideIdx.length) throw new Error('demoteRandom: n incompatible with seed');
      const dem = rng.shuffle(wideIdx.slice()).slice(0, j).sort((a, b) => a - b);
      st = startSeed(seedCfg, dem, rng, parseFloat(A.jitter || '0.02')); if (A.scaleTo) { const f = parseFloat(A.scaleTo) / seedCfg.L; for (let i = 0; i < N; i++) { st.z[3 * i] *= f; st.z[3 * i + 1] *= f; } st.L0override = parseFloat(A.scaleTo); } }
    else if (family === 'seed' && demoteSets) { // demotion curves: set = demoteSets[floor(k/perSet)], first start of each set unjittered
      const si = Math.floor(k / perSet); if (si >= demoteSets.length) break;
      st = startSeed(seedCfg, demoteSets[si], rng, (k % perSet) === 0 ? 0 : parseFloat(A.jitter || '0.02')); st.meta.set_index = si; }
    else if (family === 'seed') st = startSeed(seedCfg, demote, rng, k === first && !A.jitter ? 0 : parseFloat(A.jitter || '0.02'));
    else if (family === 'caphom') { // v2: cap homotopy from a seed; set = demoteSets[floor(k/perSet)], first start of each set unjittered
      const si = Math.floor(k / perSet); if (si >= demoteSets.length) break;
      st = { caphom: { D: demoteSets[si], jitter: (k % perSet) === 0 ? 0 : parseFloat(A.jitter || '0.02') }, meta: { set_index: si, demoted: demoteSets[si] } }; }
    else if (family.startsWith('freeprefix')) { // --Lswitch may be a comma list: start k uses entry k mod len
      const Ls = String(A.Lswitch || '4.80').split(',').map(Number);
      st = startFreePrefix(rng, L0, n, family.split(':')[1] || 'uniform', Ls[k % Ls.length], P); }
    else throw new Error('unknown family ' + family);
    if (st.L0override) { rec0L0 = st.L0override; } else rec0L0 = L0;
    if (!st.caphom && (family !== 'seed' || A.demoteRandom) && st.mask.reduce((a, b) => a + b, 0) !== n) throw new Error('start mask count mismatch');
    const ts = Date.now(); EVALS = 0;
    const res = st.caphom ? caphomSolve(seedCfg, st.caphom.D, rng, P, st.caphom.jitter) : solveStart(st.z, st.mask, rec0L0, rng, P);
    if (st.caphom) st.mask = res.mask;
    const rec = { start: k, seed, family: fam, rng_init: RET.rng0, n_class: st.mask.reduce((a, b) => a + b, 0), tau: TAU, meta: st.meta, ok: res.ok, stats: res.stats, ret: [] };
    if (res.curve) rec.curve = res.curve;
    if (st.meta && st.meta.retain_prefix) rec.ret.push(st.meta.retain_prefix);
    if (res.ok) {
      let zz = res.z, LL = res.L, mm = res.mask; rec.L_mbh = LL;
      rec.ret.push(retain('mbh', zz, mm, LL));
      if (LL < P.polishBelow) { const p = polishBisect(zz, mm, LL, P); zz = p.z; LL = p.L; rec.polished = true; rec.L_bisect = LL; rec.ret.push(retain('bisect', zz, mm, LL)); }
      const rep = dilateRepair(zz, mm, LL, 0); const rr2 = residuals(rep.z, mm, rep.L);
      rec.L_repaired = rep.L; rec.res_repaired = { wall: rr2.wall, pair: rr2.pair };
      rec.ret.push(retain('repaired', rep.z, mm, rep.L));
      rec.config = exportConfig(rep.z, mm, rep.L); rec.class_info = classInfo(rep.z, mm);
      if (P.slpBelow > 0 && rep.L < P.slpBelow) {
        const sp = polishSLP(rep.z, mm, rep.L, { iters: P.slpIters }); const rs = residuals(sp.z, mm, sp.L);
        rec.L_slp = sp.L; rec.res_slp = { wall: rs.wall, pair: rs.pair }; rec.slp_accepted = sp.acc; rec.config_slp = exportConfig(sp.z, mm, sp.L); rec.class_info_slp = classInfo(sp.z, mm);
        rec.ret.push(retain('slp', sp.z, mm, sp.L));
      }
      const key = (r) => (r.L_slp !== undefined ? r.L_slp : r.L_repaired);
      rec.L_best = key(rec);
      if (!best || key(rec) < key(best)) best = rec;
    } else if (res.z) { rec.near = { L_target: res.L, E: res.stats.fixed_E_final }; rec.ret.push(retain('near', res.z, res.mask, res.L)); }
    rec.retained = rec.ret.filter(e => e.kind).map(e => e.kind + ':' + e.file);
    rec.evals = EVALS; rec.ms = Date.now() - ts;
    done++;
    if (logPath) fs.appendFileSync(logPath, JSON.stringify(rec) + '\n');
    if (!A.quiet) console.log(`start ${k} ok=${res.ok} L=${rec.L_best ? rec.L_best.toFixed(10) : '-'} wW=${rec.class_info ? (rec.class_info_slp || rec.class_info).wide_count_W : '-'} min=${res.stats.minimizations} ms=${rec.ms} best=${best ? best.L_best.toFixed(10) : '-'}`);
  }
  const summary = { runner_file: path.basename(__filename), runner_sha256: SELF_SHA256, algo_version: ALGO_VERSION, batch: RET.batch, source_commit: RET.commit,
    seed, family, n, tau: TAU, TCAP, first, starts_requested: starts, starts_done: done, termination,
    budget_note: termination === 'wall_time_limit' ? 'wall-clock experiment; prefix-reproducible only (the safety cap --minutes was hit)' : 'deterministic budget: fixed start count; every start has deterministic per-start budgets (params) and RNG makeRng(seed, start)',
    wall_seconds: (Date.now() - t0) / 1000, params: P, L0,
    seedcfg: A.seedcfg || null, demote, demoteSets, perSet, best_L: best ? best.L_best : null, best_start: best ? best.start : null,
    retained_files: RET.files, retention_rule: 'FROZEN iff L <= U_LO; NEAR_U iff U_HI <= L <= U+1e-6 or residual in (-1e-9,0) with L <= U+1e-3 (every stage)' };
  if (out) { fs.writeFileSync(path.join(out, 'summary.json'), JSON.stringify(summary, null, 1) + '\n'); if (best) fs.writeFileSync(path.join(out, 'best.json'), JSON.stringify(best, null, 1) + '\n'); }
  console.log(JSON.stringify({ done, termination, best_L: summary.best_L, best_start: summary.best_start, secs: summary.wall_seconds }));
}

function smoke() {
  // (1) gradient vs central finite differences in the class parametrisation; (2) class invariant under
  // moves and SLP; (3) E = 0 on a trivially feasible grid.
  setTau(W_TAU);
  const rng = makeRng(7, 7); let worst = 0;
  for (let rep = 0; rep < 5; rep++) {
    const st = startUniform(rng, 4.3, 10); const g = new Float64Array(NV); energy(st.z, st.mask, 4.3, g);
    for (let k = 0; k < NV; k++) { const h = 1e-6; const zp = Float64Array.from(st.z), zm = Float64Array.from(st.z); zp[k] += h; zm[k] -= h;
      const fd = (energy(zp, st.mask, 4.3, null) - energy(zm, st.mask, 4.3, null)) / (2 * h); worst = Math.max(worst, Math.abs(fd - g[k]) / (1 + Math.abs(fd))); }
  }
  const stats = {}; let viol = 0;
  for (let rep = 0; rep < 300; rep++) { const st = startGapcross(rng, 4.8, 12); const pw = perturb(st.z, st.mask, 4.8, rng, stats, { moveset: 'v3', pswap: 0.3 });
    if (pw.mask.reduce((a, b) => a + b, 0) !== 12) viol++; for (let i = 0; i < N; i++) if (pw.mask[i] && Math.abs(thetaOf(pw.w, pw.mask, i)) > TCAP) viol++; }
  const z = new Float64Array(NV), mask = new Uint8Array(N); for (let i = 0; i < N; i++) { z[3 * i] = 0.5 + (i % 5) * 1.0; z[3 * i + 1] = 0.5 + Math.floor(i / 5) * 1.0; mask[i] = i < 10 ? 1 : 0; }
  const E0 = energy(z, mask, 5, null); const r0 = residuals(z, mask, 5);
  const ok = worst < 1e-5 && viol === 0 && E0 === 0 && r0.pair >= 0 && r0.wall >= 0;
  console.log(JSON.stringify({ grad_rel_err_max: worst, class_violations_in_300_moves: viol, grid_E: E0, grid_res: r0, moves: stats, tW_deg: tW * 180 / Math.PI, tM_deg: tM * 180 / Math.PI }));
  console.log(ok ? 'SMOKE PASS' : 'SMOKE FAIL');
}

function polishCmd(A) { // node class_search.js polish IN.json OUT.json --tau W  (SLP with hard class bounds)
  setTau(tauFrom(A.tau)); const c = loadConfig(A._[1]);
  const sp = polishSLP(c.z, c.mask, c.L, { iters: parseInt(A.iters || '600') }); const rs = residuals(sp.z, c.mask, sp.L);
  const o = { source: A._[1], L_in: c.L, L_out: sp.L, residuals: { wall: rs.wall, pair: rs.pair }, accepted: sp.acc, config_slp: exportConfig(sp.z, c.mask, sp.L), class_info: classInfo(sp.z, c.mask),
    note: 'SLP with hard class bounds (floats, discovery only). Not a certificate.' };
  fs.writeFileSync(A._[2], JSON.stringify(o, null, 1) + '\n');
  console.log(JSON.stringify({ L_in: c.L, L_out: sp.L, res: o.residuals, acc: sp.acc }));
}

// v2 NEGATIVE CONTROLS (CONSTRUCTION_RULES_v2 s.1): synthetic records injected into the SAME retention function
// retain() used by every search stage. Base configuration: --cfg (a feasible float configuration, e.g. the
// N(10,W) U-level record of C03), centres scaled to the synthetic side. SYNTHETIC: these are not packings.
//   A: side U - 1e-12            -> must be FROZEN
//   B: side U + 5e-7             -> must be NEAR_U
//   C: side U + 2e-6, residuals >= 0 (dilated)            -> must NOT be retained (window upper edge)
//   D: side U + 5e-4, shifted so the wall residual is -5e-10 -> must be NEAR_U (residual window)
//   E: side U + 2e-3, same shift                            -> must NOT be retained (outside U + 1e-3)
function negcontrol(A) {
  setTau(tauFrom(A.tau || 'W'));
  RET.root = path.resolve(A.retainRoot || 'negcontrol_v2'); RET.batch = 'NEGCTRL'; RET.commit = A.commit || 'unknown'; RET.seed = 0; RET.family = 'synthetic_negative_control'; RET.rng0 = null; RET.files = [];
  const c = loadConfig(A.cfg); const Uf = 4.67553009360455095;
  const scaled = (Lt) => { const z = Float64Array.from(c.z); for (let i = 0; i < N; i++) { z[3 * i] *= Lt / c.L; z[3 * i + 1] *= Lt / c.L; } return z; };
  const shifted = (Lt) => { const z = scaled(Lt); computeVerts(z, c.mask); let mx = -Infinity; for (let q = 0; q < 4 * N; q++) mx = Math.max(mx, VX[q]); const d = (Lt - mx) + 5e-10; for (let i = 0; i < N; i++) z[3 * i] += d; return z; };
  const cases = [
    { name: 'A_U_minus_1e-12', L: Uf - 1e-12, z: scaled(Uf - 1e-12), expect: 'FROZEN' },
    { name: 'B_U_plus_5e-7', L: Uf + 5e-7, z: scaled(Uf + 5e-7), expect: 'NEAR_U' },
    { name: 'C_U_plus_2e-6', L: Uf + 2e-6, z: scaled(Uf + 2e-6), expect: null },
    { name: 'D_U_plus_5e-4_wall_-5e-10', L: Uf + 5e-4, z: shifted(Uf + 5e-4), expect: 'NEAR_U' },
    { name: 'E_U_plus_2e-3_wall_-5e-10', L: Uf + 2e-3, z: shifted(Uf + 2e-3), expect: null },
  ];
  const out = []; let pass = true;
  cases.forEach((cs, idx) => { RET.start = idx; const e = retain('negctrl_' + cs.name, cs.z, c.mask, cs.L, { SYNTHETIC_NEGATIVE_CONTROL: true, base_cfg: A.cfg });
    const ok = (e.kind || null) === cs.expect; pass = pass && ok; out.push({ case: cs.name, side: cs.L.toPrecision(17), wall: e.wall, pair: e.pair, retained_as: e.kind || null, expected: cs.expect, file: e.file || null, ok }); });
  const res = { command: 'negcontrol', runner_file: path.basename(__filename), runner_sha256: SELF_SHA256, algo_version: ALGO_VERSION, base_cfg: A.cfg, retain_root: RET.root, cases: out, NEGATIVE_CONTROLS: pass ? 'PASS' : 'FAIL',
    note: 'Synthetic records (not packings) injected into retain(), the function called after every search stage.' };
  if (A.out) fs.writeFileSync(A.out, JSON.stringify(res, null, 1) + String.fromCharCode(10));
  console.log(JSON.stringify(res, null, 1));
  if (!pass) process.exitCode = 1;
}

if (require.main === module) {
  const A = parseArgs(process.argv.slice(2)); const cmd = A._[0] || 'search';
  if (cmd === 'smoke') smoke(); else if (cmd === 'polish') polishCmd(A); else if (cmd === 'negcontrol') negcontrol(A); else if (cmd === 'sha') console.log(SELF_SHA256); else search(A);
}
module.exports = { energy, residuals, setTau, thetaOf, fold, tOf, W_TAU, M_TAU };
