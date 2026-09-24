// DISCOVERY ONLY (floating point).  Nothing produced by this file is a proof or a certificate.
// Team B worker fd2 (run 20260924-05).  The energy (exact separating-axis penetration penalties),
// the L-BFGS routine and the L-continuation are adapted, with attribution, from
// teams/team-b/runs/20260923-01/h16w/discovery/h16w_search.js (Team B worker h16w); the radius
// continuation, the square half-size parameter, the families and the deterministic iteration budget are new.
//
// Model FD_m(w): 16 closed unit squares, the first NN = 16-m NARROW (theta = tW sin(phi), so the width
// |cos|+|sin| <= w by construction; tW = asin(w/sqrt2) - pi/4), the last m FREE (theta = phi), and one open
// disk of radius r; all in [0,L]^2 with pairwise disjoint interiors.  At L = V the radius r is maximised by
// continuation + basin hopping.  r >= 1/2 at L <= V would be a candidate FD_m(w) counterexample, to be
// exported exactly and decided only by ../fd_exact.py.
//
// Budgets are DETERMINISTIC: counted L-BFGS iterations, fixed seeds, no wall-clock limits.
//
// usage: node fd_search.js <campaign> <m> <w_num/w_den> <family> <idx_from> <idx_to> <out.jsonl>
//   env (optional): ITCAP (250000), HOPS (10), MAXIT (3000), MAXSTEPS (80), SHAKES (2)
'use strict';
const fs = require('fs');
const path = require('path');

const V = 11689 / 2500;
const INPUTS = path.join(__dirname, '..', 'inputs');

// ------------------------------------------------------------------ args
const [CAMPAIGN, M_S, W_S, FAMILY, FROM_S, TO_S, OUT] = process.argv.slice(2);
const M = parseInt(M_S);
const NN = 16 - M;                       // narrow squares 0..NN-1, free squares NN..15
const W = (() => { const [a, b] = W_S.split('/'); return parseFloat(a) / (b ? parseFloat(b) : 1); })();
const tW = Math.asin(W / Math.SQRT2) - Math.PI / 4;
const ITCAP = parseInt(process.env.ITCAP || '250000');
const HOPS = parseInt(process.env.HOPS || '10');
const MAXIT = parseInt(process.env.MAXIT || '3000');
const MAXSTEPS = parseInt(process.env.MAXSTEPS || '80');
const SHAKES = parseInt(process.env.SHAKES || '2');
const RCAP = 0.5 + 2e-6;                 // float 'hit' threshold (margin for later exact export)
const NSQ = 16, NV = 3 * NSQ + 2;
let HS = 0.5;                            // square half side (0.5; inflated only in the export polish)

// ------------------------------------------------------------------ RNG
function mulberry32(a) {
  return function () {
    a |= 0; a = a + 0x6D2B79F5 | 0;
    let t = Math.imul(a ^ a >>> 15, 1 | a);
    t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t;
    return ((t ^ t >>> 14) >>> 0) / 4294967296;
  };
}
function strHash(s) { let h = 2166136261 >>> 0; for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619) >>> 0; } return h; }
let rnd = mulberry32(1);
function gauss() { let u = 0; while (u === 0) u = rnd(); const v = rnd(); return Math.sqrt(-2 * Math.log(u)) * Math.cos(2 * Math.PI * v); }
function jit(s) { return s * gauss(); }

// ------------------------------------------------------------------ model
function theta(z, i) { return i < NN ? tW * Math.sin(z[3 * i + 2]) : z[3 * i + 2]; }
function dthdphi(z, i) { return i < NN ? tW * Math.cos(z[3 * i + 2]) : 1; }
const TH = new Float64Array(NSQ), C = new Float64Array(NSQ), S = new Float64Array(NSQ), GT = new Float64Array(NSQ);

