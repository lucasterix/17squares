'use strict';
// cons-lpx analysis (DISCOVERY floats): SLP-refine EVERY logged record of the given batch logs inside its own
// stratum (branch cell fixed, free class angles, narrow class fixed at 0) and group the refined states into
// contact systems by invariants: refined L* (1e-8), class-level stressed-row signature, stressed-row count and
// the sorted multiset of stresses (duals, 1e-6).  Nothing here is exact; exact values come from the
// rationalised exports (exact_lpx.py + master verifier).  No lower-bound inference.
// Usage: node e1s_systems.js OUT.json LOG1.jsonl:CONFIG1.json [LOG2.jsonl:CONFIG2.json ...]
const X = require('./lpx.js');
const fs = require('fs');

const out = process.argv[2];
const pairs = process.argv.slice(3).map(s => s.split(':'));
const PHASE = (r) => (r.first && r.first.phase) || 'cold(walk.js)';
const res = [];
for (const [logp, cfgp] of pairs) {
  const cfg = JSON.parse(fs.readFileSync(cfgp, 'utf8'));
  const strata = {};
  if (cfg.points) for (const p of cfg.points) strata[p.id] = p.stratum; else strata['_'] = cfg.stratum;
  const lines = fs.readFileSync(logp, 'utf8').split('\n').filter(Boolean);
  const coldHit = new Set();
  for (const l of lines) { const r = JSON.parse(l); if (r.type === 'record_cold_hit') coldHit.add((r.point || '_') + '|' + r.key); }
  lines.forEach((l, ln) => {
    const r = JSON.parse(l);
    if (r.type !== 'record') return;
    const pid = r.point || '_';
    const S = X.loadStratum(strata[pid]);
    const angs = strata[pid].classes.map(c => Math.atan2(X.ratToFloat(c.sin), X.ratToFloat(c.cos)));
    const st = X.stateFromJSON(r.state);
    const rf = X.slpRefine(S.cls, S.nClass, angs, st, { maxIter: 300 });
    const sst = rf.st, g = rf.g;
    const stressed = X.stressed(sst, 1e-9);
    const sig = {};
    const rows = [];
    for (const [row, y] of stressed) {
      let key;
      if (row < X.NW) { key = `W${S.cls[row >> 2]}`; }
      else { const p = row - X.NW, i = X.PI[p], j = X.PJ[p], b = sst.beta[p]; const o = (b & 4) ? j : i; key = `P${Math.min(S.cls[i], S.cls[j])}${Math.max(S.cls[i], S.cls[j])}n${S.cls[o]}`; }
      sig[key] = (sig[key] || 0) + 1;
      rows.push([row, y]);
    }
    const sigStr = Object.keys(sig).sort().map(k => `${k}:${sig[k]}`).join(',');
    const duals = stressed.map(s => s[1]).sort((a, b) => a - b).map(v => +v.toFixed(6));
    res.push({ log: logp.replace(/\\/g, '/'), line: ln + 1, point: r.point || null, key: r.key, L_grid: r.L, phase: PHASE(r),
      cold_found: PHASE(r) !== 'seeded' || coldHit.has(pid + '|' + r.key),
      L_star: sst.L, L_star_p17: sst.L.toPrecision(17), angs_deg: Array.from(rf.angs).map(a => a * 180 / Math.PI), slp_iters: rf.iters,
      residuals: X.minResiduals(g, sst), n_stressed: stressed.length, sig: sigStr, duals,
      state: X.stateToJSON(sst, { cls: Array.from(S.cls) }) });
  });
}
// group
const groups = [];
for (const e of res) {
  let gidx = groups.findIndex(g => Math.abs(g.L_star - e.L_star) < 1e-8 && g.sig === e.sig && g.n_stressed === e.n_stressed &&
    g.duals.length === e.duals.length && g.duals.every((v, k) => Math.abs(v - e.duals[k]) < 1e-5));
  if (gidx < 0) { groups.push({ L_star: e.L_star, sig: e.sig, n_stressed: e.n_stressed, duals: e.duals, members: [], cold_members: 0, best: e }); gidx = groups.length - 1; }
  const G = groups[gidx];
  G.members.push([e.log, e.line, e.point, e.key, e.phase]);
  if (e.cold_found) G.cold_members++;
  if (e.L_star < G.best.L_star) G.best = e;
}
groups.sort((a, b) => a.L_star - b.L_star);
fs.writeFileSync(out, JSON.stringify({ note: 'DISCOVERY floats; grouping by invariants (L* 1e-8, class signature, #stressed, sorted duals 1e-5) is post-hoc and not a proof of distinctness or identity', n_records: res.length, groups: groups.map(g => ({ L_star: g.L_star, L_star_p17: g.L_star.toPrecision(17), sig: g.sig, n_stressed: g.n_stressed, duals: g.duals, n_members: g.members.length, cold_members: g.cold_members, members: g.members, best: g.best })) }, null, 0));
for (const g of groups) console.log(g.L_star.toPrecision(12), g.n_stressed, g.members.length, g.cold_members, g.sig);
