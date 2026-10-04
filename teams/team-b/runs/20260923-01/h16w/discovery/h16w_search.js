// DISCOVERY ONLY (floating point).  Nothing produced by this file is a proof.
// Team B worker h16w (run 20260923-01).  Adapted, with attribution, from
// teams/team-b/runs/20260923-01/h16/discovery/h16search.js at producer commit 370fcae
// (energy, exact SAT penetration penalties, L-BFGS, continuation copied; mode and starts new).
//
// Mode h16w: 15 narrow unit squares with theta = t_{w1} sin(phi) (width <= w1 by construction),
// one unit square Z of free orientation (index 15), one open disk of radius 1/2; all inside
// [0,L]^2 with pairwise disjoint interiors; minimise L (continuation + basin hopping).
// A result with L <= V and zero penalty would be a candidate H16W counterexample at w1
// (then exported exactly and checked by h16w_exact.py).
//
// usage: W1=<w1> node h16w_search.js <family> <seed> <nstarts> <hops> <seconds> <out.json>
//   families: wA, wAz2, wB, wBz2, gridm1, cross, random, djunc
'use strict';
const fs = require('fs');
const W1 = parseFloat(process.env.W1 || '1.0958');
const W = W1;
const tW = Math.asin(W / Math.SQRT2) - Math.PI / 4;
const V = 11689 / 2500;
const U = 4.67553009360455;

// ------------------------------------------------------------------ RNG
function mulberry32(a) {
  return function () {
    a |= 0; a = a + 0x6D2B79F5 | 0;
    let t = Math.imul(a ^ a >>> 15, 1 | a);
    t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t;
    return ((t ^ t >>> 14) >>> 0) / 4294967296;
  };
}
let rnd = mulberry32(1);
function gauss() {
  let u = 0, v = 0;
  while (u === 0) u = rnd();
  v = rnd();
  return Math.sqrt(-2 * Math.log(u)) * Math.cos(2 * Math.PI * v);
}

// ------------------------------------------------------------------ model
// z layout: for i < n: z[3i]=x, z[3i+1]=y, z[3i+2]=phi ; disk mode: z[3n]=a, z[3n+1]=b
// narrow: theta = tW sin(phi); wide (sq17, i = 16): theta = pi/4 + (pi/4 - tW) sin(phi)
let MODE = 'disk';   // h16w uses the 'disk' energy branch with square 15 = Z (free tilt)
let NSQ = 16;          // number of squares (15 narrow + Z)
let NV = 50;
const ZI = 15;
let BOXH = 0.5 / Math.SQRT2;   // box mode: half side of the empty axis-parallel box
function setMode(m) {
  MODE = m;
  NSQ = (m === 'sq17') ? 17 : 16;
  NV = 3 * NSQ + (m === 'sq17' ? 0 : 2);
  if (m === 'box' && process.env.BOXSIDE) BOXH = parseFloat(process.env.BOXSIDE) / 2;
}
function theta(z, i) {
  if (i === ZI) return z[3 * i + 2];          // Z: arbitrary orientation
  return tW * Math.sin(z[3 * i + 2]);          // narrow: |theta| <= t_{w1}
}
function dthdphi(z, i) {
  if (i === ZI) return 1;
  return tW * Math.cos(z[3 * i + 2]);
}
function phiFromTheta(th, wide) {
  if (wide) {
    let s = (th - Math.PI / 4) / (Math.PI / 4 - tW);
    s = Math.max(-1, Math.min(1, s));
    return Math.asin(s);
  }
  let s = th / tW; s = Math.max(-1, Math.min(1, s));
  return Math.asin(s);
}

const TH = new Float64Array(20), C = new Float64Array(20), S = new Float64Array(20);
const GT = new Float64Array(20);   // dE/dtheta accumulators

