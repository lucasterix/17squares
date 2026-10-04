'use strict';
// retro: n-generic port of the pinned free route, version retro_search_v1. DISCOVERY (floating point only;
// nothing here is a certificate). Label: verification/infrastructure, zero exclusion content.
//
// Port, with attribution, of Team B cons-free cons_free_search.js (teams/team-b/runs/20260923-01/cons-free/,
// sha256 bd7db178...a1e0, used verbatim by cons-obst CMP1 with B1 settings) restricted to the route that was
// actually run as the "pinned free route": --mode cont --moveset v1, start families uniform / grid / insert
// (the E1-independent cons-free families), L-BFGS, monotonic basin hopping, continuation in L, bisection polish,
// dilation repair and in-run SLP (slp_polish_n_v1.js = verbatim n-generic cons-free slp_polish.js).
// Kernel: teams/team-b/runs/20260924-04/cons-obst/lib/core_v1.js (copied verbatim to lib/core_v1.js, sha256
// d517369f...57ce; energy/gradient bit-identical to cons-free, tether unused here).
//
// n-generic changes (all versioned here; the n = 17 behaviour is bit-identical, see controls/control_a_*):
//  * N = --n (default 17).
//  * grid start family "grid_v1": dims = all (r,c) with r,c in {m, m+1, m+2}, m = floor(sqrt(n)), r*c >= n, sorted
//    by (max(r,c), min(r,c), r). At n = 17 this is exactly cons-free's literal list
//    [[4,5],[5,4],[5,5],[4,6],[6,4],[5,6],[6,5],[6,6]] (asserted at start-up).
//  * optional per-start cap --maxEvals (energy evaluations inside L-BFGS), checked wherever cons-free checks its
//    minimisation cap maxMin; default Infinity (no effect).
//  * retention (CONSTRUCTION_RULES_v2) with an n-specific float threshold --retainThr (default U_float at n = 17),
//    applied to every OUTPUT (repaired end state and SLP output); files written once, never overwritten.
//  * per-start CPU time (process.cpuUsage) recorded as cpu_ms; extra fields are appended after cons-free's fields.
// Nothing else is changed: PRNG, move probabilities, continuation schedule, polish and repair are cons-free's.
//
// Usage: node retro_search_v1.js --n N --seed S --family uniform|grid|insert --starts K [--first F] --out DIR
//        [--L0 4.90] [--polishBelow 4.76] [--slpBelow 0] [--maxMin 1500] [--maxEvals Inf] [--retainThr x] [--quiet]

const fs = require('fs');
const path = require('path');
const { makeRng, makeKernel, wrapAngle, exportConfig } = require('./lib/core_v1.js');
const { makeSLP } = require('./slp_polish_n_v1.js');
const { retain } = require('./retain_n_v1.js');

function gridDims(N) {
  const m = Math.floor(Math.sqrt(N)); const out = [];
  for (let r = m; r <= m + 2; r++) for (let c = m; c <= m + 2; c++) if (r * c >= N) out.push([r, c]);
  out.sort((a, b) => (Math.max(...a) - Math.max(...b)) || (Math.min(...a) - Math.min(...b)) || (a[0] - b[0]));
  return out;
}
{ const d = JSON.stringify(gridDims(17)); if (d !== JSON.stringify([[4, 5], [5, 4], [5, 5], [4, 6], [6, 4], [5, 6], [6, 5], [6, 6]])) throw new Error('grid_v1 does not reproduce cons-free dims at n=17: ' + d); }

