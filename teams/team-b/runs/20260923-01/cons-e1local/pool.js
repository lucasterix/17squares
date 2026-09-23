'use strict';
// Post-hoc candidate pool (clustering is POST-HOC deduplication, not a search restriction).
// Usage (from this directory): node pool.js      -> pool/pool.json, pool/summary.json
// Reads campaigns/B*/results.jsonl; takes each branch's FINAL (unconstrained) configuration,
// re-validates actual geometry in floats (all 68 vertices x 4 walls, all 136 pairs, verifier
// residual formulas), sorts by L, groups by side value (1e-9) and sub-clusters each group into
// geometric variants (distance below < 0.05 to a variant representative).
// Metric d(P,Q) = min over the 8 container symmetries and relabellings of
//   max_i ( |centre_i(P') - centre_pi(i)(Q)| + fold(theta_i - theta_pi(i)) ),  P' = P scaled to Q's side.
// Also d_core(P,E1): same, but only E1's squares other than {4, 9, 13} (slider/rattler squares
// of E1) must be matched (rectangular bottleneck assignment).
const P = require('./pack.js');
const fs = require('fs');
const path = require('path');
const HERE = __dirname;
const E1 = P.loadE1(path.join(HERE, '../../../../../archive/legacy_workspace/candidate_data.json'));
const U = E1.L;

function cfgToZ(cfg) { const z = new Float64Array(51); cfg.squares.forEach((s, i) => { z[3 * i] = parseFloat(s.x); z[3 * i + 1] = parseFloat(s.y); z[3 * i + 2] = parseFloat(s.theta); }); return { z, L: parseFloat(cfg.L) }; }

function dCore(z, L) {
  const core = []; for (let i = 0; i < 17; i++) if (![4, 9, 13].includes(i)) core.push(i);
  const sc = U / L; const zs = Float64Array.from(z); for (let i = 0; i < 17; i++) { zs[3 * i] *= sc; zs[3 * i + 1] *= sc; }
  const maps = [(x, y) => [x, y, 1], (x, y) => [U - x, y, -1], (x, y) => [x, U - y, -1], (x, y) => [U - x, U - y, 1], (x, y) => [y, x, -1], (x, y) => [U - y, x, 1], (x, y) => [y, U - x, 1], (x, y) => [U - y, U - x, -1]];
  let best = Infinity;
  for (const mp of maps) {
    const zz = new Float64Array(51); for (let i = 0; i < 17; i++) { const [a, b, s] = mp(zs[3 * i], zs[3 * i + 1]); zz[3 * i] = a; zz[3 * i + 1] = b; zz[3 * i + 2] = s * zs[3 * i + 2]; }
    const C = core.map(r => { const row = []; for (let j = 0; j < 17; j++) row.push(Math.hypot(zz[3 * j] - E1.z[3 * r], zz[3 * j + 1] - E1.z[3 * r + 1]) + P.fold(zz[3 * j + 2] - E1.z[3 * r + 2])); return row; });
    const vals = Array.from(new Set(C.flat())).sort((a, b) => a - b);
    const ok = (th) => { const match = new Int32Array(17).fill(-1); const tryK = (i, seen) => { for (let j = 0; j < 17; j++) if (C[i][j] <= th && !seen[j]) { seen[j] = 1; if (match[j] < 0 || tryK(match[j], seen)) { match[j] = i; return true; } } return false; }; for (let i = 0; i < C.length; i++) if (!tryK(i, new Uint8Array(17))) return false; return true; };
    let lo = 0, hi = vals.length - 1; while (lo < hi) { const mid = (lo + hi) >> 1; if (ok(vals[mid])) hi = mid; else lo = mid + 1; }
    best = Math.min(best, vals[lo]);
  }
  return best;
}

