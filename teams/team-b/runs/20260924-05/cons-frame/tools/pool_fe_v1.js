'use strict';
// cons-frame post-hoc pool / identity tool, version pool_fe_v1 (DISCOVERY, floats; clustering is POST-HOC, never
// imposed on the search). Distance: cons-pt's trimmed D4 + relabelling distance (lib/ptcore_v2_d40d7d5.js, verbatim
// copy of the cons-obst copy @e51c611d, sha256 f9e5f4df...048af): min over the 8 container symmetries and
// relabellings of the 15th smallest |c_i - g c'_p(i)| + fold(theta_i - eps_g theta'_p(i)), centred, rescaled to 4.68.
// References: cons-pt refs_v1.json (135 structures; teams/team-b/runs/20260923-02/cons-pt/refs) and E1_float.json.
// For every runner record with side < 4.70 (L_slp if present else L_repaired; config_slp or config): distance to E1,
// nearest reference, cluster (threshold 0.03) and novelty flag (> 0.06 from every reference).
// usage: node tools/pool_fe_v1.js OUT.json FILE.jsonl [FILE.jsonl ...]
const fs = require('fs'), path = require('path');
const PT = require('../lib/ptcore_v2_d40d7d5.js');
const U_FLOAT = 4.675530093604551;
const REFDIR = path.join(__dirname, '../../../20260923-02/cons-pt/refs');
const toZ = (cfg) => { const z = new Float64Array(51); cfg.squares.forEach((s, i) => { z[3 * i] = +s.x; z[3 * i + 1] = +s.y; z[3 * i + 2] = +s.theta; }); return z; };
const e1 = JSON.parse(fs.readFileSync(path.join(REFDIR, 'E1_float.json'), 'utf8'));
const FE1 = PT.normForm(toZ({ squares: e1.squares }), +e1.L);
const refs = JSON.parse(fs.readFileSync(path.join(REFDIR, 'refs_v1.json'), 'utf8')).refs.map(r => { const z = new Float64Array(51); r.squares.forEach((s, i) => { z[3 * i] = s[0]; z[3 * i + 1] = s[1]; z[3 * i + 2] = s[2]; }); return { id: r.id, L: r.L, F: PT.normForm(z, r.L) }; });
function tilts(cfg) { return cfg.squares.map(s => { const q = Math.PI / 2; let a = (+s.theta) % q; if (a < 0) a += q; return Math.min(a, q - a) * 180 / Math.PI; }).filter(a => a > 5).map(a => +a.toFixed(2)).sort((a, b) => b - a); }
const [out, ...files] = process.argv.slice(2);
const rows = [];
for (const f of files) for (const l of fs.readFileSync(f, 'utf8').split('\n')) {
  if (!l.trim()) continue; const r = JSON.parse(l); if (!r.ok) continue;
  const cfg = r.config_slp || r.config; const L = r.L_slp !== undefined ? r.L_slp : r.L_repaired;
  if (!(L < 4.70)) continue;
  rows.push({ id: `${r.stratum}|${r.family}|${r.seed}|${r.start}`, L, cfg, src: path.relative(path.join(__dirname, '..'), f).replace(/\\/g, '/') });
}
rows.sort((a, b) => a.L - b.L);
const reps = [], all = [];
for (const r of rows) {
  const F = PT.normForm(toZ(r.cfg), r.L);
  const dE1 = PT.trimDist(F, FE1, Infinity);
  let nn = null; for (const q of refs) { const d = PT.trimDist(F, q.F, nn ? nn.d : 0.5); if (d !== Infinity && (!nn || d < nn.d)) nn = { id: q.id, L: q.L, d }; }
  const dmin = Math.min(dE1, nn ? nn.d : Infinity);
  const row = { id: r.id, src: r.src, L: r.L, L_minus_U_float: r.L - U_FLOAT, dist_E1: dE1, nearest_ref: nn, novel_gt_0p06: dmin > 0.06, tilts_gt5deg: tilts(r.cfg) };
  all.push(row);
  const rep = reps.find(p => PT.withinDist(F, p.F, 0.03));
  if (rep) { rep.members.push(r.id); continue; }
  reps.push(Object.assign({ F, members: [r.id], config: r.cfg }, row));
}
const res = { tool: 'tools/pool_fe_v1.js', n_below_470: rows.length, n_reps: reps.length, n_novel: all.filter(x => x.novel_gt_0p06).length,
  U_level_dist_E1_max: Math.max(-1, ...all.filter(x => Math.abs(x.L - U_FLOAT) <= 1e-9).map(x => x.dist_E1)),
  reps: reps.map(({ F, ...x }) => x), rows: all };
fs.writeFileSync(out, JSON.stringify(res, null, 1) + '\n');
console.log(JSON.stringify({ n_below_470: res.n_below_470, n_reps: res.n_reps, n_novel: res.n_novel, U_level_dist_E1_max: res.U_level_dist_E1_max,
  reps: reps.map(p => ({ L: +p.L.toFixed(9), n: p.members.length, dE1: +p.dist_E1.toFixed(4), nn: p.nearest_ref ? [p.nearest_ref.id, +p.nearest_ref.d.toFixed(4)] : null, novel: p.novel_gt_0p06 })) }));
