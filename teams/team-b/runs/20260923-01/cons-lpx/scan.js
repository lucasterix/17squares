'use strict';
// cons-lpx outer scan over rational angle-stratum grid points (DISCOVERY floats only).
// Usage: node scan.js CONFIG.json
// CONFIG: { campaign_id, out_dir, seed, points:[{id, stratum}], seed_time_s, cold_time_s, temps, mps,
//           max_sweeps, stall, record_L, refine_top, refine_L, pool_size, init_seeds:[states] }
// Per point: (1) seeded PT from the process's running pool of best distinct states (neighbour transfer)
// and any init_seeds, (2) cold PT from random layouts, (3) SLP refinement of the angle classes (fixed
// branch cells) for the best distinct catalogue entries.  Output: <out_dir>/<campaign_id>.jsonl
const X = require('./lpx.js');
const W = require('./walkcore.js');
const fs = require('fs');
const path = require('path');

const cfg = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
fs.mkdirSync(cfg.out_dir, { recursive: true });
const logF = fs.openSync(path.join(cfg.out_dir, `${cfg.campaign_id}.jsonl`), 'a');
function log(o) { fs.writeSync(logF, JSON.stringify(o) + '\n'); }
const rng = X.makeRng(cfg.seed);
const t0 = Date.now();
log({ type: 'config', cfg: Object.assign({}, cfg, { points: cfg.points.map(p => p.id), init_seeds: (cfg.init_seeds || []).length }), started: new Date().toISOString() });

let pool = (cfg.init_seeds || []).map(s => ({ L: s.L, state: s }));
const POOL = cfg.pool_size || 6;
const summary = [];
for (const pt of cfg.points) {
  if (cfg.total_time_s && Date.now() - t0 > cfg.total_time_s * 1000) { log({ type: 'stop', reason: 'total_time', at: pt.id }); break; }
  const S = X.loadStratum(pt.stratum);
  const angs = pt.stratum.classes.map(c => Math.atan2(X.ratToFloat(c.sin), X.ratToFloat(c.cos)));
  const catalogue = new Map();
  const common = { g: S.g, cls: S.cls, nClass: S.nClass, rng, temps: cfg.temps, mps: cfg.mps, maxSweeps: cfg.max_sweeps, stall: cfg.stall,
    recordL: cfg.record_L || 4.70, hitL: cfg.hit_L, lsBudget: cfg.ls_budget, catalogue,
    log: (o) => log(Object.assign({ point: pt.id }, o)) };
  let rs = null, rc = null;
  if (pool.length && cfg.seed_time_s > 0) {
    rs = W.runPT(Object.assign({}, common, { timeMs: cfg.seed_time_s * 1000, seeds: pool.map(p => p.state), seedStarts: 1 }));
  }
  if (cfg.cold_time_s > 0) rc = W.runPT(Object.assign({}, common, { timeMs: cfg.cold_time_s * 1000 }));
  const ents = Array.from(catalogue.values()).sort((a, b) => a.L - b.L);
  // SLP refinement over the free angle classes with fixed branch cells
  const refined = [];
  const refL = cfg.refine_L || 4.70;
  for (const e of ents.slice(0, cfg.refine_top || 3)) {
    if (e.L > refL) break;
    const st = X.stateFromJSON(e.state);
    const r = X.slpRefine(S.cls, S.nClass, angs, st, { maxIter: cfg.slp_iter || 200 });
    const rec = { key: e.key, L_grid: e.L, L_refined: r.st.L, angs_deg: Array.from(r.angs).map(a => a * 180 / Math.PI), slp_iters: r.iters,
      residuals: X.minResiduals(r.g, r.st), state: X.stateToJSON(r.st, { cls: Array.from(S.cls) }) };
    refined.push(rec);
    log(Object.assign({ type: 'refined', point: pt.id }, rec));
  }
  const best = ents[0] || null;
  const coldBest = rc ? rc.starts.reduce((m, s) => Math.min(m, s.bestL), Infinity) : null;
  const seededBest = rs ? rs.starts.reduce((m, s) => Math.min(m, s.bestL), Infinity) : null;
  const ps = { type: 'point', id: pt.id, deg: pt.stratum.classes.map(c => c.deg_exact_float), bestL: best ? best.L : Math.min(rs && rs.best ? rs.best.L : Infinity, rc && rc.best ? rc.best.L : Infinity),
    bestKey: best ? best.key : null, coldBest, seededBest, coldStarts: rc ? rc.starts.length : 0, seededStarts: rs ? rs.starts.length : 0,
    n_catalogue: ents.length, catalogue: ents.slice(0, 40).map(e => [e.key, e.hits, e.sig, e.first.phase, e.cold ? 1 : 0]),
    moves: (rs ? rs.totalMoves : 0) + (rc ? rc.totalMoves : 0), elapsed_s: (Date.now() - t0) / 1000,
    bestState: best ? best.state : (() => { const bb = [rs && rs.best, rc && rc.best].filter(Boolean).sort((a, b) => a.L - b.L)[0]; return bb ? X.stateToJSON(bb, { cls: Array.from(S.cls) }) : null; })() };
  log(ps); summary.push({ id: pt.id, bestL: ps.bestL, coldBest, seededBest, refined: refined.map(r => r.L_refined) });
  // update pool with distinct best states (positions transfer between neighbouring grid points)
  for (const e of ents.slice(0, POOL)) pool.push({ L: e.L, state: e.state });
  pool.sort((a, b) => a.L - b.L);
  const seen = new Set(); pool = pool.filter(p => { const k = p.L.toFixed(7); if (seen.has(k)) return false; seen.add(k); return true; }).slice(0, POOL);
  console.log(JSON.stringify({ point: pt.id, bestL: ps.bestL, coldBest, seededBest, refined: refined.map(r => r.L_refined), t: ps.elapsed_s }));
}
log({ type: 'summary', campaign_id: cfg.campaign_id, seed: cfg.seed, points: summary, lp: X.LPSTAT, wall_s: (Date.now() - t0) / 1000 });
fs.writeFileSync(path.join(cfg.out_dir, `${cfg.campaign_id}.summary.json`), JSON.stringify({ campaign_id: cfg.campaign_id, seed: cfg.seed, points: summary, lp: X.LPSTAT, wall_s: (Date.now() - t0) / 1000 }, null, 1));