// returns energy, fills g (length NV) if g given
function energy(z, L, g) {
  const n = NSQ;
  let E = 0;
  if (g) g.fill(0);
  for (let i = 0; i < n; i++) {
    TH[i] = theta(z, i); C[i] = Math.cos(TH[i]); S[i] = Math.sin(TH[i]); GT[i] = 0;
  }
  // containment
  for (let i = 0; i < n; i++) {
    const c = C[i], s = S[i];
    const ac = Math.abs(c), as = Math.abs(s);
    const w = ac + as;
    const dw = (s >= 0 ? 1 : -1) * c - (c >= 0 ? 1 : -1) * s;   // dw/dtheta
    const x = z[3 * i], y = z[3 * i + 1];
    let v;
    v = w / 2 - x; if (v > 0) { E += v * v; if (g) { g[3 * i] -= 2 * v; GT[i] += v * dw; } }
    v = x + w / 2 - L; if (v > 0) { E += v * v; if (g) { g[3 * i] += 2 * v; GT[i] += v * dw; } }
    v = w / 2 - y; if (v > 0) { E += v * v; if (g) { g[3 * i + 1] -= 2 * v; GT[i] += v * dw; } }
    v = y + w / 2 - L; if (v > 0) { E += v * v; if (g) { g[3 * i + 1] += 2 * v; GT[i] += v * dw; } }
  }
  // pairs
  for (let i = 0; i < n; i++) {
    const xi = z[3 * i], yi = z[3 * i + 1];
    for (let j = i + 1; j < n; j++) {
      const dx = z[3 * j] - xi, dy = z[3 * j + 1] - yi;
      if (dx * dx + dy * dy >= 2) continue;   // circumradii sqrt2/2 each
      const p1 = dx * C[i] + dy * S[i];
      const p2 = -dx * S[i] + dy * C[i];
      const p3 = dx * C[j] + dy * S[j];
      const p4 = -dx * S[j] + dy * C[j];
      let k = 1, m = Math.abs(p1);
      if (Math.abs(p2) > m) { k = 2; m = Math.abs(p2); }
      if (Math.abs(p3) > m) { k = 3; m = Math.abs(p3); }
      if (Math.abs(p4) > m) { k = 4; m = Math.abs(p4); }
      const D = TH[j] - TH[i];
      const cD = Math.cos(D), sD = Math.sin(D);
      const wd = Math.abs(cD) + Math.abs(sD);
      const pen = (1 + wd) / 2 - m;
      if (pen <= 0) continue;
      E += pen * pen;
      if (!g) continue;
      const f = 2 * pen;
      const dwd = (sD >= 0 ? 1 : -1) * cD - (cD >= 0 ? 1 : -1) * sD;
      GT[j] += f * 0.5 * dwd; GT[i] -= f * 0.5 * dwd;
      let nx, ny, sg, dproj_dth;
      if (k === 1) { nx = C[i]; ny = S[i]; sg = p1 >= 0 ? 1 : -1; dproj_dth = p2; }
      else if (k === 2) { nx = -S[i]; ny = C[i]; sg = p2 >= 0 ? 1 : -1; dproj_dth = -p1; }
      else if (k === 3) { nx = C[j]; ny = S[j]; sg = p3 >= 0 ? 1 : -1; dproj_dth = p4; }
      else { nx = -S[j]; ny = C[j]; sg = p4 >= 0 ? 1 : -1; dproj_dth = -p3; }
      // pen = ... - sg*proj ; proj = d.n , d = c_j - c_i
      g[3 * j] -= f * sg * nx; g[3 * j + 1] -= f * sg * ny;
      g[3 * i] += f * sg * nx; g[3 * i + 1] += f * sg * ny;
      if (k <= 2) GT[i] -= f * sg * dproj_dth; else GT[j] -= f * sg * dproj_dth;
    }
  }
  if (MODE === 'disk') {
    const a = z[3 * n], b = z[3 * n + 1];
    let v;
    v = 0.5 - a; if (v > 0) { E += v * v; if (g) g[3 * n] -= 2 * v; }
    v = a - L + 0.5; if (v > 0) { E += v * v; if (g) g[3 * n] += 2 * v; }
    v = 0.5 - b; if (v > 0) { E += v * v; if (g) g[3 * n + 1] -= 2 * v; }
    v = b - L + 0.5; if (v > 0) { E += v * v; if (g) g[3 * n + 1] += 2 * v; }
    for (let i = 0; i < n; i++) {
      const rx = a - z[3 * i], ry = b - z[3 * i + 1];
      if (rx * rx + ry * ry >= 1.4572) continue;  // (1/2 + sqrt2/2)^2 = 1.4571...
      const c = C[i], s = S[i];
      const u = rx * c + ry * s, w = -rx * s + ry * c;
      const du = Math.abs(u) - 0.5, dv = Math.abs(w) - 0.5;
      let sd, dsdu = 0, dsdv = 0;
      if (du > 0 && dv > 0) { sd = Math.hypot(du, dv); dsdu = (u >= 0 ? 1 : -1) * du / sd; dsdv = (w >= 0 ? 1 : -1) * dv / sd; }
      else if (du > 0) { sd = du; dsdu = (u >= 0 ? 1 : -1); }
      else if (dv > 0) { sd = dv; dsdv = (w >= 0 ? 1 : -1); }
      else if (du >= dv) { sd = du; dsdu = (u >= 0 ? 1 : -1); }
      else { sd = dv; dsdv = (w >= 0 ? 1 : -1); }
      const q = 0.5 - sd;
      if (q <= 0) continue;
      E += q * q;
      if (!g) continue;
      const f = -2 * q;  // dE/dsd
      // du/dP = e1=(c,s), dv/dP = e2=(-s,c); du/dC = -e1; dv/dC = -e2; du/dth = w; dv/dth = -u
      const gx = f * (dsdu * c - dsdv * s), gy = f * (dsdu * s + dsdv * c);
      g[3 * n] += gx; g[3 * n + 1] += gy;
      g[3 * i] -= gx; g[3 * i + 1] -= gy;
      GT[i] += f * (dsdu * w - dsdv * u);
    }
  }
  if (MODE === 'box') {
    // empty open axis-parallel box of half side BOXH centred at (a, b)
    const a = z[3 * n], b = z[3 * n + 1], h = BOXH;
    let v;
    v = h - a; if (v > 0) { E += v * v; if (g) g[3 * n] -= 2 * v; }
    v = a - L + h; if (v > 0) { E += v * v; if (g) g[3 * n] += 2 * v; }
    v = h - b; if (v > 0) { E += v * v; if (g) g[3 * n + 1] -= 2 * v; }
    v = b - L + h; if (v > 0) { E += v * v; if (g) g[3 * n + 1] += 2 * v; }
    for (let i = 0; i < n; i++) {
      const dx = z[3 * i] - a, dy = z[3 * i + 1] - b;
      const c = C[i], s = S[i];
      const ac = Math.abs(c), as = Math.abs(s), w = ac + as;
      const dw = (s >= 0 ? 1 : -1) * c - (c >= 0 ? 1 : -1) * s;
      const q1 = h + w / 2 - Math.abs(dx);
      const q2 = h + w / 2 - Math.abs(dy);
      const pu = dx * c + dy * s, pv = -dx * s + dy * c;
      const q3 = 0.5 + h * w - Math.abs(pu);
      const q4 = 0.5 + h * w - Math.abs(pv);
      let k = 1, pen = q1;
      if (q2 < pen) { k = 2; pen = q2; }
      if (q3 < pen) { k = 3; pen = q3; }
      if (q4 < pen) { k = 4; pen = q4; }
      if (pen <= 0) continue;
      E += pen * pen;
      if (!g) continue;
      const f = 2 * pen;
      if (k === 1) { const sg = dx >= 0 ? 1 : -1; g[3 * i] -= f * sg; g[3 * n] += f * sg; GT[i] += f * 0.5 * dw; }
      else if (k === 2) { const sg = dy >= 0 ? 1 : -1; g[3 * i + 1] -= f * sg; g[3 * n + 1] += f * sg; GT[i] += f * 0.5 * dw; }
      else if (k === 3) { const sg = pu >= 0 ? 1 : -1; g[3 * i] -= f * sg * c; g[3 * i + 1] -= f * sg * s; g[3 * n] += f * sg * c; g[3 * n + 1] += f * sg * s; GT[i] += f * (h * dw - sg * pv); }
      else { const sg = pv >= 0 ? 1 : -1; g[3 * i] += f * sg * s; g[3 * i + 1] -= f * sg * c; g[3 * n] -= f * sg * s; g[3 * n + 1] += f * sg * c; GT[i] += f * (h * dw + sg * pu); }
    }
  }
  if (g) for (let i = 0; i < n; i++) g[3 * i + 2] += GT[i] * dthdphi(z, i);
  return E;
}

