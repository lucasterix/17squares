'use strict';
// retro: n-generic SLP polisher, version slp_polish_n_v1. DISCOVERY (floats) only; nothing here is a certificate.
//
// VERBATIM port, with attribution, of Team B cons-free slp_polish.js
// (teams/team-b/runs/20260923-01/cons-free/slp_polish.js, sha256 6ed31667...c132b, the version used by the pinned
// runner cons_free_search.js sha256 bd7db178...a1e0). The ONLY change: the module constant N = 17 became the
// parameter of the factory makeSLP(N); every arithmetic operation and its order are unchanged, so at N = 17 the
// output is bit-identical (checked in controls/control_a_*).
//
// Given a feasible (or dilation-repaired) configuration, repeatedly
//   (1) linearize at z: near-active wall constraints and, for every near pair, the separation constraints
//       m.(P_jw - P_iv) >= 0 on the CURRENT best separating edge normal m,
//   (2) solve min dL s.t. the linearized constraints and a trust region (dense simplex),
//   (3) restore float feasibility by uniform dilation z -> k z, L -> k L,
//   (4) accept iff the repaired side decreased; adapt rho.
// Usage: node slp_polish_n_v1.js --n N IN.json OUT.json [--iters 200]

const fs = require('fs');
const CORNERS = [[-0.5, -0.5], [0.5, -0.5], [0.5, 0.5], [-0.5, 0.5]];

