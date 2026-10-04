'use strict';
// cons-lpx outer scan v2 over rational angle-stratum grid points (DISCOVERY floats only; versioned copy of
// scan.js, which is unchanged).  LABELLED restricted experiment: fixed rational angles per stratum, narrow
// squares at exactly 0; nothing is exhaustive; no lower-bound inference.
// Usage:  node scan_v2.js CONFIG.json
//         node scan_v2.js --negative-control OUT_DIR     (mandatory retention control, once per runner version)
// CONFIG: { campaign_id, out_dir, retain_root, seed, points:[{id, stratum}], seeded_starts, cold_starts, temps, mps,
//           max_sweeps, stall, record_L, hit_L, ls_budget, refine_top, refine_L, slp_iter, pool_size, init_seeds,
//           wall_cap_s (optional safety net; hitting it labels the batch wall-clock-truncated) }
// Deterministic budget: per point `seeded_starts` seeded PT starts (if the pool is non-empty) and `cold_starts`
// cold PT starts; start seed = mix32(seed, point index, phase, start index) (function startSeed below).
// Every LP optimum and every SLP-refined state passes retain_v2.js (FROZEN/ and NEAR_U/ under retain_root).
const X = require('./lpx.js');
const W = require('./walkcore_v2.js');
const RT = require('./retain_v2.js');
const fs = require('fs');
const path = require('path');
const SCAN_VERSION = 'cons-lpx-scan-v2';

function startSeed(seed, pointIdx, phaseCode, startIdx) {
  let h = (seed >>> 0) ^ 0x85ebca6b;
  for (const v of [pointIdx, phaseCode, startIdx]) { h = Math.imul(h ^ (v >>> 0), 0x9e3779b1) >>> 0; h = (h ^ (h >>> 15)) >>> 0; }
  return h >>> 0;
}
function pinned(cfgPath) {
  const files = ['lpx.js', 'walkcore_v2.js', 'retain_v2.js', 'scan_v2.js'];
  const o = {};
  for (const f of files) o[f] = RT.sha256File(path.join(__dirname, f));
  if (cfgPath) o.config = RT.sha256File(cfgPath);
  return o;
}

function negativeControl(outDir) {
  // Inject synthetic records into the SAME retention path the batches use and read them back.
  const prov = { synthetic: true, note: 'negative control; not a packing', hashes: pinned(null), node: process.version };
  const ret = RT.makeRetainer(outDir, 'NEGCTRL', prov);
  const base = { x: new Float64Array(17).fill(1), y: new Float64Array(17).fill(1), beta: new Int8Array(136), basis: new Int32Array(35), yB: new Float64Array(35) };
  const cases = [
    { name: 'U-1e-12', L: RT.U_FLOAT - 1e-12, expect: 'apparent' },
    { name: 'U+5e-7', L: RT.U_FLOAT + 5e-7, expect: 'near' },
    { name: 'U_float exactly', L: RT.U_FLOAT, expect: 'near' },
    { name: 'U-ulp', L: 4.67553009360455, expect: 'apparent' },
    { name: 'U+2e-6 (outside band)', L: RT.U_FLOAT + 2e-6, expect: null },
  ];
  const out = [];
  for (const c of cases) {
    const st = Object.assign({}, base, { L: c.L });
    const got = ret.check(st, { synthetic: true, case: c.name }, () => ({ wall: -5e-10, pair: -5e-10 }));
    out.push({ case: c.name, L: c.L, L_p17: c.L.toPrecision(17), expect: c.expect, classified: got, ok: got === c.expect });
  }
  // read back from disk
  const read = (p) => fs.existsSync(p) ? fs.readFileSync(p, 'utf8').trim().split('\n').filter(Boolean).map(JSON.parse) : [];
  const fa = read(path.join(outDir, 'FROZEN', 'NEGCTRL.apparent.jsonl'));
  const fn = read(path.join(outDir, 'NEAR_U', 'NEGCTRL.near.jsonl'));
  const onDisk = (name, arr) => arr.some(r => r.meta && r.meta.case === name);
  for (const r of out) r.on_disk = r.expect === 'apparent' ? onDisk(r.case, fa) : r.expect === 'near' ? onDisk(r.case, fn) : !(onDisk(r.case, fa) || onDisk(r.case, fn));
  const res = { control: 'CONSTRUCTION_RULES_v2 negative control', runner: SCAN_VERSION, retain_version: RT.RETAIN_VERSION, U_float: RT.U_FLOAT,
    cases: out, all_ok: out.every(r => r.ok && r.on_disk), n_frozen_lines: fa.length, n_near_lines: fn.length, hashes: pinned(null), node: process.version,
    time: new Date().toISOString() };
  fs.writeFileSync(path.join(outDir, 'negative_control_result.json'), JSON.stringify(res, null, 1));
  console.log(JSON.stringify({ all_ok: res.all_ok, cases: out.map(r => [r.case, r.classified, r.ok, r.on_disk]) }));
  process.exit(res.all_ok ? 0 : 1);
}

