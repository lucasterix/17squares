'use strict';
// Deduplicate refs/refs_raw_v1.json by the trimmed D4+relabelling distance (ptcore_v1.trimDist).
// Greedy in increasing L: a ref is kept unless within DEDUP of an already kept ref.
const C = require('./ptcore_v1.js'); const fs = require('fs'); const crypto = require('crypto');
const DEDUP = 0.03;
const raw = JSON.parse(fs.readFileSync('refs/refs_raw_v1.json', 'utf8'));
const items = raw.refs.map(r => { const z = new Float64Array(3 * C.N); r.squares.forEach((s, i) => { z[3*i]=s[0]; z[3*i+1]=s[1]; z[3*i+2]=s[2]; }); return { id: r.id, L: r.L, z, F: C.normForm(z, r.L) }; });
items.sort((a, b) => a.L - b.L || (a.id < b.id ? -1 : 1));
const kept = [];
for (const it of items) {
  let dup = null;
  for (const k of kept) { const d = C.trimDist(it.F, k.F, DEDUP); if (d <= DEDUP) { dup = k; break; } }
  if (dup) dup.members.push(it.id); else { it.members = [it.id]; kept.push(it); }
}
// pairwise distances among kept (nearest-neighbour stats)
const nn = kept.map(() => Infinity);
for (let a = 0; a < kept.length; a++) for (let b = a + 1; b < kept.length; b++) {
  const d = C.trimDist(kept[a].F, kept[b].F, Infinity); if (d < nn[a]) nn[a] = d; if (d < nn[b]) nn[b] = d;
}
const e1 = kept.find(k => k.members.includes('E1'));
const out = { generator: 'dedupe_refs_v1.js', input: 'refs/refs_raw_v1.json', input_sha256: crypto.createHash('sha256').update(fs.readFileSync('refs/refs_raw_v1.json')).digest('hex'),
  dedup_radius: DEDUP, metric: 'trimmed D4+relabelling distance: min over 8 container symmetries and relabellings of the 15th smallest per-square cost |c_i - g c_p(i)| + fold(theta_i - eps_g theta_p(i)) (centred coordinates rescaled to side 4.68; fold = distance mod pi/2)',
  n_raw: items.length, n_kept: kept.length,
  refs: kept.map((k, i) => ({ id: k.id, L: k.L, members: k.members, nn_dist: nn[i], dist_E1: C.trimDist(k.F, e1.F, Infinity), squares: Array.from({ length: C.N }, (_, q) => [k.z[3*q], k.z[3*q+1], k.z[3*q+2]]) })) };
fs.writeFileSync('refs/refs_v1.json', JSON.stringify(out, null, 0) + '\n');
console.log('kept', kept.length, 'of', items.length);
for (const r of out.refs) console.log(r.id.padEnd(22), r.L.toFixed(9), 'members', String(r.members.length).padStart(3), 'nn', r.nn_dist.toFixed(3), 'dE1', r.dist_E1.toFixed(3));