// residual report: min pair separation, min wall, min disk clearance (floats)
function residuals(z, L) {
  const n = NSQ;
  for (let i = 0; i < n; i++) { TH[i] = theta(z, i); C[i] = Math.cos(TH[i]); S[i] = Math.sin(TH[i]); }
  let wall = Infinity, pair = Infinity, disk = Infinity;
  for (let i = 0; i < n; i++) {
    const w = Math.abs(C[i]) + Math.abs(S[i]);
    const x = z[3 * i], y = z[3 * i + 1];
    wall = Math.min(wall, x - w / 2, L - w / 2 - x, y - w / 2, L - w / 2 - y);
    for (let j = i + 1; j < n; j++) {
      const dx = z[3 * j] - x, dy = z[3 * j + 1] - y;
      const m = Math.max(Math.abs(dx * C[i] + dy * S[i]), Math.abs(-dx * S[i] + dy * C[i]),
        Math.abs(dx * C[j] + dy * S[j]), Math.abs(-dx * S[j] + dy * C[j]));
      const D = TH[j] - TH[i];
      const sep = m - (1 + Math.abs(Math.cos(D)) + Math.abs(Math.sin(D))) / 2;
      pair = Math.min(pair, sep);
    }
  }
  if (MODE === 'disk') {
    const a = z[3 * n], b = z[3 * n + 1];
    wall = Math.min(wall, a - 0.5, L - 0.5 - a, b - 0.5, L - 0.5 - b);
    for (let i = 0; i < n; i++) {
      const rx = a - z[3 * i], ry = b - z[3 * i + 1];
      const u = rx * C[i] + ry * S[i], w = -rx * S[i] + ry * C[i];
      const du = Math.abs(u) - 0.5, dv = Math.abs(w) - 0.5;
      let sd;
      if (du > 0 && dv > 0) sd = Math.hypot(du, dv); else sd = Math.max(du, dv);
      disk = Math.min(disk, sd - 0.5);
    }
  }
  if (MODE === 'box') {
    const a = z[3 * n], b = z[3 * n + 1], h = BOXH;
    wall = Math.min(wall, a - h, L - h - a, b - h, L - h - b);
    for (let i = 0; i < n; i++) {
      const dx = z[3 * i] - a, dy = z[3 * i + 1] - b, c = C[i], s = S[i], w = Math.abs(c) + Math.abs(s);
      const sep = Math.max(Math.abs(dx) - h - w / 2, Math.abs(dy) - h - w / 2,
        Math.abs(dx * c + dy * s) - 0.5 - h * w, Math.abs(-dx * s + dy * c) - 0.5 - h * w);
      disk = Math.min(disk, sep);
    }
  }
  return { wall, pair, disk };
}