if (process.argv[2] === '--negative-control') negativeControl(process.argv[3]);

const cfgPath = process.argv[2];
const cfg = JSON.parse(fs.readFileSync(cfgPath, 'utf8'));
fs.mkdirSync(cfg.out_dir, { recursive: true });
const logPath = path.join(cfg.out_dir, `${cfg.campaign_id}.jsonl`);
if (fs.existsSync(logPath)) { console.error('refusing to append to an existing batch log ' + logPath); process.exit(2); }
const logF = fs.openSync(logPath, 'a');
function log(o) { fs.writeSync(logF, JSON.stringify(o) + '\n'); }
const t0 = Date.now();
const hashes = pinned(cfgPath);
const provenance = { campaign_id: cfg.campaign_id, scan_version: SCAN_VERSION, walk_version: W.ALGO_VERSION, retain_version: RT.RETAIN_VERSION,
  hashes, node: process.version, seed: cfg.seed, config_path: cfgPath.replace(/\\/g, '/'),
  label: 'LABELLED restricted experiment: fixed rational angles (stratum), narrow squares at exactly 0; not exhaustive' };
const retainer = RT.makeRetainer(cfg.retain_root || '.', cfg.campaign_id, provenance);
log({ type: 'config', cfg: Object.assign({}, cfg, { points: cfg.points.map(p => p.id), init_seeds: (cfg.init_seeds || []).length }), provenance,
  seed_rule: 'start_seed = startSeed(seed, point index, phase code (1 seeded, 2 cold), start index) in scan_v2.js', started: new Date().toISOString() });

