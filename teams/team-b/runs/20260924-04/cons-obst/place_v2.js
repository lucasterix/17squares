'use strict';
// cons-obst actual-square placement runner, version place_v2 = place_v1 with ANCHORED obstacles in phase B and in
// the ascent (the only changes; marked "v2:" below). DISCOVERY (floats); nothing here is a certificate.
// v2: phase B keeps the tether (w = 1e-2) of every obstacle coordinate to its repaired value and moves only the
//     17-k free squares (cons-free v2 moveset restricted to them), then releases the tether and runs one untethered
//     L-BFGS (obstacles relax slightly); the ascent does the same at every level (anchors scaled with L).
//     Descent, polish and SLP are unchanged (everything free). Same seeds as place_v1 (paired design).
// --- place_v1 header follows ---
// Obstacle-first construction: for one screened obstacle set (k tilted unit squares, repaired at L_t) place all 17
// ACTUAL unit squares (obstacles free to move: tethered in phase A, untethered afterwards; the 17-k others with
// free position and free tilt) with the actual-square SAT penalty of lib/core_v1.js (cons-free formulas), then
// minimise the side:
//   start  : the 17-k squares at axis orientation on available-centre sample points (b = 1, step 0.05) chosen
//            greedily with L_inf separation >= 1 under four orderings (bottom-left, x-y, wall distance, random);
//            the ordering placing most points wins; missing squares go to the largest holes.
//   phase A: L = L_t, tether w = 1e-2 on every obstacle coordinate (x, y, theta) to its repaired value, L-BFGS and
//            HOPS_A monotonic basin-hopping hops that move only the 17-k free squares;
//   phase B: L = L_t, no tether, HOPS_B hops moving every square (cons-free moveset v2: reinsertion, swap,
//            re-angle, jiggle, local cluster rotation, strip shift); a kick from the best state after 50
//            non-improving hops;
//   ascent : if phase B is not feasible, raise L through L_t + {0.002,0.005,0.01,0.02,0.04,0.08,0.16,0.32}
//            (centres scaled by L'/L), at each level L-BFGS + <= 20 hops, stop at the first feasible level;
//            if none is feasible, uniform dilation repair of the last state;
//   descent: cons-free continuation (L <- L - delta, delta0 = max(2e-4, d/4), deltaMin = 2e-5, 40/12 hops per
//            level, <= MAXMIN_DESC local minimisations), then bisection polish (L-BFGS only) and dilation repair,
//            then the verbatim cons-free SLP polisher (comparator/slp_polish.js, 300 iterations) if L < 4.72.
// Every accepted final configuration is float-feasible (dilation repaired: residuals >= 0 up to rounding).
// Deterministic: rng = makeRng(4501, numeric part of the set id); iteration budgets only (no clock).
// Usage: node place_v2.js SETS.json JOBS.json PART NPARTS OUT.jsonl [RETAIN_BASE_DIR (default: this directory)]
const fs = require('fs'), path = require('path');
const C = require('./lib/core_v1.js');
const CAP = require('./lib/capacity_v1.js');
const RET = require('./lib/retain_v1.js');
const { polishSLP, residuals: slpResiduals } = require('./comparator/slp_polish.js');

const N = 17, NV = 51, ETOL = 1e-20, SEED = 4501;
const P = { anchored_phaseB_and_ascent: true, tetherW: 1e-2, hopsA: 60, hopsB: 200, stagnB: 50, ascent: [0.002, 0.005, 0.01, 0.02, 0.04, 0.08, 0.16, 0.32], ascentHops: 20,
  deltaMin: 2e-5, mbh: 40, mbhFine: 12, mbhDeltaCut: 1e-3, maxMinDesc: 1000, maxIter: 3000, polishBelow: 4.76, slpBelow: 4.72, slpIters: 300 };
const K = C.makeKernel(N);
const DEG = Math.PI / 180;

function scale(z, f) { const w = Float64Array.from(z); for (let i = 0; i < N; i++) { w[3 * i] *= f; w[3 * i + 1] *= f; } return w; }

