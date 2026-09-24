'use strict';
// probe: b=1 / 64/65 / 0.923 capacity of E1's own 7-square tilted cluster (E1 60-digit data as floats), centres
// scaled by L/U about the origin, as a function of L (DISCOVERY; float screen of lib/capacity_v1.js).
const fs = require('fs'), path = require('path');
const CAP = require('../lib/capacity_v1.js');
const d = JSON.parse(fs.readFileSync(path.join(__dirname, '../../../../../../archive/legacy_workspace/candidate_data.json'), 'utf8'));
const U = Number(d.L); const sq = d.squares.map(s => [Number(s.x), Number(s.y), Math.atan2(Number(s.sin), Number(s.cos))]);
const S = [0, 3, 4, 5, 7, 8, 13];
const out = [];
for (const dL of [-1e-3, -1e-4, -1e-5, -1e-6, 0, 1e-6, 1e-5, 1e-4, 7e-5, 1e-3]) {
  const L = U + dL; const ob = S.map(i => [sq[i][0] * L / U, sq[i][1] * L / U, sq[i][2]]);
  const r = { dL };
  for (const [bn, b] of [['b1', 1], ['b64_65', 64 / 65], ['b0923', 0.923]]) { const c = CAP.capacity(ob, L, b, 8); r[bn] = [c.xsum_min, c.ysum_min, c.flow_min]; }
  out.push(r); console.log(JSON.stringify(r));
}
fs.writeFileSync(path.join(__dirname, '../screen/probe_e1_capacity_v1.json'), JSON.stringify(out, null, 1) + '\n');
