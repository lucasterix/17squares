'use strict';
// slp.js -- local polish of a numerically feasible configuration by sequential linear programming.
// FLOATING POINT, DISCOVERY ONLY.  Variables: 17 centres, 17 angles, side L.  At each iteration the
// constraints are linearised at the VERTEX level (smooth pieces):
//   wall:  every vertex v of every square: v_x >= 0, v_y >= 0, L - v_x >= 0, L - v_y >= 0;
//   pair:  for the currently best separating edge normal n of the owner square o (sign s so that
//          s n.(a_p - a_o) > 0), every near-active vertex b of the other square p:
//          s n.(b - a_o) - 1/2 >= 0          (restriction to one axis per pair: a sufficient condition)
// LP: minimise dL subject to the linearised constraints and a box trust region |dz_k|,|dL| <= r.
// After each step, exact-in-float feasibility is restored by uniform inflation of centres and side by
// k = 1 + 2*max(0, -min residual) (walls gain (k-1)h >= (k-1)/2, pairs gain (k-1)|n.d| >= ~(k-1)).
// usage: node slp.js IN.json OUT.json [--index I]   (IN: summary.json / pool / config file)
const fs = require('fs');
const N = 17, D = 3 * N;

function verts(z, i) {
  const x = z[3 * i], y = z[3 * i + 1], t = z[3 * i + 2], c = Math.cos(t), s = Math.sin(t);
  const out = [];
  for (const [a, b] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) out.push([x + (a * c - b * s) / 2, y + (a * s + b * c) / 2, a, b]);
  return out;
}
function bestAxis(z, i, j) {
  // returns {gap, owner, other, nx, ny, sgn}
  const dx = z[3 * j] - z[3 * i], dy = z[3 * j + 1] - z[3 * i + 1];
  let best = null;
  for (const [o, p] of [[i, j], [j, i]]) {
    const t = z[3 * o + 2], c = Math.cos(t), s = Math.sin(t);
    for (const [nx, ny] of [[c, s], [-s, c]]) {
      const sg = (o === i ? 1 : -1) * ((nx * dx + ny * dy) >= 0 ? 1 : -1);
      // gap = min over vertices b of p of sg n.(b - a_o) - 1/2
      let g = Infinity;
      for (const v of verts(z, p)) g = Math.min(g, sg * (nx * (v[0] - z[3 * o]) + ny * (v[1] - z[3 * o + 1])) - 0.5);
      if (!best || g > best.gap) best = { gap: g, owner: o, other: p, nx, ny, sgn: sg };
    }
  }
  return best;
}
function minResidual(z, L) {
  let m = Infinity;
  for (let i = 0; i < N; i++) for (const v of verts(z, i)) m = Math.min(m, v[0], v[1], L - v[0], L - v[1]);
  for (let i = 0; i < N; i++) for (let j = i + 1; j < N; j++) {
    const dx = z[3 * j] - z[3 * i], dy = z[3 * j + 1] - z[3 * i + 1];
    if (dx * dx + dy * dy > 2.5) continue;          // separated with margin > 0.08
    m = Math.min(m, bestAxis(z, i, j).gap);
  }
  return m;
}

