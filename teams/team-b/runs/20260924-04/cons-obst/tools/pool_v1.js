'use strict';
// cons-obst post-hoc pool / statistics tool, version pool_v1. DISCOVERY (floats); clustering is POST-HOC, never
// imposed on the search. Distance: cons-pt's trimmed D4 + relabelling distance (lib/ptcore_v2_d40d7d5.js, verbatim
// copy of d40d7d57:teams/team-b/runs/20260923-02/cons-pt/ptcore_v2.js, sha256 f9e5f4df...048af): min over the 8
// container symmetries and relabellings of the 15th smallest |c_i - g c'_p(i)| + fold(theta_i - eps_g theta'_p(i))
// in centred coordinates rescaled to side 4.68. References: cons-pt refs_v1.json (135 structures from cons-free,
// cons-assembly, cons-sym and E1; sha256 9c9c4b9a...294d) and refs/E1_float.json.
// usage: node tools/pool_v1.js ARM_NAME OUT.json FILE.jsonl [FILE.jsonl ...]
//   FILE lines: place_v1 records (final.config) or cons-free runner records (config_slp or config).
const fs = require('fs'), path = require('path');
const PT = require('../lib/ptcore_v2_d40d7d5.js');
const U_FLOAT = 4.675530093604551;
const REFDIR = path.join(__dirname, '../../../20260923-02/cons-pt/refs');
const toZ = (cfg) => { const z = new Float64Array(51); cfg.squares.forEach((s, i) => { z[3 * i] = +s.x; z[3 * i + 1] = +s.y; z[3 * i + 2] = +s.theta; }); return z; };
const e1 = JSON.parse(fs.readFileSync(path.join(REFDIR, 'E1_float.json'), 'utf8'));
const FE1 = PT.normForm(toZ({ squares: e1.squares }), +e1.L);
const refs = JSON.parse(fs.readFileSync(path.join(REFDIR, 'refs_v1.json'), 'utf8')).refs.map(r => { const z = new Float64Array(51); r.squares.forEach((s, i) => { z[3 * i] = s[0]; z[3 * i + 1] = s[1]; z[3 * i + 2] = s[2]; }); return { id: r.id, L: r.L, F: PT.normForm(z, r.L) }; });
function tilts(cfg) { return cfg.squares.map(s => { const q = Math.PI / 2; let a = (+s.theta) % q; if (a < 0) a += q; return Math.min(a, q - a) * 180 / Math.PI; }).filter(a => a > 5).map(a => +a.toFixed(2)).sort((a, b) => b - a); }
function main() {
  const [arm, out, ...files] = process.argv.slice(2);
  const rows = [];
  for (const f of files) for (const l of fs.readFileSync(f, 'utf8').split('\n')) {
    if (!l.trim()) continue; const r = JSON.parse(l);
    let cfg, L, meta;
    if (r.runner && r.runner.startsWith('place_')) { cfg = r.final.config; L = r.final.L; meta = { id: `${r.runner.replace('.js', '')}:${r.id}`, runner: r.runner, arm: r.job.arm, family: r.family, sub: r.sub, k: r.k }; }
    else { if (!r.ok) continue; cfg = r.config_slp || r.config; L = r.L_slp !== undefined ? r.L_slp : r.L_repaired; meta = { id: `${r.family}-${r.seed}-${r.start}`, arm, family: r.family }; }
    rows.push({ meta, L, cfg, src: path.relative(path.join(__dirname, '..'), f).replace(/\\/g, '/') });
  }
  const low = rows.filter(r => r.L < 4.70).sort((a, b) => a.L - b.L);
  const reps = [];
  for (const r of low) {
    const F = PT.normForm(toZ(r.cfg), r.L);
    const rep = reps.find(p => PT.withinDist(F, p.F, 0.03));
    if (rep) { rep.members.push(r.meta.id); continue; }
    const dE1 = PT.trimDist(F, FE1, Infinity);
    let nn = null; for (const q of refs) { const d = PT.trimDist(F, q.F, nn ? nn.d : 0.5); if (d !== Infinity && (!nn || d < nn.d)) nn = { id: q.id, L: q.L, d }; }
    reps.push({ F, id: r.meta.id, meta: r.meta, L: r.L, L_minus_U_float: r.L - U_FLOAT, dist_E1: dE1, nearest_ref: nn, tilts_gt5deg: tilts(r.cfg), members: [r.meta.id], src: r.src, config: r.cfg });
  }
  const stat = (sel) => { const xs = rows.filter(sel); const Ls = xs.map(r => r.L).sort((a, b) => a - b);
    return { n: xs.length, below_470: Ls.filter(L => L < 4.70).length, U_level_1e9: Ls.filter(L => Math.abs(L - U_FLOAT) <= 1e-9).length, below_U_float: Ls.filter(L => L < U_FLOAT).length,
      best_L: Ls.length ? Ls[0] : null, median_L: Ls.length ? Ls[Math.floor(Ls.length / 2)] : null }; };
  const groups = {};
  for (const r of rows) { for (const key of [r.meta.runner ? `runner:${r.meta.runner}` : null, `arm:${r.meta.arm}`, `family:${r.meta.family}`, `arm:${r.meta.arm}|family:${r.meta.family}`, r.meta.sub ? `sub:${r.meta.sub}` : null].filter(Boolean)) groups[key] = true; }
  const stats = { all: stat(() => true) };
  for (const key of Object.keys(groups).sort()) stats[key] = stat(r => key.split('|').every(kv => { const [a, b] = kv.split(':'); return String(r.meta[a]) === b; }));
  const res = { tool: 'tools/pool_v1.js', arm, files: files.map(f => path.relative(path.join(__dirname, '..'), f).replace(/\\/g, '/')), stats,
    n_below_470: low.length, representatives: reps.map(({ F, ...x }) => x),
    note: 'post-hoc clustering at trimmed distance <= 0.03 (first member = lowest side); distances computed in floats; discovery only' };
  fs.writeFileSync(out, JSON.stringify(res, null, 1) + '\n');
  console.log(JSON.stringify({ stats: res.stats.all, reps: reps.map(p => [p.id, p.L.toFixed(10), p.dist_E1.toFixed(3), p.nearest_ref ? `${p.nearest_ref.id}@${p.nearest_ref.d.toFixed(3)}` : 'none<0.5', p.members.length, p.tilts_gt5deg.length]) }));
}
main();
