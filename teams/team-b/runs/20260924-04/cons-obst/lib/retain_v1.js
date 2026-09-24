'use strict';
// cons-obst retention path, version retain_v1 (CONSTRUCTION_RULES_v2 section 1; no tolerance gate).
//  * float side L < U_FLOAT                                  -> APPARENT IMPROVEMENT -> FROZEN/<label>.json
//  * U_FLOAT <= L <= U_FLOAT + 1e-6, or some residual in (-1e-9, 0) -> UNCERTAIN NEAR-THRESHOLD -> NEAR_U/<label>.json
//  * otherwise not retained.
// Scope (stated so it can be challenged): applied to every OUTPUT configuration a runner reports: the end state
// of the fixed-side search at the target side L_t < U (retained whatever its residuals), and the polished and
// SLP outputs. Intermediate basin-hopping states inside a search are not outputs and are not examined.
// Retained files are written once and never overwritten (a numeric original is immutable): an existing file
// name gets a numeric suffix instead.
const fs = require('fs'), path = require('path');
const U_FLOAT = 4.675530093604551;
function classify(L, wall, pair) {
  if (L < U_FLOAT) return 'FROZEN';
  if (L <= U_FLOAT + 1e-6) return 'NEAR_U';
  if ((wall < 0 && wall > -1e-9) || (pair < 0 && pair > -1e-9)) return 'NEAR_U';
  return null;
}
function retain(baseDir, label, L, wall, pair, payload) {
  const cls = classify(L, wall, pair);
  if (!cls) return null;
  const dir = path.join(baseDir, cls); fs.mkdirSync(dir, { recursive: true });
  let f = path.join(dir, label + '.json'), q = 1;
  while (fs.existsSync(f)) { f = path.join(dir, `${label}__${q}.json`); q++; }
  const rec = Object.assign({ retention_class: cls, retention_tool: 'lib/retain_v1.js', U_float: U_FLOAT, L_float: L, L_minus_U_float: L - U_FLOAT, min_wall: wall, min_pair: pair }, payload);
  fs.writeFileSync(f, JSON.stringify(rec, null, 1) + '\n', { flag: 'wx' });
  return { cls, file: path.relative(baseDir, f).replace(/\\/g, '/') };
}
module.exports = { classify, retain, U_FLOAT };