// dense simplex: minimise c.x s.t. A x <= b, x >= 0, b >= 0 (slack basis feasible). Bland's rule.
function simplex(A, b, c) {
  const m = A.length, n = c.length, W = n + m + 1;
  const T = []; for (let i = 0; i < m; i++) { const r = new Float64Array(W); for (let j = 0; j < n; j++) r[j] = A[i][j]; r[n + i] = 1; r[W - 1] = b[i]; T.push(r); }
  const obj = new Float64Array(W); for (let j = 0; j < n; j++) obj[j] = c[j];
  const basis = []; for (let i = 0; i < m; i++) basis.push(n + i);
  const eps = 1e-11;
  for (let iter = 0; iter < 20000; iter++) {
    let e = -1; for (let j = 0; j < W - 1; j++) if (obj[j] < -eps) { e = j; break; }
    if (e < 0) break;
    let l = -1, best = Infinity;
    for (let i = 0; i < m; i++) if (T[i][e] > eps) { const q = T[i][W - 1] / T[i][e]; if (q < best - 1e-15 || (Math.abs(q - best) <= 1e-15 && basis[i] < basis[l])) { best = q; l = i; } }
    if (l < 0) return null; // unbounded (cannot happen with the box)
    const pr = T[l], pv = pr[e]; for (let j = 0; j < W; j++) pr[j] /= pv;
    for (let i = 0; i < m; i++) if (i !== l) { const f = T[i][e]; if (f !== 0) { const r = T[i]; for (let j = 0; j < W; j++) r[j] -= f * pr[j]; } }
    { const f = obj[e]; if (f !== 0) for (let j = 0; j < W; j++) obj[j] -= f * pr[j]; }
    basis[l] = e;
  }
  const x = new Float64Array(n); for (let i = 0; i < m; i++) if (basis[i] < n) x[basis[i]] = T[i][W - 1];
  return x;
}

function buildLP(z, L, r) {
  const act = Math.min(0.25, 12 * r + 1e-7);
  const rows = [], rhs = [];  // each row: gradient over 52 vars (z..., L); constraint value c: c + g.d >= 0
  const push = (g, c) => { rows.push(g); rhs.push(Math.max(c, 0)); };
  for (let i = 0; i < N; i++) {
    const t = z[3 * i + 2], c = Math.cos(t), s = Math.sin(t);
    for (const [vx, vy, a, b] of verts(z, i)) {
      const dvx = (-a * s - b * c) / 2, dvy = (a * c - b * s) / 2;   // d(vertex)/dt
      const cons = [[vx, 1, 0, dvx, 0], [vy, 0, 1, dvy, 0], [L - vx, -1, 0, -dvx, 1], [L - vy, 0, -1, -dvy, 1]];
      for (const [val, gx, gy, gt, gL] of cons) {
        if (val > act) continue;
        const g = new Float64Array(D + 1);
        g[3 * i] = gx; g[3 * i + 1] = gy; g[3 * i + 2] = gt; g[D] = gL;
        push(g, val);
      }
    }
  }
  for (let i = 0; i < N; i++) for (let j = i + 1; j < N; j++) {
    const dx = z[3 * j] - z[3 * i], dy = z[3 * j + 1] - z[3 * i + 1];
    if (Math.sqrt(dx * dx + dy * dy) > Math.SQRT2 + act) continue;
    const B = bestAxis(z, i, j);
    if (B.gap > act) continue;
    const o = B.owner, p = B.other, sg = B.sgn, nx = B.nx, ny = B.ny;
    const tp = z[3 * p + 2], cp = Math.cos(tp), sp = Math.sin(tp);
    for (const [bx, by, a, b] of verts(z, p)) {
      const val = sg * (nx * (bx - z[3 * o]) + ny * (by - z[3 * o + 1])) - 0.5;
      if (val > act) continue;
      const g = new Float64Array(D + 1);
      g[3 * p] += sg * nx; g[3 * p + 1] += sg * ny;
      g[3 * o] -= sg * nx; g[3 * o + 1] -= sg * ny;
      const dbx = (-a * sp - b * cp) / 2, dby = (a * cp - b * sp) / 2;
      g[3 * p + 2] += sg * (nx * dbx + ny * dby);
      g[3 * o + 2] += sg * (-ny * (bx - z[3 * o]) + nx * (by - z[3 * o + 1]));   // dn/dt_o = (-ny, nx)
      push(g, val);
    }
  }
  // variables: x = [d+ (52), d- (52)], d = d+ - d-; constraints: -g.d <= c ; d+ <= r ; d- <= r
  const nv = 2 * (D + 1), A = [], b = [];
  for (let k = 0; k < rows.length; k++) { const row = new Float64Array(nv); for (let q = 0; q <= D; q++) { row[q] = -rows[k][q]; row[D + 1 + q] = rows[k][q]; } A.push(row); b.push(rhs[k]); }
  for (let q = 0; q < nv; q++) { const row = new Float64Array(nv); row[q] = 1; A.push(row); b.push(r); }
  const c = new Float64Array(nv); c[D] = 1; c[2 * D + 1] = -1;
  return { A, b, c, ncons: rows.length };
}

