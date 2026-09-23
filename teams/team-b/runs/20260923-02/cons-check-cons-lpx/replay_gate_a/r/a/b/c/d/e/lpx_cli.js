'use strict';
// cons-lpx CLI (DISCOVERY floats; exact step is exact_lpx.py).
//   node lpx_cli.js solve CELL.json OUT.json      -- LP optimum of one branch cell (beta given, or from x/y)
const X = require('./lpx.js');
const fs = require('fs');

function geomFromCell(cell) {
  const cosA = cell.cos.map(X.ratToFloat), sinA = cell.sin.map(X.ratToFloat);
  return X.makeGeom(cosA, sinA);
}

function cmdSolve(inp, out) {
  const cell = JSON.parse(fs.readFileSync(inp, 'utf8'));
  const g = geomFromCell(cell);
  let beta;
  if (cell.beta) beta = Int8Array.from(cell.beta);
  else beta = X.branchesFromPositions(g, Float64Array.from(cell.x_float), Float64Array.from(cell.y_float));
  const t0 = Date.now();
  const st = X.solveBeta(g, beta, null);
  if (!st) { fs.writeFileSync(out, JSON.stringify({ status: 'infeasible' })); console.log('infeasible'); return; }
  const res = X.minResiduals(g, st);
  const o = Object.assign({ status: 'opt', ms: Date.now() - t0, stats: X.LPSTAT, residuals: res, stressed: X.stressed(st) }, X.stateToJSON(st));
  let st2 = null;
  if (cell.descend) { st2 = X.descend(g, st); o.descended = X.stateToJSON(st2); }
  fs.writeFileSync(out, JSON.stringify(o));
  console.log(JSON.stringify({ L: st.L, ms: o.ms, stats: X.LPSTAT, residuals: res, nStressed: o.stressed.length, Ldesc: st2 ? st2.L : null }));
}


// node lpx_cli.js refine IN.json OUT.json : IN = {cls:[17], angs_deg:[per class], x_float, y_float | beta}
// float geometry from class angles; beta from positions (max-gap), LP + descend, then SLP over free classes.
function cmdRefine(inp, out) {
  const o = JSON.parse(fs.readFileSync(inp, 'utf8'));
  const cls = Int32Array.from(o.cls), nClass = o.angs_deg.length;
  const angs = o.angs_deg.map(d => d * Math.PI / 180);
  const g = X.geomFromClassAngles(cls, angs);
  const beta = o.beta ? Int8Array.from(o.beta) : X.branchesFromPositions(g, Float64Array.from(o.x_float), Float64Array.from(o.y_float));
  let st = X.solveBeta(g, beta, null);
  if (!st) { fs.writeFileSync(out, JSON.stringify({ status: 'infeasible' })); console.log('infeasible'); return; }
  const L0 = st.L; st = X.descend(g, st); const L1 = st.L;
  const r = X.slpRefine(cls, nClass, angs, st, { maxIter: o.maxIter || 300 });
  const res = { status: 'opt', L_initial: L0, L_descend: L1, L_refined: r.st.L, angs_deg: Array.from(r.angs).map(a => a * 180 / Math.PI), iters: r.iters,
    residuals: X.minResiduals(r.g, r.st), stressed: X.stressed(r.st), state: X.stateToJSON(r.st, { cls: Array.from(cls) }), grad: Array.from(X.envelopeGrad(r.g, cls, nClass, r.st)) };
  fs.writeFileSync(out, JSON.stringify(res));
  console.log(JSON.stringify({ L_initial: L0, L_descend: L1, L_refined: r.st.L, angs_deg: res.angs_deg, iters: r.iters, residuals: res.residuals, nStressed: res.stressed.length }));
}

const [, , mode, a, b] = process.argv;
if (mode === 'solve') cmdSolve(a, b);
else if (mode === 'refine') cmdRefine(a, b);
else { console.error('usage: node lpx_cli.js solve CELL.json OUT.json'); process.exit(2); }
