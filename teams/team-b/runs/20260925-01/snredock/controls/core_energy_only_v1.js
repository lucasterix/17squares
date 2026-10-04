'use strict';
// Control helper core_energy_only_v1: computes the energy of given 17-square poses with the UNCHANGED pinned kernel
// ../inputs/core_v1.js ONLY (it does not load sn_redock_v1.js), in its own process.  Used by stage0_c1_rigid_v1.py to
// test bit-equality of the rigid engine's energy with core_v1's energy on the same expanded poses.
// usage: node core_energy_only_v1.js IN.json OUT.json   IN: {L, cases: [{expanded: [[x, y, theta] strings]}]}
const fs = require('fs'), path = require('path'), crypto = require('crypto');
const CORE = path.join(__dirname, '..', 'inputs', 'core_v1.js');
const SHA = crypto.createHash('sha256').update(fs.readFileSync(CORE)).digest('hex');
if (SHA !== 'd517369f6d942c49c463112546a7c7ae279628c89e3a3fd84d8a8171eb4257ce') throw new Error('core_v1.js changed');
const core = require(CORE);
const inp = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
const L = parseFloat(inp.L);
const out = [];
for (const cs of inp.cases) {
  const N = cs.expanded.length;
  const k = core.makeKernel(N);
  const z = new Float64Array(3 * N);
  cs.expanded.forEach((r, i) => { z[3 * i] = parseFloat(r[0]); z[3 * i + 1] = parseFloat(r[1]); z[3 * i + 2] = parseFloat(r[2]); });
  const E = k.energy(z, L, null);
  const b = Buffer.alloc(8); b.writeDoubleBE(E);
  out.push({ E: E.toPrecision(17), E_hex: b.toString('hex') });
}
fs.writeFileSync(process.argv[3], JSON.stringify({ tool: 'core_energy_only_v1.js', core_sha256: SHA, node: process.version, results: out }, null, 1) + '\n');
