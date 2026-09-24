'use strict';
// cons-infl: famdist_v1.js -- DISCOVERY tool (floats; not a certificate).
// Structure-family identification by the trimmed D4 + relabelling distance used by cons-pt
// (teams/team-b/runs/20260923-02/cons-pt/REPORT.md, "Distance used by the penalty"), re-implemented here:
//   d_K(A,B) = min over the 8 container symmetries g and relabellings p of the K-th smallest of
//              |c_i - g c'_p(i)| + fold(theta_i - eps_g theta'_p(i)),
//   centred coordinates rescaled to side 4.68, fold(t) = distance of t to the nearest multiple of pi/2,
//   eps_g = +1 for rotations and -1 for reflections.  K = 15 ("trimmed", 2 squares may be ignored, as
//   cons-pt) and K = 17 (full bottleneck distance).  Computed exactly (for the float costs) by threshold
//   bipartite matching: the smallest cost t such that a matching of size K exists among pairs with cost <= t.
// Usage:
//   node tools/famdist_v1.js --refs REFS.json --cands CANDS.json --out OUT.json [--K 15]
//   REFS.json / CANDS.json: array of {id, L, squares:[{x,y,theta}] or [[x,y,theta],...]}.
const fs = require('fs');
const HP = Math.PI / 2;
function fold(t) { const r = t - HP * Math.round(t / HP); return Math.abs(r); }
function norm(cfg) {
  const L = +cfg.L; const s = 4.68 / L; const out = [];
  for (const q of cfg.squares) {
    const x = Array.isArray(q) ? +q[0] : +q.x, y = Array.isArray(q) ? +q[1] : +q.y, t = Array.isArray(q) ? +q[2] : +q.theta;
    out.push([(x - L / 2) * s, (y - L / 2) * s, t]);
  }
  return out;
}
// the 8 symmetries of the centred square: (x,y) -> M(x,y), eps = det M
const SYM = [[1, 0, 0, 1], [0, -1, 1, 0], [-1, 0, 0, -1], [0, 1, -1, 0], [1, 0, 0, -1], [-1, 0, 0, 1], [0, 1, 1, 0], [0, -1, -1, 0]];
function costMatrix(A, B, g) {
  const [a, b, c, d] = SYM[g]; const eps = a * d - b * c; const n = A.length; const C = [];
  for (let i = 0; i < n; i++) {
    const row = new Float64Array(n);
    for (let j = 0; j < n; j++) {
      const bx = a * B[j][0] + b * B[j][1], by = c * B[j][0] + d * B[j][1];
      row[j] = Math.hypot(A[i][0] - bx, A[i][1] - by) + fold(A[i][2] - eps * B[j][2]);
    }
    C.push(row);
  }
  return C;
}
function maxMatching(C, t) { // Kuhn's algorithm on the threshold graph
  const n = C.length; const matchR = new Int32Array(n).fill(-1); let size = 0;
  function aug(i, seen) {
    for (let j = 0; j < n; j++) {
      if (C[i][j] > t || seen[j]) continue; seen[j] = 1;
      if (matchR[j] < 0 || aug(matchR[j], seen)) { matchR[j] = i; return true; }
    }
    return false;
  }
  for (let i = 0; i < n; i++) if (aug(i, new Uint8Array(n))) size++;
  return size;
}
function bottleneck(C, K, upper) {
  const vals = []; for (const r of C) for (const v of r) if (v < upper) vals.push(v);
  if (!vals.length) return Infinity;
  vals.sort((x, y) => x - y);
  if (maxMatching(C, vals[vals.length - 1]) < K) return Infinity;
  let lo = 0, hi = vals.length - 1;
  while (lo < hi) { const mid = (lo + hi) >> 1; if (maxMatching(C, vals[mid]) >= K) hi = mid; else lo = mid + 1; }
  return vals[lo];
}
function dist(A, B, K) {
  if (A.length !== B.length) return Infinity;
  let best = Infinity, bg = -1;
  for (let g = 0; g < 8; g++) { const d = bottleneck(costMatrix(A, B, g), K, best); if (d < best) { best = d; bg = g; } }
  return { d: best, g: bg };
}
function parseArgs() { const a = process.argv.slice(2), o = {}; for (let k = 0; k < a.length; k++) if (a[k].startsWith('--')) { o[a[k].slice(2)] = a[k + 1]; k++; } return o; }
function main() {
  const A = parseArgs();
  const refs = JSON.parse(fs.readFileSync(A.refs, 'utf8')); const cands = JSON.parse(fs.readFileSync(A.cands, 'utf8'));
  const R = refs.map(r => ({ id: r.id, L: +r.L, z: norm(r) }));
  const out = [];
  for (const c of cands) {
    const z = norm(c); let b15 = { d: Infinity }, b17 = { d: Infinity }, id15 = null, id17 = null, dE1_15 = null, dE1_17 = null;
    for (const r of R) {
      const d15 = dist(z, r.z, 15); if (d15.d < b15.d) { b15 = d15; id15 = r.id; }
      if (r.id === 'E1') { dE1_15 = d15.d; dE1_17 = dist(z, r.z, 17).d; }
    }
    // full (K=17) distance only to the trimmed-nearest reference and E1 (cheap)
    const rn = R.find(r => r.id === id15); if (rn) { b17 = dist(z, rn.z, 17); id17 = rn.id; }
    out.push({ id: c.id, L: +c.L, nearest_ref_trimmed15: { id: id15, d: b15.d, L_ref: rn ? rn.L : null }, full17_to_that_ref: b17.d, dist_E1_trimmed15: dE1_15, dist_E1_full17: dE1_17 });
  }
  fs.writeFileSync(A.out, JSON.stringify({ tool: 'famdist_v1.js', metric: 'trimmed D4+relabelling (K=15) and full bottleneck (K=17); centred, rescaled to side 4.68; cost |dc|+fold(dtheta)', refs_file: A.refs, n_refs: R.length, results: out }, null, 1) + '\n');
  console.log('done', out.length);
}
if (require.main === module) main();
module.exports = { norm, dist, fold };
