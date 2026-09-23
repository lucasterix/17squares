'use strict';
// relax_nearfeasible.js IN.json OUT.json     (FLOAT DISCOVERY)
// For each near-feasible record (INFEASIBLE at its target side Lt, catools.pool-like file), find the
// feasible local optimum it relaxes to: makeFeasible (expand the side until the penalty vanishes),
// continuation compress, then slp.js polish. Output = polished-record format (records[]) so the
// results can enter the pool. Deterministic (no randomness).
const fs = require('fs');
const path = require('path');
const Module = require('module');
const file = path.join(__dirname, 'assembly.js');
const src = fs.readFileSync(file, 'utf8').replace(/\nmain\(\);\s*$/, '\nmodule.exports = { makeFeasible, compress, residuals, D, N };\n');
const m = new Module(file, module); m.filename = file; m.paths = Module._nodeModulePaths(__dirname); m._compile(src, file);
const A = m.exports;
const { slp, minResidual } = require('./slp.js');
const [inp, out] = process.argv.slice(2);
const d = JSON.parse(fs.readFileSync(inp, 'utf8'));
const recs = [];
for (const c of d.candidates) {
  const Lt = Number(c.config.L);
  const z = new Float64Array(A.D); c.config.squares.forEach((q, i) => { z[3 * i] = Number(q.x); z[3 * i + 1] = Number(q.y); z[3 * i + 2] = Number(q.theta); });
  const f = A.makeFeasible(z, Lt, 40, 0.0005);
  if (!f) { recs.push({ id: c.id, fail: 'no feasible expansion within 40 x 0.0005' }); continue; }
  const L_feasible = f.L;
  let cur = A.compress(f.z, f.L, { step0: 1e-4, minStep: 1e-9, maxIt: 20000, SR: 0.9999 });
  const L_pen = cur.L;
  const sp = slp(cur.z, cur.L, false); if (sp.L < cur.L) cur = { z: sp.z, L: sp.L };
  const mr = minResidual(cur.z, cur.L);
  recs.push({ campaign_dir: c.campaign_dir, family: c.family, base_seed: null, start_idx: c.start_idx, start_seed: c.start_seed, params: c.params,
    source_near_feasible_id: c.id, energy_at_Lt: c.energy_at_Lt, L_first_feasible: L_feasible, L_runner: L_pen, L_slp: cur.L, min_residual_float: mr,
    config: { L: cur.L.toPrecision(17), squares: [...Array(A.N).keys()].map(i => ({ x: cur.z[3 * i].toPrecision(17), y: cur.z[3 * i + 1].toPrecision(17), theta: cur.z[3 * i + 2].toPrecision(17) })) } });
  console.log(c.id, c.energy_at_Lt.toExponential(3), L_feasible.toFixed(6), L_pen.toFixed(10), cur.L.toFixed(12), mr.toExponential(2));
}
fs.writeFileSync(out, JSON.stringify({ method: 'relax_nearfeasible.js: makeFeasible + compress + slp.js from B6 near-feasible records (float discovery; not a certificate)', records: recs }, null, 1) + '\n');
