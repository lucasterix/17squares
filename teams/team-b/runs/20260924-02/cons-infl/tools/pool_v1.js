'use strict';
// cons-infl: pool_v1.js -- POST-HOC pool and structure families (floats; discovery only; nothing imposed on the search).
// Input: one or more JSONL files of post-hoc SLP outputs (tools/slp_post_v1.js: fields L_slp, config, res_slp) and/or
// runner records (fields L_repaired, config).  Records are sorted by side; a record joins the first cluster whose
// representative satisfies (|dL| <= 1e-7 and d15 <= 0.10) or d15 <= 0.03 (d15 = trimmed D4+relabelling distance,
// tools/famdist_v1.js; the rule of cons-pt with the side tolerance widened from 1e-9 to 1e-7 because GR outputs
// are less converged); representative = lowest side.  Each representative gets its nearest pooled reference
// (inputs/refs_pooled_v1.json: cons-free, cons-assembly, cons-sym, cons-pt, E1), full K=17 distance to it, and the
// distance to E1.  "new" = d15 > 0.08 from every reference (the cons-pt convention).
// Usage: node tools/pool_v1.js --refs inputs/refs_pooled_v1.json --out OUT.json [--below 4.70] [--label NAME] FILE [FILE ...]
const fs = require('fs'), crypto = require('crypto');
const { norm, dist, fold } = require('./famdist_v1.js');
const U_FLOAT = 4.675530093604551;
const a = process.argv.slice(2), opt = { below: '4.70', label: '' }, files = [];
for (let k = 0; k < a.length; k++) { if (a[k].startsWith('--')) { opt[a[k].slice(2)] = a[k + 1]; k++; } else files.push(a[k]); }
const below = +opt.below;
const refsD = JSON.parse(fs.readFileSync(opt.refs, 'utf8'));
const REFS = refsD.refs.map(r => ({ id: r.id, src: r.src, L: r.L, z: norm(r) }));
const recs = [];
const hashes = {};
for (const f of files) {
  hashes[f] = crypto.createHash('sha256').update(fs.readFileSync(f)).digest('hex');
  let line = 0;
  for (const l of fs.readFileSync(f, 'utf8').split('\n')) {
    line++; if (!l.trim()) continue; const r = JSON.parse(l);
    const L = r.L_slp !== undefined ? r.L_slp : r.L_repaired; if (!(L < below) || !r.config) continue;
    recs.push({ file: f, line, L, start: r.start, seed: r.seed, family: r.family, rank: r.rank, src_seed: r.src_seed, res: r.res_slp || r.res_repaired, cfg: r.config, z: norm(r.config) });
  }
}
recs.sort((x, y) => x.L - y.L);
const clusters = [];
for (const r of recs) {
  let joined = false;
  for (const c of clusters) {
    const d = dist(r.z, c.rep.z, 15).d;
    if ((Math.abs(r.L - c.rep.L) <= 1e-7 && d <= 0.10) || d <= 0.03) { c.members.push(r); c.Lmax = Math.max(c.Lmax, r.L); joined = true; break; }
  }
  if (!joined) clusters.push({ rep: r, members: [r], Lmax: r.L });
}
function angles(cfg) { return cfg.squares.map(q => fold(+q.theta) * 180 / Math.PI).sort((x, y) => x - y); }
const E1 = REFS.find(r => r.id === 'E1');
const out = clusters.map((c, idx) => {
  let best = { d: Infinity }, bid = null, bsrc = null, bL = null;
  for (const R of REFS) { const d = dist(c.rep.z, R.z, 15); if (d.d < best.d) { best = d; bid = R.id; bsrc = R.src; bL = R.L; } }
  const R = REFS.find(x => x.id === bid);
  const ang = angles(c.rep.cfg);
  return { cluster: idx, L: c.rep.L, L_str: c.rep.L.toPrecision(17), L_minus_Ufloat: c.rep.L - U_FLOAT, members: c.members.length, L_member_max: c.Lmax,
    member_sources: [...new Set(c.members.map(m => m.file))],
    representative: { file: c.rep.file, line: c.rep.line, start: c.rep.start, seed: c.rep.seed, family: c.rep.family, rank: c.rep.rank, src_seed: c.rep.src_seed },
    float_min_wall_residual: c.rep.res ? c.rep.res.wall : null, float_min_pair_residual: c.rep.res ? c.rep.res.pair : null,
    nearest_ref: { id: bid, src: bsrc, L: bL, d15: best.d, d17: R ? dist(c.rep.z, R.z, 17).d : null },
    dist_E1_d15: dist(c.rep.z, E1.z, 15).d, dist_E1_d17: dist(c.rep.z, E1.z, 17).d,
    new_structure_d15_gt_0_08: best.d > 0.08,
    n_tilted_gt_0_5deg: ang.filter(x => x > 0.5).length, folded_angles_deg_sorted: ang.map(x => +x.toFixed(4)), config: c.rep.cfg };
});
const rec = { tool: 'tools/pool_v1.js', label: opt.label, posthoc: true, below, refs: opt.refs, refs_sha256: crypto.createHash('sha256').update(fs.readFileSync(opt.refs)).digest('hex'),
  inputs: hashes, n_records: recs.length, n_clusters: clusters.length, below_U: recs.filter(r => r.L < U_FLOAT).length,
  clustering: 'sorted by side; join first cluster with (|dL|<=1e-7 and d15<=0.10) or d15<=0.03; representative = lowest side; d15 = trimmed D4+relabelling distance (15 of 17 squares, cost |dc|+fold(dtheta), centred, rescaled to side 4.68)',
  clusters: out };
fs.writeFileSync(opt.out, JSON.stringify(rec, null, 1) + '\n');
for (const c of out.slice(0, 40)) console.log(c.cluster, c.L.toFixed(10), 'm=' + c.members, 'near=' + c.nearest_ref.id + '(' + c.nearest_ref.d15.toFixed(3) + ',L=' + (c.nearest_ref.L || 0).toFixed(7) + ')', 'dE1=' + c.dist_E1_d15.toFixed(3), c.new_structure_d15_gt_0_08 ? 'NEW' : '', 'tilt=' + c.n_tilted_gt_0_5deg);
console.log(JSON.stringify({ n_records: recs.length, n_clusters: clusters.length, below_U: rec.below_U }));
