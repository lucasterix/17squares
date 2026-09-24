'use strict';
// cons-pt core, version ptcore_v2 (DISCOVERY ONLY: IEEE floats, no certificate value).
// v2 = v1 (all functions unchanged) + withinDist (decision d(F,G) <= t without computing d).
// 17 closed unit squares Q_i = c_i + R(theta_i)[-1/2,1/2]^2 in [0,L]^2.
// Config vector z (Float64Array, length 3N): z[3i]=x_i, z[3i+1]=y_i, z[3i+2]=theta_i (absolute
// coordinates at the side L of the replica that owns it).
//
// Overlap energy (margin m >= 0; m = 0 in the search):
//   pair (i,j):  Delta = c_j - c_i, phi = theta_j - theta_i,
//                H = 1/2 + (|cos phi| + |sin phi|)/2   (sum of the two support half-widths on ANY of
//                the four edge normals u_i, v_i, u_j, v_j -- identical for all four axes),
//                gap_k = |Delta . n_k| - H  (separating-axis gap on edge normal n_k, either order),
//                pairGap = max_k gap_k,   pen = max(0, m - pairGap),   E += pen^2.
//   walls:       h(theta) = (|cos theta| + |sin theta|)/2 (support half-width in x and in y),
//                residuals x-h, L-x-h, y-h, L-y-h;  v = max(0, m - residual), E += v^2.
// With m = 0: E = 0 iff every pair is weakly separated on one of its 4 edge normals (separating
// axis theorem for convex polygons: disjoint interiors, contact allowed) and every square lies in
// the closed container.  E > 0 otherwise.  No shrinking, no relaxation.
// Pair skip: if |Delta| >= sqrt2*(1+m) + 1e-12 then pairGap >= m (the Minkowski difference is a
// convex polygon whose consecutive edge normals are <= 90 deg apart, so the best edge-normal gap is
// >= Euclidean distance / sqrt2 >= (|Delta| - sqrt2)/sqrt2), hence pen = 0 exactly.

const N = 17;
const SQ2 = Math.SQRT2;
const HALF_PI = Math.PI / 2;
const U_FLOAT = 4.67553009360455; // float value of U (display only; exact comparison is done in Python)

// ---------------------------------------------------------------- PRNG (sfc32, splitmix32 seeding)
class RNG {
  constructor(seed) {
    let s = seed >>> 0;
    const sm = () => {
      s = (s + 0x9e3779b9) >>> 0;
      let z = s;
      z = Math.imul(z ^ (z >>> 16), 0x85ebca6b) >>> 0;
      z = Math.imul(z ^ (z >>> 13), 0xc2b2ae35) >>> 0;
      return (z ^ (z >>> 16)) >>> 0;
    };
    this.a = sm(); this.b = sm(); this.c = sm(); this.d = sm();
    for (let i = 0; i < 16; i++) this.u32();
    this.spare = null;
  }
  u32() {
    const a = this.a, b = this.b, c = this.c, d = this.d;
    const t = (((a + b) >>> 0) + d) >>> 0;
    this.d = (d + 1) >>> 0;
    this.a = (b ^ (b >>> 9)) >>> 0;
    this.b = (c + (c << 3)) >>> 0;
    const cr = ((c << 21) | (c >>> 11)) >>> 0;
    this.c = (cr + t) >>> 0;
    return t;
  }
  rand() { // uniform [0,1), 53 bits
    const hi = this.u32() >>> 5, lo = this.u32() >>> 6;
    return (hi * 67108864 + lo) / 9007199254740992;
  }
  int(n) { return Math.floor(this.rand() * n); }
  normal() {
    if (this.spare !== null) { const v = this.spare; this.spare = null; return v; }
    let u = 0; while (u === 0) u = this.rand();
    const v = this.rand();
    const r = Math.sqrt(-2 * Math.log(u));
    this.spare = r * Math.sin(2 * Math.PI * v);
    return r * Math.cos(2 * Math.PI * v);
  }
  getState() { return [this.a, this.b, this.c, this.d, this.spare]; }
  setState(s) { this.a = s[0] >>> 0; this.b = s[1] >>> 0; this.c = s[2] >>> 0; this.d = s[3] >>> 0; this.spare = s[4]; }
}

