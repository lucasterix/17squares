// DISCOVERY ONLY (floating point).  Nothing produced by this file is a proof.
//
// Minimise the container side L for
//   mode "disk":  16 unit squares with |theta| <= t_W (width <= W = 2289/2000)
//                 plus one open disk of radius 1/2, disk disjoint from the square
//                 interiors, everything inside [0,L]^2        (H16 counterexample search)
//   mode "box":   16 narrow squares plus an empty open axis-parallel box of side BOXSIDE (env)
//   mode "sq17":  16 such narrow squares plus one unit square of width >= W
//                 (an actual m = 1 packing search)
// Penalties: exact SAT penetration depth for square pairs
//   p = (1 + w(dtheta))/2 - max_k |d . n_k|   (n_k the four edge normals),
// exact signed distance square/disk-centre, exact containment of bounding boxes.
// Energy = sum of squared positive parts.  L-BFGS at fixed L, continuation in L
// (scale centres, shrink step on failure), then basin hopping with
// adjacency-changing moves.
//
// usage: node h16search.js <mode> <family> <seed> <nstarts> <hops> <seconds> <out.json>
'use strict';
const fs = require('fs');

const W = 2289 / 2000;
const tW = Math.asin(W / Math.SQRT2) - Math.PI / 4;   // ~ 0.157613 rad ~ 9.03 deg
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
let MODE = 'disk';
let NSQ = 16;          // number of squares
let NV = 50;
let BOXH = 0.5 / Math.SQRT2;   // box mode: half side of the empty axis-parallel box
function setMode(m) {
  MODE = m;
  NSQ = (m === 'sq17') ? 17 : 16;
  NV = 3 * NSQ + (m === 'sq17' ? 0 : 2);
  if (m === 'box' && process.env.BOXSIDE) BOXH = parseFloat(process.env.BOXSIDE) / 2;
}
function theta(z, i) {
  if (MODE === 'sq17' && i === 16) return Math.PI / 4 + (Math.PI / 4 - tW) * Math.sin(z[3 * i + 2]);
  return tW * Math.sin(z[3 * i + 2]);
}
function dthdphi(z, i) {
  if (MODE === 'sq17' && i === 16) return (Math.PI / 4 - tW) * Math.cos(z[3 * i + 2]);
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

// ------------------------------------------------------------------ starts
function zeros() { return new Float64Array(NV); }
function setSq(z, i, x, y, th) {
  z[3 * i] = x; z[3 * i + 1] = y;
  z[3 * i + 2] = phiFromTheta(th, MODE === 'sq17' && i === 16);
}
function setExtra(z, x, y) {   // disk/box or wide square
  if (MODE !== 'sq17') { z[3 * NSQ] = x; z[3 * NSQ + 1] = y; }
  else setSq(z, 16, x, y, Math.PI / 4 + (rnd() - 0.5) * 0.3);
}
function jit(s) { return s * gauss(); }
function randTh(scale) { return Math.max(-tW, Math.min(tW, scale * (2 * rnd() - 1))); }

let E1 = null;
function loadE1() {
  if (E1) return E1;
  try {
    const d = JSON.parse(fs.readFileSync(process.env.E1PATH || '../../../../../../archive/legacy_workspace/candidate_data.json', 'utf8'));
    E1 = d.squares.map(q => [parseFloat(q.x), parseFloat(q.y), parseFloat(q.theta)]);
  } catch (e) { E1 = null; }
  return E1;
}
function fold(th) {   // representative in (-pi/4, pi/4]
  let t = th % (Math.PI / 2);
  if (t > Math.PI / 4) t -= Math.PI / 2;
  if (t <= -Math.PI / 4) t += Math.PI / 2;
  return t;
}

function makeStart(family) {
  const z = zeros();
  let L0 = 4.8;
  const sgn = () => (rnd() < 0.5 ? -1 : 1);
  if (family === 'cross' || family === 'tiltblocks') {
    L0 = family === 'cross' ? 4.72 : 5.0;
    let k = 0;
    for (let bx = 0; bx < 2; bx++) for (let by = 0; by < 2; by++) {
      const ox = bx === 0 ? 0 : L0 - 2, oy = by === 0 ? 0 : L0 - 2;
      const al = family === 'cross' ? jit(0.01) : sgn() * tW * rnd();
      const ca = Math.cos(al), sa = Math.sin(al);
      const bcx = ox + 1, bcy = oy + 1;
      const sh = family === 'cross' ? 0 : 0.12;
      for (let i = 0; i < 2; i++) for (let j = 0; j < 2; j++) {
        const lx = (i - 0.5) * (1 + sh), ly = (j - 0.5) * (1 + sh);
        const cx = bcx + (bx === 0 ? -1 : 1) * 0.0 + lx * ca - ly * sa, cy = bcy + lx * sa + ly * ca;
        setSq(z, k++, cx + jit(0.003), cy + jit(0.003), Math.max(-tW, Math.min(tW, al + jit(0.01))));
      }
    }
    setExtra(z, L0 / 2 + jit(0.02), L0 / 2 + jit(0.02));
  } else if (family === 'stagger') {
    // rows (or columns) of 4 with alternating horizontal offsets; extra object in a random gap
    L0 = 5.3;
    const off = 0.9 * rnd(), col = rnd() < 0.5;
    const ys = [0, 1, 2, 3].map(r => 0.55 + r * (L0 - 1.1) / 3);
    let k = 0;
    const gapRow = Math.floor(rnd() * 4);
    for (let r = 0; r < 4; r++) {
      const o = (r % 2) * off;
      for (let c = 0; c < 4; c++) {
        let x = 0.55 + o + c * 1.05; if (x > L0 - 0.55) x -= 4 * 1.05;
        const y = ys[r];
        const th = randTh(tW);
        if (col) setSq(z, k++, y + jit(0.02), x + jit(0.02), th); else setSq(z, k++, x + jit(0.02), y + jit(0.02), th);
      }
    }
    const ex = 0.5 + rnd() * (L0 - 1), ey = gapRow < 3 ? (ys[gapRow] + ys[gapRow + 1]) / 2 : ys[3];
    if (col) setExtra(z, ey, ex); else setExtra(z, ex, ey);
  } else if (family === 'rows') {
    // square counts per row summing to 16, extra object inserted into a random row
    const pats = [[4, 4, 4, 4], [5, 4, 4, 3], [3, 5, 5, 3], [4, 5, 4, 3], [5, 5, 3, 3], [4, 4, 5, 3], [5, 3, 5, 3]];
    const pat = pats[Math.floor(rnd() * pats.length)].slice();
    // random permutation of rows
    for (let i = pat.length - 1; i > 0; i--) { const j = Math.floor(rnd() * (i + 1)); const t = pat[i]; pat[i] = pat[j]; pat[j] = t; }
    const er = Math.floor(rnd() * 4);
    L0 = 6.2;
    let k = 0;
    const col = rnd() < 0.5;
    for (let r = 0; r < 4; r++) {
      const cnt = pat[r] + (r === er ? 1 : 0);
      const epos = r === er ? Math.floor(rnd() * cnt) : -1;
      const y = 0.55 + r * (L0 - 1.1) / 3 + jit(0.05);
      for (let c = 0; c < cnt; c++) {
        const x = 0.6 + c * (L0 - 1.2) / Math.max(1, cnt - 1) + jit(0.03);
        const X = col ? y : x, Y = col ? x : y;
        if (c === epos) setExtra(z, X, Y); else setSq(z, k++, X, Y, randTh(tW));
      }
    }
  } else if (family === 'random') {
    L0 = 6.0;
    for (let i = 0; i < 16; i++) setSq(z, i, 0.6 + rnd() * (L0 - 1.2), 0.6 + rnd() * (L0 - 1.2), randTh(tW));
    setExtra(z, 0.6 + rnd() * (L0 - 1.2), 0.6 + rnd() * (L0 - 1.2));
  } else if (family === 'diskwall' || family === 'diskcorner') {
    // jittered grid of 16, one grid cell's neighbourhood opened for the extra object at a wall/corner
    L0 = 5.6;
    const pts = [];
    for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++) pts.push([0.6 + i * (L0 - 1.2) / 3, 0.6 + j * (L0 - 1.2) / 3]);
    let ex, ey;
    if (family === 'diskcorner') { ex = 0.5; ey = 0.5; }
    else { const w = Math.floor(rnd() * 4); const t = 0.5 + rnd() * (L0 - 1); [ex, ey] = [[t, 0.5], [t, L0 - 0.5], [0.5, t], [L0 - 0.5, t]][w]; }
    // push squares away from the extra object radially
    let k = 0;
    for (const [px, py] of pts) {
      let dx = px - ex, dy = py - ey; const r = Math.hypot(dx, dy) + 1e-9;
      const push = Math.max(0, 1.2 - r);
      let x = px + push * dx / r, y = py + push * dy / r;
      x = Math.max(0.6, Math.min(L0 - 0.6, x)); y = Math.max(0.6, Math.min(L0 - 0.6, y));
      setSq(z, k++, x + jit(0.02), y + jit(0.02), randTh(tW));
    }
    if (family === 'diskcorner') {
      const c = Math.floor(rnd() * 4); ex = (c & 1) ? L0 - 0.5 : 0.5; ey = (c & 2) ? L0 - 0.5 : 0.5;
      // mirror squares accordingly
      for (let i = 0; i < 16; i++) { if (c & 1) z[3 * i] = L0 - z[3 * i]; if (c & 2) z[3 * i + 1] = L0 - z[3 * i + 1]; }
    }
    setExtra(z, ex, ey);
  } else if (family === 'e1derived') {
    const e = loadE1();
    if (!e) throw new Error('E1 data not found (set E1PATH)');
    L0 = 4.9;
    const f = L0 / U;
    const drop = Math.floor(rnd() * 17);
    let k = 0;
    for (let i = 0; i < 17; i++) {
      const [x, y, th] = e[i];
      if (i === drop) { setExtra(z, x * f, y * f); continue; }
      setSq(z, k++, x * f + jit(0.01), y * f + jit(0.01), Math.max(-tW, Math.min(tW, fold(th))));
    }
    if (MODE === 'sq17') setSq(z, 16, z[48], z[49], Math.PI / 4 - Math.abs(fold(e[drop][2])) * 0 + (fold(e[drop][2]) > 0 ? 0 : 0));
  } else if (family === 'crosstilt') {
    // cross with alternating individual tilts inside blocks (pinwheel-like)
    L0 = 5.0;
    let k = 0;
    for (let bx = 0; bx < 2; bx++) for (let by = 0; by < 2; by++) {
      const ox = bx === 0 ? 0 : L0 - 2.2, oy = by === 0 ? 0 : L0 - 2.2;
      for (let i = 0; i < 2; i++) for (let j = 0; j < 2; j++) {
        const th = ((i + j + bx + by) % 2 ? 1 : -1) * tW * (0.3 + 0.7 * rnd());
        setSq(z, k++, ox + 0.6 + i * 1.1 + jit(0.01), oy + 0.6 + j * 1.1 + jit(0.01), th);
      }
    }
    setExtra(z, L0 / 2 + jit(0.05), L0 / 2 + jit(0.05));
  } else throw new Error('unknown family ' + family);
  return { z, L0 };
}

