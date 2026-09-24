'use strict';
// cons-obst centre-capacity SCREEN, version capacity_v1. DISCOVERY ONLY (floating point; conservative
// erosion of the forbidden regions; nothing here is a certificate and a screen failure excludes nothing).
//
// Geometry follows the master's centre-capacity route (research/master/new-routes-20260924/NEW_ROUTES.tex,
// REPORT.md) and Team B's exact implementation er6-audit/er6_lib.py (sweep_projection, greedy_points),
// re-implemented here in floating point for speed (own code, same construction):
//  * obstacles O_1..O_k: closed unit squares (centre, frame angle);
//  * a remaining square carries an axis-parallel core of side b (b = 1: axis square; b = 64/65: any square
//    with unsigned tilt <= 1/64 rad; b = 0.923: tilt <= 5 deg), concentric with it;
//  * available centres E_b = [1/2, L-1/2]^2 minus the union of int(O_i + [-b/2, b/2]^2)
//    ([1/2, L-1/2]^2 holds the centre of EVERY unit square contained in [0,L]^2, whatever its tilt);
//  * half-open strips of width b in x (phase a): centres in one strip are b-separated in y, so the strip holds
//    at most nu_b(Y) centres, Y = closed y-projection of E_b over the closed strip; same with x and y swapped;
//  * bipartite flow (NEW_ROUTES "finite bipartite-flow strengthening"): x-strip i -> y-strip j edge of capacity 1
//    iff the closed cell meets E_b, vertex capacities nu_b; every placement induces an integer flow.
// Float conservativeness: every open forbidden half-plane h is replaced by h - EPS (region shrinks, E grows),
// so rounding can only enlarge the computed capacities by construction of the test (up to float error ~1e-15
// against EPS = 1e-9). Discovery screen only.

const EPS = 1e-9;

function hull(pts) {
  const p = pts.slice().sort((a, b) => a[0] - b[0] || a[1] - b[1]);
  const cr = (o, a, b) => (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0]);
  const lo = [], up = [];
  for (const q of p) { while (lo.length >= 2 && cr(lo[lo.length - 2], lo[lo.length - 1], q) <= 1e-15) lo.pop(); lo.push(q); }
  for (let i = p.length - 1; i >= 0; i--) { const q = p[i]; while (up.length >= 2 && cr(up[up.length - 2], up[up.length - 1], q) <= 1e-15) up.pop(); up.push(q); }
  return lo.slice(0, -1).concat(up.slice(0, -1));
}

// open forbidden region for one obstacle (x, y, theta) and core side b: halfplanes {n.z < h} (unit n), bbox
function forbiddenRegion(ob, b, eps) {
  const [x, y, t] = ob; const c = Math.cos(t), s = Math.sin(t);
  const pts = [];
  for (const [p, q] of [[-0.5, -0.5], [0.5, -0.5], [0.5, 0.5], [-0.5, 0.5]]) {
    const vx = x + c * p - s * q, vy = y + s * p + c * q;
    for (const [e, f] of [[-b / 2, -b / 2], [b / 2, -b / 2], [b / 2, b / 2], [-b / 2, b / 2]]) pts.push([vx + e, vy + f]);
  }
  const H = hull(pts); const rows = [];
  for (let i = 0; i < H.length; i++) {
    const a = H[i], d = H[(i + 1) % H.length];
    let nx = d[1] - a[1], ny = -(d[0] - a[0]); const nn = Math.hypot(nx, ny); nx /= nn; ny /= nn;
    rows.push([nx, ny, nx * a[0] + ny * a[1] - eps]);
  }
  let x0 = Infinity, x1 = -Infinity, y0 = Infinity, y1 = -Infinity;
  for (const [u, v] of H) { x0 = Math.min(x0, u); x1 = Math.max(x1, u); y0 = Math.min(y0, v); y1 = Math.max(y1, v); }
  return { rows, bbox: [x0, x1, y0, y1], verts: H };
}
function swapRegion(R) { // exchange the roles of x and y
  return { rows: R.rows.map(([a, b, h]) => [b, a, h]), bbox: [R.bbox[2], R.bbox[3], R.bbox[0], R.bbox[1]], verts: R.verts.map(([u, v]) => [v, u]) };
}