function energy(z, L, r, g) {
  let E = 0;
  if (g) g.fill(0);
  for (let i = 0; i < NSQ; i++) { TH[i] = theta(z, i); C[i] = Math.cos(TH[i]); S[i] = Math.sin(TH[i]); GT[i] = 0; }
  const h2 = 2 * HS;
  for (let i = 0; i < NSQ; i++) {        // containment
    const c = C[i], s = S[i];
    const w = h2 * (Math.abs(c) + Math.abs(s));
    const dw = h2 * ((s >= 0 ? 1 : -1) * c - (c >= 0 ? 1 : -1) * s);
    const x = z[3 * i], y = z[3 * i + 1];
    let v;
    v = w / 2 - x; if (v > 0) { E += v * v; if (g) { g[3 * i] -= 2 * v; GT[i] += v * dw; } }
    v = x + w / 2 - L; if (v > 0) { E += v * v; if (g) { g[3 * i] += 2 * v; GT[i] += v * dw; } }
    v = w / 2 - y; if (v > 0) { E += v * v; if (g) { g[3 * i + 1] -= 2 * v; GT[i] += v * dw; } }
    v = y + w / 2 - L; if (v > 0) { E += v * v; if (g) { g[3 * i + 1] += 2 * v; GT[i] += v * dw; } }
  }
  const pairCut = 8 * HS * HS;
  for (let i = 0; i < NSQ; i++) {        // pairs (separating-axis penetration)
    const xi = z[3 * i], yi = z[3 * i + 1];
    for (let j = i + 1; j < NSQ; j++) {
      const dx = z[3 * j] - xi, dy = z[3 * j + 1] - yi;
      if (dx * dx + dy * dy >= pairCut) continue;
      const p1 = dx * C[i] + dy * S[i], p2 = -dx * S[i] + dy * C[i];
      const p3 = dx * C[j] + dy * S[j], p4 = -dx * S[j] + dy * C[j];
      let k = 1, m = Math.abs(p1);
      if (Math.abs(p2) > m) { k = 2; m = Math.abs(p2); }
      if (Math.abs(p3) > m) { k = 3; m = Math.abs(p3); }
      if (Math.abs(p4) > m) { k = 4; m = Math.abs(p4); }
      const D = TH[j] - TH[i];
      const cD = Math.cos(D), sD = Math.sin(D);
      const wd = Math.abs(cD) + Math.abs(sD);
      const pen = HS * (1 + wd) - m;
      if (pen <= 0) continue;
      E += pen * pen;
      if (!g) continue;
      const f = 2 * pen;
      const dwd = (sD >= 0 ? 1 : -1) * cD - (cD >= 0 ? 1 : -1) * sD;
      GT[j] += f * HS * dwd; GT[i] -= f * HS * dwd;
      let nx, ny, sg, dproj;
      if (k === 1) { nx = C[i]; ny = S[i]; sg = p1 >= 0 ? 1 : -1; dproj = p2; }
      else if (k === 2) { nx = -S[i]; ny = C[i]; sg = p2 >= 0 ? 1 : -1; dproj = -p1; }
      else if (k === 3) { nx = C[j]; ny = S[j]; sg = p3 >= 0 ? 1 : -1; dproj = p4; }
      else { nx = -S[j]; ny = C[j]; sg = p4 >= 0 ? 1 : -1; dproj = -p3; }
      g[3 * j] -= f * sg * nx; g[3 * j + 1] -= f * sg * ny;
      g[3 * i] += f * sg * nx; g[3 * i + 1] += f * sg * ny;
      if (k <= 2) GT[i] -= f * sg * dproj; else GT[j] -= f * sg * dproj;
    }
  }
  {                                       // disk
    const n = NSQ, a = z[3 * n], b = z[3 * n + 1];
    let v;
    v = r - a; if (v > 0) { E += v * v; if (g) g[3 * n] -= 2 * v; }
    v = a - L + r; if (v > 0) { E += v * v; if (g) g[3 * n] += 2 * v; }
    v = r - b; if (v > 0) { E += v * v; if (g) g[3 * n + 1] -= 2 * v; }
    v = b - L + r; if (v > 0) { E += v * v; if (g) g[3 * n + 1] += 2 * v; }
    const cut = (r + HS * Math.SQRT2) * (r + HS * Math.SQRT2);
    for (let i = 0; i < NSQ; i++) {
      const rx = a - z[3 * i], ry = b - z[3 * i + 1];
      if (rx * rx + ry * ry >= cut) continue;
      const c = C[i], s = S[i];
      const u = rx * c + ry * s, w = -rx * s + ry * c;
      const du = Math.abs(u) - HS, dv = Math.abs(w) - HS;
      let sd, dsdu = 0, dsdv = 0;
      if (du > 0 && dv > 0) { sd = Math.hypot(du, dv); dsdu = (u >= 0 ? 1 : -1) * du / sd; dsdv = (w >= 0 ? 1 : -1) * dv / sd; }
      else if (du > 0) { sd = du; dsdu = (u >= 0 ? 1 : -1); }
      else if (dv > 0) { sd = dv; dsdv = (w >= 0 ? 1 : -1); }
      else if (du >= dv) { sd = du; dsdu = (u >= 0 ? 1 : -1); }
      else { sd = dv; dsdv = (w >= 0 ? 1 : -1); }
      const q = r - sd;
      if (q <= 0) continue;
      E += q * q;
      if (!g) continue;
      const f = -2 * q;
      const gx = f * (dsdu * c - dsdv * s), gy = f * (dsdu * s + dsdv * c);
      g[3 * n] += gx; g[3 * n + 1] += gy;
      g[3 * i] -= gx; g[3 * i + 1] -= gy;
      GT[i] += f * (dsdu * w - dsdv * u);
    }
  }
  if (g) for (let i = 0; i < NSQ; i++) g[3 * i + 2] += GT[i] * dthdphi(z, i);
  return E;
}

// float clearance of the disk position and residual separations (diagnostics only)
function sqDist(a, b, i, z) {
  const rx = a - z[3 * i], ry = b - z[3 * i + 1];
  const th = theta(z, i), c = Math.cos(th), s = Math.sin(th);
  const u = rx * c + ry * s, w = -rx * s + ry * c;
  const du = Math.abs(u) - HS, dv = Math.abs(w) - HS;
  if (du > 0 && dv > 0) return Math.hypot(du, dv);
  return Math.max(du, dv);
}
function clearance(z, L, a, b) {
  let m = Math.min(a, L - a, b, L - b);
  for (let i = 0; i < NSQ; i++) { const d = sqDist(a, b, i, z); if (d < m) m = d; }
  return m;
}
function bestSpot(z, L) {
  let best = { a: L / 2, b: L / 2, c: -1 };
  const n = 120;
  for (let ia = 0; ia <= n; ia++) for (let ib = 0; ib <= n; ib++) {
    const a = L * ia / n, b = L * ib / n;
    const c = clearance(z, L, a, b);
    if (c > best.c) best = { a, b, c };
  }
  let st = L / n;
  while (st > 1e-9) {                     // pattern search refinement
    let moved = false;
    for (const [da, db] of [[1, 0], [-1, 0], [0, 1], [0, -1], [1, 1], [1, -1], [-1, 1], [-1, -1]]) {
      const a = best.a + st * da, b = best.b + st * db;
      const c = clearance(z, L, a, b);
      if (c > best.c) { best = { a, b, c }; moved = true; break; }
    }
    if (!moved) st *= 0.5;
  }
  return best;
}
function residuals(z, L, r) {
  let wall = Infinity, pair = Infinity;
  for (let i = 0; i < NSQ; i++) { TH[i] = theta(z, i); C[i] = Math.cos(TH[i]); S[i] = Math.sin(TH[i]); }
  for (let i = 0; i < NSQ; i++) {
    const w = 2 * HS * (Math.abs(C[i]) + Math.abs(S[i])), x = z[3 * i], y = z[3 * i + 1];
    wall = Math.min(wall, x - w / 2, L - w / 2 - x, y - w / 2, L - w / 2 - y);
    for (let j = i + 1; j < NSQ; j++) {
      const dx = z[3 * j] - x, dy = z[3 * j + 1] - y;
      const m = Math.max(Math.abs(dx * C[i] + dy * S[i]), Math.abs(-dx * S[i] + dy * C[i]),
        Math.abs(dx * C[j] + dy * S[j]), Math.abs(-dx * S[j] + dy * C[j]));
      const D = TH[j] - TH[i];
      pair = Math.min(pair, m - HS * (1 + Math.abs(Math.cos(D)) + Math.abs(Math.sin(D))));
    }
  }
  const a = z[3 * NSQ], b = z[3 * NSQ + 1];
  const diskClear = clearance(z, L, a, b) - r;
  return { wall, pair, diskClear };
}

