'use strict';
// retro retention path, version retain_n_v1 (CONSTRUCTION_RULES_v2 section 1; no tolerance gate).
// n-generic copy of cons-obst lib/retain_v1.js (sha256 of the original recorded in pins.json): the only change is
// that the float threshold THR is a parameter (default U_float for n = 17; for n = 28 the float value of the previous
// public record 3 + 2 sqrt 2, fixed in prereg.json). Classes:
//  * float side L < THR                                         -> APPARENT IMPROVEMENT -> FROZEN/<label>.json
//  * THR <= L <= THR + 1e-6, or some residual in (-1e-9, 0)     -> UNCERTAIN NEAR-THRESHOLD -> NEAR/<label>.json
//  * otherwise not retained.
// Scope: every OUTPUT configuration the runner reports (repaired end state of each start and its SLP output).
// Intermediate basin-hopping states are not outputs and are not examined. Files are written once (flag 'wx');
// an existing name gets a numeric suffix. The exact decision is separate (exact_admit_n_v1.py).
const fs = require('fs'), path = require('path');
const U_FLOAT = 4.675530093604551;
function classify(L, wall, pair, thr) {
  const T = thr === undefined ? U_FLOAT : thr;
  if (L < T) return 'FROZEN';
  if (L <= T + 1e-6) return 'NEAR';
  if ((wall < 0 && wall > -1e-9) || (pair < 0 && pair > -1e-9)) return 'NEAR';
  return null;
}
function retain(baseDir, label, L, wall, pair, payload, thr) {
  const T = thr === undefined ? U_FLOAT : thr;
  const cls = classify(L, wall, pair, T);
  if (!cls) return null;
  const dir = path.join(baseDir, cls); fs.mkdirSync(dir, { recursive: true });
  let f = path.join(dir, label + '.json'), q = 1;
  while (fs.existsSync(f)) { f = path.join(dir, `${label}__${q}.json`); q++; }
  const rec = Object.assign({ retention_class: cls, retention_tool: 'retain_n_v1.js', threshold_float: T, L_float: L, L_minus_threshold_float: L - T, min_wall: wall, min_pair: pair }, payload);
  fs.writeFileSync(f, JSON.stringify(rec, null, 1) + '\n', { flag: 'wx' });
  return { cls, file: path.relative(baseDir, f).replace(/\\/g, '/') };
}
module.exports = { classify, retain, U_FLOAT };
