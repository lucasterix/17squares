'use strict';
// cons-sym post-processing: collect every configuration of the given top.json
// files with L < --window, run the smooth deep polish (src/deep_polish.js, full
// space, no restriction) on each, re-validate with the SAT residuals and write a
// top.json-like file {deep: [...]} (records keep provenance and the pre-polish L).
// FLOAT DISCOVERY ONLY. Deterministic (no random numbers).
// Usage: node deep_collect.js --out OUT.json --window 4.72 FILE1.json FILE2.json ...
const fs = require('fs');
const C = require('./symcore.js');
const DP = require('./deep_polish.js');

const argv = process.argv.slice(2);
let out = null, window = 4.72; const files = [];
while (argv.length) {
  const a = argv.shift();
  if (a === '--out') out = argv.shift(); else if (a === '--window') window = parseFloat(argv.shift()); else files.push(a);
}
const items = [];
for (const f of files) {
  const d = JSON.parse(fs.readFileSync(f, 'utf8'));
  for (const [key, lst] of Object.entries(d)) {
    if (!Array.isArray(lst)) continue;
    lst.forEach((r, k) => { if (r.Lf < window) items.push({ file: f.replace(/\\/g, '/'), list: key, k, r }); });
  }
}
const t0 = Date.now();
const res = [];
for (const it of items) {
  const st = DP.loadCfg(it.r.config);
  const d = DP.deepPolish(st.X, st.Y, st.T, st.L, { outer: 40 });
  const feasible = d.res.pair > -1e-12 && d.res.wall > -1e-12;
  const keepDeep = feasible && d.L < it.r.Lf;
  const prov = {}; for (const k of ['seed', 'start_index', 'source', 'sigma', 'trial', 'family', 'detail', 'episode', 'cycle', 'disc', 'L_sym']) if (k in it.r) prov[k] = it.r[k];
  res.push({ Lf: keepDeep ? d.L : it.r.Lf, L_before_deep: it.r.Lf, deep_applied: keepDeep, deep_L: d.L, deep_pair: d.res.pair, deep_wall: d.res.wall,
    wall: keepDeep ? d.res.wall : it.r.wall, pair: keepDeep ? d.res.pair : it.r.pair, src_file: it.file, src_list: it.list, src_rank: it.k, ...prov,
    config: keepDeep ? C.exportConfig(d.X, d.Y, d.T, d.L) : it.r.config });
}
res.sort((a, b) => a.Lf - b.Lf);
fs.writeFileSync(out, JSON.stringify({ deep: res, meta: { tool: 'src/deep_collect.js', files, window, n: res.length, seconds: (Date.now() - t0) / 1000 } }));
console.log(JSON.stringify({ n: res.length, seconds: (Date.now() - t0) / 1000, best: res.length ? res[0].Lf : null }));