// open slice (lo, hi) in u of region at height v (u = first coordinate), or null
function sliceOpen(R, v) {
  let lo = -Infinity, hi = Infinity;
  for (const [nu, nv, h] of R.rows) {
    if (Math.abs(nu) < 1e-300) { if (!(nv * v < h)) return null; }
    else if (nu > 0) { const w = (h - nv * v) / nu; if (w < hi) hi = w; }
    else { const w = (h - nv * v) / nu; if (w > lo) lo = w; }
  }
  return lo < hi ? [lo, hi] : null;
}
function uncovered(u0, u1, ivals) { // is some point of [u0,u1] outside the union of the open intervals?
  let cur = u0;
  for (;;) {
    let reach = null;
    for (const [lo, hi] of ivals) if (lo < cur && cur < hi && (reach === null || hi > reach)) reach = hi;
    if (reach === null) return true;
    if (reach > u1) return false;
    cur = reach;
  }
}
function freeAt(v, u0, u1, regs) {
  const iv = []; for (const R of regs) { const s = sliceOpen(R, v); if (s) iv.push(s); }
  return uncovered(u0, u1, iv);
}
// closed projection onto v of E ∩ ([u0,u1] x [v0,v1]); returns merged closed intervals
function projection(u0, u1, v0, v1, regions) {
  if (u0 > u1 || v0 > v1) return [];
  const rel = regions.filter(R => R.bbox[0] < u1 && R.bbox[1] > u0 && R.bbox[2] < v1 && R.bbox[3] > v0);
  const rows = []; for (const R of rel) for (const r of R.rows) rows.push(r);
  rows.push([1, 0, u0]); rows.push([1, 0, u1]);
  const crit = [v0, v1];
  for (let i = 0; i < rows.length; i++) {
    const [a1, b1, c1] = rows[i];
    for (let j = i + 1; j < rows.length; j++) {
      const [a2, b2, c2] = rows[j]; const det = a1 * b2 - a2 * b1;
      if (Math.abs(det) > 1e-14) { const v = (a1 * c2 - a2 * c1) / det; if (v > v0 && v < v1) crit.push(v); }
    }
  }
  crit.sort((a, b) => a - b);
  const ys = []; for (const v of crit) if (!ys.length || v - ys[ys.length - 1] > 1e-13) ys.push(v);
  const parts = [];
  const ok = ys.map(v => freeAt(v, u0, u1, rel));
  for (let k = 0; k < ys.length; k++) if (ok[k]) parts.push([ys[k], ys[k]]);
  for (let k = 0; k + 1 < ys.length; k++) { const m = (ys[k] + ys[k + 1]) / 2; if (freeAt(m, u0, u1, rel)) parts.push([ys[k], ys[k + 1]]); }
  parts.sort((a, b) => a[0] - b[0]);
  const out = [];
  for (const [lo, hi] of parts) { if (out.length && lo <= out[out.length - 1][1] + 1e-12) { if (hi > out[out.length - 1][1]) out[out.length - 1][1] = hi; } else out.push([lo, hi]); }
  return out;
}
function nu(ivals, b) { // greedy maximum number of b-separated points in a union of closed intervals
  let cnt = 0, last = -Infinity;
  for (const [lo, hi] of ivals) { let z = Math.max(lo, last + b); while (z <= hi + 1e-12) { cnt++; last = z; z += b; } }
  return cnt;
}
function strips(lo, hi, a, b) { // closed parts of half-open strips [a+jb, a+(j+1)b) meeting [lo,hi]
  const out = []; const j0 = Math.floor((lo - a) / b), j1 = Math.floor((hi - a) / b);
  for (let j = j0; j <= j1; j++) { const s0 = Math.max(lo, a + j * b), s1 = Math.min(hi, a + (j + 1) * b); if (s0 <= s1) out.push([s0, s1]); }
  return out;
}
function maxflow(capL, capR, adj) { // simple bipartite max-flow with vertex capacities (augmenting paths)
  const nL = capL.length, nR = capR.length; const f = adj.map(r => r.map(() => 0));
  const usedL = capL.map(() => 0), usedR = capR.map(() => 0); let flow = 0;
  for (;;) {
    // BFS over residual graph: source -> L (cap-used) -> R via edges (1-f) or back via f -> sink
    const prevL = new Array(nL).fill(-2), prevR = new Array(nR).fill(-2); const q = [];
    for (let i = 0; i < nL; i++) if (usedL[i] < capL[i]) { prevL[i] = -1; q.push(['L', i]); }
    let end = -1;
    while (q.length && end < 0) {
      const [side, v] = q.shift();
      if (side === 'L') { for (let j = 0; j < nR; j++) if (adj[v][j] && f[v][j] === 0 && prevR[j] === -2) { prevR[j] = v; if (usedR[j] < capR[j]) { end = j; break; } q.push(['R', j]); } }
      else { for (let i = 0; i < nL; i++) if (f[i][v] === 1 && prevL[i] === -2) { prevL[i] = v; q.push(['L', i]); } }
    }
    if (end < 0) break;
    let j = end; usedR[j]++;
    for (;;) { const i = prevR[j]; f[i][j] = 1; const pj = prevL[i]; if (pj === -1) { usedL[i]++; break; } f[i][pj] = 0; j = pj; }
    flow++;
  }
  return flow;
}

