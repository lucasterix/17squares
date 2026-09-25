'use strict';
// Non-author energy probe (snredock-codecheck). DISCOVERY floats only.
// Loads the UNCHANGED pinned kernel ../snredock/inputs/core_v1.js (sha256 checked) and evaluates
// core_v1 energy(z, L) on given expanded poses (strings -> parseFloat), without and with a gradient buffer,
// each in a FRESH kernel instance.  Prints IEEE-754 hex bits.
// usage: node own_core_energy_v1.js IN.json OUT.json   IN: {L, cases: [[[x,y,t] x17], ...]}
const fs = require('fs');
const path = require('path');
const crypto = require('crypto');
const CORE = path.join(__dirname, '..', 'snredock', 'inputs', 'core_v1.js');
const SHA = 'd517369f6d942c49c463112546a7c7ae279628c89e3a3fd84d8a8171eb4257ce';
const got = crypto.createHash('sha256').update(fs.readFileSync(CORE)).digest('hex');
if (got !== SHA) throw new Error('core changed ' + got);
const core = require(CORE);
function hex(v) { const b = Buffer.alloc(8); b.writeDoubleBE(v); return b.toString('hex'); }
const inp = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
const L = parseFloat(inp.L);
const out = [];
for (const cs of inp.cases) {
  const N = cs.length;
  const z = new Float64Array(3 * N);
  cs.forEach((p, i) => { z[3 * i] = parseFloat(p[0]); z[3 * i + 1] = parseFloat(p[1]); z[3 * i + 2] = parseFloat(p[2]); });
  const k1 = core.makeKernel(N);
  const e1 = k1.energy(Float64Array.from(z), L, null);
  const k2 = core.makeKernel(N);
  const e2 = k2.energy(Float64Array.from(z), L, new Float64Array(3 * N));
  out.push({ E: e1.toPrecision(17), E_hex: hex(e1), E_grad_hex: hex(e2) });
}
fs.writeFileSync(process.argv[3], JSON.stringify({ core_sha256: got, L: inp.L, results: out }, null, 1) + '\n');