// ------------------------------------------------------------------ hops
function perturb(z, L) {
  const y = Float64Array.from(z);
  const kind = Math.floor(rnd() * 5);
  const hasExtra = true;
  if (kind === 0) {           // global jitter
    const s = [0.01, 0.03, 0.08][Math.floor(rnd() * 3)];
    for (let i = 0; i < NSQ; i++) { y[3 * i] += jit(s); y[3 * i + 1] += jit(s); y[3 * i + 2] += jit(0.3); }
    if (MODE !== 'sq17') { y[3 * NSQ] += jit(s); y[3 * NSQ + 1] += jit(s); }
  } else if (kind === 1) {    // swap the extra object with a random narrow square (adjacency change)
    const i = Math.floor(rnd() * 16);
    let ex, ey, ix = y[3 * i], iy = y[3 * i + 1];
    if (MODE !== 'sq17') { ex = y[3 * NSQ]; ey = y[3 * NSQ + 1]; y[3 * NSQ] = ix; y[3 * NSQ + 1] = iy; }
    else { ex = y[48]; ey = y[49]; y[48] = ix; y[49] = iy; }
    y[3 * i] = ex; y[3 * i + 1] = ey; y[3 * i + 2] = (2 * rnd() - 1) * 1.5;
  } else if (kind === 2) {    // relocate one random square to a random place
    const i = Math.floor(rnd() * NSQ);
    y[3 * i] = 0.5 + rnd() * (L - 1); y[3 * i + 1] = 0.5 + rnd() * (L - 1);
  } else if (kind === 3) {    // re-randomise tilts of a random subset
    for (let i = 0; i < 16; i++) if (rnd() < 0.3) y[3 * i + 2] = (2 * rnd() - 1) * 1.5;
  } else {                    // shift a random row/column band
    const ax = rnd() < 0.5 ? 0 : 1, lo = rnd() * L, hi = lo + 0.5 + rnd();
    const sh = jit(0.15);
    for (let i = 0; i < NSQ; i++) { const c = y[3 * i + 1 - ax]; if (c > lo && c < hi) y[3 * i + ax] += sh; }
  }
  return y;
}