function perturb(z, L, rng, mask, v2, stats) {
  const w = Float64Array.from(z);
  const mov = []; for (let i = 0; i < N; i++) if (mask[i]) mov.push(i);
  const pick = () => mov[rng.int(mov.length)];
  if (v2 && rng.u() < 0.3) {
    if (rng.u() < 0.5) { // rigid rotation of a local cluster about its centroid
      const c = pick(), rho = rng.range(1.2, 2.2); const mem = [];
      for (let i = 0; i < N; i++) { if (!mask[i]) continue; const dx = w[3 * i] - w[3 * c], dy = w[3 * i + 1] - w[3 * c + 1]; if (dx * dx + dy * dy <= rho * rho) mem.push(i); }
      let cx = 0, cy = 0; for (const i of mem) { cx += w[3 * i]; cy += w[3 * i + 1]; } cx /= mem.length; cy /= mem.length;
      const phi = rng.u() < 0.3 ? (rng.u() < 0.5 ? 1 : -1) * Math.PI / 4 : rng.range(-0.6, 0.6);
      const co = Math.cos(phi), si = Math.sin(phi);
      for (const i of mem) { const dx = w[3 * i] - cx, dy = w[3 * i + 1] - cy; w[3 * i] = cx + co * dx - si * dy; w[3 * i + 1] = cy + si * dx + co * dy; w[3 * i + 2] += phi; }
      stats.cluster = (stats.cluster || 0) + 1;
    } else { // shift a horizontal or vertical strip
      const horiz = rng.u() < 0.5, a = horiz ? 1 : 0, b = 1 - a;
      const s0 = rng.range(0, L), wdt = rng.range(0.6, 1.6), sh = rng.range(-0.5, 0.5);
      for (let i = 0; i < N; i++) if (mask[i] && Math.abs(w[3 * i + a] - s0) < wdt / 2) w[3 * i + b] += sh;
      stats.strip = (stats.strip || 0) + 1;
    }
    return w;
  }
  const r = rng.u();
  if (r < 0.35) {
    K.energy(w, L, null);
    let worst = mov[0]; for (const i of mov) if (K.SQV[i] > K.SQV[worst]) worst = i;
    if (rng.u() < 0.3) worst = pick();
    const [x, y] = K.largestHole(w, L, worst, rng);
    w[3 * worst] = x; w[3 * worst + 1] = y; w[3 * worst + 2] = rng.u() < 0.5 ? 0 : rng.range(-Math.PI / 4, Math.PI / 4);
    stats.reinsert = (stats.reinsert || 0) + 1;
  } else if (r < 0.55 && mov.length > 1) {
    const i = pick(); let j = pick(); let g = 0; while (j === i && g++ < 20) j = pick();
    const tx = w[3 * i], ty = w[3 * i + 1]; w[3 * i] = w[3 * j]; w[3 * i + 1] = w[3 * j + 1]; w[3 * j] = tx; w[3 * j + 1] = ty;
    stats.swap = (stats.swap || 0) + 1;
  } else if (r < 0.70) {
    const k = 1 + rng.int(2);
    for (let t = 0; t < k; t++) { const i = pick(); w[3 * i + 2] = rng.u() < 0.25 ? 0 : rng.range(-Math.PI / 4, Math.PI / 4); }
    stats.reangle = (stats.reangle || 0) + 1;
  } else {
    const sig = rng.range(0.03, 0.15);
    for (const i of mov) { w[3 * i] += sig * rng.normal(); w[3 * i + 1] += sig * rng.normal(); w[3 * i + 2] += 2 * sig * rng.normal(); }
    stats.jiggle = (stats.jiggle || 0) + 1;
  }
  return w;
}