// ------------------------------------------------------------------ L-BFGS (adapted from h16w_search.js)
let ITERS = 0;
function lbfgs(z, L, r, maxit, tol) {
  const nv = NV, Mm = 8;
  const g = new Float64Array(nv), gn = new Float64Array(nv), d = new Float64Array(nv), zn = new Float64Array(nv);
  const sList = [], yList = [], rho = [];
  let E = energy(z, L, r, g);
  let it = 0, Echk = E;
  const alpha = new Float64Array(Mm);
  while (it < maxit) {
    if (E < tol) return { z, E, it, reason: 'feasible' };
    for (let k = 0; k < nv; k++) d[k] = -g[k];
    const mm = sList.length;
    for (let h = mm - 1; h >= 0; h--) {
      let a = 0; const sh = sList[h], yh = yList[h];
      for (let k = 0; k < nv; k++) a += sh[k] * d[k];
      a *= rho[h]; alpha[h] = a;
      for (let k = 0; k < nv; k++) d[k] -= a * yh[k];
    }
    if (mm > 0) {
      const sh = sList[mm - 1], yh = yList[mm - 1];
      let sy = 0, yy = 0;
      for (let k = 0; k < nv; k++) { sy += sh[k] * yh[k]; yy += yh[k] * yh[k]; }
      const gam = sy / yy;
      for (let k = 0; k < nv; k++) d[k] *= gam;
    } else {
      let gg = 0; for (let k = 0; k < nv; k++) gg += g[k] * g[k];
      const sc = Math.min(1, 0.01 / Math.sqrt(gg + 1e-300));
      for (let k = 0; k < nv; k++) d[k] *= sc;
    }
    for (let h = 0; h < mm; h++) {
      let b = 0; const sh = sList[h], yh = yList[h];
      for (let k = 0; k < nv; k++) b += yh[k] * d[k];
      b *= rho[h];
      for (let k = 0; k < nv; k++) d[k] += sh[k] * (alpha[h] - b);
    }
    let gd = 0; for (let k = 0; k < nv; k++) gd += g[k] * d[k];
    if (!(gd < 0)) {
      sList.length = 0; yList.length = 0; rho.length = 0;
      let gg = 0; for (let k = 0; k < nv; k++) gg += g[k] * g[k];
      if (gg < 1e-40) return { z, E, it, reason: 'stationary' };
      const sc = Math.min(1, 0.01 / Math.sqrt(gg));
      for (let k = 0; k < nv; k++) d[k] = -g[k] * sc;
      gd = 0; for (let k = 0; k < nv; k++) gd += g[k] * d[k];
    }
    let t = 1, En = 0, ok = false;
    for (let ls = 0; ls < 40; ls++) {
      for (let k = 0; k < nv; k++) zn[k] = z[k] + t * d[k];
      En = energy(zn, L, r, gn);
      if (En <= E + 1e-4 * t * gd) { ok = true; break; }
      t *= 0.5;
    }
    it++;
    if (!ok) {
      if (sList.length === 0) return { z, E, it, reason: 'linesearch' };
      sList.length = 0; yList.length = 0; rho.length = 0; continue;
    }
    const sv = new Float64Array(nv), yv = new Float64Array(nv);
    let sy = 0;
    for (let k = 0; k < nv; k++) { sv[k] = zn[k] - z[k]; yv[k] = gn[k] - g[k]; sy += sv[k] * yv[k]; }
    const Eold = E;
    for (let k = 0; k < nv; k++) { z[k] = zn[k]; g[k] = gn[k]; }
    E = En;
    if (sy > 1e-18) {
      sList.push(sv); yList.push(yv); rho.push(1 / sy);
      if (sList.length > Mm) { sList.shift(); yList.shift(); rho.shift(); }
    }
    if (it > 50 && Eold - E <= 0 && E > tol) return { z, E, it, reason: 'stalled' };
    // slow-progress exit (deterministic): every 250 iterations the energy must at least halve while it is
    // still far above the feasibility tolerance; otherwise the relaxation is declared infeasible
    if (it % 250 === 0) {
      if (it >= 500 && E > 1e-16 && E > 0.5 * Echk) return { z, E, it, reason: 'slow' };
      Echk = E;
    }
  }
  return { z, E, it, reason: E < tol ? 'feasible' : 'maxit' };
}
const TOL = 1e-22;
function relax(z, L, r) { const res = lbfgs(Float64Array.from(z), L, r, MAXIT, TOL); ITERS += res.it; return res; }
function budgetLeft(startIters) { return ITERS - startIters < ITCAP; }

function scaleZ(z, f) {
  const y = Float64Array.from(z);
  for (let i = 0; i <= NSQ; i++) { y[3 * i] *= f; y[3 * i + 1] *= f; }
  return y;
}
function shake(z) {
  const y = Float64Array.from(z);
  const sg = 0.003 + 0.02 * rnd();
  for (let k = 0; k < NV; k++) y[k] += sg * gauss() * ((k < 3 * NSQ && k % 3 === 2) ? 5 : 1);
  return y;
}

// feasible start at L = V with a small disk: relax at L0 (enlarging if needed), then L-continuation to V
const R0 = 0.02;
function feasibleAtV(z, L0, it0) {
  let L = Math.max(L0, V);
  z = scaleZ(z, L / L0);
  let ok = false;
  for (let k = 0; k < 40 && budgetLeft(it0); k++) {
    const res = relax(z, L, R0);
    if (res.E < TOL) { z = res.z; ok = true; break; }
    const Ln = L * 1.03; z = scaleZ(res.z, Ln / L); L = Ln;
  }
  if (!ok) return null;
  let step = 0.03, nsteps = 0;
  while (L > V && nsteps < 4 * MAXSTEPS && step > 1e-4 && budgetLeft(it0)) {
    nsteps++;
    const Lt = Math.max(V, L - step);
    let res = relax(scaleZ(z, Lt / L), Lt, R0);
    let good = res.E < TOL;
    for (let t = 0; !good && t < 3 * SHAKES; t++) { res = relax(shake(scaleZ(z, Lt / L)), Lt, R0); good = res.E < TOL; }
    if (good) { z = res.z; L = Lt; step = Math.min(step * 1.6, 0.1); } else step *= 0.5;
  }
  FEAS_L = L;
  return L === V ? z : null;
}
let FEAS_L = 0;
// alternative feasible start: at L = V, grow the square half side HS from 0.35 to 1/2 (squares shrunk, then
// inflated back by continuation; a Lubachevsky-Stillinger-like compression).  Returns z at HS = 1/2 or null.
let FEAS_HS = 0;
function growHSAtV(z, L0, it0) {
  let y = scaleZ(z, V / L0);
  let hs = 0.35;
  HS = hs;
  let res = relax(y, V, R0);
  for (let t = 0; res.E >= TOL && t < 3 * SHAKES; t++) res = relax(shake(y), V, R0);
  if (res.E >= TOL) { HS = 0.5; FEAS_HS = 0; return null; }
  y = res.z;
  let step = 0.02, nsteps = 0;
  while (hs < 0.5 && step > 1e-4 && nsteps < 4 * MAXSTEPS && budgetLeft(it0)) {
    nsteps++;
    const ht = Math.min(0.5, hs + step);
    HS = ht;
    let r2 = relax(y, V, R0);
    let good = r2.E < TOL;
    for (let t = 0; !good && t < 3 * SHAKES; t++) { r2 = relax(shake(y), V, R0); good = r2.E < TOL; }
    if (good) { y = r2.z; hs = ht; step = Math.min(step * 1.6, 0.05); } else step *= 0.5;
  }
  HS = 0.5;
  FEAS_HS = hs;
  JAMMED = y;
  return hs === 0.5 ? y : null;
}
let JAMMED = null;