function makeSLP(N) {
  function verts(z) {
    const V = [];
    for (let i = 0; i < N; i++) {
      const x = z[3 * i], y = z[3 * i + 1], c = Math.cos(z[3 * i + 2]), s = Math.sin(z[3 * i + 2]);
      V.push(CORNERS.map(([a, b]) => [x + c * a - s * b, y + s * a + c * b]));
    }
    return V;
  }
  function axesOf(z, k) { const c = Math.cos(z[3 * k + 2]), s = Math.sin(z[3 * k + 2]); return [[c, s], [-s, c]]; }
  function bestAxis(z, V, i, j) {
    let best = null;
    for (const k of [i, j]) {
      const ax = axesOf(z, k);
      for (let a = 0; a < 2; a++) {
        const n = ax[a];
        const pa = V[i].map(p => n[0] * p[0] + n[1] * p[1]), pb = V[j].map(p => n[0] * p[0] + n[1] * p[1]);
        const g1 = Math.min(...pb) - Math.max(...pa), g2 = Math.min(...pa) - Math.max(...pb);
        const g = Math.max(g1, g2), sign = g1 >= g2 ? 1 : -1;
        if (!best || g > best.gap) best = { gap: g, owner: k, axis: a, sign };
      }
    }
    return best;
  }
  function residuals(z, L) {
    const V = verts(z); let wall = Infinity, pair = Infinity;
    for (const P of V) for (const [x, y] of P) wall = Math.min(wall, x, y, L - x, L - y);
    for (let i = 0; i < N; i++) for (let j = i + 1; j < N; j++) pair = Math.min(pair, bestAxis(z, V, i, j).gap);
    return { wall, pair };
  }
  function repair(z, L) {
    const r = residuals(z, L);
    if (!(r.pair > -0.25) || !(r.wall > -0.1) || !(L > 0)) return null;
    const k = Math.max(1, 1 / (1 + Math.min(r.pair, 0)), 0.5 / (0.5 + Math.min(r.wall, 0))) * (1 + 4e-16);
    const w = Float64Array.from(z); for (let i = 0; i < N; i++) { w[3 * i] *= k; w[3 * i + 1] *= k; }
    return { z: w, L: L * k, k };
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
  function slpStep(z, L, rho, cut) {
    const V = verts(z);
    const NVAR = 3 * N + 1;
    const rows = [], rhs = [];
    const addRow = (coef, bnd) => { rows.push(coef); rhs.push(bnd); };
    for (let i = 0; i < N; i++) for (let v = 0; v < 4; v++) {
      const [px, py] = V[i][v], rx = px - z[3 * i], ry = py - z[3 * i + 1];
      const jx = -ry, jy = rx;
      if (px < cut) { const c = new Float64Array(NVAR); c[3 * i] = -1; c[3 * i + 2] = -jx; addRow(c, px); }
      if (L - px < cut) { const c = new Float64Array(NVAR); c[3 * i] = 1; c[3 * i + 2] = jx; c[3 * N] = -1; addRow(c, L - px); }
      if (py < cut) { const c = new Float64Array(NVAR); c[3 * i + 1] = -1; c[3 * i + 2] = -jy; addRow(c, py); }
      if (L - py < cut) { const c = new Float64Array(NVAR); c[3 * i + 1] = 1; c[3 * i + 2] = jy; c[3 * N] = -1; addRow(c, L - py); }
    }
    for (let i = 0; i < N; i++) for (let j = i + 1; j < N; j++) {
      const dx = z[3 * j] - z[3 * i], dy = z[3 * j + 1] - z[3 * i + 1];
      if (dx * dx + dy * dy > (Math.SQRT2 + cut) ** 2) continue;
      const ba = bestAxis(z, V, i, j); if (ba.gap > cut) continue;
      const n = axesOf(z, ba.owner)[ba.axis], m = [ba.sign * n[0], ba.sign * n[1]], Jm = [-m[1], m[0]];
      const pa = V[i].map(p => m[0] * p[0] + m[1] * p[1]), pb = V[j].map(p => m[0] * p[0] + m[1] * p[1]);
      const maxA = Math.max(...pa), minB = Math.min(...pb), tol = 0.05 + 6 * rho;
      for (let v = 0; v < 4; v++) { if (pa[v] < maxA - tol) continue;
        for (let w = 0; w < 4; w++) { if (pb[w] > minB + tol) continue;
          const Pi = V[i][v], Pj = V[j][w];
          const f = pb[w] - pa[v];
          const g = new Float64Array(NVAR);
          g[3 * j] += m[0]; g[3 * j + 1] += m[1]; g[3 * i] -= m[0]; g[3 * i + 1] -= m[1];
          const rjx = Pj[0] - z[3 * j], rjy = Pj[1] - z[3 * j + 1], rix = Pi[0] - z[3 * i], riy = Pi[1] - z[3 * i + 1];
          g[3 * j + 2] += m[0] * (-rjy) + m[1] * rjx;
          g[3 * i + 2] -= m[0] * (-riy) + m[1] * rix;
          g[3 * ba.owner + 2] += Jm[0] * (Pj[0] - Pi[0]) + Jm[1] * (Pj[1] - Pi[1]);
          const c = new Float64Array(NVAR); for (let k = 0; k < NVAR; k++) c[k] = -g[k];
          addRow(c, f);
        }
      }
    }
    const A = [], b = [], kept = [];
    for (let r = 0; r < rows.length; r++) {
      let s1 = 0; for (let k = 0; k < NVAR; k++) s1 += Math.abs(rows[r][k]);
      if (rhs[r] >= rho * s1) continue;
      const row = new Float64Array(2 * NVAR); for (let k = 0; k < NVAR; k++) { row[k] = rows[r][k]; row[NVAR + k] = -rows[r][k]; }
      A.push(row); b.push(rhs[r] / rho); kept.push(r);
    }
    for (let k = 0; k < 2 * NVAR; k++) { const row = new Float64Array(2 * NVAR); row[k] = 1; A.push(row); b.push(1); }
    const cvec = new Float64Array(2 * NVAR); cvec[3 * N] = 1; cvec[NVAR + 3 * N] = -1;
    const sol = simplex(A, b, cvec, 20000); if (!sol) return null;
    const d = new Float64Array(NVAR); for (let k = 0; k < NVAR; k++) d[k] = rho * (sol.x[k] - sol.x[NVAR + k]);
    for (let k = 0; k < NVAR; k++) if (!(Math.abs(d[k]) <= rho * (1 + 1e-9))) return null;
    for (let r = 0; r < rows.length; r++) { let s = 0; for (let k = 0; k < NVAR; k++) s += rows[r][k] * d[k]; if (!(s <= rhs[r] + 1e-9 * rho)) return null; }
    return { d, nrows: kept.length, piv: sol.piv };
  }
  function polishSLP(z0, L0, opts) {
    let z = Float64Array.from(z0), L = L0; const rep0 = repair(z, L); if (!rep0) return { z, L, hist: [], failed: 'input far from feasible' }; z = rep0.z; L = rep0.L;
    let rho = opts.rho0 || 2e-3; const hist = [];
    for (let it = 0; it < (opts.iters || 200) && rho > 1e-13; it++) {
      const st = slpStep(z, L, rho, Math.max(0.02, 10 * rho)); if (!st) { rho /= 4; continue; }
      const zn = Float64Array.from(z); for (let k = 0; k < 3 * N; k++) zn[k] += st.d[k];
      const Ln = L + st.d[3 * N];
      const rp = repair(zn, Ln);
      let good = false;
      if (rp && rp.L < L - 1e-15 && rp.L > 0.9 * L) { const rr = residuals(rp.z, rp.L); good = rr.wall >= -1e-14 && rr.pair >= -1e-14; }
      if (good) { hist.push({ it, L: rp.L, rho, dL: st.d[3 * N], k: rp.k, rows: st.nrows, piv: st.piv }); z = rp.z; L = rp.L; rho = Math.min(rho * 2, 0.02); }
      else rho /= 4;
    }
    return { z, L, hist };
  }
  return { polishSLP, residuals };
}

function main() {
  const argv = process.argv.slice(2);
  const ni = argv.indexOf('--n'); if (ni < 0) throw new Error('--n N is required');
  const N = parseInt(argv[ni + 1]); argv.splice(ni, 2);
  const it = argv.indexOf('--iters'); const iters = it >= 0 ? parseInt(argv[it + 1]) : 200; if (it >= 0) argv.splice(it, 2);
  const [inp, out] = argv;
  const { polishSLP, residuals } = makeSLP(N);
  let d = JSON.parse(fs.readFileSync(inp, 'utf8')); if (d.config) d = d.config;
  if (d.squares.length !== N) throw new Error('square count != n');
  const z = new Float64Array(3 * N); d.squares.forEach((s, i) => { z[3 * i] = +s.x; z[3 * i + 1] = +s.y; z[3 * i + 2] = +s.theta; });
  const L0 = +d.L; const t0 = Date.now(); const c0 = process.cpuUsage();
  const r = polishSLP(z, L0, { iters });
  const res = residuals(r.z, r.L);
  const cfg = { L: r.L.toPrecision(17), squares: [] };
  for (let i = 0; i < N; i++) cfg.squares.push({ x: r.z[3 * i].toPrecision(17), y: r.z[3 * i + 1].toPrecision(17), theta: r.z[3 * i + 2].toPrecision(17) });
  const cu = process.cpuUsage(c0);
  const o = { tool: 'slp_polish_n_v1.js', n: N, source: inp, L_in: d.L, L_out: r.L, residuals_out: res, iterations_accepted: r.hist.length, seconds: (Date.now() - t0) / 1000,
    cpu_seconds: (cu.user + cu.system) / 1e6, last_hist: r.hist.slice(-5), config: cfg,
    note: 'SLP polish (floats, discovery). Accepted iterates are dilation-repaired: float residuals >= 0. Not a certificate.' };
  fs.writeFileSync(out, JSON.stringify(o, null, 1) + '\n');
  console.log(JSON.stringify({ L_in: +d.L, L_out: r.L, res, acc: r.hist.length, secs: o.seconds }));
}
if (require.main === module) main();
module.exports = { makeSLP };
