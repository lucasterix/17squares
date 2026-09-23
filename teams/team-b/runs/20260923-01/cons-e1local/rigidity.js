'use strict';
// First-order rigidity of E1 over ALL 512 distinct first-order selections (numerical, floats).
// Replay: python dump_rows.py && node rigidity.js     -> analysis/e1_rigidity.json
// For each selection (one separating option per disjunctive pair):
//   (a) LP  min dL  s.t. row.dz >= 0 (all active rows), |dz_q| <= 1  -> should be 0 (cross-check of
//       the NNLS/Farkas test with a different algorithm: interior-point LP);
//   (b) critical cone K = {dz : dL = 0, row.dz >= 0}: for each of the 51 coordinates and each sign,
//       LP  max +-dz_c  over K intersect the unit box; value > 1e-6 => coordinate mobile to first order.
// First-order information only; not a certificate; E1 data rounded to double.
const P = require('./pack.js');
const fs = require('fs');
const path = require('path');
const D = JSON.parse(fs.readFileSync(path.join(__dirname, 'analysis', 'e1_rows.json'), 'utf8'));
const toSparse = (row, keepL) => { const idx = [], val = []; for (let q = 0; q < 52; q++) { if (!keepL && q === 51) continue; if (Math.abs(row[q]) > 0) { idx.push(q); val.push(-row[q]); } } return { idx, val }; };

const opts = D.disjunctive.map(d => d.options.length);
let total = 1; for (const k of opts) total *= k;
const mobileUnion = {}, mobileCount = {};
let worstMinDL = 0, nSel = 0;
const perSel = [];
const t0 = Date.now();
for (let code = 0; code < total; code++) {
  let x = code; const sel = [];
  for (const k of opts) { sel.push(x % k); x = Math.floor(x / k); }
  let rows = D.fixed_rows.slice();
  D.disjunctive.forEach((d, a) => { rows = rows.concat(d.options[sel[a]].rows); });
  // (a) min dL
  const cL = new Float64Array(52); cL[51] = 1;
  const lpa = P.lpIPM(cL, rows.map(r => toSparse(r, true)), rows.map(() => 0), 52);
  const minDL = lpa.x[51]; worstMinDL = Math.min(worstMinDL, minDL);
  // (b) mobility in the critical cone (dL removed = fixed at 0)
  const sp = rows.map(r => toSparse(r, false));
  const mob = new Set();
  for (let c = 0; c < 51; c++) for (const s of [1, -1]) {
    const cc = new Float64Array(51); cc[c] = -s; // minimise -s*dz_c
    const lp = P.lpIPM(cc, sp, rows.map(() => 0), 51);
    if (s * lp.x[c] > 1e-6) { mob.add(Math.floor(c / 3)); const key = `sq${Math.floor(c / 3)} ${['dx', 'dy', 'dth'][c % 3]}${s > 0 ? '+' : '-'}`; mobileUnion[key] = true; mobileCount[key] = (mobileCount[key] || 0) + 1; }
  }
  perSel.push({ selection: sel.map((k, a) => D.disjunctive[a].options[k].names.join('/')), minDL, mobile_squares: [...mob].sort((a, b) => a - b) });
  nSel++;
}
const squaresEver = new Set(); perSel.forEach(p => p.mobile_squares.forEach(q => squaresEver.add(q)));
const out = { scope: 'numerical first-order rigidity of E1 (floats); not a certificate', selections: nSel, worst_LP_min_dL: worstMinDL,
  squares_mobile_in_some_selection: [...squaresEver].sort((a, b) => a - b),
  mobile_coordinate_counts_over_selections: mobileCount, runtime_s: (Date.now() - t0) / 1000,
  distinct_mobile_sets: [...new Set(perSel.map(p => JSON.stringify(p.mobile_squares)))].map(s => ({ set: JSON.parse(s), count: perSel.filter(p => JSON.stringify(p.mobile_squares) === s).length })) };
fs.writeFileSync(path.join(__dirname, 'analysis', 'e1_rigidity.json'), JSON.stringify(out, null, 1));
console.log(JSON.stringify(out, null, 1));
