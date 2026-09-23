'use strict';
// Stats of all final configurations whose side equals U within 1e-9 (float): distance to E1
// (full metric and core metric excluding E1's squares 4, 9, 13). Replay: node e1group_stats.js
const P = require('./pack.js'); const fs = require('fs'); const path = require('path');
const E1 = P.loadE1(path.join(__dirname, '../../../../../archive/legacy_workspace/candidate_data.json'));
const src = fs.readFileSync(path.join(__dirname, 'pool.js'), 'utf8');
const dCore = new Function('P', 'E1', 'U', src.slice(src.indexOf('function dCore'), src.indexOf('function main')) + '; return dCore;')(P, E1, E1.L);
let n = 0, maxFull = 0, maxCore = 0, hist = {};
for (const c of fs.readdirSync(path.join(__dirname, 'campaigns'))) {
  if (!c.startsWith('B')) continue;
  for (const line of fs.readFileSync(path.join(__dirname, 'campaigns', c, 'results.jsonl'), 'utf8').split('\n')) {
    if (!line.trim()) continue; const r = JSON.parse(line); if (r.final_L === undefined || Math.abs(r.final_L - E1.L) > 1e-9) continue;
    const z = new Float64Array(51); r.config.squares.forEach((s, i) => { z[3 * i] = +s.x; z[3 * i + 1] = +s.y; z[3 * i + 2] = +s.theta; });
    const L = +r.config.L; const df = P.distanceTo(z, L, E1.z, E1.L).d, dc = dCore(z, L);
    n++; maxFull = Math.max(maxFull, df); maxCore = Math.max(maxCore, dc); const b = (Math.floor(dc * 100) / 100).toFixed(2); hist[b] = (hist[b] || 0) + 1;
  }
}
const out = { n_configs_at_U: n, max_dist_E1_full: maxFull, max_dist_E1_core_excl_4_9_13: maxCore, core_distance_histogram_0p01_bins: hist };
fs.writeFileSync(path.join(__dirname, 'analysis', 'e1group_stats.json'), JSON.stringify(out, null, 1)); console.log(JSON.stringify(out));