// radius continuation at L = V
function growR(z, r, it0) {
  let best = { z: Float64Array.from(z), r };
  let step = 0.02, nsteps = 0;
  while (step > 1e-7 && nsteps < MAXSTEPS && best.r < RCAP && budgetLeft(it0)) {
    nsteps++;
    const rt = Math.min(best.r + step, RCAP);
    let res = relax(best.z, V, rt);
    let good = res.E < TOL;
    for (let t = 0; !good && t < SHAKES; t++) { res = relax(shake(best.z), V, rt); good = res.E < TOL; }
    if (good) { best = { z: res.z, r: rt }; step = Math.min(step * 1.6, 0.05); } else step *= 0.5;
  }
  return best;
}
// place the disk at the float best spot of a feasible square configuration and grow from there
function placeAndGrow(z, it0) {
  const sp = bestSpot(z, V);
  const y = Float64Array.from(z);
  y[3 * NSQ] = sp.a; y[3 * NSQ + 1] = sp.b;
  let r = Math.max(R0, 0.995 * sp.c);
  const res = relax(y, V, r);
  let zz = res.z;
  if (res.E >= TOL) { r = R0; const r2 = relax(y, V, R0); if (r2.E >= TOL) return null; zz = r2.z; }
  return growR(zz, r, it0);
}

// ------------------------------------------------------------------ families
// Each family returns {sq: [{x,y,th,pref}] (16 entries), disk: [a,b], L0}.  The m entries of highest pref
// become the free squares (ties broken by order); all others are narrow (tilt clamped to |theta| <= tW).
function symMap(L0) {
  const rot = Math.floor(rnd() * 4), flip = rnd() < 0.5;
  return (x, y) => {
    let X = x, Y = y;
    if (flip) { const t = X; X = Y; Y = t; }
    for (let q = 0; q < rot; q++) { const t = X; X = L0 - Y; Y = t; }
    return [X, Y];
  };
}
function randFreeTh() { return (rnd() - 0.5) * Math.PI / 2; }
function loadJSON(p) { return JSON.parse(fs.readFileSync(p, 'utf8')); }
function frac(s) { const t = String(s).split('/'); return parseFloat(t[0]) / (t.length > 1 ? parseFloat(t[1]) : 1); }
const PACK16 = ['pack16_mm_8_8_transpose.json', 'pack16_mp_rplus_m64_rot180.json', 'pack16_mp_wide_a_rot180.json',
  'pack16_pm_wide_a.json', 'pack16_pm_wide_b.json'];