// ------------------------------------------------------------------ L-BFGS
function lbfgs(z, L, maxit, tol) {
  const nv = NV, M = 8;
  const g = new Float64Array(nv), gn = new Float64Array(nv), d = new Float64Array(nv), zn = new Float64Array(nv);
  const sList = [], yList = [], rho = [];
  let E = energy(z, L, g);
  let it = 0;
  const alpha = new Float64Array(M);
  while (it < maxit) {
    if (E < tol) return { z, E, it, reason: 'feasible' };
    // direction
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
    if (!(gd < 0)) {   // reset
      sList.length = 0; yList.length = 0; rho.length = 0;
      let gg = 0; for (let k = 0; k < nv; k++) gg += g[k] * g[k];
      if (gg < 1e-40) return { z, E, it, reason: 'stationary' };
      const sc = Math.min(1, 0.01 / Math.sqrt(gg));
      for (let k = 0; k < nv; k++) d[k] = -g[k] * sc;
      gd = 0; for (let k = 0; k < nv; k++) gd += g[k] * d[k];
    }
    // backtracking
    let t = 1, En = 0, ok = false;
    for (let ls = 0; ls < 40; ls++) {
      for (let k = 0; k < nv; k++) zn[k] = z[k] + t * d[k];
      En = energy(zn, L, gn);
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
      if (sList.length > M) { sList.shift(); yList.shift(); rho.shift(); }
    }
    if (Eold - E < 1e-16 * Eold && E > tol) {
      // stalled
      if (it > 50 && Eold - E <= 0) return { z, E, it, reason: 'stalled' };
    }
  }
  return { z, E, it, reason: E < tol ? 'feasible' : 'maxit' };
}