function mbhFixed(z0, L, rng, hops, mask, v2, stagnMax, stats) {
  let z = Float64Array.from(z0); let r = K.lbfgs(z, L, P.maxIter, ETOL); stats.minimizations++;
  let cur = Float64Array.from(z), rc = r, stagn = 0, h = 0;
  while (r.E > ETOL && h < hops) {
    const w = perturb(cur, L, rng, mask, v2, stats); const rw = K.lbfgs(w, L, P.maxIter, ETOL); stats.minimizations++; h++;
    if (rw.E < rc.E) { cur = w; rc = rw; stagn = 0; } else stagn++;
    if (rc.E < r.E) { z = Float64Array.from(cur); r = rc; }
    if (stagnMax && stagn >= stagnMax) { cur = perturb(perturb(z, L, rng, mask, v2, stats), L, rng, mask, v2, stats); rc = K.lbfgs(cur, L, P.maxIter, ETOL); stats.minimizations++; stagn = 0; stats.kicks = (stats.kicks || 0) + 1; }
  }
  return { z, E: r.E, hops: h };
}

function greedyStart(obst, Lt, m, rng) {
  const pts = CAP.availablePoints(obst, Lt, 1, 0.05);
  const orders = {
    bottomleft: pts.slice().sort((a, b) => (a[0] + a[1]) - (b[0] + b[1]) || a[0] - b[0]),
    xminusy: pts.slice().sort((a, b) => (a[0] - a[1]) - (b[0] - b[1]) || a[0] - b[0]),
    walldist: pts.slice().sort((a, b) => Math.min(a[0], a[1], Lt - a[0], Lt - a[1]) - Math.min(b[0], b[1], Lt - b[0], Lt - b[1]) || a[0] - b[0] || a[1] - b[1]),
    random: (() => { const a = pts.slice(); for (let i = a.length - 1; i > 0; i--) { const j = rng.int(i + 1); const t = a[i]; a[i] = a[j]; a[j] = t; } return a; })(),
  };
  let best = null, bestName = null;
  for (const [name, ord] of Object.entries(orders)) {
    const ch = [];
    for (const p of ord) { if (ch.every(q => Math.max(Math.abs(p[0] - q[0]), Math.abs(p[1] - q[1])) >= 1 - 1e-12)) ch.push(p); if (ch.length >= m) break; }
    if (!best || ch.length > best.length) { best = ch; bestName = name; }
  }
  return { chosen: best, order: bestName, n_available_points: pts.length };
}

function structure(z) {
  const t = []; for (let i = 0; i < N; i++) { const a = C.foldDeg(z[3 * i + 2]); if (a > 5) t.push(+a.toFixed(3)); }
  return { n_tilted_gt5deg: t.length, tilts_deg: t.sort((a, b) => b - a) };
}