function famPack16(idx) {
  const d = loadJSON(path.join(INPUTS, PACK16[idx % 5]));
  const js = [0, 0.002, 0.01, 0.03][Math.floor(idx / 5) % 4];
  const sq = [];
  const keys = d.A ? Object.keys(d.A).sort() : Object.keys(d.cores).sort();
  for (const k of keys) {
    const e = d.A ? d.A[k] : d.cores[k].concat(['0']);
    sq.push({ x: frac(e[0]) + jit(js), y: frac(e[1]) + jit(js), th: 2 * Math.atan(frac(e[2])), pref: 0 });
  }
  for (let i = 0; i < 2; i++) sq.push({ x: frac(d.T[i][0]) + jit(js), y: frac(d.T[i][1]) + jit(js), th: 2 * Math.atan(d.signs[i] * frac(d.m[i])), pref: 1 });
  return { sq, disk: [V / 2, V / 2], L0: V };
}
function witnessAB(kind) {       // H16W witnesses A/B rebuilt at L = V (gaps absorb V - 4.67)
  const sq = [], disks = [];
  if (kind === 'A') {
    const g = V - 4, lows = [0, 1, 2 + g, 3 + g];
    for (const a of lows) for (const b of lows) if (!(a === 1 && b === 1)) sq.push([a + 0.5, b + 0.5]);
    disks.push([1.5, 1.5], [2 + 0.2072, 2 + 0.2072]);
  } else {
    for (const a of [0, 1, 2, V - 1]) for (const b of [0, 1, 2]) sq.push([a + 0.5, b + 0.5]);
    for (const a of [0, 1, 2]) sq.push([a + 0.5, V - 0.5]);
    disks.push([3.45 + (V - 4.67) / 2, 3.45 + (V - 4.67) / 2], [V - 0.5, V - 0.5]);
  }
  return { sq, disks };
}
function famWitnessAB(kind, idx) {
  const { sq: s0, disks } = witnessAB(kind);
  const map = symMap(V);
  const sq = [];
  let disk;
  const variant = idx % 2;
  const pick = Math.floor(rnd() * s0.length);
  if (variant === 0) {          // disk 1 grown into a free square, disk 2 stays, one axis square designated free
    const dsw = rnd() < 0.5;
    const grow = dsw ? disks[1] : disks[0], keep = dsw ? disks[0] : disks[1];
    s0.forEach((p, i) => { const [X, Y] = map(p[0], p[1]); sq.push({ x: X + jit(0.005), y: Y + jit(0.005), th: i === pick ? randFreeTh() : 0, pref: i === pick ? 1 : 0 }); });
    const [gx, gy] = map(grow[0], grow[1]); sq.push({ x: gx + jit(0.02), y: gy + jit(0.02), th: randFreeTh(), pref: 2 });
    disk = map(keep[0], keep[1]);
  } else {                      // both disks grown into free squares, one axis square becomes the disk
    s0.forEach((p, i) => { if (i === pick) return; const [X, Y] = map(p[0], p[1]); sq.push({ x: X + jit(0.005), y: Y + jit(0.005), th: 0, pref: 0 }); });
    for (const q of disks) { const [gx, gy] = map(q[0], q[1]); sq.push({ x: gx + jit(0.02), y: gy + jit(0.02), th: randFreeTh(), pref: 2 }); }
    disk = map(s0[pick][0], s0[pick][1]);
  }
  return { sq, disk, L0: V };
}
function famWitnessC(idx) {     // witness C (14 axis + 3 disks at 23/5), centres spread to V; two disks grown
  const L0 = 4.6, f = V / L0;
  const s0 = [];
  for (const b of [0, 1]) for (const a of [0, 1, 2, 3]) s0.push([a + 0.5, b + 0.5]);
  for (const b of [2, L0 - 1]) for (const a of [0, 1, 2]) s0.push([a + 0.5, b + 0.5]);
  const disks = [[3.5, 2.5], [4.1, 3.3], [3.5, 4.1]];
  const keepIdx = idx % 3;
  const map = symMap(V);
  const sq = [];
  s0.forEach(p => { const [X, Y] = map(p[0] * f, p[1] * f); sq.push({ x: X + jit(0.005), y: Y + jit(0.005), th: 0, pref: 0 }); });
  disks.forEach((q, i) => { if (i === keepIdx) return; const [X, Y] = map(q[0] * f, q[1] * f); sq.push({ x: X + jit(0.02), y: Y + jit(0.02), th: randFreeTh(), pref: 2 }); });
  const disk = map(disks[keepIdx][0] * f, disks[keepIdx][1] * f);
  return { sq, disk, L0: V };
}
function gaps(total) { const g = [0, 1, 2, 3, 4].map(() => rnd()); const t = g.reduce((a, b) => a + b, 0); return g.map(v => v * total / t); }
function famGrid() {
  const gx = gaps(V - 4), gy = gaps(V - 4);
  const xs = [], ys = [];
  let acc = 0; for (let i = 0; i < 4; i++) { acc += gx[i]; xs.push(acc + i + 0.5); }
  acc = 0; for (let i = 0; i < 4; i++) { acc += gy[i]; ys.push(acc + i + 0.5); }
  const cells = [];
  for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++) cells.push([i, j]);
  const f1 = Math.floor(rnd() * 16);
  let f2 = Math.floor(rnd() * 15); if (f2 >= f1) f2++;
  const sq = cells.map(([i, j], k) => ({ x: xs[i] + jit(0.01), y: ys[j] + jit(0.01), th: (k === f1 || k === f2) ? randFreeTh() : jit(0.5 * tW), pref: (k === f1 || k === f2) ? 1 : 0 }));
  const [i1, j1] = cells[f1];
  const ji = Math.max(0, Math.min(2, i1 - (rnd() < 0.5 ? 1 : 0))), jj = Math.max(0, Math.min(2, j1 - (rnd() < 0.5 ? 1 : 0)));
  return { sq, disk: [(xs[ji] + xs[ji + 1]) / 2, (ys[jj] + ys[jj + 1]) / 2], L0: V };
}
function famCross(idx) {       // row gap after row a, column gap after column b (a,b in {1,2,3}); disk at the junction
  const g = V - 4;
  const a = 1 + Math.floor(rnd() * 3), b = 1 + Math.floor(rnd() * 3);
  const xs = [0, 1, 2, 3].map(i => i + 0.5 + (i >= b ? g : 0)), ys = [0, 1, 2, 3].map(j => j + 0.5 + (j >= a ? g : 0));
  const around = [[b - 1, a - 1], [b, a - 1], [b - 1, a], [b, a]];
  const pairType = idx % 2;   // 0: diagonal pair of junction cells, 1: adjacent pair
  let fr;
  if (pairType === 0) fr = rnd() < 0.5 ? [around[0], around[3]] : [around[1], around[2]];
  else { const opts = [[0, 1], [0, 2], [1, 3], [2, 3]][Math.floor(rnd() * 4)]; fr = [around[opts[0]], around[opts[1]]]; }
  const isFree = (i, j) => fr.some(p => p[0] === i && p[1] === j);
  const sq = [];
  for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++) {
    const f = isFree(i, j);
    sq.push({ x: xs[i] + jit(0.003), y: ys[j] + jit(0.003), th: f ? (Math.PI / 4) * rnd() * (rnd() < 0.5 ? 1 : -1) : jit(0.3 * tW), pref: f ? 1 : 0 });
  }
  return { sq, disk: [b + g / 2, a + g / 2], L0: V };
}
function famDiag() {           // 4x4 grid minus two cells; two 45-degree squares near the holes; disk in a hole
  const L0 = V + 0.3;
  const g = (L0 - 4) / 3;
  const pos = [0, 1, 2, 3].map(i => 0.5 + i * (1 + g));
  const h1 = [Math.floor(rnd() * 4), Math.floor(rnd() * 4)];
  const dirs = [[1, 0], [0, 1], [-1, 0], [0, -1], [1, 1], [1, -1], [-1, 1], [-1, -1]];
  let h2;
  for (let t = 0; t < 50; t++) { const d = dirs[Math.floor(rnd() * 8)]; const c = [h1[0] + d[0], h1[1] + d[1]]; if (c[0] >= 0 && c[0] < 4 && c[1] >= 0 && c[1] < 4) { h2 = c; break; } }
  const sq = [];
  for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++) {
    if ((i === h1[0] && j === h1[1]) || (i === h2[0] && j === h2[1])) continue;
    sq.push({ x: pos[i] + jit(0.01), y: pos[j] + jit(0.01), th: jit(0.5 * tW), pref: 0 });
  }
  // two free squares at 45 degrees near junctions adjacent to the holes
  const jn = (c) => [Math.max(0, Math.min(2, c[0] - (rnd() < 0.5 ? 1 : 0))), Math.max(0, Math.min(2, c[1] - (rnd() < 0.5 ? 1 : 0)))];
  const j1 = jn(h1), j2 = jn(h2);
  for (const jj of [j1, j2]) sq.push({ x: (pos[jj[0]] + pos[jj[0] + 1]) / 2 + jit(0.05), y: (pos[jj[1]] + pos[jj[1] + 1]) / 2 + jit(0.05), th: Math.PI / 4 + jit(0.1), pref: 1 });
  const dh = rnd() < 0.5 ? h1 : h2;
  return { sq, disk: [pos[dh[0]], pos[dh[1]]], L0 };
}
function famE1V() {            // E1V: one tilted square -> the disk, (m or fewer) tilted squares stay free, rest narrow
  const d = loadJSON(path.join(INPUTS, 'e1v.json'));
  const all = d.squares.map(e => ({ x: frac(e.x), y: frac(e.y), th: Math.atan2(frac(e.sin), frac(e.cos)) }));
  const tilted = all.map((e, i) => i).filter(i => Math.abs(all[i].th) > 1e-9);
  const order = tilted.slice();
  for (let i = order.length - 1; i > 0; i--) { const j = Math.floor(rnd() * (i + 1)); const t = order[i]; order[i] = order[j]; order[j] = t; }
  const diskIdx = order[0];
  const freeSet = new Set(order.slice(1, 1 + Math.min(M, 6)));
  const sq = [];
  all.forEach((e, i) => {
    if (i === diskIdx) return;
    const pref = freeSet.has(i) ? 2 : (tilted.includes(i) ? 1 : 0);
    const js = pref === 1 ? 0.0 : 0.0;
    sq.push({ x: e.x + jit(js), y: e.y + jit(js), th: e.th, pref });
  });
  return { sq, disk: [all[diskIdx].x, all[diskIdx].y], L0: V };
}
function famRandom(idx) {
  if (idx % 2 === 1) {          // random row-structured start: 14 narrow squares in 4 rows with random counts
    const counts = (rnd() < 0.5 ? [4, 4, 4, 2] : [4, 4, 3, 3]);
    for (let i = 3; i > 0; i--) { const j = Math.floor(rnd() * (i + 1)); const t = counts[i]; counts[i] = counts[j]; counts[j] = t; }
    const gy = gaps(V - 4);
    const tr = rnd() < 0.5;
    const sq = [];
    let yacc = 0;
    const slots = [];
    for (let row = 0; row < 4; row++) {
      yacc += gy[row];
      const yc = yacc + row + 0.5;
      const k = counts[row];
      const gx = gaps(V - 4).slice(0, 5);
      // positions of 4 slots; k of them get narrow squares, the others are free slots
      const xsRow = []; let xacc = 0; for (let i = 0; i < 4; i++) { xacc += gx[i]; xsRow.push(xacc + i + 0.5); }
      const perm = [0, 1, 2, 3]; for (let i = 3; i > 0; i--) { const j = Math.floor(rnd() * (i + 1)); const t = perm[i]; perm[i] = perm[j]; perm[j] = t; }
      perm.forEach((p, q) => { if (q < k) sq.push({ x: xsRow[p] + jit(0.02), y: yc + jit(0.02), th: (2 * rnd() - 1) * tW, pref: 0 }); else slots.push([xsRow[p], yc]); });
    }
    for (let f = 0; f < 2; f++) { const sl = slots[f % slots.length]; sq.push({ x: sl[0] + jit(0.1), y: sl[1] + jit(0.1), th: randFreeTh(), pref: 1 }); }
    const disk = [0.6 + rnd() * (V - 1.2), 0.6 + rnd() * (V - 1.2)];
    if (tr) { sq.forEach(e => { const t = e.x; e.x = e.y; e.y = t; e.th = -e.th; }); }
    return { sq, disk: tr ? [disk[1], disk[0]] : disk, L0: V };
  }
  const L0 = 6.0;
  const sq = [];
  for (let i = 0; i < 16; i++) sq.push({ x: 0.6 + rnd() * (L0 - 1.2), y: 0.6 + rnd() * (L0 - 1.2), th: (i >= 14) ? randFreeTh() : (2 * rnd() - 1) * tW, pref: i >= 14 ? 1 : 0 });
  return { sq, disk: [0.6 + rnd() * (L0 - 1.2), 0.6 + rnd() * (L0 - 1.2)], L0 };
}
function makeStart(family, idx) {
  if (family === 'pack16') return famPack16(idx);
  if (family === 'wA') return famWitnessAB('A', idx);
  if (family === 'wB') return famWitnessAB('B', idx);
  if (family === 'wC') return famWitnessC(idx);
  if (family === 'grid') return famGrid();
  if (family === 'cross') return famCross(idx);
  if (family === 'diag') return famDiag();
  if (family === 'e1v') return famE1V();
  if (family === 'random') return famRandom(idx);
  throw new Error('unknown family ' + family);
}
function toZ(st) {
  // stable sort by pref: the m highest-pref squares become free (indices NN..15)
  const order = st.sq.map((e, i) => i).sort((p, q) => (st.sq[p].pref - st.sq[q].pref) || (p - q));
  const z = new Float64Array(NV);
  order.forEach((k, pos) => {
    const e = st.sq[k];
    z[3 * pos] = e.x; z[3 * pos + 1] = e.y;
    if (pos < NN) { let s = e.th / tW; s = Math.max(-1, Math.min(1, s)); z[3 * pos + 2] = Math.asin(s); }
    else z[3 * pos + 2] = e.th;
  });
  z[3 * NSQ] = st.disk[0]; z[3 * NSQ + 1] = st.disk[1];
  return z;
}