function main() {
  // Pool members: FINAL (unconstrained, re-optimised) configurations of the branch campaigns B*.
  // Constrained continuation points (C*) and constrained stage-0 points are excluded (reported as curves).
  const items = [];
  const cdir = path.join(HERE, 'campaigns');
  for (const c of fs.readdirSync(cdir)) {
    if (!c.startsWith('B')) continue;
    const f = path.join(cdir, c, 'results.jsonl'); if (!fs.existsSync(f)) continue;
    for (const line of fs.readFileSync(f, 'utf8').split('\n')) {
      if (!line.trim()) continue; let r; try { r = JSON.parse(line); } catch (e) { continue; }
      if (!r.config || r.final_L === undefined) continue;
      const { z, L } = cfgToZ(r.config);
      const res = P.residuals(z, L);
      items.push({ campaign: c, id: r.id, family: r.family, z, L, res });
    }
  }
  items.sort((a, b) => a.L - b.L);
  // level 1: group by final side value (consecutive values within 1e-9); level 2: geometric variants (distance < 0.05)
  const groups = [];
  for (const it of items) {
    if (it.res.wall < 0 || it.res.pair < 0) continue; // only float-feasible configurations enter the pool
    let g = groups.length ? groups[groups.length - 1] : null;
    if (!g || it.L - g.L0 > 1e-9) { g = { L0: it.L, variants: [], n: 0, sources: new Set(), families: new Set() }; groups.push(g); }
    g.n++; g.sources.add(it.campaign); g.families.add(it.family);
    if (g.variants.length < 12) {
      let joined = false;
      for (const v of g.variants) { if (P.distanceTo(it.z, it.L, v.z, v.L).d < 0.05) { joined = true; v.count++; break; } }
      if (!joined) g.variants.push(Object.assign({}, it, { count: 1 }));
    }
  }
  const out = groups.slice(0, 15).map((g, k) => {
    const reps = g.variants.map(v => ({ v, dE: P.distanceTo(v.z, v.L, E1.z, E1.L), dc: dCore(v.z, v.L) }));
    reps.sort((a, b) => a.dc - b.dc);
    const r = reps[0].v, tc = P.tightContacts(r.z, r.L, 1e-9);
    return { rank: k + 1, L: r.L.toPrecision(17), L_minus_U_float: r.L - U, min_wall_residual: r.res.wall, min_pair_residual: r.res.pair,
      residual_convention: 'nonnegative = feasible; wall = min over vertices of (x,y,L-x,L-y); pair = max over the 4 edge normals of the two squares of max(min(B)-max(A), min(A)-max(B)); float evaluation',
      dist_E1: reps[0].dE.d, dist_E1_symmetry: reps[0].dE.sym, dist_E1_core_excl_4_9_13: reps[0].dc,
      min_dist_E1_over_variants: Math.min(...reps.map(x => x.dE.d)), n_tight_pairs_1e9: tc.pairs.length, n_tight_walls_1e9: tc.walls.length,
      tight_pairs: tc.pairs, tight_walls: tc.walls,
      source: `${r.campaign}:${r.id}`, n_configs_with_this_value: g.n, n_geometric_variants_first12: g.variants.length, campaigns: [...g.sources], families: [...g.families], config: P.exportCfg(r.z, r.L) };
  });
  fs.mkdirSync(path.join(HERE, 'pool'), { recursive: true });
  fs.writeFileSync(path.join(HERE, 'pool', 'pool.json'), JSON.stringify({ note: 'post-hoc grouping (NOT a search restriction) of the final re-optimised configurations of all cons-e1local branch campaigns (labelled LOCAL search near E1); floats; not certificates. Groups = distinct final side values (1e-9); variants = geometric sub-clusters at distance < 0.05.', U_float: U, n_configs: items.length, n_value_groups: groups.length, pool: out }, null, 1));
  const lines = out.map(o => `${o.rank}\tL-U=${o.L_minus_U_float.toExponential(4)}\td_E1=${o.dist_E1.toFixed(3)}\td_core=${o.dist_E1_core_excl_4_9_13.toFixed(3)}\tpairs=${o.n_tight_pairs_1e9}\twalls=${o.n_tight_walls_1e9}\tn=${o.n_configs_with_this_value}\tvariants=${o.n_geometric_variants_first12}\t${o.source}`);
  console.log(`final configs ${items.length}; value groups ${groups.length}; first 15:\n` + lines.join('\n'));
}
main();