// ---------------------------------------------------------------- energy and gradient
// grad: Float64Array(3N) or null; if gL is an array of length 1, dE/dL is accumulated in gL[0].
function energy(z, L, m, grad, gL) {
  const cs = new Float64Array(N), sn = new Float64Array(N);
  for (let i = 0; i < N; i++) { cs[i] = Math.cos(z[3 * i + 2]); sn[i] = Math.sin(z[3 * i + 2]); }
  if (grad) grad.fill(0);
  let E = 0;
  const skip2 = Math.pow(SQ2 * (1 + m) + 1e-12, 2);
  for (let i = 0; i < N; i++) {
    const xi = z[3 * i], yi = z[3 * i + 1];
    for (let j = i + 1; j < N; j++) {
      const dx = z[3 * j] - xi, dy = z[3 * j + 1] - yi;
      if (dx * dx + dy * dy >= skip2) continue;
      // phi = theta_j - theta_i
      const cph = cs[j] * cs[i] + sn[j] * sn[i];
      const sph = sn[j] * cs[i] - cs[j] * sn[i];
      const H = 0.5 + 0.5 * (Math.abs(cph) + Math.abs(sph));
      // four axes: u_i=(ci,si), v_i=(-si,ci), u_j, v_j
      const p0 = dx * cs[i] + dy * sn[i];
      const p1 = -dx * sn[i] + dy * cs[i];
      const p2 = dx * cs[j] + dy * sn[j];
      const p3 = -dx * sn[j] + dy * cs[j];
      const a0 = Math.abs(p0), a1 = Math.abs(p1), a2 = Math.abs(p2), a3 = Math.abs(p3);
      let k = 0, P = a0;
      if (a1 > P) { P = a1; k = 1; }
      if (a2 > P) { P = a2; k = 2; }
      if (a3 > P) { P = a3; k = 3; }
      const pen = m + H - P;
      if (pen <= 0) continue;
      E += pen * pen;
      if (!grad) continue;
      const f = 2 * pen; // dE = f*(dH - dP)
      let nx, ny, s, pk;
      if (k === 0) { nx = cs[i]; ny = sn[i]; pk = p0; }
      else if (k === 1) { nx = -sn[i]; ny = cs[i]; pk = p1; }
      else if (k === 2) { nx = cs[j]; ny = sn[j]; pk = p2; }
      else { nx = -sn[j]; ny = cs[j]; pk = p3; }
      s = pk >= 0 ? 1 : -1;
      // dP/dc_j = s n, dP/dc_i = -s n
      grad[3 * j] -= f * s * nx; grad[3 * j + 1] -= f * s * ny;
      grad[3 * i] += f * s * nx; grad[3 * i + 1] += f * s * ny;
      // dP/dtheta of the owner of n: d(Delta.u)/dtheta = Delta.v ; d(Delta.v)/dtheta = -Delta.u
      let dPdth;
      if (k === 0) dPdth = s * p1; else if (k === 1) dPdth = -s * p0;
      else if (k === 2) dPdth = s * p3; else dPdth = -s * p2;
      if (k < 2) grad[3 * i + 2] -= f * dPdth; else grad[3 * j + 2] -= f * dPdth;
      // dH/dphi, dphi/dtheta_j = 1, dphi/dtheta_i = -1
      const sc = cph > 0 ? 1 : (cph < 0 ? -1 : 0), ss = sph > 0 ? 1 : (sph < 0 ? -1 : 0);
      const dH = 0.5 * (-sc * sph + ss * cph);
      grad[3 * j + 2] += f * dH; grad[3 * i + 2] -= f * dH;
    }
  }
  for (let i = 0; i < N; i++) {
    const x = z[3 * i], y = z[3 * i + 1];
    const ac = Math.abs(cs[i]), as = Math.abs(sn[i]);
    const h = 0.5 * (ac + as);
    let dh = 0;
    if (grad) {
      const sc = cs[i] > 0 ? 1 : (cs[i] < 0 ? -1 : 0), ss = sn[i] > 0 ? 1 : (sn[i] < 0 ? -1 : 0);
      dh = 0.5 * (-sc * sn[i] + ss * cs[i]);
    }
    let v;
    v = m - (x - h); if (v > 0) { E += v * v; if (grad) { grad[3 * i] -= 2 * v; grad[3 * i + 2] += 2 * v * dh; } }
    v = m - (L - x - h); if (v > 0) { E += v * v; if (grad) { grad[3 * i] += 2 * v; grad[3 * i + 2] += 2 * v * dh; if (gL) gL[0] -= 2 * v; } }
    v = m - (y - h); if (v > 0) { E += v * v; if (grad) { grad[3 * i + 1] -= 2 * v; grad[3 * i + 2] += 2 * v * dh; } }
    v = m - (L - y - h); if (v > 0) { E += v * v; if (grad) { grad[3 * i + 1] += 2 * v; grad[3 * i + 2] += 2 * v * dh; if (gL) gL[0] -= 2 * v; } }
  }
  return E;
}