// ------------------------------------------------------------------ main
function exportZ(z, L) {
  const sq = [];
  for (let i = 0; i < NSQ; i++) sq.push({ x: z[3 * i].toPrecision(17), y: z[3 * i + 1].toPrecision(17), theta: theta(z, i).toPrecision(17), wide: MODE === 'sq17' && i === 16 });
  const o = { L: L.toPrecision(17), squares: sq };
  if (MODE === 'disk') o.disk = { x: z[3 * NSQ].toPrecision(17), y: z[3 * NSQ + 1].toPrecision(17), r: '0.5' };
  if (MODE === 'box') o.box = { x: z[3 * NSQ].toPrecision(17), y: z[3 * NSQ + 1].toPrecision(17), side: (2 * BOXH).toPrecision(17) };
  o.residuals = residuals(z, L);
  return o;
}

function main() {
  const [mode, family, seedS, nstartsS, hopsS, secS, out] = process.argv.slice(2);
  setMode(mode);
  const seed = parseInt(seedS), nstarts = parseInt(nstartsS), hops = parseInt(hopsS), secs = parseFloat(secS);
  rnd = mulberry32(seed * 7919 + 17);
  const t0 = Date.now();
  const rec = { mode, family, seed, box_side: MODE === 'box' ? 2 * BOXH : undefined, nstarts_requested: nstarts, hops_per_start: hops, seconds_budget: secs, runs: [], note: 'DISCOVERY ONLY (floats); no lower-bound implication' };
  let gbest = null;
  let s = 0;
  for (; s < nstarts; s++) {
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
    rec.runs.push({ start: s, L_after_continuation: firstL, L_best: best.L, hops_done: h, hops_accepted: acc, residuals: r });
    if (!gbest || best.L < gbest.L) gbest = { z: best.z, L: best.L, start: s };
    process.stderr.write(`start ${s}: L0cont=${firstL.toFixed(6)} best=${best.L.toFixed(7)} (hops ${h}, acc ${acc}) global=${gbest.L.toFixed(7)}\n`);
  }
  if (!rec.stop) rec.stop = 'all starts done';
  rec.starts_done = rec.runs.length;
  rec.wall_seconds = (Date.now() - t0) / 1000;
  rec.lbfgs_iterations = EVALS; rec.successful_shakes = SHAKE_OK; rec.shakes_per_failed_step = SHAKES;
  if (gbest) { rec.best_L = gbest.L; rec.best_start = gbest.start; rec.best = exportZ(gbest.z, gbest.L); rec.best_below_V = gbest.L <= V; rec.best_below_U = gbest.L < U; }
  fs.writeFileSync(out, JSON.stringify(rec, null, 1).replace(/\r\n/g, '\n'));
}

if (require.main === module) main();
module.exports = { setMode, energy, residuals, lbfgs, continuation, makeStart, feasibleStart, scaleZ, exportZ, theta };