// ------------------------------------------------------------------ hops
function perturb(z) {
  const y = Float64Array.from(z);
  const kind = Math.floor(rnd() * 7);
  if (kind === 0) {
    const s = [0.01, 0.03, 0.08][Math.floor(rnd() * 3)];
    for (let i = 0; i < NSQ; i++) { y[3 * i] += jit(s); y[3 * i + 1] += jit(s); y[3 * i + 2] += jit(i < NN ? 0.3 : 0.2); }
  } else if (kind === 1 && M > 0) {       // swap a free square with a narrow square (positions)
    const i = Math.floor(rnd() * NN), j = NN + Math.floor(rnd() * M);
    const ex = y[3 * j], ey = y[3 * j + 1];
    y[3 * j] = y[3 * i]; y[3 * j + 1] = y[3 * i + 1]; y[3 * j + 2] = randFreeTh();
    y[3 * i] = ex; y[3 * i + 1] = ey;
  } else if (kind === 2 && M > 0) {       // re-randomise free tilts
    for (let j = NN; j < NSQ; j++) if (rnd() < 0.7) y[3 * j + 2] = randFreeTh();
  } else if (kind === 3) {                 // swap the disk with a random square
    const i = Math.floor(rnd() * NSQ);
    const ex = y[3 * NSQ], ey = y[3 * NSQ + 1];
    y[3 * NSQ] = y[3 * i]; y[3 * NSQ + 1] = y[3 * i + 1];
    y[3 * i] = ex; y[3 * i + 1] = ey; if (i >= NN) y[3 * i + 2] = randFreeTh();
  } else if (kind === 4 && M > 0) {       // move a free square to a random place
    const j = NN + Math.floor(rnd() * M);
    y[3 * j] = 0.7 + rnd() * (V - 1.4); y[3 * j + 1] = 0.7 + rnd() * (V - 1.4); y[3 * j + 2] = randFreeTh();
  } else if (kind === 5) {                 // shift a band
    const ax = rnd() < 0.5 ? 0 : 1, lo = rnd() * V, hi = lo + 0.5 + rnd();
    const sh = jit(0.15);
    for (let i = 0; i < NSQ; i++) { const c = y[3 * i + 1 - ax]; if (c > lo && c < hi) y[3 * i + ax] += sh; }
  } else {                                 // tilt the narrow squares to random extremes
    for (let i = 0; i < NN; i++) if (rnd() < 0.3) y[3 * i + 2] = (rnd() < 0.5 ? -1 : 1) * Math.PI / 2;
  }
  return y;
}

