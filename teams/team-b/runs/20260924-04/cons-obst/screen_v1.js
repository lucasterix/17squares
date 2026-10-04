'use strict';
// cons-obst capacity screen runner, version screen_v1. DISCOVERY ONLY (float, conservative erosion EPS = 1e-9;
// see lib/capacity_v1.js). A NECESSARY-condition screen: a pass is not a packing, a fail excludes nothing.
// For every repaired obstacle set (k obstacles) and each target side L_t, computes for core sides
// b in {1, 64/65, 0.923} with 8 strip phases per direction: min over phases of the x-strip sum, of the y-strip sum,
// and min over the 64 phase pairs of the bipartite-flow bound. pass_b = (flow_min(b) >= 17 - k).
// Usage: node screen_v1.js SETS.json OUT.jsonl
const fs = require('fs');
const CAP = require('./lib/capacity_v1.js');
const BS = [['b1', 1], ['b64_65', 64 / 65], ['b0923', 0.923]];
function main() {
  const [inp, out] = process.argv.slice(2);
  const D = JSON.parse(fs.readFileSync(inp, 'utf8'));
  fs.writeFileSync(out, '');
  const t0 = Date.now(); let n = 0;
  for (const st of D.sets) {
    const rec = { id: st.id, family: st.family, sub: st.sub, k: st.k, m: 17 - st.k, source: st.source, targets: {} };
    for (const [tname, rep] of Object.entries(st.repaired)) {
      if (rep.status !== 'ok') { rec.targets[tname] = { status: rep.status }; continue; }
      const r = { status: 'screened', L_t: rep.L_t };
      for (const [bn, b] of BS) {
        const c = CAP.capacity(rep.obstacles, rep.L_t, b, 8);
        r[bn] = { xsum_min: c.xsum_min, ysum_min: c.ysum_min, flow_min: c.flow_min, flow_phase: c.flow_phase, xsums: c.xsums, ysums: c.ysums, pass: c.flow_min >= 17 - st.k };
      }
      rec.targets[tname] = r;
    }
    fs.appendFileSync(out, JSON.stringify(rec) + '\n'); n++;
  }
  console.log(JSON.stringify({ screened_sets: n, seconds: (Date.now() - t0) / 1000 }));
}
main();