function scaleZ(z, f) {
  const y = Float64Array.from(z);
  for (let i = 0; i < NSQ; i++) { y[3 * i] *= f; y[3 * i + 1] *= f; }
  if (MODE !== 'sq17') { y[3 * NSQ] *= f; y[3 * NSQ + 1] *= f; }
  return y;
}

const TOL = 1e-22;
const SHAKES = parseInt(process.env.SHAKES || '3');
let EVALS = 0, SHAKE_OK = 0;
function relax(z, L, maxit) { const r = lbfgs(Float64Array.from(z), L, maxit || 4000, TOL); EVALS += r.it; return r; }

// make feasible by enlarging L if necessary
function feasibleStart(z, L) {
  for (let k = 0; k < 40; k++) {
    const r = relax(z, L, 6000);
    if (r.E < TOL) return { z: r.z, L };
    const Ln = L * 1.03;
    z = scaleZ(r.z, Ln / L); L = Ln;
  }
  return null;
}

function continuation(z, L, opts) {
  let best = { z: Float64Array.from(z), L };
  let step = opts.step0 || 0.03;
  let nsteps = 0;
  while (step > (opts.minStep || 2e-7) && nsteps < (opts.maxSteps || 400)) {
    nsteps++;
    const Lt = best.L - step;
    const r = relax(scaleZ(best.z, Lt / best.L), Lt, opts.maxit || 4000);
    if (r.E < TOL) { best = { z: r.z, L: Lt }; step = Math.min(step * 1.6, 0.1); continue; }
    let ok = false;
    for (let t = 0; t < (opts.shakes || 0); t++) {
      const y = scaleZ(best.z, Lt / best.L);
      const sg = 0.003 + 0.02 * rnd();
      for (let k = 0; k < NV; k++) y[k] += sg * gauss() * ((k < 3 * NSQ && k % 3 === 2) ? 5 : 1);
      const r2 = relax(y, Lt, opts.maxit || 4000);
      if (r2.E < TOL) { best = { z: r2.z, L: Lt }; ok = true; SHAKE_OK++; break; }
    }
    if (!ok) step *= 0.5;
  }
  return best;
}

// ------------------------------------------------------------------ starts (new for h16w)
function zeros() { return new Float64Array(NV); }
function setSq(z, i, x, y, th) {
  z[3 * i] = x; z[3 * i + 1] = y;
  if (i === ZI) { z[3 * i + 2] = th; return; }
  let s = th / tW; s = Math.max(-1, Math.min(1, s)); z[3 * i + 2] = Math.asin(s);
}
function setDisk(z, x, y) { z[3 * NSQ] = x; z[3 * NSQ + 1] = y; }
function jit(s) { return s * gauss(); }
function randTh(scale) { return Math.max(-tW, Math.min(tW, scale * (2 * rnd() - 1))); }
function symMap(L0, rot, flip) {
  return (x, y) => {
    let X = x, Y = y;
    if (flip) { const t = X; X = Y; Y = t; }
    for (let r = 0; r < rot; r++) { const t = X; X = L0 - Y; Y = t; }
    return [X, Y];
  };
}

