'use strict';
// cons-obst: post-hoc retention of the comparator (verbatim cons-free runner, which has no retention path) with the
// SAME retention module lib/retain_v1.js (negative control: control_run/retention_control_v1.json).
// Examined outputs of every runner record: the dilation-repaired configuration (config, L_repaired, res_repaired)
// and the in-run SLP output (config_slp, L_slp, res_slp). Labels CMP1_<family>_<seed>_<start>_<stage>.
// usage: node tools/retain_comparator_v1.js starts.jsonl [starts.jsonl ...]
const fs = require('fs'), path = require('path');
const RET = require('../lib/retain_v1.js');
const base = path.join(__dirname, '..');
let n = 0, kept = [];
for (const f of process.argv.slice(2)) for (const l of fs.readFileSync(f, 'utf8').split('\n')) {
  if (!l.trim()) continue; const r = JSON.parse(l); if (!r.ok) continue; n++;
  const src = path.relative(base, f).replace(/\\/g, '/');
  const lab = `CMP1_${r.family}_${r.seed}_${r.start}`;
  const a = RET.retain(base, lab + '_repaired', r.L_repaired, r.res_repaired.wall, r.res_repaired.pair, { source: src, runner: 'comparator/cons_free_search.js', stage: 'repaired', start: r.start, seed: r.seed, family: r.family, config: r.config });
  if (a) kept.push(a);
  if (r.config_slp) { const b = RET.retain(base, lab + '_slp', r.L_slp, r.res_slp.wall, r.res_slp.pair, { source: src, runner: 'comparator/cons_free_search.js + slp_polish.js', stage: 'slp', start: r.start, seed: r.seed, family: r.family, config: r.config_slp }); if (b) kept.push(b); }
}
console.log(JSON.stringify({ records_ok: n, retained: kept.length, FROZEN: kept.filter(x => x.cls === 'FROZEN').length, NEAR_U: kept.filter(x => x.cls === 'NEAR_U').length }));