let pool = (cfg.init_seeds || []).map(s => ({ L: s.L, state: s }));
const POOL = cfg.pool_size || 6;
const summary = [];
let truncated = false;
for (let pi = 0; pi < cfg.points.length; pi++) {
  const pt = cfg.points[pi];
  const S = X.loadStratum(pt.stratum);
  const angs = pt.stratum.classes.map(c => Math.atan2(X.ratToFloat(c.sin), X.ratToFloat(c.cos)));
  const catalogue = new Map();
  const wallLeft = cfg.wall_cap_s ? cfg.wall_cap_s * 1000 - (Date.now() - t0) : Infinity;
  const common = { g: S.g, cls: S.cls, nClass: S.nClass, temps: cfg.temps, mps: cfg.mps, maxSweeps: cfg.max_sweeps, stall: cfg.stall,
    recordL: cfg.record_L || 4.70, hitL: cfg.hit_L, lsBudget: cfg.ls_budget, catalogue, retainer, metaBase: { point: pt.id },
    log: (o) => log(Object.assign({ point: pt.id }, o)) };
  let rs = null, rc = null;
  if (pool.length && cfg.seeded_starts > 0) {
    log({ type: 'seed_pool', point: pt.id, pool: pool.map(p => ({ L: p.L, L_p17: p.L.toPrecision(17) })) });
    rs = W.runPT(Object.assign({}, common, { phase: 'seeded', nStarts: cfg.seeded_starts, seeds: pool.map(p => p.state), wallCapMs: wallLeft,
      seedFor: (k) => startSeed(cfg.seed, pi, 1, k) }));
  }
  if (cfg.cold_starts > 0) rc = W.runPT(Object.assign({}, common, { phase: 'cold', nStarts: cfg.cold_starts,
    wallCapMs: cfg.wall_cap_s ? cfg.wall_cap_s * 1000 - (Date.now() - t0) : Infinity, seedFor: (k) => startSeed(cfg.seed, pi, 2, k) }));
  if ((rs && rs.wallTruncated) || (rc && rc.wallTruncated)) truncated = true;
  const ents = Array.from(catalogue.values()).sort((a, b) => a.L - b.L);
  const refined = [];
  const refL = cfg.refine_L || 4.70;
  // distinct stressed systems first: one representative per (L to 1e-8, signature)
  const reps = []; const seenRep = new Set();
  for (const e of ents) { const k = e.L.toFixed(8) + '|' + e.sig; if (!seenRep.has(k)) { seenRep.add(k); reps.push(e); } }
  for (const e of reps.slice(0, cfg.refine_top || 3)) {
    if (e.L > refL) break;
    const st = X.stateFromJSON(e.state);
    const r = X.slpRefine(S.cls, S.nClass, angs, st, { maxIter: cfg.slp_iter || 200 });
    const res = X.minResiduals(r.g, r.st);
    retainer.check(r.st, { where: 'slpRefine', point: pt.id, from_key: e.key, angs_deg: Array.from(r.angs).map(a => a * 180 / Math.PI) }, () => res);
    const rec = { key: e.key, L_grid: e.L, L_refined: r.st.L, L_refined_p17: r.st.L.toPrecision(17), angs_deg: Array.from(r.angs).map(a => a * 180 / Math.PI),
      slp_iters: r.iters, residuals: res, state: X.stateToJSON(r.st, { cls: Array.from(S.cls) }) };
    refined.push(rec);
    log(Object.assign({ type: 'refined', point: pt.id }, rec));
  }
  const best = ents[0] || null;
  const coldBest = rc && rc.starts.length ? rc.starts.reduce((m, s) => Math.min(m, s.bestL), Infinity) : null;
  const seededBest = rs && rs.starts.length ? rs.starts.reduce((m, s) => Math.min(m, s.bestL), Infinity) : null;
  const bb = [rs && rs.best, rc && rc.best].filter(Boolean).sort((a, b) => a.L - b.L)[0] || null;
  const ps = { type: 'point', id: pt.id, deg: pt.stratum.classes.map(c => c.deg_exact_float), bestL: bb ? bb.L : null,
    bestKey: best ? best.key : null, coldBest, seededBest, coldStarts: rc ? rc.starts.length : 0, seededStarts: rs ? rs.starts.length : 0,
    n_catalogue: ents.length, catalogue: ents.slice(0, 60).map(e => [e.key, e.hits, e.sig, e.first.phase, e.cold ? 1 : 0]),
    moves: (rs ? rs.totalMoves : 0) + (rc ? rc.totalMoves : 0), lp_solves: (rs ? rs.lpSolves : 0) + (rc ? rc.lpSolves : 0),
    elapsed_s: (Date.now() - t0) / 1000, bestState: bb ? X.stateToJSON(bb, { cls: Array.from(S.cls) }) : null };
  log(ps); summary.push({ id: pt.id, bestL: ps.bestL, coldBest, seededBest, refined: refined.map(r => r.L_refined) });
  for (const e of ents.slice(0, POOL)) pool.push({ L: e.L, state: e.state });
  pool.sort((a, b) => a.L - b.L);
  const seen = new Set(); pool = pool.filter(p => { const k = p.L.toFixed(7); if (seen.has(k)) return false; seen.add(k); return true; }).slice(0, POOL);
  console.log(JSON.stringify({ point: pt.id, bestL: ps.bestL, coldBest, seededBest, refined: refined.map(r => r.L_refined), t: ps.elapsed_s }));
  if (truncated) break;
}
const fin = { type: 'summary', campaign_id: cfg.campaign_id, seed: cfg.seed, points: summary, lp: X.LPSTAT, wall_s: (Date.now() - t0) / 1000,
  budget_kind: truncated ? 'wall-clock-truncated (safety cap hit): prefix-reproducible only' : 'deterministic iteration budget (completed)',
  retention_counts: retainer.counts, retention_duplicate_counts: retainer.dupCounts(), provenance };
log(fin);
fs.writeFileSync(path.join(cfg.out_dir, `${cfg.campaign_id}.summary.json`), JSON.stringify(fin, null, 1));
