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

const [, , mode, a, b] = process.argv;
if (mode === 'solve') cmdSolve(a, b);
else { console.error('usage: node lpx_cli.js solve CELL.json OUT.json'); process.exit(2); }