// energy contribution of square q alone (pairs with all others + its walls), m = 0; for raw Metropolis
function energyOne(z, L, q) {
  const cq = Math.cos(z[3 * q + 2]), sq = Math.sin(z[3 * q + 2]);
  const xq = z[3 * q], yq = z[3 * q + 1];
  let E = 0;
  for (let j = 0; j < N; j++) {
    if (j === q) continue;
    const dx = z[3 * j] - xq, dy = z[3 * j + 1] - yq;
    if (dx * dx + dy * dy >= 2.0000000000001) continue;
    const cj = Math.cos(z[3 * j + 2]), sj = Math.sin(z[3 * j + 2]);
    const cph = cj * cq + sj * sq, sph = sj * cq - cj * sq;
    const H = 0.5 + 0.5 * (Math.abs(cph) + Math.abs(sph));
    const P = Math.max(Math.abs(dx * cq + dy * sq), Math.abs(-dx * sq + dy * cq),
      Math.abs(dx * cj + dy * sj), Math.abs(-dx * sj + dy * cj));
    const pen = H - P;
    if (pen > 0) E += pen * pen;
  }
  const h = 0.5 * (Math.abs(cq) + Math.abs(sq));
  let v;
  v = h - xq; if (v > 0) E += v * v;
  v = xq + h - L; if (v > 0) E += v * v;
  v = h - yq; if (v > 0) E += v * v;
  v = yq + h - L; if (v > 0) E += v * v;
  return E;
}

// residuals (float): min wall residual and min pair residual (nonnegative = feasible; pair residual
// = max over the 4 edge normals of |Delta.n| - H = separation gap), worst pair.
function residuals(z, L) {
  let minW = Infinity, minP = Infinity, wp = null;
  const cs = [], sn = [];
  for (let i = 0; i < N; i++) { cs.push(Math.cos(z[3 * i + 2])); sn.push(Math.sin(z[3 * i + 2])); }
  for (let i = 0; i < N; i++) {
    const h = 0.5 * (Math.abs(cs[i]) + Math.abs(sn[i]));
    const x = z[3 * i], y = z[3 * i + 1];
    minW = Math.min(minW, x - h, L - x - h, y - h, L - y - h);
    for (let j = i + 1; j < N; j++) {
      const dx = z[3 * j] - x, dy = z[3 * j + 1] - y;
      const cph = cs[j] * cs[i] + sn[j] * sn[i], sph = sn[j] * cs[i] - cs[j] * sn[i];
      const H = 0.5 + 0.5 * (Math.abs(cph) + Math.abs(sph));
      const P = Math.max(Math.abs(dx * cs[i] + dy * sn[i]), Math.abs(-dx * sn[i] + dy * cs[i]),
        Math.abs(dx * cs[j] + dy * sn[j]), Math.abs(-dx * sn[j] + dy * cs[j]));
      const g = P - H;
      if (g < minP) { minP = g; wp = [i, j]; }
    }
  }
  return { minWall: minW, minPair: minP, worstPair: wp };
}