function runOne(st, baseDir, jobInfo) {
  const idnum = parseInt(st.id.slice(1), 10);
  const rng = C.makeRng(SEED, idnum);
  const rep = st.repaired['U-1e-4']; const Lt = rep.L_t; const k = st.k, m = N - k;
  const stats = { minimizations: 0 }; K.resetEvals(); const t0 = Date.now();
  const z = new Float64Array(NV); const mask = new Array(N).fill(true); const isObs = new Array(N).fill(false);
  rep.obstacles.forEach((o, i) => { z[3 * i] = o[0]; z[3 * i + 1] = o[1]; z[3 * i + 2] = o[2]; isObs[i] = true; });
  const gs = greedyStart(rep.obstacles, Lt, m, rng);
  for (let q = 0; q < m; q++) {
    const i = k + q;
    if (q < gs.chosen.length) { z[3 * i] = gs.chosen[q][0]; z[3 * i + 1] = gs.chosen[q][1]; z[3 * i + 2] = 0; }
    else { const [x, y] = K.largestHole(z, Lt, -1, rng, i); z[3 * i] = x; z[3 * i + 1] = y; z[3 * i + 2] = 0; }
  }
  const zStart = Float64Array.from(z);
  const rec = { id: st.id, family: st.family, sub: st.sub, k, rule: st.rule, job: jobInfo, runner: 'place_v2.js', seed: [SEED, idnum], L_t: Lt,
    start: { order: gs.order, placed_on_available_points: gs.chosen.length, n_available_points: gs.n_available_points } };
  // phase A (tethered obstacles, only free squares move)
  K.T.w = P.tetherW; K.T.anchor = Float64Array.from(zStart); K.T.mask = isObs;
  const maskA = isObs.map(b => !b);
  const A = mbhFixed(z, Lt, rng, P.hopsA, maskA, false, 0, stats);
  K.T.w = 0;
  const EA = K.energy(A.z, Lt, null);
  rec.phaseA = { E_untethered: EA, hops: A.hops };
  // v2: phase B ANCHORED (tether on obstacles, only free squares moved), then untethered release L-BFGS
  K.T.w = P.tetherW; K.T.anchor = Float64Array.from(zStart); K.T.mask = isObs;
  const Bt = mbhFixed(A.z, Lt, rng, P.hopsB, maskA, true, P.stagnB, stats);
  K.T.w = 0;
  const zB = Float64Array.from(Bt.z); const relB = K.lbfgs(zB, Lt, P.maxIter, ETOL); stats.minimizations++;
  const B = { z: zB, E: relB.E, hops: Bt.hops };
  const rB = K.residuals(B.z, Lt);
  rec.phaseB = { E: B.E, E_tethered: Bt.E, hops: B.hops, wall: rB.wall, pair: rB.pair, feasible_at_Lt: B.E <= ETOL };
  const retained = [];
  const ret = (label, zz, LL, rr, extra) => { const x = RET.retain(baseDir, `v2_${st.id}_${label}`, LL, rr.wall, rr.pair, Object.assign({ source: 'place_v2.js', set_id: st.id, rule: st.rule, seed: [SEED, idnum], stage: label, config: C.exportConfig(zz, LL, N) }, extra || {})); if (x) retained.push(x); };
  ret('phaseB_Lt', B.z, Lt, rB, { note: 'phase-B end state at the target side L_t < U, retained whatever its residuals (rules v2); negative residuals mean it is NOT a packing', E: B.E });
  // ascent
  let zc = B.z, Lc = Lt, feas = B.E <= ETOL, asc = null;
  if (!feas) {
    for (const d of P.ascent) {
      const L2 = Lt + d; const w = scale(zc, L2 / Lc);
      K.T.w = P.tetherW; K.T.anchor = scale(zStart, L2 / Lt); K.T.mask = isObs; // v2: anchored ascent level
      const Rt = mbhFixed(w, L2, rng, P.ascentHops, maskA, true, 0, stats);
      K.T.w = 0;
      const zr = Float64Array.from(Rt.z); const rr = K.lbfgs(zr, L2, P.maxIter, ETOL); stats.minimizations++;
      zc = zr; Lc = L2; if (rr.E <= ETOL) { feas = true; asc = d; break; }
    }
    if (!feas) { const dr = K.dilateRepair(zc, Lc, 0); zc = dr.z; Lc = dr.L; asc = 'dilation'; }
  }
  const dr0 = K.dilateRepair(zc, Lc, 0); zc = dr0.z; Lc = dr0.L;
  rec.ascent = { level: asc, L_feasible: Lc };
  // descent (cons-free continuation)
  let bestZ = Float64Array.from(zc), bestL = Lc; const delta0 = Math.max(2e-4, (typeof asc === 'number' ? asc : 0.02) / 4);
  let delta = delta0, minDesc = 0;
  while (delta >= P.deltaMin && minDesc < P.maxMinDesc) {
    const L2 = bestL - delta; let w = scale(bestZ, L2 / bestL);
    let rw = K.lbfgs(w, L2, P.maxIter, ETOL); stats.minimizations++; minDesc++;
    let q = 0; const KK = delta > P.mbhDeltaCut ? P.mbh : P.mbhFine;
    while (rw.E > ETOL && q < KK && minDesc < P.maxMinDesc) { const w2 = perturb(w, L2, rng, mask, false, stats); const r2 = K.lbfgs(w2, L2, P.maxIter, ETOL); stats.minimizations++; minDesc++; if (r2.E < rw.E) { w = w2; rw = r2; } q++; }
    if (rw.E <= ETOL) { bestZ = w; bestL = L2; delta = Math.min(delta * 1.5, delta0); } else delta *= 0.5;
  }
  rec.descent = { L: bestL, minimizations: minDesc };
  // polish (bisection, L-BFGS only), dilation repair
  if (bestL < P.polishBelow) {
    let pd = P.deltaMin;
    while (pd > 1e-10) { const L2 = bestL - pd; const w = scale(bestZ, L2 / bestL); const rw = K.lbfgs(w, L2, 20000, 1e-24); if (rw.E <= 1e-24) { bestZ = w; bestL = L2; } else pd *= 0.5; }
  }
  const dr1 = K.dilateRepair(bestZ, bestL, 0); bestZ = dr1.z; bestL = dr1.L;
  const r1 = K.residuals(bestZ, bestL);
  rec.polished = { L: bestL, wall: r1.wall, pair: r1.pair };
  ret('polished', bestZ, bestL, r1);
  let finZ = bestZ, finL = bestL, finR = r1;
  if (bestL < P.slpBelow) {
    const sp = polishSLP(bestZ, bestL, { iters: P.slpIters });
    const rs = slpResiduals(sp.z, sp.L);
    rec.slp = { L: sp.L, wall: rs.wall, pair: rs.pair, accepted: sp.hist.length };
    if (sp.L <= bestL) { finZ = sp.z; finL = sp.L; finR = rs; }
    ret('slp', sp.z, sp.L, rs);
  }
  // obstacle drift in normalised coordinates
  let drift = 0, adrift = 0;
  for (let i = 0; i < k; i++) { drift = Math.max(drift, Math.hypot(finZ[3 * i] / finL - zStart[3 * i] / Lt, finZ[3 * i + 1] / finL - zStart[3 * i + 1] / Lt) * Lt); const da = Math.abs(C.wrapAngle(finZ[3 * i + 2] - zStart[3 * i + 2])); adrift = Math.max(adrift, da / DEG); }
  rec.final = { L: finL, wall: finR.wall, pair: finR.pair, L_minus_U_float: finL - RET.U_FLOAT, obstacle_max_centre_drift: drift, obstacle_max_angle_drift_deg: adrift, structure: structure(finZ), config: C.exportConfig(finZ, finL, N) };
  rec.start_config = C.exportConfig(zStart, Lt, N);
  rec.retained = retained; rec.minimizations = stats.minimizations; rec.evals = K.evals(); rec.ms = Date.now() - t0;
  rec.moves = Object.fromEntries(Object.entries(stats).filter(([a]) => a !== 'minimizations'));
  return rec;
}