function makeStart(family) {
  const z = zeros();
  let L0 = 4.8;
  if (family === 'wA' || family === 'wAz2') {
    // witness A pattern (15 axis squares, hole [1,2]^2, disks (1.5,1.5),(2.207,2.207) at 4.67);
    // wA: Z replaces the hole disk; wAz2: Z replaces the junction disk
    const g = 0.67 + 0.05 * rnd(); L0 = 4 + g + 0.02;
    const lows = [0, 1, 2 + g, 3 + g];
    let k = 0;
    const map = symMap(L0, Math.floor(rnd() * 4), rnd() < 0.5);
    for (const a of lows) for (const b of lows) {
      if (a === 1 && b === 1) continue;
      const [X, Y] = map(a + 0.5, b + 0.5);
      setSq(z, k++, X + jit(0.005), Y + jit(0.005), randTh(0.3 * tW));
    }
    const d1 = map(1.5, 1.5), d2 = map(2 + 0.2072, 2 + 0.2072);
    const zc = family === 'wA' ? d1 : d2, dc = family === 'wA' ? d2 : d1;
    setSq(z, ZI, zc[0] + jit(0.02), zc[1] + jit(0.02), (rnd() - 0.5) * 1.5);
    setDisk(z, dc[0] + jit(0.02), dc[1] + jit(0.02));
  } else if (family === 'wB' || family === 'wBz2') {
    L0 = 4.69;
    let k = 0;
    const map = symMap(L0, Math.floor(rnd() * 4), rnd() < 0.5);
    for (const a of [0, 1, 2, L0 - 1]) for (const b of [0, 1, 2]) {
      const [X, Y] = map(a + 0.5, b + 0.5); setSq(z, k++, X + jit(0.005), Y + jit(0.005), randTh(0.3 * tW));
    }
    for (const a of [0, 1, 2]) { const [X, Y] = map(a + 0.5, L0 - 0.5); setSq(z, k++, X + jit(0.005), Y + jit(0.005), randTh(0.3 * tW)); }
    const d1 = map(3.45, 3.45), d2 = map(L0 - 0.5, L0 - 0.5);
    const zc = family === 'wB' ? d2 : d1, dc = family === 'wB' ? d1 : d2;
    setSq(z, ZI, zc[0] + jit(0.02), zc[1] + jit(0.02), (rnd() - 0.5) * 1.5);
    setDisk(z, dc[0] + jit(0.02), dc[1] + jit(0.02));
  } else if (family === 'gridm1') {
    // jittered 4x4 grid with random column/row gaps; Z takes one cell, the disk a nearby junction
    L0 = 4.9;
    const gx = [0, 1, 2, 3].map(() => rnd()), gy = [0, 1, 2, 3].map(() => rnd());
    const norm = (gs) => { const t = gs.reduce((a, b) => a + b, 0) + rnd(); return gs.map(v => v * (L0 - 4) / t); };
    const ox = norm(gx), oy = norm(gy);
    const xs = [], ys = [];
    let acc = 0; for (let i = 0; i < 4; i++) { acc += ox[i]; xs.push(acc + i + 0.5); }
    acc = 0; for (let i = 0; i < 4; i++) { acc += oy[i]; ys.push(acc + i + 0.5); }
    const zi = Math.floor(rnd() * 4), zj = Math.floor(rnd() * 4);
    let k = 0;
    for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++) {
      if (i === zi && j === zj) setSq(z, ZI, xs[i] + jit(0.02), ys[j] + jit(0.02), (rnd() - 0.5) * 1.5);
      else setSq(z, k++, xs[i] + jit(0.01), ys[j] + jit(0.01), randTh(tW));
    }
    const di = Math.max(0, Math.min(2, zi + (rnd() < 0.5 ? -1 : 0))), dj = Math.max(0, Math.min(2, zj + (rnd() < 0.5 ? -1 : 0)));
    setDisk(z, (xs[di] + xs[di + 1]) / 2 + jit(0.05), (ys[dj] + ys[dj + 1]) / 2 + jit(0.05));
  } else if (family === 'cross') {
    L0 = 4.75;
    let k = 0;
    const zpick = Math.floor(rnd() * 16);
    let idx = 0;
    for (let bx = 0; bx < 2; bx++) for (let by = 0; by < 2; by++) {
      const ox = bx === 0 ? 0 : L0 - 2, oy = by === 0 ? 0 : L0 - 2;
      for (let i = 0; i < 2; i++) for (let j = 0; j < 2; j++) {
        const cx = ox + i + 0.5, cy = oy + j + 0.5;
        if (idx++ === zpick) setSq(z, ZI, cx + jit(0.01), cy + jit(0.01), (rnd() - 0.5) * 1.5);
        else setSq(z, k++, cx + jit(0.003), cy + jit(0.003), randTh(0.5 * tW));
      }
    }
    setDisk(z, L0 / 2 + jit(0.02), L0 / 2 + jit(0.02));
  } else if (family === 'djunc') {
    // D at a random slot of a 4x4 grid, Z (near 45 deg) at a random junction, narrow squares elsewhere
    L0 = 4.9;
    const g = (L0 - 4) / 3;
    const xs = [0, 1, 2, 3].map(i => 0.5 + i * (1 + g)), ys = xs;
    const di = Math.floor(rnd() * 4), dj = Math.floor(rnd() * 4);
    const ji = Math.floor(rnd() * 3), jj = Math.floor(rnd() * 3);
    let k = 0;
    for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++) {
      if (i === di && j === dj) { setDisk(z, xs[i] + jit(0.01), ys[j] + jit(0.01)); continue; }
      if (k < 15) setSq(z, k++, xs[i] + jit(0.01), ys[j] + jit(0.01), randTh(0.5 * tW));
    }
    setSq(z, ZI, (xs[ji] + xs[ji + 1]) / 2 + jit(0.02), (ys[jj] + ys[jj + 1]) / 2 + jit(0.02), Math.PI / 4 + (rnd() - 0.5) * 0.3);
  } else if (family === 'random') {
    L0 = 6.0;
    for (let i = 0; i < 15; i++) setSq(z, i, 0.6 + rnd() * (L0 - 1.2), 0.6 + rnd() * (L0 - 1.2), randTh(tW));
    setSq(z, ZI, 0.8 + rnd() * (L0 - 1.6), 0.8 + rnd() * (L0 - 1.6), (rnd() - 0.5) * 1.5);
    setDisk(z, 0.6 + rnd() * (L0 - 1.2), 0.6 + rnd() * (L0 - 1.2));
  } else throw new Error('unknown family ' + family);
  return { z, L0 };
}