// ---------------------------------------------------------------- L-BFGS (deterministic)
// f(x, g) -> value, fills g.  Returns {f, iters, evals, reason}.
function lbfgs(f, x, opt) {
  const n = x.length, M = opt.mem || 8, maxIter = opt.maxIter || 300;
  const fTol = opt.fTol === undefined ? 1e-30 : opt.fTol;
  const gTol = opt.gTol === undefined ? 1e-15 : opt.gTol;
  const g = new Float64Array(n), xn = new Float64Array(n), gn = new Float64Array(n), d = new Float64Array(n);
  const S = [], Y = [], RHO = [];
  let fx = f(x, g), evals = 1, it = 0, reason = 'maxIter';
  const alpha = new Float64Array(M);
  let stall = 0;
  for (it = 0; it < maxIter; it++) {
    if (fx <= fTol) { reason = 'fTol'; break; }
    let gmax = 0; for (let i = 0; i < n; i++) { const a = Math.abs(g[i]); if (a > gmax) gmax = a; }
    if (gmax <= gTol) { reason = 'gTol'; break; }
    // two-loop recursion
    for (let i = 0; i < n; i++) d[i] = -g[i];
    const k = S.length;
    for (let t = k - 1; t >= 0; t--) {
      let a = 0; const s = S[t]; for (let i = 0; i < n; i++) a += s[i] * d[i];
      a *= RHO[t]; alpha[t] = a; const y = Y[t]; for (let i = 0; i < n; i++) d[i] -= a * y[i];
    }
    if (k > 0) {
      const s = S[k - 1], y = Y[k - 1]; let sy = 0, yy = 0;
      for (let i = 0; i < n; i++) { sy += s[i] * y[i]; yy += y[i] * y[i]; }
      const gam = sy / yy; for (let i = 0; i < n; i++) d[i] *= gam;
    } else {
      const sc = Math.min(1, (opt.step0 || 0.05) / gmax); for (let i = 0; i < n; i++) d[i] *= sc;
    }
    for (let t = 0; t < k; t++) {
      let b = 0; const y = Y[t]; for (let i = 0; i < n; i++) b += y[i] * d[i];
      b *= RHO[t]; const s = S[t]; const c = alpha[t] - b; for (let i = 0; i < n; i++) d[i] += c * s[i];
    }
    let gd = 0; for (let i = 0; i < n; i++) gd += g[i] * d[i];
    if (!(gd < 0)) { // reset to steepest descent
      S.length = 0; Y.length = 0; RHO.length = 0;
      const sc = Math.min(1, (opt.step0 || 0.05) / gmax);
      for (let i = 0; i < n; i++) d[i] = -g[i] * sc;
      gd = 0; for (let i = 0; i < n; i++) gd += g[i] * d[i];
    }
    // backtracking Armijo
    let step = 1, fnew = 0, ok = false;
    for (let ls = 0; ls < 40; ls++) {
      for (let i = 0; i < n; i++) xn[i] = x[i] + step * d[i];
      fnew = f(xn, gn); evals++;
      if (fnew <= fx + 1e-4 * step * gd) { ok = true; break; }
      step *= 0.5;
    }
    if (!ok) {
      if (S.length === 0) { reason = 'lineSearch'; break; }
      S.length = 0; Y.length = 0; RHO.length = 0; stall++;
      if (stall > 3) { reason = 'lineSearch'; break; }
      continue;
    }
    const s = new Float64Array(n), y = new Float64Array(n); let sy = 0;
    for (let i = 0; i < n; i++) { s[i] = xn[i] - x[i]; y[i] = gn[i] - g[i]; sy += s[i] * y[i]; }
    const rel = (fx - fnew) / Math.max(fx, 1e-300);
    x.set(xn); g.set(gn); fx = fnew;
    if (sy > 1e-300) { S.push(s); Y.push(y); RHO.push(1 / sy); if (S.length > M) { S.shift(); Y.shift(); RHO.shift(); } }
    if (opt.relTol && rel < opt.relTol) { stall++; if (stall > (opt.stallMax || 20)) { reason = 'stall'; it++; break; } } else stall = 0;
  }
  return { f: fx, iters: it, evals, reason };
}

