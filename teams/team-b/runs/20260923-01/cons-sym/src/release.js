'use strict';
// cons-sym batch runner (2): symmetry release. FLOAT DISCOVERY ONLY.
// Takes the best symmetric configurations of every cell (top.json files of the
// symmetric-subspace batch), breaks the symmetry with random perturbations of all
// centres and signed angles (full space, no constraint kept), and polishes with
// the free-L penalty continuation in the FULL 52-dimensional space. Records
// whether L drops below the symmetric optimum of the source configuration.
// Usage: node release.js --in a/top.json,b/top.json --seed 201 --minutes 25 --out DIR [--per-cell 8] [--deep 1 --deep-max 4.70]
// --deep 1 (added after batch B2; default 0 keeps B2 replay identical): after the penalty
// polish, run the smooth augmented-Lagrangian polish of src/deep_polish.js when the
// penalty-polished L < --deep-max; keep it when float-feasible and smaller (both recorded).
const fs = require('fs');
const path = require('path');
const C = require('./symcore.js');

const args = {};
for (let i = 2; i < process.argv.length; i += 2) args[process.argv[i].replace(/^--/, '')] = process.argv[i + 1];
const inputs = args.in.split(',');
const seed = parseInt(args.seed || '1', 10);
const minutes = parseFloat(args.minutes || '5');
const outDir = args.out;
const perCell = parseInt(args['per-cell'] || '8', 10);
const cellFilter = args.cells ? new Set(args.cells.split(',')) : null;
const SIGMAS = [0.002, 0.01, 0.03, 0.08];
const U = 4.67553009360455;
const DEEP = parseInt(args.deep || '0', 10) === 1;
const DEEP_MAX = parseFloat(args['deep-max'] || '4.70');
const DP = DEEP ? require('./deep_polish.js') : null;
fs.mkdirSync(outDir, { recursive: true });
const frozenDir = path.join(__dirname, '..', 'FROZEN');
const R = C.rng(seed);
const t0 = Date.now(), deadline = t0 + minutes * 60000;

// sources: per cell, top configurations (distinct L by > 1e-6)
const sources = [];
for (const f of inputs) {
  const top = JSON.parse(fs.readFileSync(f, 'utf8'));
  for (const cell of Object.keys(top)) {
    if (cellFilter && !cellFilter.has(cell)) continue;
    const list = top[cell].slice().sort((a, b) => a.Lf - b.Lf);
    const kept = [];
    for (const q of list) { if (kept.length >= perCell) break; if (kept.every((k) => Math.abs(k.Lf - q.Lf) > 1e-6)) kept.push(q); }
    kept.forEach((q, rank) => sources.push({ id: `${cell}#${rank}`, cell, rank, Lsym: q.Lf, cfg: q.config, src_file: f, src_seed: q.seed, src_index: q.start_index, trials: 0, ms: 0, best: Infinity, drops: 0 }));
  }
}
function load(cfg) {
  const L = parseFloat(cfg.L);
  const X = new Float64Array(C.N), Y = new Float64Array(C.N), T = new Float64Array(C.N);
  cfg.squares.forEach((q, i) => { X[i] = parseFloat(q.x) - L / 2; Y[i] = parseFloat(q.y) - L / 2; T[i] = parseFloat(q.theta); });
  return { X, Y, T, L };
}
const resFile = fs.createWriteStream(path.join(outDir, 'results.jsonl'));
let top = [], gi = 0, frozen = 0, lastWrite = Date.now();
function insertTop(rec) {
  if (top.some((q) => Math.abs(q.Lf - rec.Lf) < 1e-8)) return;
  top.push(rec); top.sort((a, b) => a.Lf - b.Lf); if (top.length > 60) top.length = 60;
}
function writeState(done) {
  const per = {};
  for (const s of sources) {
    per[s.id] = { cell: s.cell, rank: s.rank, L_sym: s.Lsym, trials: s.trials, cpu_seconds: s.ms / 1000, best_release_L: isFinite(s.best) ? s.best : null,
      drop: isFinite(s.best) ? s.Lsym - s.best : null, trials_with_drop_gt_1em7: s.drops };
  }
  fs.writeFileSync(path.join(outDir, 'summary.json'), JSON.stringify({ runner: 'src/release.js', seed, minutes, sigmas: SIGMAS, inputs, per_cell_sources: perCell,
    deep_polish: DEEP, deep_max: DEEP ? DEEP_MAX : null, status: done ? 'complete' : 'running', termination_reason: done ? 'wall-time budget exhausted' : null, wall_seconds: (Date.now() - t0) / 1000, trials: gi, frozen, per_source: per }, null, 1));
  fs.writeFileSync(path.join(outDir, 'top.json'), JSON.stringify({ released: top }));
}
while (Date.now() < deadline && sources.length) {
  let s = sources[0]; for (const x of sources) if (x.ms < s.ms) s = x; // equal time per source
  const sigma = SIGMAS[s.trials % SIGMAS.length];
  const ts = Date.now();
  const st = load(s.cfg);
  for (let i = 0; i < C.N; i++) { st.X[i] += sigma * C.gauss(R); st.Y[i] += sigma * C.gauss(R); st.T[i] += sigma * C.gauss(R); }
  const pol = C.polishFull(st.X, st.Y, st.T, st.L, 500);
  let rep = C.repair(pol.X, pol.Y, pol.T, pol.L);
  const Lpen_f = rep.L; let deepInfo = null;
  if (DEEP && rep.L < DEEP_MAX) {
    const d = DP.deepPolish(rep.X, rep.Y, rep.T, rep.L, { outer: 30 });
    deepInfo = { L: d.L, pair: d.res.pair, wall: d.res.wall, restructures: d.restructures };
    if (d.res.pair > -1e-12 && d.res.wall > -1e-12 && d.L < rep.L) rep = { X: d.X, Y: d.Y, T: d.T, L: d.L, res: d.res };
  }
  const ms = Date.now() - ts;
  s.trials++; s.ms += ms;
  const drop = s.Lsym - rep.L;
  if (drop > 1e-7) s.drops++;
  if (rep.L < s.best) s.best = rep.L;
  const rec = { i: gi, source: s.id, sigma, L_sym: s.Lsym, Lpen: pol.L, Lf: rep.L, drop, wall: rep.res.wall, pair: rep.res.pair, evals: pol.evals, ms };
  if (DEEP) { rec.Lf_penalty = Lpen_f; rec.deep = deepInfo; }
  resFile.write(JSON.stringify(rec) + '\n');
  insertTop({ Lf: rep.L, source: s.id, sigma, trial: gi, seed, L_sym: s.Lsym, wall: rep.res.wall, pair: rep.res.pair, config: C.exportConfig(rep.X, rep.Y, rep.T, rep.L) });
  if (rep.L < U - 1e-9 && rep.res.pair > -1e-12 && rep.res.wall > -1e-12) {
    frozen++; fs.mkdirSync(frozenDir, { recursive: true });
    fs.writeFileSync(path.join(frozenDir, `release_seed${seed}_i${gi}.json`), JSON.stringify({ note: 'FREEZE: numerical L<U candidate', runner: 'src/release.js', seed, trial: gi, source: s.id, residuals: rep.res, config: C.exportConfig(rep.X, rep.Y, rep.T, rep.L) }, null, 1));
  }
  gi++;
  if (Date.now() - lastWrite > 60000) { writeState(false); lastWrite = Date.now(); }
}
writeState(true); resFile.end();
console.log(JSON.stringify({ done: true, trials: gi, frozen, best: top.length ? top[0].Lf : null }));