function exportZ(z, r, L) {
  if (L === undefined) L = V;
  const sq = [];
  for (let i = 0; i < NSQ; i++) sq.push({ x: z[3 * i].toPrecision(17), y: z[3 * i + 1].toPrecision(17), theta: theta(z, i).toPrecision(17), role: i < NN ? 'narrow' : 'free' });
  return { L: L.toPrecision(17), r: r.toPrecision(17), squares: sq, disk: { x: z[3 * NSQ].toPrecision(17), y: z[3 * NSQ + 1].toPrecision(17) }, residuals: residuals(z, L, r) };
}

// ------------------------------------------------------------------ L continuation after a hit (r = RCAP)
function continueL(z) {
  let best = { z: Float64Array.from(z), L: V };
  let step = 0.01, nsteps = 0;
  while (step > 1e-7 && nsteps < MAXSTEPS) {
    nsteps++;
    const Lt = best.L - step;
    const res = relax(scaleZ(best.z, Lt / best.L), Lt, RCAP);
    if (res.E < TOL) { best = { z: res.z, L: Lt }; step = Math.min(step * 1.6, 0.05); } else step *= 0.5;
  }
  return best;
}

function gradcheck() {
  // engineering check of the analytic gradient against central differences (random overlapping configs)
  rnd = mulberry32(12345);
  let worst = 0;
  for (let trial = 0; trial < 20; trial++) {
    const z = new Float64Array(NV);
    for (let i = 0; i < NSQ; i++) { z[3 * i] = 0.3 + rnd() * 4.2; z[3 * i + 1] = 0.3 + rnd() * 4.2; z[3 * i + 2] = (rnd() - 0.5) * 3; }
    z[3 * NSQ] = 0.3 + rnd() * 4.2; z[3 * NSQ + 1] = 0.3 + rnd() * 4.2;
    HS = trial % 2 ? 0.5 : 0.5 + 1e-3;
    const r = 0.1 + 0.4 * rnd();
    const g = new Float64Array(NV);
    energy(z, V, r, g);
    for (let k = 0; k < NV; k++) {
      const h = 1e-6, zp = Float64Array.from(z), zm = Float64Array.from(z);
      zp[k] += h; zm[k] -= h;
      const fd = (energy(zp, V, r) - energy(zm, V, r)) / (2 * h);
      const err = Math.abs(fd - g[k]) / Math.max(1, Math.abs(fd));
      if (err > worst) worst = err;
    }
  }
  HS = 0.5;
  console.log('gradcheck worst relative error ' + worst.toExponential(3) + (worst < 1e-4 ? ' OK' : ' SUSPICIOUS (kinks can cause isolated mismatches)'));
}

// export polish (engineering step before the exact check): relax a stored float configuration with
// squares inflated to half side 1/2 + eta and the disk radius r_p, at its own L.  The exact checker then
// decides the rounded rational configuration with unit squares; the inflation provides the rounding margin.
// usage: node fd_search.js polish <m> <w> <in.json> <eta> <r_p> <out.json>
function polish() {
  const cfg = JSON.parse(fs.readFileSync(FAMILY, 'utf8'));
  const eta = parseFloat(FROM_S), rp = parseFloat(TO_S);
  const L = parseFloat(cfg.L);
  const z = new Float64Array(NV);
  const narrow = cfg.squares.filter(e => e.role === 'narrow'), free = cfg.squares.filter(e => e.role !== 'narrow');
  if (narrow.length !== NN || free.length !== M) throw new Error('role counts do not match m');
  narrow.concat(free).forEach((e, i) => {
    z[3 * i] = parseFloat(e.x); z[3 * i + 1] = parseFloat(e.y);
    const th = parseFloat(e.theta);
    if (i < NN) { let q = th / tW; q = Math.max(-1, Math.min(1, q)); z[3 * i + 2] = Math.asin(q); } else z[3 * i + 2] = th;
  });
  z[3 * NSQ] = parseFloat(cfg.disk.x); z[3 * NSQ + 1] = parseFloat(cfg.disk.y);
  HS = 0.5 + eta;
  const res = lbfgs(Float64Array.from(z), L, rp, 50000, 1e-26);
  const out = { note: 'export polish (floats, DISCOVERY): squares inflated to half side 1/2+eta, disk radius r_p', eta, r_p: rp, E: res.E, reason: res.reason, feasible: res.E < 1e-26 };
  const ex = exportZ(res.z, rp, L);
  ex.residuals_inflated = ex.residuals;
  HS = 0.5;
  ex.residuals_unit = residuals(res.z, L, rp);
  Object.assign(out, ex);
  fs.writeFileSync(OUT, JSON.stringify(out, null, 1) + String.fromCharCode(10));
  console.log('polish: E = ' + res.E.toExponential(3) + ' (' + res.reason + '), feasible = ' + out.feasible + ', unit residuals ' + JSON.stringify(ex.residuals_unit));
}

