'use strict';
// POST-HOC pool of polished structures (cons-pt), version pool_v1.  Nothing here was imposed during the
// search.  Input: every campaigns/*/p*/polish.jsonl (SLP outputs = actual 17-square configurations with
// float residuals >= 0).  Clustering: records sorted by polished side; a record joins the first
// cluster whose representative (lowest side) satisfies |dL| <= 1e-9 and d <= 0.10, or d <= 0.03
// (d = ptcore trimmed D4+relabelling distance); otherwise it opens a new cluster.
// Output pool/pool_v1.json: clusters with count, campaigns, first discovery, distance to E1 and to the
// nearest reference structure (refs_v1: cons-free, cons-assembly, cons-sym pools + E1), full-digit data.
const C = require('./ptcore_v2.js');
const fs = require('fs'), path = require('path'), crypto = require('crypto');
const here = __dirname;
const U_FLOAT = 4.6755300936045509516;
const camps = fs.readdirSync(path.join(here, 'campaigns')).filter(c => fs.statSync(path.join(here, 'campaigns', c)).isDirectory()).sort();
const recs = [];
const inputs = {};
for (const c of camps) {
  const cd = path.join(here, 'campaigns', c);
  for (const p of fs.readdirSync(cd).filter(x => /^p\d+$/.test(x)).sort()) {
    const f = path.join(cd, p, 'polish.jsonl');
    if (!fs.existsSync(f)) continue;
    inputs['campaigns/' + c + '/' + p + '/polish.jsonl'] = crypto.createHash('sha256').update(fs.readFileSync(f)).digest('hex');
    const lines = fs.readFileSync(f, 'utf8').split('\n').filter(Boolean);
    lines.forEach((l, k) => { const r = JSON.parse(l); recs.push({ camp: c, proc: p, line: k + 1, sweep: r.sweep, replica: r.replica, why: r.why, L: r.L_out, Ls: r.L_out_str, z: r.z_out, mw: r.min_wall, mp: r.min_pair, slpIt: r.slp_iters }); });
  }
}
recs.sort((a, b) => a.L - b.L || (a.camp < b.camp ? -1 : a.camp > b.camp ? 1 : 0) || a.line - b.line);
const toZ = l => { const z = new Float64Array(51); l.forEach((s, i) => { z[3 * i] = s[0]; z[3 * i + 1] = s[1]; z[3 * i + 2] = s[2]; }); return z; };
const refsD = JSON.parse(fs.readFileSync(path.join(here, 'refs', 'refs_v1.json'), 'utf8'));
const refs = refsD.refs.map(r => ({ id: r.id, L: r.L, F: C.normForm(toZ(r.squares), r.L) }));
const e1 = refs.find(r => r.id === 'E1') || null;
const e1raw = JSON.parse(fs.readFileSync(path.join(here, 'refs', 'E1_float.json'), 'utf8'));
const FE1 = C.normForm(toZ(e1raw.squares.map(s => [s.x, s.y, s.theta])), e1raw.L);
const clusters = [];
for (const r of recs) {
  r.F = C.normForm(toZ(r.z), r.L);
  let home = null;
  for (const cl of clusters) {
    const rep = cl.rep;
    if (Math.abs(r.L - rep.L) <= 1e-9 && C.withinDist(r.F, rep.F, 0.10)) { home = cl; break; }
    if (C.withinDist(r.F, rep.F, 0.03)) { home = cl; break; }
  }
  if (home) { home.members.push(r); } else clusters.push({ rep: r, members: [r] });
}
const out = [];
for (const cl of clusters) {
  const r = cl.rep;
  let best = Infinity, id = null;
  for (const rf of refs) { const d = C.trimDist(r.F, rf.F, best); if (d < best) { best = d; id = rf.id; } }
  const camps2 = [...new Set(cl.members.map(m => m.camp))].sort();
  const first = cl.members.slice().sort((a, b) => (a.camp < b.camp ? -1 : a.camp > b.camp ? 1 : 0) || a.proc.localeCompare(b.proc) || a.sweep - b.sweep)[0];
  const folded = r.z.map(s => Math.abs(s[2] - Math.PI / 2 * Math.round(s[2] / (Math.PI / 2))) * 180 / Math.PI).sort((a, b) => a - b);
  out.push({ L: r.L, L_str: r.Ls, L_minus_Ufloat: r.L - U_FLOAT, members: cl.members.length, campaigns: camps2,
    L_member_range: [Math.min(...cl.members.map(m => m.L)), Math.max(...cl.members.map(m => m.L))],
    representative: { campaign: r.camp, proc: r.proc, polish_line: r.line, sweep: r.sweep, replica: r.replica, why: r.why },
    first_found: { campaign: first.camp, proc: first.proc, sweep: first.sweep },
    float_min_wall_residual: r.mw, float_min_pair_residual: r.mp,
    dist_E1_posthoc: C.trimDist(r.F, FE1, Infinity), nearest_known: { id, dist: best },
    outside_basin_radius_0_08_of_every_known_ref: best > 0.08,
    slp_iterations_of_representative: r.slpIt, slp_hit_iteration_cap_400: r.slpIt >= 400,
    same_side_as_a_known_ref_1e_9: refs.some(rf => Math.abs(rf.L - r.L) <= 1e-9),
    n_tilted_gt_0_5deg: folded.filter(a => a > 0.5).length, folded_angles_deg_sorted: folded.map(a => +a.toFixed(4)),
    config: { L: r.Ls, squares: r.z.map(s => ({ x: s[0].toString(), y: s[1].toString(), theta: s[2].toString() })) } });
}
const res = { generator: 'pool_v1.js', ptcore: 'ptcore_v2.js', posthoc: true, clustering: 'records sorted by polished side; join first cluster with (|dL|<=1e-9 and d<=0.10) or d<=0.03; representative = lowest side; d = trimmed D4+relabelling distance (15 of 17 squares, cost |dc|+fold(dtheta), centred coordinates rescaled to side 4.68)',
  residual_convention: 'float; wall = min over squares of min(x-h,L-x-h,y-h,L-y-h), h=(|cos|+|sin|)/2; pair = min over pairs of max over the 4 edge normals of the separation gap; nonnegative = feasible',
  inputs, n_records: recs.length, n_clusters: out.length, below_U: out.filter(c => c.L < U_FLOAT).length,
  clusters: out };
fs.mkdirSync(path.join(here, 'pool'), { recursive: true });
fs.writeFileSync(path.join(here, 'pool', 'pool_v1.json'), JSON.stringify(res, null, 1) + '\n');
console.log('records', recs.length, 'clusters', out.length, 'below U', res.below_U);
for (const c of out.slice(0, 40)) console.log(c.L.toFixed(10), String(c.members).padStart(4), c.campaigns.join(','), 'dE1', c.dist_E1_posthoc.toFixed(3), 'near', c.nearest_known.id, c.nearest_known.dist.toFixed(3), c.outside_basin_radius_0_08_of_every_known_ref ? 'FAR>0.08' : '', c.slp_hit_iteration_cap_400 ? 'SLPcap' : '', c.same_side_as_a_known_ref_1e_9 ? 'L=knownL' : '', 'tilted', c.n_tilted_gt_0_5deg);