// ------------------------------------------------------------------ hops
function perturb(z, L) {
  const y = Float64Array.from(z);
  const kind = Math.floor(rnd() * 6);
  if (kind === 0) {           // global jitter
    const s = [0.01, 0.03, 0.08][Math.floor(rnd() * 3)];
    for (let i = 0; i < NSQ; i++) { y[3 * i] += jit(s); y[3 * i + 1] += jit(s); y[3 * i + 2] += jit(0.3); }
    y[3 * NSQ] += jit(s); y[3 * NSQ + 1] += jit(s);
  } else if (kind === 1) {    // swap the disk with a random narrow square
    const i = Math.floor(rnd() * 15);
    const ex = y[3 * NSQ], ey = y[3 * NSQ + 1];
    y[3 * NSQ] = y[3 * i]; y[3 * NSQ + 1] = y[3 * i + 1];
    y[3 * i] = ex; y[3 * i + 1] = ey; y[3 * i + 2] = (2 * rnd() - 1) * 1.5;
  } else if (kind === 2) {    // swap Z with a random narrow square
    const i = Math.floor(rnd() * 15);
    const ex = y[3 * ZI], ey = y[3 * ZI + 1];
    y[3 * ZI] = y[3 * i]; y[3 * ZI + 1] = y[3 * i + 1]; y[3 * ZI + 2] = (rnd() - 0.5) * 1.5;
    y[3 * i] = ex; y[3 * i + 1] = ey;
  } else if (kind === 3) {    // re-randomise tilts of a random subset, incl. Z
    for (let i = 0; i < 15; i++) if (rnd() < 0.3) y[3 * i + 2] = (2 * rnd() - 1) * 1.5;
    if (rnd() < 0.5) y[3 * ZI + 2] = (rnd() - 0.5) * 1.5;
  } else if (kind === 4) {    // relocate the disk to a random place
    y[3 * NSQ] = 0.5 + rnd() * (L - 1); y[3 * NSQ + 1] = 0.5 + rnd() * (L - 1);
  } else {                    // shift a random row/column band
    const ax = rnd() < 0.5 ? 0 : 1, lo = rnd() * L, hi = lo + 0.5 + rnd();
    const sh = jit(0.15);
    for (let i = 0; i < NSQ; i++) { const c = y[3 * i + 1 - ax]; if (c > lo && c < hi) y[3 * i + ax] += sh; }
  }
  return y;
}