function makeRunner(N) {
  const NV = 3 * N;
  const K = makeKernel(N);
  const { energy, residuals, lbfgs, dilateRepair, largestHole, SQV } = K;
  const SLP = makeSLP(N);
  const DIMS = gridDims(N);

  function startUniform(rng, L) {
    const z = new Float64Array(NV);
    for (let i = 0; i < N; i++) { z[3 * i] = rng.range(0.5, L - 0.5); z[3 * i + 1] = rng.range(0.5, L - 0.5); z[3 * i + 2] = rng.range(-Math.PI / 4, Math.PI / 4); }
    return z;
  }
  function startGrid(rng, L) {
    const [r, c] = DIMS[rng.int(DIMS.length)];
    const cells = []; for (let a = 0; a < r; a++) for (let b = 0; b < c; b++) cells.push([a, b]);
    for (let k = cells.length - 1; k > 0; k--) { const m = rng.int(k + 1); const t = cells[k]; cells[k] = cells[m]; cells[m] = t; }
    const z = new Float64Array(NV); const hx = L / c, hy = L / r;
    for (let i = 0; i < N; i++) {
      const [a, b] = cells[i];
      z[3 * i] = (b + 0.5 + rng.range(-0.35, 0.35)) * hx; z[3 * i + 1] = (a + 0.5 + rng.range(-0.35, 0.35)) * hy;
      z[3 * i + 2] = rng.range(-Math.PI / 4, Math.PI / 4);
    }
    return { z, dims: [r, c] };
  }
  function startInsert(rng, L) {
    const z = new Float64Array(NV);
    for (let i = 0; i < N; i++) {
      const [x, y] = largestHole(z, L, -1, rng, i);
      z[3 * i] = x; z[3 * i + 1] = y; z[3 * i + 2] = rng.range(-Math.PI / 4, Math.PI / 4);
    }
    return z;
  }
  // moveset v1 (cons-free): the v2/v3 branches of cons-free consume no random numbers when moveset = v1
  function perturb(z, L, rng, stats) {
    const w = new Float64Array(z);
    const r = rng.u();
    if (r < 0.35) {
      energy(w, L, null);
      let worst = 0; for (let i = 1; i < N; i++) if (SQV[i] > SQV[worst]) worst = i;
      if (rng.u() < 0.3) worst = rng.int(N);
      const [x, y] = largestHole(w, L, worst, rng);
      w[3 * worst] = x; w[3 * worst + 1] = y; w[3 * worst + 2] = rng.range(-Math.PI / 4, Math.PI / 4);
      stats.reinsert++;
    } else if (r < 0.55) {
      const i = rng.int(N); let j = rng.int(N - 1); if (j >= i) j++;
      const tx = w[3 * i], ty = w[3 * i + 1]; w[3 * i] = w[3 * j]; w[3 * i + 1] = w[3 * j + 1]; w[3 * j] = tx; w[3 * j + 1] = ty;
      stats.swap++;
    } else if (r < 0.70) {
      const k = 1 + rng.int(2);
      for (let t = 0; t < k; t++) { const i = rng.int(N); w[3 * i + 2] = rng.u() < 0.25 ? 0 : rng.range(-Math.PI / 4, Math.PI / 4); }
      stats.reangle++;
    } else {
      const sig = rng.range(0.03, 0.15);
      for (let i = 0; i < N; i++) { w[3 * i] += sig * rng.normal(); w[3 * i + 1] += sig * rng.normal(); w[3 * i + 2] += 2 * sig * rng.normal(); }
      stats.jiggle++;
    }
    return w;
  }
  // continuation in L + MBH (cons-free mode 'cont'); cap checks: cons-free's maxMin, plus maxEvals (default Inf)
  function solveStart(z0, L0, rng, P) {
    const stats = { reinsert: 0, swap: 0, reangle: 0, jiggle: 0, minimizations: 0, accepted_moves: 0, feasible_levels: 0 };
    const ETOL = P.etol;
    const capOK = () => stats.minimizations < P.maxMin && K.evals() < P.maxEvals;
    let z = new Float64Array(z0), L = L0;
    let r = lbfgs(z, L, P.maxIter, ETOL); stats.minimizations++;
    let tries = 0;
    while (r.E > ETOL && tries < 200) {
      const w = perturb(z, L, rng, stats); const rw = lbfgs(w, L, P.maxIter, ETOL); stats.minimizations++;
      if (rw.E < r.E) { z = w; r = rw; }
      tries++; if (tries % 20 === 0) { L += 0.05; }
    }
    if (r.E > ETOL) return { ok: false, stats };
    let bestZ = new Float64Array(z), bestL = L; stats.feasible_levels++;
    let delta = P.delta0;
    while (delta >= P.deltaMin && capOK()) {
      const Lt = bestL - delta;
      let w = new Float64Array(bestZ); for (let i = 0; i < N; i++) { w[3 * i] *= Lt / bestL; w[3 * i + 1] *= Lt / bestL; }
      let rw = lbfgs(w, Lt, P.maxIter, ETOL); stats.minimizations++;
      let k = 0;
      const KK = delta > P.mbhDeltaCut ? P.mbhMoves : P.mbhMovesFine;
      while (rw.E > ETOL && k < KK && capOK()) {
        const w2 = perturb(w, Lt, rng, stats); const r2 = lbfgs(w2, Lt, P.maxIter, ETOL); stats.minimizations++;
        if (r2.E < rw.E) { w = w2; rw = r2; stats.accepted_moves++; }
        k++;
      }
      if (rw.E <= ETOL) { bestZ = w; bestL = Lt; stats.feasible_levels++; delta = Math.min(delta * 1.5, P.delta0); }
      else delta *= 0.5;
    }
    if (!(K.evals() < P.maxEvals)) stats.eval_cap_hit = true;
    return { ok: true, z: bestZ, L: bestL, stats };
  }
  function polish(z0, L0, P) {
    let bestZ = new Float64Array(z0), bestL = L0, delta = P.deltaMin;
    while (delta > 1e-10) {
      const Lt = bestL - delta;
      const w = new Float64Array(bestZ); for (let i = 0; i < N; i++) { w[3 * i] *= Lt / bestL; w[3 * i + 1] *= Lt / bestL; }
      const rw = lbfgs(w, Lt, 20000, P.etolPolish);
      if (rw.E <= P.etolPolish) { bestZ = w; bestL = Lt; } else delta *= 0.5;
    }
    return { z: bestZ, L: bestL };
  }
  return { K, SLP, startUniform, startGrid, startInsert, solveStart, polish, residuals, dilateRepair, DIMS };
}

