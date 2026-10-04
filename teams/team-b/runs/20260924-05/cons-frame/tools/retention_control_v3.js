'use strict';
// cons-frame retention negative control for runner fe_search_v2 (CONSTRUCTION_RULES_v2 section 1): the runner's
// in-run retention path is lib/retain_v1.js (cons-obst @e51c611d, verbatim). Synthetic records are injected into
// that exact path with base control_run/retention_v3/ (never into the real FROZEN/ or NEAR_U/).
const fs = require('fs'), path = require('path');
const RET = require('../lib/retain_v1.js');
const base = path.join(__dirname, '..', 'control_run', 'retention_v3');
const U = RET.U_FLOAT;
const cases = [['CONTROL_below_1e-12', U - 1e-12, 0, 0, 'FROZEN'], ['CONTROL_near_5e-7', U + 5e-7, 0, 0, 'NEAR_U'],
  ['CONTROL_above_2e-6', U + 2e-6, 0, 0, null], ['CONTROL_negres', 4.70, -5e-10, 0, 'NEAR_U']];
const out = [];
for (const [lab, L, w, p, exp] of cases) { const r = RET.retain(base, lab, L, w, p, { runner: 'fe_search_v3.js (control)', config: null }); out.push({ label: lab, L, wall: w, pair: p, expected: exp, got: r ? r.cls : null, ok: (r ? r.cls : null) === exp }); }
const res = { tool: 'tools/retention_control_v2.js', retain_module: 'lib/retain_v1.js', runner_version: 'fe_search_v3 (same retention module lib/retain_v1.js)', cases: out, all_ok: out.every(c => c.ok) };
fs.writeFileSync(path.join(base, 'retention_control_v2.json'), JSON.stringify(res, null, 1) + '\n');
console.log(JSON.stringify({ all_ok: res.all_ok }));