function exportZ(z, L) {
  const sq = [];
  for (let i = 0; i < NSQ; i++) sq.push({ x: z[3 * i].toPrecision(17), y: z[3 * i + 1].toPrecision(17), theta: theta(z, i).toPrecision(17), role: i === ZI ? 'Z' : 'narrow' });
  const o = { L: L.toPrecision(17), squares: sq, disk: { x: z[3 * NSQ].toPrecision(17), y: z[3 * NSQ + 1].toPrecision(17), r: '0.5' } };
  o.residuals = residuals(z, L);
  const th = theta(z, ZI); o.Z_width = Math.abs(Math.cos(th)) + Math.abs(Math.sin(th));
  return o;
}

function main() {
  const [family, seedS, nstartsS, hopsS, secS, out] = process.argv.slice(2);
  setMode('disk');
  const seed = parseInt(seedS), nstarts = parseInt(nstartsS), hops = parseInt(hopsS), secs = parseFloat(secS);
  rnd = mulberry32(seed * 7919 + 101);
  const t0 = Date.now();
  const rec = { tool: 'h16w_search.js', mode: 'h16w (15 narrow + free Z + disk)', w1: W1, t_w1_deg: tW * 180 / Math.PI, family, seed, nstarts_requested: nstarts, hops_per_start: hops, seconds_budget: secs, runs: [], note: 'DISCOVERY ONLY (floats); no lower-bound implication; feasible means energy < 1e-22 (penalties ~1e-11)' };
  let gbest = null;
  for (let s = 0; s < nstarts; s++) {
    if ((Date.now() - t0) / 1000 > secs) { rec.stop = 'time budget'; break; }
    const { z, L0 } = makeStart(family);
    const fs0 = feasibleStart(z, L0);
    if (!fs0) { rec.runs.push({ start: s, result: 'no feasible start' }); continue; }
    let best = continuation(fs0.z, fs0.L, { step0: 0.03, shakes: SHAKES });
    const firstL = best.L;
    let acc = 0, h = 0;
    for (; h < hops; h++) {
      if ((Date.now() - t0) / 1000 > secs) break;
      const Lh = best.L * 1.015;
      const y = perturb(scaleZ(best.z, Lh / best.L), Lh);
      const f = feasibleStart(y, Lh);
      if (!f) continue;
      const c = continuation(f.z, f.L, { step0: 0.01, shakes: SHAKES });
      if (c.L < best.L - 1e-9) { best = c; acc++; }
    }
    const r = residuals(best.z, best.L);
    const th = theta(best.z, ZI);
    rec.runs.push({ start: s, L_after_continuation: firstL, L_best: best.L, hops_done: h, hops_accepted: acc, residuals: r, Z_tilt_deg: th * 180 / Math.PI });
    if (!gbest || best.L < gbest.L) gbest = { z: best.z, L: best.L, start: s };
    process.stderr.write(`[${family} s${seed}] start ${s}: cont=${firstL.toFixed(6)} best=${best.L.toFixed(7)} (hops ${h}, acc ${acc}) global=${gbest.L.toFixed(7)}\n`);
    if (gbest.L <= V) process.stderr.write('*** L <= V reached: export and check exactly ***\n');
  }
  if (!rec.stop) rec.stop = 'all starts done';
  rec.starts_done = rec.runs.length;
  rec.wall_seconds = (Date.now() - t0) / 1000;
  rec.lbfgs_iterations = EVALS; rec.successful_shakes = SHAKE_OK;
  if (gbest) { rec.best_L = gbest.L; rec.best_start = gbest.start; rec.best = exportZ(gbest.z, gbest.L); rec.best_below_V = gbest.L <= V; rec.best_below_U = gbest.L < U; }
  fs.writeFileSync(out, JSON.stringify(rec, null, 1).replace(/\r\n/g, '\n') + '\n');
}

if (require.main === module) main();
