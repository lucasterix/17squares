'use strict';
// cons-sym core: FLOAT DISCOVERY ONLY. Nothing here is a certificate.
// Coordinates are CENTRED: container is [-L/2, L/2]^2; square i has centre
// (X[i], Y[i]) and orientation T[i] (radians, signed, unrestricted).
// Residual convention (matches master verifier): wall residual = distance of the
// extreme vertex inside the wall (>= 0 feasible); pair residual = max over the
// four edge normals of the separation gap min(B)-max(A) or min(A)-max(B)
// (>= 0 feasible). Penetration d = -pair residual.

const N = 17;
const HP = Math.PI / 2;
const SQRT2 = Math.SQRT2;

// ---------------------------------------------------------------------------
// Deterministic RNG (mulberry32) so every batch is replayable from its seed.
function rng(seed) {
  let a = seed >>> 0;
  return function () {
    a = (a + 0x6D2B79F5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
function gauss(R) {
  let u = 0, v = 0;
  while (u === 0) u = R();
  while (v === 0) v = R();
  return Math.sqrt(-2 * Math.log(u)) * Math.cos(2 * Math.PI * v);
}

// ---------------------------------------------------------------------------
// Symmetries of the container about its centre: [m00, m01, m10, m11, eps].
// (u,v) -> M(u,v); orientation theta -> eps*theta (valid modulo pi/2, which is
// the symmetry of a square: rotations keep theta mod pi/2, reflections in lines
// at angles 0, pi/4, pi/2, 3pi/4 send theta to 2*alpha - theta = -theta mod pi/2).
const G = {
  e: [1, 0, 0, 1, 1],
  r90: [0, -1, 1, 0, 1],
  r180: [-1, 0, 0, -1, 1],
  r270: [0, 1, -1, 0, 1],
  mx: [-1, 0, 0, 1, -1], // mirror in vertical midline x = L/2
  my: [1, 0, 0, -1, -1], // mirror in horizontal midline
  md: [0, 1, 1, 0, -1], // mirror in main diagonal
  ma: [0, -1, -1, 0, -1], // mirror in anti-diagonal
};
const GROUPS = {
  C2: ['e', 'r180'],
  C4: ['e', 'r90', 'r180', 'r270'],
  D1m: ['e', 'mx'],
  D1d: ['e', 'md'],
  D2m: ['e', 'mx', 'my', 'r180'],
  D2d: ['e', 'md', 'ma', 'r180'],
  D4: ['e', 'r90', 'r180', 'r270', 'mx', 'my', 'md', 'ma'],
};
// Slot kinds. images = coset representatives producing the orbit.
//  gen  : free (u,v,theta); orbit = whole group.
//  cfree: centre square, free theta (only for rotation groups).
//  cfix : centre square invariant under a mirror: theta in {0, pi/4}.
//  vl   : on vertical midline u=0, theta in {0,pi/4};  hl: on v=0.
//  dl   : on main diagonal u=v, theta in {0,pi/4};     al: on u=-v.
const SLOT_IMAGES = {
  D1m: { vl: ['e'] },
  D1d: { dl: ['e'] },
  D2m: { vl: ['e', 'my'], hl: ['e', 'mx'] },
  D2d: { dl: ['e', 'ma'], al: ['e', 'md'] },
  D4: { vl: ['e', 'r90', 'r180', 'r270'], dl: ['e', 'r90', 'r180', 'r270'] },
};
function rep(k, n) { return Array(n).fill(k); }
const CELLS = {
  C2_c8: { group: 'C2', slots: ['cfree', ...rep('gen', 8)] },
  C4_c4: { group: 'C4', slots: ['cfree', ...rep('gen', 4)] },
  D1m_k1: { group: 'D1m', slots: ['vl', ...rep('gen', 8)] },
  D1m_k3: { group: 'D1m', slots: [...rep('vl', 3), ...rep('gen', 7)] },
  D1d_k1: { group: 'D1d', slots: ['dl', ...rep('gen', 8)] },
  D1d_k3: { group: 'D1d', slots: [...rep('dl', 3), ...rep('gen', 7)] },
  D1d_k5: { group: 'D1d', slots: [...rep('dl', 5), ...rep('gen', 6)] },
  D2m_00: { group: 'D2m', slots: ['cfix', ...rep('gen', 4)] },
  D2m_11: { group: 'D2m', slots: ['cfix', 'vl', 'hl', ...rep('gen', 3)] },
  D2d_00: { group: 'D2d', slots: ['cfix', ...rep('gen', 4)] },
  D2d_11: { group: 'D2d', slots: ['cfix', 'dl', 'al', ...rep('gen', 3)] },
  D2d_20: { group: 'D2d', slots: ['cfix', 'dl', 'dl', ...rep('gen', 3)] },
  D2d_22: { group: 'D2d', slots: ['cfix', 'dl', 'dl', 'al', 'al', ...rep('gen', 2)] },
  D4_002: { group: 'D4', slots: ['cfix', 'gen', 'gen'] },
  D4_021: { group: 'D4', slots: ['cfix', 'dl', 'dl', 'gen'] },
  D4_111: { group: 'D4', slots: ['cfix', 'vl', 'dl', 'gen'] },
};

// Build an expanded cell description: for every slot the parameter offset, the
// number of parameters, the discrete-angle flag and the list of images.
function compileCell(name) {
  const cell = CELLS[name];
  const grp = GROUPS[cell.group];
  const slots = [];
  let np = 0, nsq = 0, ndisc = 0;
  for (const kind of cell.slots) {
    let images, npar, disc;
    if (kind === 'gen') { images = grp; npar = 3; disc = false; }
    else if (kind === 'cfree') { images = ['e']; npar = 1; disc = false; }
    else if (kind === 'cfix') { images = ['e']; npar = 0; disc = true; }
    else { images = SLOT_IMAGES[cell.group][kind]; npar = 1; disc = true; }
    slots.push({ kind, images: images.map((g) => G[g]), off: np, npar, disc, discIndex: disc ? ndisc : -1 });
    np += npar; nsq += images.length; if (disc) ndisc++;
  }
  if (nsq !== N) throw new Error(`cell ${name} has ${nsq} squares`);
  return { name, group: cell.group, slots, np, ndisc };
}

// params p (length np), disc angles (array of 0/1 -> 0 or pi/4) -> X,Y,T
function expand(cc, p, disc, X, Y, T) {
  let k = 0;
  for (const s of cc.slots) {
    let u, v, t;
    const q = s.off;
    switch (s.kind) {
      case 'gen': u = p[q]; v = p[q + 1]; t = p[q + 2]; break;
      case 'cfree': u = 0; v = 0; t = p[q]; break;
      case 'cfix': u = 0; v = 0; t = disc[s.discIndex] * Math.PI / 4; break;
      case 'vl': u = 0; v = p[q]; t = disc[s.discIndex] * Math.PI / 4; break;
      case 'hl': u = p[q]; v = 0; t = disc[s.discIndex] * Math.PI / 4; break;
      case 'dl': u = p[q]; v = p[q]; t = disc[s.discIndex] * Math.PI / 4; break;
      case 'al': u = p[q]; v = -p[q]; t = disc[s.discIndex] * Math.PI / 4; break;
    }
    for (const g of s.images) {
      X[k] = g[0] * u + g[1] * v; Y[k] = g[2] * u + g[3] * v; T[k] = g[4] * t; k++;
    }
  }
}
// pull back full gradient (gX,gY,gT) to parameter gradient gp
function pullback(cc, gX, gY, gT, gp) {
  gp.fill(0);
  let k = 0;
  for (const s of cc.slots) {
    let du = 0, dv = 0, dt = 0;
    for (const g of s.images) {
      du += g[0] * gX[k] + g[2] * gY[k];
      dv += g[1] * gX[k] + g[3] * gY[k];
      dt += g[4] * gT[k];
      k++;
    }
    const q = s.off;
    switch (s.kind) {
      case 'gen': gp[q] = du; gp[q + 1] = dv; gp[q + 2] = dt; break;
      case 'cfree': gp[q] = dt; break;
      case 'cfix': break;
      case 'vl': gp[q] = dv; break;
      case 'hl': gp[q] = du; break;
      case 'dl': gp[q] = du + dv; break;
      case 'al': gp[q] = du - dv; break;
    }
  }
}

// ---------------------------------------------------------------------------
// Penalty energy of ACTUAL unit squares: sum of squared wall violations plus
// sum over pairs of squared SAT penetration depth d = min over the 4 edge
// normals of the projected-interval overlap (d > 0 iff interiors overlap).
const _c = new Float64Array(N), _s = new Float64Array(N), _e = new Float64Array(N), _de = new Float64Array(N);
function sgn(x) { return x > 0 ? 1 : x < 0 ? -1 : 0; }
function energy(X, Y, T, L, gX, gY, gT, out) {
  const h = L / 2;
  let E = 0, dL = 0;
  const grad = gX !== null;
  if (grad) { gX.fill(0); gY.fill(0); gT.fill(0); }
  for (let i = 0; i < N; i++) {
    const c = Math.cos(T[i]), s = Math.sin(T[i]);
    _c[i] = c; _s[i] = s;
    _e[i] = (Math.abs(c) + Math.abs(s)) / 2;
    _de[i] = (-sgn(c) * s + sgn(s) * c) / 2;
    const e = _e[i];
    let w;
    w = X[i] + e - h; if (w > 0) { E += w * w; if (grad) { gX[i] += 2 * w; gT[i] += 2 * w * _de[i]; } dL -= w; }
    w = -X[i] + e - h; if (w > 0) { E += w * w; if (grad) { gX[i] -= 2 * w; gT[i] += 2 * w * _de[i]; } dL -= w; }
    w = Y[i] + e - h; if (w > 0) { E += w * w; if (grad) { gY[i] += 2 * w; gT[i] += 2 * w * _de[i]; } dL -= w; }
    w = -Y[i] + e - h; if (w > 0) { E += w * w; if (grad) { gY[i] -= 2 * w; gT[i] += 2 * w * _de[i]; } dL -= w; }
  }
  for (let i = 0; i < N; i++) {
    for (let j = i + 1; j < N; j++) {
      const dx = X[j] - X[i], dy = Y[j] - Y[i];
      if (dx * dx + dy * dy >= 2) continue;
      let best = Infinity, bk = 0, bo = 0, bnx = 0, bny = 0, bp = 0, bcp = 0, bsp = 0;
      for (let side = 0; side < 2 && best > 0; side++) {
        const k = side === 0 ? i : j, o = side === 0 ? j : i;
        for (let a = 0; a < 2; a++) {
          const nx = a === 0 ? _c[k] : -_s[k];
          const ny = a === 0 ? _s[k] : _c[k];
          const p = dx * nx + dy * ny;
          const cp = nx * _c[o] + ny * _s[o]; // cos(phi - T_o)
          const sp = ny * _c[o] - nx * _s[o]; // sin(phi - T_o)
          const ov = 0.5 + (Math.abs(cp) + Math.abs(sp)) / 2 - Math.abs(p);
          if (ov < best) { best = ov; bk = k; bo = o; bnx = nx; bny = ny; bp = p; bcp = cp; bsp = sp; }
          if (best <= 0) break;
        }
      }
      if (best > 0) {
        const d = best;
        E += d * d;
        if (grad) {
          const sp_ = sgn(bp);
          // d(ov)/d(dx,dy) = -sgn(p) n ; dx = X[j]-X[i]
          const fx = 2 * d * (-sp_) * bnx, fy = 2 * d * (-sp_) * bny;
          gX[j] += fx; gY[j] += fy; gX[i] -= fx; gY[i] -= fy;
          const dpdphi = -dx * bny + dy * bnx;
          const gprime = (-sgn(bcp) * bsp + sgn(bsp) * bcp) / 2; // d r_o / d psi
          gT[bk] += 2 * d * (gprime - sp_ * dpdphi);
          gT[bo] += 2 * d * (-gprime);
        }
      }
    }
  }
  if (out) out.dL = dL;
  return E;
}

// Float residuals of an actual configuration (discovery-level validation).
function residuals(X, Y, T, L) {
  const h = L / 2;
  let wmin = Infinity, pmin = Infinity, pi = -1, pj = -1;
  const c = new Float64Array(N), s = new Float64Array(N);
  for (let i = 0; i < N; i++) {
    c[i] = Math.cos(T[i]); s[i] = Math.sin(T[i]);
    const e = (Math.abs(c[i]) + Math.abs(s[i])) / 2;
    wmin = Math.min(wmin, h - X[i] - e, h + X[i] - e, h - Y[i] - e, h + Y[i] - e);
  }
  for (let i = 0; i < N; i++) for (let j = i + 1; j < N; j++) {
    const dx = X[j] - X[i], dy = Y[j] - Y[i];
    let best = -Infinity;
    for (const [k, o] of [[i, j], [j, i]]) for (let a = 0; a < 2; a++) {
      const nx = a === 0 ? c[k] : -s[k], ny = a === 0 ? s[k] : c[k];
      const p = dx * nx + dy * ny;
      const cp = nx * c[o] + ny * s[o], sp = ny * c[o] - nx * s[o];
      const gap = Math.abs(p) - 0.5 - (Math.abs(cp) + Math.abs(sp)) / 2;
      if (gap > best) best = gap;
    }
    if (best < pmin) { pmin = best; pi = i; pj = j; }
  }
  return { wall: wmin, pair: pmin, pair_ij: [pi, pj] };
}

// Scale centres about the container centre to remove float penetrations, then
// take the smallest container side containing all squares. Scaling by s >= 1
// never decreases any separation gap for fixed orientations.
function repair(X, Y, T, L) {
  const r = residuals(X, Y, T, L);
  let s = 1;
  if (r.pair < 0) { const d = -r.pair; s = 1 + 1.05 * d / (1 - d) + 4e-16; }
  const X2 = Float64Array.from(X, (x) => x * s), Y2 = Float64Array.from(Y, (y) => y * s);
  let x0 = Infinity, x1 = -Infinity, y0 = Infinity, y1 = -Infinity;
  for (let i = 0; i < N; i++) {
    const e = (Math.abs(Math.cos(T[i])) + Math.abs(Math.sin(T[i]))) / 2;
    x0 = Math.min(x0, X2[i] - e); x1 = Math.max(x1, X2[i] + e);
    y0 = Math.min(y0, Y2[i] - e); y1 = Math.max(y1, Y2[i] + e);
  }
  const cx = (x0 + x1) / 2, cy = (y0 + y1) / 2;
  for (let i = 0; i < N; i++) { X2[i] -= cx; Y2[i] -= cy; }
  const Lf = Math.max(x1 - x0, y1 - y0) * (1 + 1e-15);
  return { X: X2, Y: Y2, T: Float64Array.from(T), L: Lf, scale: s, res: residuals(X2, Y2, T, Lf) };
}

// ---------------------------------------------------------------------------
// L-BFGS with Armijo backtracking. f(x, g) returns value and fills g.
function lbfgs(f, x, opts) {
  const n = x.length, m = opts.m || 8, maxIter = opts.maxIter || 500;
  const gtol = opts.gtol || 1e-12, ftarget = opts.ftarget === undefined ? -Infinity : opts.ftarget;
  const S = [], Yv = [], rho = [];
  let g = new Float64Array(n);
  let fx = f(x, g);
  const d = new Float64Array(n), xn = new Float64Array(n), gn = new Float64Array(n), al = new Float64Array(m);
  let it = 0, evals = 1, stall = 0;
  for (; it < maxIter; it++) {
    if (fx <= ftarget) break;
    let gmax = 0; for (let i = 0; i < n; i++) gmax = Math.max(gmax, Math.abs(g[i]));
    if (gmax < gtol) break;
    for (let i = 0; i < n; i++) d[i] = -g[i];
    const k = S.length;
    for (let l = k - 1; l >= 0; l--) {
      let a = 0; for (let i = 0; i < n; i++) a += S[l][i] * d[i];
      a *= rho[l]; al[l] = a;
      for (let i = 0; i < n; i++) d[i] -= a * Yv[l][i];
    }
    if (k > 0) {
      let sy = 0, yy = 0; for (let i = 0; i < n; i++) { sy += S[k - 1][i] * Yv[k - 1][i]; yy += Yv[k - 1][i] * Yv[k - 1][i]; }
      const gam = sy / yy; for (let i = 0; i < n; i++) d[i] *= gam;
    } else {
      const sc = Math.min(1, 0.1 / (gmax + 1e-300)); for (let i = 0; i < n; i++) d[i] *= sc;
    }
    for (let l = 0; l < k; l++) {
      let b = 0; for (let i = 0; i < n; i++) b += Yv[l][i] * d[i];
      b *= rho[l];
      for (let i = 0; i < n; i++) d[i] += S[l][i] * (al[l] - b);
    }
    let gd = 0; for (let i = 0; i < n; i++) gd += g[i] * d[i];
    if (!(gd < 0)) { S.length = 0; Yv.length = 0; rho.length = 0; const sc = Math.min(1, 0.1 / (gmax + 1e-300)); for (let i = 0; i < n; i++) d[i] = -g[i] * sc; gd = 0; for (let i = 0; i < n; i++) gd += g[i] * d[i]; }
    let step = 1, fn, ok = false;
    for (let ls = 0; ls < 40; ls++) {
      for (let i = 0; i < n; i++) xn[i] = x[i] + step * d[i];
      fn = f(xn, gn); evals++;
      if (fn <= fx + 1e-4 * step * gd) { ok = true; break; }
      step *= 0.5;
    }
    if (!ok) { if (S.length === 0) break; S.length = 0; Yv.length = 0; rho.length = 0; continue; }
    const sv = new Float64Array(n), yv = new Float64Array(n);
    let sy = 0;
    for (let i = 0; i < n; i++) { sv[i] = xn[i] - x[i]; yv[i] = gn[i] - g[i]; sy += sv[i] * yv[i]; }
    if (sy > 1e-300) { S.push(sv); Yv.push(yv); rho.push(1 / sy); if (S.length > m) { S.shift(); Yv.shift(); rho.shift(); } }
    const rel = (fx - fn) / Math.max(Math.abs(fx), 1e-300);
    x.set(xn); g.set(gn);
    stall = rel < (opts.ftolRel || 1e-15) ? stall + 1 : 0;
    fx = fn;
    if (stall >= 10) break;
  }
  return { f: fx, it, evals };
}

// ---------------------------------------------------------------------------
// Objectives. Full space: z = [X(17), Y(17), T(17)] (+ L for free-L).
const FX = new Float64Array(N), FY = new Float64Array(N), FT = new Float64Array(N);
const GX = new Float64Array(N), GY = new Float64Array(N), GT = new Float64Array(N);
function fullFixedL(L) {
  return (z, g) => {
    FX.set(z.subarray(0, N)); FY.set(z.subarray(N, 2 * N)); FT.set(z.subarray(2 * N, 3 * N));
    const E = energy(FX, FY, FT, L, GX, GY, GT, null);
    g.set(GX, 0); g.set(GY, N); g.set(GT, 2 * N);
    return E;
  };
}
function fullFreeL(mu) {
  const o = {};
  return (z, g) => {
    FX.set(z.subarray(0, N)); FY.set(z.subarray(N, 2 * N)); FT.set(z.subarray(2 * N, 3 * N));
    const L = z[3 * N];
    const E = energy(FX, FY, FT, L, GX, GY, GT, o);
    for (let i = 0; i < N; i++) { g[i] = mu * GX[i]; g[N + i] = mu * GY[i]; g[2 * N + i] = mu * GT[i]; }
    g[3 * N] = 1 + mu * o.dL;
    return L + mu * E;
  };
}
function symFixedL(cc, disc, L) {
  return (p, g) => {
    expand(cc, p, disc, FX, FY, FT);
    const E = energy(FX, FY, FT, L, GX, GY, GT, null);
    pullback(cc, GX, GY, GT, g);
    return E;
  };
}
function symFreeL(cc, disc, mu) {
  const o = {}; const gp = new Float64Array(cc.np);
  return (z, g) => {
    const p = z.subarray(0, cc.np); const L = z[cc.np];
    expand(cc, p, disc, FX, FY, FT);
    const E = energy(FX, FY, FT, L, GX, GY, GT, o);
    pullback(cc, GX, GY, GT, gp);
    for (let i = 0; i < cc.np; i++) g[i] = mu * gp[i];
    g[cc.np] = 1 + mu * o.dL;
    return L + mu * E;
  };
}

// Free-L penalty continuation: minimise L + mu*E for increasing mu.
const MU_SCHEDULE = [1e2, 1e3, 1e4, 1e5, 1e6, 1e7, 1e8, 1e9, 1e10, 1e11];
function polishFull(X, Y, T, L, iters) {
  const z = new Float64Array(3 * N + 1);
  z.set(X, 0); z.set(Y, N); z.set(T, 2 * N); z[3 * N] = L;
  let evals = 0;
  for (const mu of MU_SCHEDULE) { const r = lbfgs(fullFreeL(mu), z, { maxIter: iters || 400, m: 10 }); evals += r.evals; }
  return { X: z.slice(0, N), Y: z.slice(N, 2 * N), T: z.slice(2 * N, 3 * N), L: z[3 * N], evals };
}
function polishSym(cc, disc, p, L, iters) {
  const z = new Float64Array(cc.np + 1); z.set(p, 0); z[cc.np] = L;
  let evals = 0;
  for (const mu of MU_SCHEDULE) { const r = lbfgs(symFreeL(cc, disc, mu), z, { maxIter: iters || 400, m: 10 }); evals += r.evals; }
  return { p: z.slice(0, cc.np), L: z[cc.np], evals };
}

// Stratified random start in a fundamental domain of the cell's group
// (shared by the compression runner's symmetric start family).
const DOMAIN = {
  C2: (u, v) => u > 0 || (u === 0 && v >= 0),
  C4: (u, v) => u > 0 && v >= 0,
  D1m: (u) => u >= 0,
  D1d: (u, v) => u >= v,
  D2m: (u, v) => u >= 0 && v >= 0,
  D2d: (u, v) => u >= Math.abs(v),
  D4: (u, v) => u >= v && v >= 0,
};
function toDomain(group, u, v) {
  for (const gn of GROUPS[group]) {
    const g = G[gn]; const a = g[0] * u + g[1] * v, b = g[2] * u + g[3] * v;
    if (DOMAIN[group](a, b)) return [a, b];
  }
  return [u, v];
}
function lhs(R, n) {
  const out = []; for (let k = 0; k < n; k++) out.push((k + R()) / n);
  for (let k = n - 1; k > 0; k--) { const j = Math.floor(R() * (k + 1)); [out[k], out[j]] = [out[j], out[k]]; }
  return out;
}
function symRandomStart(cc, L, R) {
  const Rr = L / 2 - 0.5;
  const p = new Float64Array(cc.np);
  const gens = cc.slots.filter((s) => s.kind === 'gen');
  const lines = cc.slots.filter((s) => s.npar === 1);
  const A = lhs(R, Math.max(gens.length, 1)), B = lhs(R, Math.max(gens.length, 1)), Th = lhs(R, Math.max(gens.length, 1));
  gens.forEach((s, k) => {
    const [u, v] = toDomain(cc.group, (2 * A[k] - 1) * Rr, (2 * B[k] - 1) * Rr);
    p[s.off] = u; p[s.off + 1] = v; p[s.off + 2] = Th[k] * HP;
  });
  const Ls = lhs(R, Math.max(lines.length, 1));
  lines.forEach((s, k) => {
    if (s.kind === 'cfree') p[s.off] = R() * HP;
    else p[s.off] = (2 * Ls[k] - 1) * Rr * (s.kind === 'dl' || s.kind === 'al' ? 0.95 : 1);
  });
  return p;
}

// Folded orientation in [-pi/4, pi/4).
function fold(t) { let u = t % HP; if (u < -Math.PI / 4) u += HP; if (u >= Math.PI / 4) u -= HP; return u; }

// Export an actual configuration in container coordinates [0,L]^2.
function exportConfig(X, Y, T, L) {
  const squares = [];
  for (let i = 0; i < N; i++) squares.push({ x: (X[i] + L / 2).toPrecision(19), y: (Y[i] + L / 2).toPrecision(19), theta: T[i].toPrecision(19) });
  return { L: L.toPrecision(19), squares };
}

module.exports = { N, HP, SQRT2, rng, gauss, G, GROUPS, CELLS, compileCell, expand, pullback, energy, residuals, repair, lbfgs,
  fullFixedL, fullFreeL, symFixedL, symFreeL, polishFull, polishSym, fold, exportConfig, MU_SCHEDULE, symRandomStart };