// full screen for one obstacle set at side L and core side b; NP phases per direction
function capacity(obstacles, L, b, NP) {
  NP = NP || 8;
  const lo = 0.5, hi = L - 0.5;
  const RX = obstacles.map(o => forbiddenRegion(o, b, EPS)); const RY = RX.map(swapRegion);
  const phases = []; for (let p = 0; p < NP; p++) phases.push(p * b / NP);
  const X = phases.map(a => strips(lo, hi, a, b).map(([s0, s1]) => { const Y = projection(s0, s1, lo, hi, RX); return { s0, s1, Y, cap: nu(Y, b) }; }));
  const Yd = phases.map(a => strips(lo, hi, a, b).map(([s0, s1]) => { const Xp = projection(s0, s1, lo, hi, RY); return { s0, s1, Y: Xp, cap: nu(Xp, b) }; }));
  const xs = X.map(st => st.reduce((t, s) => t + s.cap, 0)), ys = Yd.map(st => st.reduce((t, s) => t + s.cap, 0));
  const meets = (Y, a0, a1) => Y.some(([p, q]) => p <= a1 && q >= a0);
  let flowMin = Infinity, argFlow = null;
  for (let p = 0; p < NP; p++) for (let q = 0; q < NP; q++) {
    const A = X[p], B = Yd[q];
    const adj = A.map(sx => B.map(sy => (meets(sx.Y, sy.s0, sy.s1) && meets(sy.Y, sx.s0, sx.s1)) ? 1 : 0));
    const fl = maxflow(A.map(s => s.cap), B.map(s => s.cap), adj);
    if (fl < flowMin) { flowMin = fl; argFlow = [p, q]; }
  }
  const minX = Math.min(...xs), minY = Math.min(...ys);
  return { b, NP, xsum_min: minX, xsum_phase: xs.indexOf(minX), ysum_min: minY, ysum_phase: ys.indexOf(minY), flow_min: flowMin, flow_phase: argFlow, xsums: xs, ysums: ys };
}

// available-centre sample points (b = 1, no erosion): used to seed actual-square placement (not a screen)
function availablePoints(obstacles, L, b, step) {
  const R = obstacles.map(o => forbiddenRegion(o, b, 0)); const pts = [];
  for (let x = 0.5; x <= L - 0.5 + 1e-12; x += step) for (let y = 0.5; y <= L - 0.5 + 1e-12; y += step) {
    let free = true;
    for (const r of R) { if (x <= r.bbox[0] || x >= r.bbox[1] || y <= r.bbox[2] || y >= r.bbox[3]) continue; if (r.rows.every(([a, c, h]) => a * x + c * y < h)) { free = false; break; } }
    if (free) pts.push([x, y]);
  }
  return pts;
}

module.exports = { capacity, projection, forbiddenRegion, swapRegion, nu, strips, maxflow, availablePoints, EPS };