function main() {
  const [setsPath, jobsPath, part, nparts, out, retBase] = process.argv.slice(2);
  const sets = Object.fromEntries(JSON.parse(fs.readFileSync(setsPath, 'utf8')).sets.map(s => [s.id, s]));
  const jobs = JSON.parse(fs.readFileSync(jobsPath, 'utf8')).jobs;
  const baseDir = retBase ? path.resolve(retBase) : __dirname;
  const done = new Set();
  if (fs.existsSync(out)) for (const l of fs.readFileSync(out, 'utf8').split('\n')) if (l.trim()) done.add(JSON.parse(l).id);
  let n = 0;
  jobs.forEach((jb, idx) => {
    if (idx % +nparts !== +part || done.has(jb.id)) return;
    const rec = runOne(sets[jb.id], baseDir, jb);
    fs.appendFileSync(out, JSON.stringify(rec) + '\n'); n++;
    console.log(`${jb.id} ${jb.arm} k=${rec.k} EB=${rec.phaseB.E.toExponential(2)} L=${rec.final.L.toFixed(7)} tilted=${rec.final.structure.n_tilted_gt5deg} ms=${rec.ms}`);
  });
  console.log(JSON.stringify({ part: +part, nparts: +nparts, placed: n, skipped_done: done.size }));
}
if (require.main === module) main();
module.exports = { runOne, P };
