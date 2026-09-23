'use strict';
// DISCOVERY ONLY (floating point).  Float mirror of ../wp_verify.py used as a placement oracle:
// branch and bound over (centre in [0,L/2]^2, tau in [0,TM]) with the same 'surely in' test
// (four quadratics in tau at fixed box corners), FULL unit squares, and threshold thr (e.g.
// 1/(1+margin)).  Boxes whose surely-in weight stays below thr down to width hfine are reported
// (clustered); these are the placements the exact verifier would reject.
// usage: const { vOracle } = require('./vorcl.js');
//        vOracle(pts /* [[x,y,u],...] all points with u>0 */, L, thr, hfine, maxRecord)
const TM = 1697 / 4096;
const SKIP = 0.002;   // after a failure, skip boxes whose centre is within SKIP of it (per coordinate)
function vOracle(pts, L, thr, hfine, maxRecord, G = 16, TG = 8) {
  const half = L / 2;
  const BK = 0.25, NB = Math.ceil(L / BK) + 2;
  const buckets = Array.from({ length: NB * NB }, () => []);
  for (const p of pts) buckets[Math.min(NB - 1, Math.floor(p[0] / BK)) * NB + Math.min(NB - 1, Math.floor(p[1] / BK))].push(p);
  const near = (cx, cy, rad) => { const res = []; const i0 = Math.max(0, Math.floor((cx - rad) / BK)), i1 = Math.min(NB - 1, Math.floor((cx + rad) / BK)); const j0 = Math.max(0, Math.floor((cy - rad) / BK)), j1 = Math.min(NB - 1, Math.floor((cy + rad) / BK)); for (let i = i0; i <= i1; i++) for (let j = j0; j <= j1; j++) for (const p of buckets[i * NB + j]) res.push(p); return res; };
  const EPS = 1e-12;
  function qmax(A, B, C, t0, t1) { // max of A t^2 + B t + C on [t0,t1]
    let m = Math.max(A * t0 * t0 + B * t0 + C, A * t1 * t1 + B * t1 + C);
    if (A < 0) { const tv = -B / (2 * A); if (tv > t0 && tv < t1) m = Math.max(m, C - B * B / (4 * A)); }
    return m;
  }
  const fails = []; let nodes = 0;
  for (let ix = 0; ix < G; ix++) for (let iy = 0; iy < G; iy++) for (let it = 0; it < TG; it++) {
    const X0 = half * ix / G, X1 = half * (ix + 1) / G, Y0 = half * iy / G, Y1 = half * (iy + 1) / G;
    const T0 = TM * it / TG, T1 = TM * (it + 1) / TG;
    const cand0 = near((X0 + X1) / 2, (Y0 + Y1) / 2, Math.SQRT1_2 + Math.hypot(X1 - X0, Y1 - Y0) / 2 + 1e-9);
    const stack = [[X0, X1, Y0, Y1, T0, T1, cand0, 0]];
    const local = new Set();
    const lkey = (a, b, c) => Math.floor(a / SKIP) + ',' + Math.floor(b / SKIP) + ',' + Math.floor(c / SKIP);
    while (stack.length) {
      let [x0, x1, y0, y1, t0, t1, cand, inh] = stack.pop();
      nodes++;
      if (local.size && local.has(lkey((x0 + x1) / 2, (y0 + y1) / 2, (t0 + t1) / 2))) continue;
      const r = (1 - t0 * t0 + 2 * t0) / (2 * (1 + t0 * t0));
      if (x0 < r) x0 = r; if (y0 < r) y0 = r;
      if (x0 > x1 || y0 > y1) continue;
      let sure = 0; const und = [];
      for (const p of cand) {
        const px = p[0], py = p[1];
        const ex = px < x0 ? x0 - px : (px > x1 ? px - x1 : 0), ey = py < y0 ? y0 - py : (py > y1 ? py - y1 : 0);
        if (ex * ex + ey * ey > 0.5 + 1e-9) continue;
        const fx = Math.max(px - x0, x1 - px), fy = Math.max(py - y0, y1 - py);
        if (fx * fx + fy * fy <= 0.25 - 1e-12) { sure += p[2]; continue; }
        let ok = true;
        let DX = px - x0, DY = py - y0;
        if (qmax(-(DX + 0.5), 2 * DY, DX - 0.5, t0, t1) > -EPS) ok = false;
        if (ok) { DX = px - x1; DY = py - y1; if (qmax(DX - 0.5, -2 * DY, -DX - 0.5, t0, t1) > -EPS) ok = false; }
        if (ok) { DX = px - x1; DY = py - y0; if (qmax(-(DY + 0.5), -2 * DX, DY - 0.5, t0, t1) > -EPS) ok = false; }
        if (ok) { DX = px - x0; DY = py - y1; if (qmax(DY - 0.5, 2 * DX, -DY - 0.5, t0, t1) > -EPS) ok = false; }
        if (ok) sure += p[2]; else und.push(p);
      }
      const tot = inh + sure;
      if (tot >= thr) continue;
      const wx = x1 - x0, wy = y1 - y0, wt = 1.5 * (t1 - t0);
      if (Math.max(wx, wy, wt) < 1e-3) { // confirm a genuine violation at the box centre (full unit square)
        const cx = (x0 + x1) / 2, cy = (y0 + y1) / 2, tc = (t0 + t1) / 2;
        const c = (1 - tc * tc) / (1 + tc * tc), s = 2 * tc / (1 + tc * tc);
        let w = inh;
        for (const p of cand) { const dx = p[0] - cx, dy = p[1] - cy; if (Math.abs(dx * c + dy * s) <= 0.5 && Math.abs(-dx * s + dy * c) <= 0.5) w += p[2]; }
        if (w < thr) { const f = [w, cx, cy, tc]; fails.push(f); local.add(lkey(cx, cy, tc)); continue; }
      }
      if (Math.max(wx, wy, wt) < hfine) { const f = [tot, (x0 + x1) / 2, (y0 + y1) / 2, (t0 + t1) / 2]; fails.push(f); local.add(lkey(f[1], f[2], f[3])); continue; }
      if (wx >= wy && wx >= wt) { const m = (x0 + x1) / 2; stack.push([x0, m, y0, y1, t0, t1, und, tot]); stack.push([m, x1, y0, y1, t0, t1, und, tot]); }
      else if (wy >= wt) { const m = (y0 + y1) / 2; stack.push([x0, x1, y0, m, t0, t1, und, tot]); stack.push([x0, x1, m, y1, t0, t1, und, tot]); }
      else { const m = (t0 + t1) / 2; stack.push([x0, x1, y0, y1, t0, m, und, tot]); stack.push([x0, x1, y0, y1, m, t1, und, tot]); }
      if (fails.length > 200000) break;
    }
  }
  fails.sort((a, b) => a[0] - b[0]);
  const chosen = [];
  const key = f => Math.round(f[1] / 0.002) + ',' + Math.round(f[2] / 0.002) + ',' + Math.round(f[3] / 0.002);
  const seen = new Set();
  for (const f of fails) { const k = key(f); if (seen.has(k)) continue; seen.add(k); chosen.push([f[0], f[1], f[2], 2 * Math.atan(f[3])]); if (chosen.length >= maxRecord) break; }
  return { chosen, nfail: fails.length, nodes, minw: fails.length ? fails[0][0] : null };
}
module.exports = { vOracle };
