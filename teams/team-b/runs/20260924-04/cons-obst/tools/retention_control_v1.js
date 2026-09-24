'use strict';
// Mandatory negative control of the retention path (CONSTRUCTION_RULES_v2 section 1): synthetic records at
// U_FLOAT - 1e-12 (must go to FROZEN), U_FLOAT + 5e-7 (must go to NEAR_U), U_FLOAT + 2e-6 (not retained), and a
// residual -5e-10 at a large side (must go to NEAR_U). Files are written under control_run/retention/ (not the
// production FROZEN/NEAR_U directories). Output: control_run/retention_control_v1.json
const fs = require('fs'), path = require('path');
const RET = require('../lib/retain_v1.js');
const base = path.join(__dirname, '..', 'control_run', 'retention');
fs.mkdirSync(base, { recursive: true });
const cases = [['CONTROL_below', RET.U_FLOAT - 1e-12, 0, 0, 'FROZEN'], ['CONTROL_nearU', RET.U_FLOAT + 5e-7, 0, 0, 'NEAR_U'], ['CONTROL_above', RET.U_FLOAT + 2e-6, 0, 0, null], ['CONTROL_negres', 4.8, 0, -5e-10, 'NEAR_U']];
const out = cases.map(([lab, L, w, p, exp]) => { const r = RET.retain(base, lab, L, w, p, { synthetic: true }); const got = r ? r.cls : null; return { label: lab, L, wall: w, pair: p, expected: exp, got, file: r ? r.file : null, ok: got === exp }; });
const res = { tool: 'tools/retention_control_v1.js', retain_module: 'lib/retain_v1.js', cases: out, all_ok: out.every(c => c.ok) };
fs.writeFileSync(path.join(__dirname, '..', 'control_run', 'retention_control_v1.json'), JSON.stringify(res, null, 1) + '\n');
console.log(JSON.stringify({ all_ok: res.all_ok, got: out.map(c => c.got) }));
