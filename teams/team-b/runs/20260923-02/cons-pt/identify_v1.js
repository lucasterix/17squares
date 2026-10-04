'use strict';
// POST-HOC identification of the final and best replica states of a finished campaign (cons-pt),
// version identify_v1.  For every process and every replica with L_r <= Lmax (default 4.685) the
// final state and the best (lowest-energy) state are SLP-polished (slp_v1, no de-duplication, no
// budget) and labelled with the polished side, distance to E1 and nearest known reference.
// Every polished output passes through the same retention rule as pt_runner (CONSTRUCTION_RULES_v2 s.1:
// side < U_float -> FROZEN; side in [U_float, U_float+1e-6] or a residual in (-1e-9,0) -> NEAR_U),
// written with tag <campaign>_<proc>_posthoc.
// usage: node identify_v1.js CAMPAIGN_ID [Lmax]
const C = require('./ptcore_v2.js');
const S = require('./slp_v1.js');
const fs = require('fs'), path = require('path');
const here = __dirname;
const U_FLOAT = 4.6755300936045509516;
const cid = process.argv[2]; const Lmax = +(process.argv[3] || 4.685);
const toZ = l => { const z = new Float64Array(51); l.forEach((s, i) => { z[3 * i] = s[0]; z[3 * i + 1] = s[1]; z[3 * i + 2] = s[2]; }); return z; };
const zl = z => Array.from({ length: 17 }, (_, i) => [z[3 * i], z[3 * i + 1], z[3 * i + 2]]);
const e1raw = JSON.parse(fs.readFileSync(path.join(here, 'refs', 'E1_float.json'), 'utf8'));
const FE1 = C.normForm(toZ(e1raw.squares.map(s => [s.x, s.y, s.theta])), e1raw.L);
const refs = JSON.parse(fs.readFileSync(path.join(here, 'refs', 'refs_v1.json'), 'utf8')).refs.map(r => ({ id: r.id, F: C.normForm(toZ(r.squares), r.L) }));
function classify(L, res) {
  if (L < U_FLOAT) return 'APPARENT_IMPROVEMENT';
  const nearRes = (res.minWall < 0 && res.minWall > -1e-9) || (res.minPair < 0 && res.minPair > -1e-9);
  if (L <= U_FLOAT + 1e-6 || nearRes) return 'NEAR_THRESHOLD';
  return null;
}
const cd = path.join(here, 'campaigns', cid);
const summary = [];
for (const p of fs.readdirSync(cd).filter(x => /^p\d+$/.test(x)).sort()) {
  const spec = JSON.parse(fs.readFileSync(path.join(cd, 'spec_' + p + '.json'), 'utf8'));
  const fin = JSON.parse(fs.readFileSync(path.join(cd, p, 'final.json'), 'utf8'));
  const tag = cid + '_' + p + '_posthoc';
  const rows = [];
  spec.ladder.forEach((Lr, r) => {
    if (Lr > Lmax) return;
    for (const [kind, zlist, E] of [['final', fin.final_states[r], fin.finalE[r]], ['best', fin.best_states[r], fin.bestE[r]]]) {
      let z = toZ(zlist), L = Lr;
      const k0 = C.dilationFactor(C.residuals(z, L), 1e-12);
      if (k0 > 1) { const d = C.dilate(z, L, k0 * (1 + 1e-15)); z = d.z; L = d.L; }
      const q = S.slp(z, L, {});
      const F = C.normForm(q.z, q.L);
      let best = Infinity, id = null; for (const rf of refs) { const d = C.trimDist(F, rf.F, best); if (d < best) { best = d; id = rf.id; } }
      const cls = classify(q.L, q.res);
      if (cls) {
        const dir = path.join(here, cls === 'APPARENT_IMPROVEMENT' ? 'FROZEN' : 'NEAR_U'); fs.mkdirSync(dir, { recursive: true });
        fs.appendFileSync(path.join(dir, tag + '.jsonl'), JSON.stringify({ class: cls, kind: 'posthoc_polish_output(identify_v1, slp_v1)', L: q.L, L_str: q.L.toString(), L_minus_Ufloat: q.L - U_FLOAT,
          min_wall_residual: q.res.minWall, min_pair_residual: q.res.minPair, worst_pair: q.res.worstPair, E: C.energy(q.z, q.L, 0, null, null),
          squares: zl(q.z).map(s => ({ x: s[0].toString(), y: s[1].toString(), theta: s[2].toString() })),
          provenance: { campaign: cid, proc: p, replica: r, L_r: Lr, state: kind, E_state: E, tool: 'identify_v1.js' } }) + '\n');
      }
      rows.push({ replica: r, L_r: Lr, state: kind, E_state: E, L_polished: q.L, L_polished_str: q.L.toString(), L_minus_Ufloat: q.L - U_FLOAT, min_wall: q.res.minWall, min_pair: q.res.minPair,
        slp_iters: q.iters, dist_E1_posthoc: C.trimDist(F, FE1, Infinity), nearest_known: { id, dist: best }, retention_class: cls, z_polished: zl(q.z) });
    }
  });
  fs.writeFileSync(path.join(cd, p, 'posthoc_identify.json'), JSON.stringify({ tool: 'identify_v1.js', campaign: cid, proc: p, Lmax, rows }, null, 0) + '\n');
  for (const r of rows) summary.push([p, r.replica, r.state, r.E_state.toExponential(4), r.L_polished.toFixed(10), 'dE1=' + r.dist_E1_posthoc.toFixed(3), r.nearest_known.id + '@' + r.nearest_known.dist.toFixed(3), r.retention_class || '']);
}
for (const s of summary) console.log(s.join(' '));