function inflate(z, L) {
  const m = minResidual(z, L);
  if (m >= 0) return { z, L, k: 1 };
  const k = 1 + 2 * (-m) + 1e-15;
  const z2 = Float64Array.from(z); for (let i = 0; i < N; i++) { z2[3 * i] *= k; z2[3 * i + 1] *= k; }
  return { z: z2, L: L * k, k };
}

function slp(z0, L0, log) {
  let st = inflate(Float64Array.from(z0), L0), z = st.z, L = st.L, r = 0.01;
  const hist = [];
  for (let it = 0; it < 400 && r > 1e-13; it++) {
    const lp = buildLP(z, L, r);
    const x = simplex(lp.A, lp.b, lp.c);
    if (!x) { r *= 0.5; continue; }
    const d = new Float64Array(D + 1); let okd = true;
    for (let q = 0; q <= D; q++) { d[q] = x[q] - x[D + 1 + q]; if (!Number.isFinite(d[q]) || Math.abs(d[q]) > r * (1 + 1e-6) + 1e-15) okd = false; }
    if (!okd) { r *= 0.5; continue; }   // numerically broken LP solution (guard added after run B4)
    const z1 = Float64Array.from(z); for (let q = 0; q < D; q++) z1[q] += d[q];
    const L1 = L + d[D];
    const nx = inflate(z1, L1);
    if (Number.isFinite(nx.L) && nx.L > 0 && nx.L < L - 1e-15) {
      hist.push([it, nx.L, r, lp.ncons]);
      z = nx.z; L = nx.L;
      if (Math.abs(d[D]) > 0.5 * r) r = Math.min(r * 2, 0.05);
    } else r *= 0.3;
    if (log) console.error(it, L.toPrecision(15), r.toExponential(2), lp.ncons);
  }
  const mres = minResidual(z, L);
  if (!Number.isFinite(L) || !(mres >= 0)) return { z: Float64Array.from(z0), L: L0, hist, failed: true };
  return { z, L, hist };
}

function loadConfig(path, index) {
  let d = JSON.parse(fs.readFileSync(path, 'utf8'));
  if (d.config) d = d.config; else if (d.top) d = d.top[index || 0].config; else if (d.candidates) d = d.candidates[index || 0].config; else if (d.results) d = d.results[index || 0].config;
  const z = new Float64Array(D); d.squares.forEach((q, i) => { z[3 * i] = Number(q.x); z[3 * i + 1] = Number(q.y); z[3 * i + 2] = Number(q.theta); });
  return { z, L: Number(d.L) };
}

if (require.main === module) {
  const args = process.argv.slice(2);
  const idx = args.includes('--index') ? Number(args[args.indexOf('--index') + 1]) : 0;
  const { z, L } = loadConfig(args[0], idx);
  const t0 = Date.now();
  const res = slp(z, L, args.includes('--log'));
  const m = minResidual(res.z, res.L);
  const out = { method: 'slp.js vertex-level SLP polish (float discovery)', source: args[0], index: idx, L_in: L, L_out: res.L, min_residual_float: m,
    iterations_accepted: res.hist.length, ms: Date.now() - t0,
    config: { L: res.L.toPrecision(17), squares: [...Array(N).keys()].map(i => ({ x: res.z[3 * i].toPrecision(17), y: res.z[3 * i + 1].toPrecision(17), theta: res.z[3 * i + 2].toPrecision(17) })) } };
  fs.writeFileSync(args[1], JSON.stringify(out, null, 1) + '\n');
  console.log(JSON.stringify({ L_in: L, L_out: res.L, min_residual_float: m, accepted: res.hist.length, ms: out.ms }));
}
module.exports = { slp, minResidual, loadConfig };