// quench at fixed side L (m = 0): modifies z in place, returns energy after quench
function quench(z, L, maxIter, stats) {
  const r = lbfgs((x, g) => energy(x, L, 0, g, null), z, { maxIter, fTol: 1e-30, gTol: 1e-16, relTol: 1e-7, stallMax: 30 });
  if (stats) { stats.quenches++; stats.evals += r.evals; }
  return r.f;
}

// ---------------------------------------------------------------- polish (penalty continuation in L)
// Variables (z, L); minimise F = L + mu * E_m(z; L) for a fixed stage schedule.  Returns stage
// outputs (each an actual configuration with its own float side) and the final one.
const POLISH_STAGES_V1 = [
  { mu: 1e2, m: 1e-7, it: 2000 }, { mu: 1e4, m: 1e-7, it: 2000 }, { mu: 1e6, m: 1e-7, it: 2000 },
  { mu: 1e8, m: 1e-7, it: 2000 }, { mu: 1e10, m: 1e-10, it: 3000 }, { mu: 1e12, m: 1e-10, it: 3000 }];
function polish(z0, L0, stages) {
  stages = stages || POLISH_STAGES_V1;
  const n = 3 * N;
  const w = new Float64Array(n + 1);
  w.set(z0); w[n] = L0;
  const out = [];
  const gz = new Float64Array(n);
  for (const st of stages) {
    const F = (x, g) => {
      const gl = [0];
      const zz = x.subarray(0, n);
      const E = energy(zz, x[n], st.m, gz, gl);
      for (let i = 0; i < n; i++) g[i] = st.mu * gz[i];
      g[n] = 1 + st.mu * gl[0];
      return x[n] + st.mu * E;
    };
    const r = lbfgs(F, w, { maxIter: st.it, fTol: -Infinity, gTol: 1e-13, relTol: 1e-16, stallMax: 50, step0: 1e-3 });
    const z = Float64Array.from(w.subarray(0, n));
    const L = w[n];
    const res = residuals(z, L);
    out.push({ mu: st.mu, m: st.m, iters: r.iters, reason: r.reason, L, E0: energy(z, L, 0, null, null), res, z });
  }
  return out;
}

// dilation repair (float): centres and L scaled by k >= 1 so that float residuals become >= target.
// new pair gap >= k*g + (k-1) (H >= 1); new wall residual >= k*w + (k-1)/2.
function dilationFactor(res, target) {
  let k = 1;
  if (res.minPair < target) k = Math.max(k, (1 + target) / (1 + res.minPair));
  if (res.minWall < target) k = Math.max(k, (0.5 + target) / (0.5 + res.minWall));
  return k;
}
function dilate(z, L, k) {
  const y = Float64Array.from(z);
  for (let i = 0; i < N; i++) { y[3 * i] *= k; y[3 * i + 1] *= k; }
  return { z: y, L: L * k };
}

// ---------------------------------------------------------------- structure distance (D4 + relabelling)
// normalised form: centred coordinates scaled to reference side LREF, folded angles.
const LREF = 4.68;
function fold(a) { return Math.abs(a - HALF_PI * Math.round(a / HALF_PI)); }
function normForm(z, L) {
  const P = new Float64Array(2 * N), T = new Float64Array(N), R = new Float64Array(N), A = new Float64Array(N);
  for (let i = 0; i < N; i++) {
    const x = (z[3 * i] / L - 0.5) * LREF, y = (z[3 * i + 1] / L - 0.5) * LREF;
    P[2 * i] = x; P[2 * i + 1] = y;
    let t = z[3 * i + 2] - HALF_PI * Math.round(z[3 * i + 2] / HALF_PI); // in [-pi/4, pi/4]
    T[i] = t; A[i] = Math.abs(t); R[i] = Math.hypot(x, y);
  }
  const Rs = Float64Array.from(R).sort(), As = Float64Array.from(A).sort();
  return { P, T, Rs, As };
}
const SYMS = [ // [a,b,c,d,eps]: (x,y) -> (a x + b y, c x + d y); eps = det
  [1, 0, 0, 1, 1], [0, -1, 1, 0, 1], [-1, 0, 0, -1, 1], [0, 1, -1, 0, 1],
  [-1, 0, 0, 1, -1], [1, 0, 0, -1, -1], [0, 1, 1, 0, -1], [0, -1, -1, 0, -1]];