function parseArgs() {
  const a = process.argv.slice(2), o = {};
  for (let k = 0; k < a.length; k++) { if (a[k].startsWith('--')) { const key = a[k].slice(2); if (k + 1 < a.length && !a[k + 1].startsWith('--')) { o[key] = a[k + 1]; k++; } else o[key] = true; } }
  return o;
}

function main() {
  const A = parseArgs();
  const N = parseInt(A.n || '17');
  const seed = parseInt(A.seed || '1'), family = A.family || 'uniform';
  const starts = parseInt(A.starts || '10'), first = parseInt(A.first || '0');
  const out = A.out || null; const L0 = parseFloat(A.L0 || '4.90');
  if ((A.moveset || 'v1') !== 'v1' || (A.mode || 'cont') !== 'cont') throw new Error('retro_search_v1 ports only --mode cont --moveset v1');
  const P = { etol: 1e-20, etolPolish: 1e-24, maxIter: parseInt(A.maxIter || '3000'), delta0: parseFloat(A.delta0 || '0.03'), deltaMin: parseFloat(A.deltaMin || '2e-5'),
    mbhMoves: parseInt(A.mbh || '40'), mbhMovesFine: parseInt(A.mbhFine || '12'), mbhDeltaCut: 1e-3, maxMin: parseInt(A.maxMin || '1500'),
    polishBelow: parseFloat(A.polishBelow || '4.76'), mode: 'cont', moveset: 'v1', slpBelow: parseFloat(A.slpBelow || '0'),
    maxEvals: A.maxEvals ? parseFloat(A.maxEvals) : Infinity, retainThr: A.retainThr ? parseFloat(A.retainThr) : 4.675530093604551 };
  const R = makeRunner(N);
  const t0 = Date.now(); const cpu0 = process.cpuUsage();
  if (out) fs.mkdirSync(out, { recursive: true });
  const logPath = out ? path.join(out, 'starts.jsonl') : null;
  const retDir = out ? path.join(out, 'retained') : null;
  let best = null; const results = [];
  let done = 0;
  for (let k = first; k < first + starts; k++) {
    const rng = makeRng(seed, k);
    let z, meta = {};
    if (family === 'uniform') z = R.startUniform(rng, L0);
    else if (family === 'grid') { const g = R.startGrid(rng, L0); z = g.z; meta.dims = g.dims; }
    else if (family === 'insert') z = R.startInsert(rng, L0);
    else throw new Error('unknown family');
    const ts = Date.now(); const cs = process.cpuUsage(); R.K.resetEvals();
    const res = R.solveStart(z, L0, rng, P);
    let rec = { start: k, seed, family, meta, ok: res.ok, stats: res.stats };
    const retained = [];
    if (res.ok) {
      let zz = res.z, LL = res.L; rec.L_mbh = LL;
      if (LL < P.polishBelow) { const p = R.polish(zz, LL, P); zz = p.z; LL = p.L; rec.polished = true; }
      const rr = R.residuals(zz, LL);
      const rep = R.dilateRepair(zz, LL, 0);
      const rr2 = R.residuals(rep.z, rep.L);
      rec.L_numeric = LL; rec.res_numeric = { wall: rr.wall, pair: rr.pair };
      rec.L_repaired = rep.L; rec.dilation_k = rep.k; rec.res_repaired = { wall: rr2.wall, pair: rr2.pair };
      rec.config = exportConfig(rep.z, rep.L, N);
      if (P.slpBelow > 0 && rep.L < P.slpBelow) {
        const sp = R.SLP.polishSLP(rep.z, rep.L, { iters: 300 });
        const rs = R.SLP.residuals(sp.z, sp.L);
        rec.L_slp = sp.L; rec.res_slp = rs; rec.slp_accepted = sp.hist.length; rec.config_slp = exportConfig(sp.z, sp.L, N);
      }
      const key = (r) => (r.L_slp !== undefined ? r.L_slp : r.L_repaired);
      if (!best || key(rec) < key(best)) best = rec;
      if (retDir) {
        const lab = `n${N}_${family}_s${seed}_k${k}`;
        const payload = (cfg, stage) => ({ n: N, stage, runner: 'retro_search_v1.js', seed, family, start: k, rng: `makeRng(${seed}, ${k})`, params: P, config: cfg });
        const a = retain(retDir, lab + '_repaired', rec.L_repaired, rr2.wall, rr2.pair, payload(rec.config, 'repaired'), P.retainThr); if (a) retained.push(a);
        if (rec.L_slp !== undefined) { const b = retain(retDir, lab + '_slp', rec.L_slp, rec.res_slp.wall, rec.res_slp.pair, payload(rec.config_slp, 'slp'), P.retainThr); if (b) retained.push(b); }
      }
    }
    rec.evals = R.K.evals(); rec.ms = Date.now() - ts;
    const cu = process.cpuUsage(cs); rec.n = N; rec.cpu_ms = (cu.user + cu.system) / 1000; rec.retained = retained;
    results.push(rec); done++;
    if (logPath) fs.appendFileSync(logPath, JSON.stringify(rec) + '\n');
    if (!A.quiet) console.log(`start ${k} ok=${res.ok} L=${rec.L_repaired ? rec.L_repaired.toFixed(7) : '-'} slp=${rec.L_slp ? rec.L_slp.toFixed(9) : '-'} min=${res.stats.minimizations} evals=${rec.evals} cpu_ms=${rec.cpu_ms.toFixed(0)}`);
  }
  const cu = process.cpuUsage(cpu0);
  const summary = { runner: 'retro_search_v1.js', n: N, seed, family, first, starts_requested: starts, starts_done: done, termination: 'starts_exhausted', wall_seconds: (Date.now() - t0) / 1000,
    cpu_seconds: (cu.user + cu.system) / 1e6, params: P, L0, grid_dims: R.DIMS,
    best_L_repaired: best ? best.L_repaired : null, best_L_slp: best && best.L_slp !== undefined ? best.L_slp : null, best_start: best ? best.start : null,
    total_evals: results.reduce((s, r) => s + r.evals, 0), total_minimizations: results.reduce((s, r) => s + r.stats.minimizations, 0),
    sorted_L: results.filter(r => r.ok).map(r => (r.L_slp !== undefined ? r.L_slp : r.L_repaired)).sort((a, b) => a - b) };
  if (out) { fs.writeFileSync(path.join(out, 'summary.json'), JSON.stringify(summary, null, 1) + '\n'); if (best) fs.writeFileSync(path.join(out, 'best.json'), JSON.stringify(best, null, 1) + '\n'); }
  console.log(JSON.stringify({ n: N, done, best_L: summary.best_L_repaired, best_L_slp: summary.best_L_slp, best_start: summary.best_start, cpu_s: summary.cpu_seconds, evals: summary.total_evals }));
}
if (require.main === module) main();
module.exports = { makeRunner, gridDims };
