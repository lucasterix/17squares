'use strict';
// DISCOVERY ONLY (floating point, not a proof).  Local normalisation of a fractional packing:
//   x_S <- x_S / max_{p in S^h, p lattice} cov(p)        (cov = h-coverage of the D4 family)
// After one pass every lattice point has cov <= 1 (each square containing p is divided by at
// least cov(p)); further passes keep this and do not decrease any mass.  The exact check of
// the result is ../nu_lattice_check.py (with a slightly smaller h, absorbing rounding).
// usage: node normalize.js STATE.json OUT.json [--passes 6] [--h H] [--nlat N]
const fs = require('fs');
const argv = process.argv.slice(2);
const opt = {}; for (let i = 2; i < argv.length; i += 2) opt[argv[i].replace(/^--/, '')] = argv[i + 1];
const st = JSON.parse(fs.readFileSync(argv[0]));
const L = st.L, NLAT = parseInt(opt.nlat || st.nlat), H = parseFloat(opt.h || st.h);
const ML = Math.round(L * NLAT);
const PASSES = parseInt(opt.passes || '6');
const log = (...s) => console.log(new Date().toISOString().slice(11, 19), ...s);
const MAPS = [
  (a, b, t) => [a, b, t], (a, b, t) => [L - a, b, -t], (a, b, t) => [a, L - b, -t], (a, b, t) => [L - a, L - b, t],
  (a, b, t) => [b, a, -t], (a, b, t) => [L - b, a, t], (a, b, t) => [b, L - a, t], (a, b, t) => [L - b, L - a, -t]];
function norm(th) { let t = th % (Math.PI / 2); if (t < 0) t += Math.PI / 2; if (t > Math.PI / 2 - 1e-9) t = 0; return t; }
const reps = st.support.map(([cx, cy, th, x]) => {
  const seen = new Set(); const imgs = [];
  for (const f of MAPS) { const [a, b, t] = f(cx, cy, th); const tt = norm(t); const k = Math.round(a * 1e9) + ',' + Math.round(b * 1e9) + ',' + Math.round(tt * 1e9); if (!seen.has(k)) { seen.add(k); imgs.push({ cx: a, cy: b, c: Math.cos(tt), s: Math.sin(tt) }); } }
  return { cx, cy, th, x, imgs };
});
// iterate the lattice points of the h-square of f row by row: cb(Y, X0, X1)
function rowsOf(f, h, cb) {
  const ext = h * (f.c + f.s);
  const Y0 = Math.max(0, Math.ceil((f.cy - ext) * NLAT - 1e-9)), Y1 = Math.min(ML, Math.floor((f.cy + ext) * NLAT + 1e-9));
  for (let Y = Y0; Y <= Y1; Y++) {
    const dy = Y / NLAT - f.cy;
    let lo = (-h - dy * f.s) / f.c, hi = (h - dy * f.s) / f.c;
    if (f.s > 1e-12) { lo = Math.max(lo, (dy * f.c - h) / f.s); hi = Math.min(hi, (dy * f.c + h) / f.s); }
    else if (Math.abs(dy * f.c) > h) continue;
    // generous by 1e-9 (count borderline points as inside: conservative for the normalisation)
    const X0 = Math.max(0, Math.ceil((f.cx + lo) * NLAT - 1e-7)), X1 = Math.min(ML, Math.floor((f.cx + hi) * NLAT + 1e-7));
    if (X0 <= X1) cb(Y, X0, X1);
  }
}
const W = ML + 2;
const cov = new Float64Array((ML + 1) * W);
function coverage() {
  cov.fill(0);
  for (const r of reps) { const m = r.x / r.imgs.length; for (const f of r.imgs) rowsOf(f, H, (Y, X0, X1) => { cov[Y * W + X0] += m; cov[Y * W + X1 + 1] -= m; }); }
  let maxc = 0;
  for (let Y = 0; Y <= ML; Y++) { let run = 0; for (let X = 0; X <= ML + 1; X++) { run += cov[Y * W + X]; cov[Y * W + X] = run; if (X <= ML && run > maxc) maxc = run; } }
  return maxc;
}
let total = reps.reduce((a, r) => a + r.x, 0);
let maxc = coverage();
log(`input: reps=${reps.length} total=${total.toFixed(7)} maxcov=${maxc.toFixed(7)} T/maxcov=${(total / maxc).toFixed(7)}`);
for (let pass = 0; pass < PASSES; pass++) {
  for (const r of reps) {
    let fm = 0;
    rowsOf(r.imgs[0], H, (Y, X0, X1) => { for (let X = X0; X <= X1; X++) { const v = cov[Y * W + X]; if (v > fm) fm = v; } });
    r.f = fm;
  }
  for (const r of reps) if (r.f > 0) r.x = r.x / r.f * (1 - 1e-12);
  total = reps.reduce((a, r) => a + r.x, 0);
  maxc = coverage();
  log(`pass ${pass}: total=${total.toFixed(7)} maxcov=${maxc.toFixed(9)}`);
}
fs.writeFileSync(argv[1], JSON.stringify({ L, Lstr: st.Lstr, nlat: NLAT, h: H, obj: total, maxcov: maxc, normalized: PASSES,
  support: reps.map(r => [r.cx, r.cy, r.th, r.x]) }));