const KEEP = 15; // trimmed: the 2 worst-matched squares are ignored (rattler-robust)
// 1D greedy maximum matching size with |a_i - b_j| <= t (both sorted)
function match1d(a, b, t) {
  let i = 0, j = 0, c = 0;
  while (i < a.length && j < b.length) {
    if (Math.abs(a[i] - b[j]) <= t) { c++; i++; j++; }
    else if (a[i] < b[j]) i++; else j++;
  }
  return c;
}
function costMatrix(F, G, s) {
  const C = new Float64Array(N * N);
  const [a, b, c, d, eps] = s;
  for (let j = 0; j < N; j++) {
    const gx = a * G.P[2 * j] + b * G.P[2 * j + 1], gy = c * G.P[2 * j] + d * G.P[2 * j + 1];
    const gt = eps * G.T[j];
    for (let i = 0; i < N; i++) {
      C[i * N + j] = Math.hypot(F.P[2 * i] - gx, F.P[2 * i + 1] - gy) + fold(F.T[i] - gt);
    }
  }
  return C;
}
function maxMatch(C, t) { // Kuhn's algorithm on bipartite graph {C <= t}
  const mR = new Int32Array(N).fill(-1);
  let cnt = 0;
  const seen = new Uint8Array(N);
  const tryK = (i) => {
    for (let j = 0; j < N; j++) {
      if (C[i * N + j] <= t && !seen[j]) {
        seen[j] = 1;
        if (mR[j] < 0 || tryK(mR[j])) { mR[j] = i; return true; }
      }
    }
    return false;
  };
  for (let i = 0; i < N; i++) { seen.fill(0); if (tryK(i)) cnt++; if (cnt + (N - 1 - i) < KEEP) break; }
  return cnt;
}
// exact trimmed bottleneck distance if <= cap, else returns Infinity (cap = Infinity for full)
// d(F,G) = min over the 8 container symmetries and all relabellings p of the 15th smallest
//          |c_i - g c'_p(i)| + fold(theta_i - eps_g theta'_p(i))  (normalised coordinates, side LREF)
function trimDist(F, G, cap) {
  if (cap !== Infinity) {
    if (match1d(F.Rs, G.Rs, cap) < KEEP || match1d(F.As, G.As, cap) < KEEP) return Infinity;
  }
  let best = Infinity;
  for (const s of SYMS) {
    const C = costMatrix(F, G, s);
    const lim = Math.min(best, cap);
    if (lim !== Infinity && maxMatch(C, lim) < KEEP) continue;
    const vals = Array.from(C).sort((p, q) => p - q);
    let lo = 0, hi = vals.length - 1;
    // smallest index with matching >= KEEP
    while (lo < hi) { const mid = (lo + hi) >> 1; if (maxMatch(C, vals[mid]) >= KEEP) hi = mid; else lo = mid + 1; }
    if (vals[lo] < best) best = vals[lo];
  }
  return best <= cap ? best : Infinity;
}

// decision version of trimDist: true iff d(F,G) <= t (same metric, same 1D prefilters)
function withinDist(F, G, t) {
  if (match1d(F.Rs, G.Rs, t) < KEEP || match1d(F.As, G.As, t) < KEEP) return false;
  for (const s of SYMS) if (maxMatch(costMatrix(F, G, s), t) >= KEEP) return true;
  return false;
}

module.exports = { withinDist, N, U_FLOAT, RNG, energy, energyOne, residuals, lbfgs, quench, polish, POLISH_STAGES_V1,
  dilationFactor, dilate, normForm, trimDist, fold, LREF, KEEP, SYMS };