// 'continue in L' for a near miss: scale a stored configuration to L0 = 4.8, put the disk at radius RCAP and
// decrease L by continuation (with shakes); prints the smallest float L reached with r = 1/2 (+2e-6).
// usage: node fd_search.js lneed <m> <w> <in.json> <seed> 0 <out.json>
function lneed() {
  const cfg = JSON.parse(fs.readFileSync(FAMILY, 'utf8'));
  rnd = mulberry32(parseInt(FROM_S));
  const L0 = parseFloat(cfg.L), Lstart = 4.8;
  const z = new Float64Array(NV);
  const narrow = cfg.squares.filter(e => e.role === 'narrow'), free = cfg.squares.filter(e => e.role !== 'narrow');
  narrow.concat(free).forEach((e, i) => {
    z[3 * i] = parseFloat(e.x); z[3 * i + 1] = parseFloat(e.y);
    const th = parseFloat(e.theta);
    if (i < NN) { let q = th / tW; q = Math.max(-1, Math.min(1, q)); z[3 * i + 2] = Math.asin(q); } else z[3 * i + 2] = th;
  });
  z[3 * NSQ] = parseFloat(cfg.disk.x); z[3 * NSQ + 1] = parseFloat(cfg.disk.y);
  let y = scaleZ(z, Lstart / L0);
  let res = relax(y, Lstart, RCAP);
  for (let t = 0; res.E >= TOL && t < 3 * SHAKES; t++) res = relax(shake(y), Lstart, RCAP);
  if (res.E >= TOL) { console.log('lneed: no feasible start at L = 4.8'); return; }
  let best = { z: res.z, L: Lstart }, step = 0.01, nsteps = 0;
  while (step > 1e-7 && nsteps < 4 * MAXSTEPS) {
    nsteps++;
    const Lt = best.L - step;
    let r2 = relax(scaleZ(best.z, Lt / best.L), Lt, RCAP);
    let good = r2.E < TOL;
    for (let t = 0; !good && t < SHAKES; t++) { r2 = relax(shake(scaleZ(best.z, Lt / best.L)), Lt, RCAP); good = r2.E < TOL; }
    if (good) { best = { z: r2.z, L: Lt }; step = Math.min(step * 1.6, 0.05); } else step *= 0.5;
  }
  const ex = exportZ(best.z, RCAP, best.L);
  ex.note = 'DISCOVERY: continue in L at disk radius 1/2 + 2e-6 from ' + path.basename(FAMILY);
  ex.iters = ITERS;
  fs.writeFileSync(OUT, JSON.stringify(ex, null, 1) + String.fromCharCode(10));
  console.log('lneed: smallest float L with r = 1/2 reached from this start: ' + best.L.toFixed(9) + ' (iters ' + ITERS + ')');
}

function main() {
  if (CAMPAIGN === 'gradcheck') { gradcheck(); return; }
  if (CAMPAIGN === 'lneed') { lneed(); return; }
  if (CAMPAIGN === 'polish') { polish(); return; }
  const from = parseInt(FROM_S), to = parseInt(TO_S);
  const out = fs.openSync(OUT, 'a');
  for (let idx = from; idx < to; idx++) {
    const seed = strHash(CAMPAIGN + '|' + FAMILY + '|' + idx);
    rnd = mulberry32(seed);
    const it0 = ITERS;
    const st = makeStart(FAMILY, idx);
    const z0 = toZ(st);
    const rec = { campaign: CAMPAIGN, m: M, w: W_S, family: FAMILY, idx, seed, tool: 'fd_search.js (DISCOVERY ONLY)' };
    let zf = feasibleAtV(z0, st.L0, it0);
    rec.start_method = 'L-continuation';
    if (!zf) {
      rec.L_continuation_jammed_at = FEAS_L;
      JAMMED = null;
      zf = growHSAtV(z0, st.L0, it0);
      rec.start_method = 'half-side growth at V';
    }
    for (let rep = 0; !zf && rep < 4 && budgetLeft(it0) && JAMMED; rep++) {
      // repair: perturb the jammed half-side configuration (hop moves) and grow the half side again
      rec.half_side_jams = (rec.half_side_jams || []).concat([FEAS_HS]);
      zf = growHSAtV(perturb(perturb(JAMMED)), V, it0);
      rec.start_method = 'half-side growth at V after ' + (rep + 1) + ' repair perturbation(s)';
    }
    if (!zf) {
      rec.result = 'no feasible start at L = V within budget'; rec.half_side_reached = FEAS_HS; rec.iters = ITERS - it0;
      fs.writeSync(out, JSON.stringify(rec) + '\n'); continue;
    }
    // first: grow from the family's own disk position; second: from the float best spot
    let best = growR(zf, R0, it0);
    const alt = placeAndGrow(best.z, it0);
    if (alt && alt.r > best.r) best = alt;
    rec.r_first = best.r;
    let cur = best, acc = 0, h = 0;
    for (; h < HOPS && budgetLeft(it0) && best.r < RCAP; h++) {
      const base = rnd() < 0.7 ? best : cur;
      const y = perturb(base.z);
      const res = relax(y, V, R0);
      if (res.E >= TOL) continue;
      const g1 = placeAndGrow(res.z, it0);
      if (!g1) continue;
      if (g1.r > best.r + 1e-9) { best = g1; acc++; }
      if (g1.r > cur.r - 0.01) cur = g1;
    }
    rec.hops_done = h; rec.hops_accepted = acc;
    rec.r_best = best.r;
    rec.hit = best.r >= RCAP;
    if (rec.hit) {
      const c = continueL(best.z);
      rec.L_min_at_r_half = c.L;
      rec.hit_config_at_Lmin = exportZ(c.z, RCAP, c.L);
    }
    rec.iters = ITERS - it0;
    rec.best_config = exportZ(best.z, best.r);
    fs.writeSync(out, JSON.stringify(rec) + '\n');
    process.stderr.write(`[${CAMPAIGN} ${FAMILY} ${idx}] r_first=${rec.r_first.toFixed(6)} r_best=${best.r.toFixed(6)} iters=${rec.iters}${rec.hit ? ' *** HIT r>=1/2 at L=V ***' : ''}\n`);
  }
  fs.closeSync(out);
}

if (require.main === module) main();
module.exports = { energy, residuals };
