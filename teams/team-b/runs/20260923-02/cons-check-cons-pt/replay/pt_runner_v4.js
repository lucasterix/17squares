'use strict';
// cons-pt runner, version pt_runner_v4 (DISCOVERY ONLY: floats; certificates are made separately in
// exact arithmetic).  Parallel tempering over the container side ("replica exchange in L") with
// basin-hopping Metropolis moves on the actual-square overlap energy, optional basin penalty.
//
// Ensemble.  Replicas r = 0..R-1 with sides L_0 < ... < L_{R-1} and temperatures T_r.  A replica
// state is a configuration z (17 centres + signed angles) stored in absolute coordinates at side L_r;
// the map phi_{r->s}: centres * (L_s/L_r), angles unchanged, identifies the replicas' coordinate
// systems (normalised coordinates u = c/L; the product Jacobian of a swap is 1).
// Replica "Hamiltonian" (dimensionless), spec.energyMode:
//     'linear' (default in v2):  H_r(z) = Et_r(z) / T_r + A * B(z)      (T_r in energy units)
//     'log'    (= v1 behaviour):  H_r(z) = ln(Et_r(z) + EPS_LOG) / T_r + A * B(z)
// v2 change log: v1's log mode with EPS_LOG = 1e-22 made exactly feasible states above U a well of depth
// ~50/T_r, so structures found above U could not swap below U (CAL1 trace); v2 adds the linear mode
// and polish de-duplication against polished outputs as well as inputs.
// v3 change log: log mode with a PER-REPLICA floor, H_r = ln(Et_r + eps_r)/T_r (spec.epsLog[r]); CAL2
// showed that linear energies make the bottom replicas greedy at E ~ 1e-3 (no exploration), while
// v1's uniform floor 1e-22 froze exactly feasible states above U.  eps_r small below U (energies there
// are > 0 anyway), larger above U (feasible and nearly feasible states comparable).
// v4 change log: ptcore_v2 (adds withinDist); spec.penalty.mode: 'smooth' (v1-v3 behaviour,
// B = sum_k max(0,1-d_k/d0)^2), 'step' (B = #{k: d_k <= d0}), 'reject' (H = +infinity whenever some
// d_k <= d0, i.e. rejection of every move or swap into the union of the d0-balls; seeds resampled).
// 'step'/'reject' only need the decision d_k <= d0 (cheaper).
// Et_r(z) = E(Q_r(z); L_r) the overlap energy after the deterministic quench Q_r at side L_r
// (L-BFGS, fixed iteration budget), B(z) = sum_k max(0, 1 - d(z, F_k)/d0)^2 the basin penalty
// (A = 0: unpenalised), d = trimmed D4+relabelling distance (ptcore_v1.trimDist).
// Within-replica move: z' = Q_r(move(z)); accept with min(1, exp(-(H_r(z') - H_r(z)))).
// Swap move (r, r+1): propose (z_r, z_{r+1}) -> (Q_r(phi z_{r+1}), Q_{r+1}(phi^{-1} z_r)); accept with
//     min(1, exp(-Delta)),  Delta = H_r(Q_r phi z_{r+1}) + H_{r+1}(Q_{r+1} phi^{-1} z_r) - H_r(z_r) - H_{r+1}(z_{r+1}).
// This is the replica-exchange detailed-balance rule for the product density prod_r exp(-H_r(z_r)) when
// the swap is the involution (z_r, z_s) -> (phi z_s, phi^{-1} z_r) (unit Jacobian); storing quenched
// images makes it exact only up to Q_r(phi Q_s(y)) = Q_r(phi y).  With raw energies (no quench) the
// rule reduces to  Delta = beta_r [E(phi z_s; L_r) - E(z_r; L_r)] + beta_s [E(phi^{-1} z_r; L_s) - E(z_s; L_s)].
// The sampler is a SEARCH HEURISTIC; no statistical or geometric conclusion is drawn from it.
//
// Retention (CONSTRUCTION_RULES_v2 section 1; no tolerance gate): retain() receives every polished
// configuration (SLP output, an actual 17-square configuration with its own float side), every replica
// state with L_r < U_float and Et <= E_RETAIN (safety net), and the negative-control records.
// Class APPARENT_IMPROVEMENT (-> FROZEN/) iff float side < U_float, whatever the residuals;
// class NEAR_THRESHOLD (-> NEAR_U/) iff side in [U_float, U_float + 1e-6] or some residual in (-1e-9, 0).
// Records are appended (never overwritten) with all digits (JS shortest round-trip repr).
const C = require('./ptcore_v2.js');
const S = require('./slp_v1.js');
const fs = require('fs'), path = require('path'), crypto = require('crypto');
const N = C.N;
const ALGO_VERSION = 'pt_runner_v4 (ptcore_v2, slp_v1)';
const U_FLOAT = 4.6755300936045509516; // parsed to the nearest double
const EPS_LOG = 1e-22;
const E_RETAIN = 1e-16;

function argv() {
  const a = {}; const v = process.argv.slice(2);
  for (let i = 0; i < v.length; i++) if (v[i].startsWith('--')) { const k = v[i].slice(2); const nx = v[i + 1]; if (nx === undefined || nx.startsWith('--')) a[k] = true; else { a[k] = nx; i++; } }
  return a;
}
function sha256File(p) { return crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex'); }
function zToList(z) { const o = []; for (let i = 0; i < N; i++) o.push([z[3 * i], z[3 * i + 1], z[3 * i + 2]]); return o; }
function listToZ(l) { const z = new Float64Array(3 * N); l.forEach((s, i) => { z[3 * i] = s[0]; z[3 * i + 1] = s[1]; z[3 * i + 2] = s[2]; }); return z; }
function scaleZ(z, k) { const y = Float64Array.from(z); for (let i = 0; i < N; i++) { y[3 * i] *= k; y[3 * i + 1] *= k; } return y; }

// ---------------------------------------------------------------- retention path
class Retention {
  constructor(root, tag) {
    this.frozenPath = path.join(root, 'FROZEN', tag + '.jsonl');
    this.nearPath = path.join(root, 'NEAR_U', tag + '.jsonl');
    fs.mkdirSync(path.dirname(this.frozenPath), { recursive: true });
    fs.mkdirSync(path.dirname(this.nearPath), { recursive: true });
    this.counts = { APPARENT_IMPROVEMENT: 0, NEAR_THRESHOLD: 0, examined: 0 };
  }
  classify(L, res) {
    if (L < U_FLOAT) return 'APPARENT_IMPROVEMENT';
    const nearRes = (res.minWall < 0 && res.minWall > -1e-9) || (res.minPair < 0 && res.minPair > -1e-9);
    if (L <= U_FLOAT + 1e-6 || nearRes) return 'NEAR_THRESHOLD';
    return null;
  }
  retain(rec) { // rec: {kind, L, z (Float64Array), res, E, provenance...}
    this.counts.examined++;
    const cls = this.classify(rec.L, rec.res);
    if (!cls) return null;
    this.counts[cls]++;
    const line = JSON.stringify({ class: cls, kind: rec.kind, L: rec.L, L_str: rec.L.toString(), L_minus_Ufloat: rec.L - U_FLOAT,
      min_wall_residual: rec.res.minWall, min_pair_residual: rec.res.minPair, worst_pair: rec.res.worstPair, E: rec.E,
      squares: zToList(rec.z).map(s => ({ x: s[0].toString(), y: s[1].toString(), theta: s[2].toString() })),
      provenance: rec.provenance, residual_convention: 'wall = min over squares of min(x-h, L-x-h, y-h, L-y-h), h=(|cos|+|sin|)/2 (= min over 68 vertices of the wall slack); pair = min over 136 pairs of max over the 4 edge normals of the separation gap; nonnegative = feasible (float)' }) + '\n';
    fs.appendFileSync(cls === 'APPARENT_IMPROVEMENT' ? this.frozenPath : this.nearPath, line);
    return cls;
  }
}

// ---------------------------------------------------------------- references for the basin penalty
function loadRefs(p) {
  const d = JSON.parse(fs.readFileSync(p, 'utf8'));
  return d.refs.map(r => { const z = listToZ(r.squares); return { id: r.id, L: r.L, F: C.normForm(z, r.L) }; });
}
function penaltyB(F, refs, d0, stats, mode) {
  if (!refs || !(d0 > 0)) return { B: 0, dmin: Infinity, id: null };
  if (mode === 'step' || mode === 'reject') {
    let B = 0, id = null;
    for (const r of refs) { if (stats) stats.penaltyDistEvals++; if (C.withinDist(F, r.F, d0)) { B++; if (!id) id = r.id; if (mode === 'reject') break; } }
    return { B, dmin: null, id };
  }
  let B = 0, dmin = Infinity, id = null;
  for (const r of refs) {
    const d = C.trimDist(F, r.F, d0);
    if (stats) stats.penaltyDistEvals++;
    if (d < d0) { const t = 1 - d / d0; B += t * t; }
    if (d < dmin) { dmin = d; id = r.id; }
  }
  return { B, dmin, id };
}

// ---------------------------------------------------------------- moves
const MOVES = ['thermal', 'jiggle', 'relocate', 'swapAngles', 'rotateCluster', 'angleResample', 'flipSign', 'swapNeighbours'];
function hOf(t) { return 0.5 * (Math.abs(Math.cos(t)) + Math.abs(Math.sin(t))); }
function nearest(z, q, k) {
  const d = [];
  for (let j = 0; j < N; j++) if (j !== q) d.push([Math.hypot(z[3 * j] - z[3 * q], z[3 * j + 1] - z[3 * q + 1]), j]);
  d.sort((a, b) => a[0] - b[0] || a[1] - b[1]);
  return d.slice(0, k).map(x => x[1]);
}
function applyMove(name, z, L, rng, P) {
  switch (name) {
    case 'thermal': { // raw Metropolis on E at temperature P.Traw (single-square moves)
      let acc = 0;
      for (let s = 0; s < P.thermalSteps; s++) {
        const q = rng.int(N);
        const e0 = C.energyOne(z, L, q);
        const ox = z[3 * q], oy = z[3 * q + 1], ot = z[3 * q + 2];
        z[3 * q] += P.sigPos * rng.normal(); z[3 * q + 1] += P.sigPos * rng.normal(); z[3 * q + 2] += P.sigAng * rng.normal();
        const e1 = C.energyOne(z, L, q);
        const de = e1 - e0; // pair terms counted once per changed pair; walls of q
        if (de <= 0 || rng.rand() < Math.exp(-de / P.Traw)) acc++;
        else { z[3 * q] = ox; z[3 * q + 1] = oy; z[3 * q + 2] = ot; }
      }
      return acc;
    }
    case 'jiggle': {
      const sg = Math.exp(Math.log(0.003) + rng.rand() * (Math.log(0.05) - Math.log(0.003)));
      for (let i = 0; i < N; i++) { z[3 * i] += sg * rng.normal(); z[3 * i + 1] += sg * rng.normal(); z[3 * i + 2] += sg * rng.normal(); }
      return 1;
    }
    case 'relocate': {
      let q;
      if (rng.rand() < 0.5) { let best = -1; q = 0; for (let i = 0; i < N; i++) { const e = C.energyOne(z, L, i); if (e > best) { best = e; q = i; } } }
      else q = rng.int(N);
      let bx = 0, by = 0, bt = 0, be = Infinity;
      for (let s = 0; s < P.relocateSamples; s++) {
        const t = (rng.rand() - 0.5) * Math.PI / 2; const h = hOf(t);
        const x = h + rng.rand() * (L - 2 * h), y = h + rng.rand() * (L - 2 * h);
        z[3 * q] = x; z[3 * q + 1] = y; z[3 * q + 2] = t;
        const e = C.energyOne(z, L, q);
        if (e < be) { be = e; bx = x; by = y; bt = t; }
      }
      z[3 * q] = bx; z[3 * q + 1] = by; z[3 * q + 2] = bt;
      return 1;
    }
    case 'swapAngles': {
      let i = rng.int(N), j = rng.int(N);
      for (let t = 0; t < 20 && (j === i || Math.abs(C.fold(z[3 * i + 2]) - C.fold(z[3 * j + 2])) < 0.05); t++) { i = rng.int(N); j = rng.int(N); }
      const a = z[3 * i + 2]; z[3 * i + 2] = z[3 * j + 2]; z[3 * j + 2] = a;
      return 1;
    }
    case 'rotateCluster': {
      const q = rng.int(N); const k = 2 + rng.int(4);
      const idx = [q].concat(nearest(z, q, k));
      let cx = 0, cy = 0; for (const i of idx) { cx += z[3 * i]; cy += z[3 * i + 1]; } cx /= idx.length; cy /= idx.length;
      const al = (rng.rand() < 0.5 ? -1 : 1) * (5 + rng.rand() * 85) * Math.PI / 180;
      const ca = Math.cos(al), sa = Math.sin(al);
      for (const i of idx) {
        const dx = z[3 * i] - cx, dy = z[3 * i + 1] - cy;
        z[3 * i] = cx + ca * dx - sa * dy; z[3 * i + 1] = cy + sa * dx + ca * dy; z[3 * i + 2] += al;
      }
      return 1;
    }
    case 'angleResample': {
      const k = 1 + rng.int(3);
      for (let s = 0; s < k; s++) { const q = rng.int(N); z[3 * q + 2] = (rng.rand() - 0.5) * Math.PI / 2; }
      return 1;
    }
    case 'flipSign': {
      const q = rng.int(N);
      const idx = rng.rand() < 0.5 ? [q] : [q].concat(nearest(z, q, 2 + rng.int(3)));
      for (const i of idx) z[3 * i + 2] = -z[3 * i + 2];
      return 1;
    }
    case 'swapNeighbours': {
      const q = rng.int(N); const nb = nearest(z, q, 4); const j = nb[rng.int(nb.length)];
      const x = z[3 * q], y = z[3 * q + 1]; z[3 * q] = z[3 * j]; z[3 * q + 1] = z[3 * j + 1]; z[3 * j] = x; z[3 * j + 1] = y;
      return 1;
    }
  }
  throw new Error('unknown move ' + name);
}
function pickMove(rng, weights) {
  let tot = 0; for (const m of MOVES) tot += weights[m] || 0;
  let u = rng.rand() * tot;
  for (const m of MOVES) { u -= weights[m] || 0; if (u < 0) return m; }
  return MOVES[MOVES.length - 1];
}

// ---------------------------------------------------------------- main
function main() {
  const a = argv();
  const here = __dirname;
  if (a['negative-control']) return negativeControl(a);
  const spec = JSON.parse(fs.readFileSync(a.spec, 'utf8'));
  const outDir = a.out; fs.mkdirSync(outDir, { recursive: true });
  const tag = spec.campaign_id + '_' + path.basename(outDir);
  const ret = new Retention(here, tag);
  const R = spec.ladder.length;
  const Ls = spec.ladder, Ts = spec.temps, Traws = spec.rawTemps;
  const pen = spec.penalty || { A: 0 };
  const refs = pen.A > 0 || (spec.seedPenalty && spec.seedPenalty.on) || spec.labelRefs ? loadRefs(path.join(here, spec.refsPath || 'refs/refs_v1.json')) : null;
  const e1 = JSON.parse(fs.readFileSync(path.join(here, 'refs', 'E1_float.json'), 'utf8'));
  const FE1 = C.normForm(listToZ(e1.squares.map(s => [s.x, s.y, s.theta])), e1.L);
  const stats = { quenches: 0, evals: 0, penaltyDistEvals: 0 };
  const statePath = path.join(outDir, 'state.json');
  const tracePath = path.join(outDir, 'trace.jsonl'), polishPath = path.join(outDir, 'polish.jsonl');
  let rng, reps, sweep0 = 0, counters, bestE, bestZ, polishLog, polishBudgetUsed;
  const provenance = { algo: ALGO_VERSION, campaign: spec.campaign_id, proc: path.basename(outDir), seed: spec.seed,
    files: Object.fromEntries(['ptcore_v2.js', 'slp_v1.js', 'pt_runner_v4.js'].map(f => [f, sha256File(path.join(here, f))])),
    node: process.version, source_commit: spec.source_commit };
  const evalState = (z, r) => { // quenched energy and penalty
    const E = C.quench(z, Ls[r], spec.qIter, stats);
    const F = C.normForm(z, Ls[r]);
    const pb = pen.A > 0 ? penaltyB(F, refs, pen.d0, stats, pen.mode) : { B: 0 };
    const Hc = spec.energyMode === 'log' ? Math.log(E + (spec.epsLog ? spec.epsLog[r] : EPS_LOG)) / Ts[r] : E / Ts[r];
    if (pen.mode === 'reject') return { E, B: pb.B, H: pb.B > 0 ? Infinity : Hc, nearRef: pb.id };
    return { E, B: pb.B, H: Hc + (pen.A || 0) * pb.B, nearRef: pb.id };
  };
  if (a.resume && (fs.existsSync(statePath) || fs.existsSync(statePath + '.tmp'))) {
    let st = fs.existsSync(statePath) ? JSON.parse(fs.readFileSync(statePath, 'utf8')) : null;
    if (fs.existsSync(statePath + '.tmp')) { try { const t2 = JSON.parse(fs.readFileSync(statePath + '.tmp', 'utf8')); if (!st || t2.sweep > st.sweep) st = t2; } catch (e) { /* incomplete tmp */ } }
    rng = new C.RNG(0); rng.setState(st.rng);
    reps = st.reps.map(x => ({ z: listToZ(x.z), E: x.E, B: x.B, H: x.H }));
    sweep0 = st.sweep; counters = st.counters; bestE = st.bestE; bestZ = st.bestZ.map(listToZ);
    polishLog = st.polishLog.map(p => ({ F: C.normForm(listToZ(p.z), p.L), Fo: p.zo ? C.normForm(listToZ(p.zo), p.Lo) : null, z: p.z, L: p.L, zo: p.zo, Lo: p.Lo })); polishBudgetUsed = st.polishBudgetUsed;
    Object.assign(stats, st.stats);
  } else {
    rng = new C.RNG(spec.seed);
    counters = { moves: {}, acc: {}, swapsTried: new Array(R - 1).fill(0), swapsAcc: new Array(R - 1).fill(0), polishes: 0, polishSkippedDedup: 0, polishSkippedBudget: 0, seedRejects: 0, retainedStates: 0 };
    for (const m of MOVES) { counters.moves[m] = new Array(R).fill(0); counters.acc[m] = new Array(R).fill(0); }
    reps = [];
    for (let r = 0; r < R; r++) { // random seeds: uniform centres, uniform signed angles, quenched at L_r
      let st = null;
      for (let t = 0; t < (spec.seedPenalty && spec.seedPenalty.on ? spec.seedPenalty.maxTries : 1); t++) {
        const z = new Float64Array(3 * N);
        for (let i = 0; i < N; i++) { const th = (rng.rand() - 0.5) * Math.PI / 2; const h = hOf(th); z[3 * i] = h + rng.rand() * (Ls[r] - 2 * h); z[3 * i + 1] = h + rng.rand() * (Ls[r] - 2 * h); z[3 * i + 2] = th; }
        const ev = evalState(z, r);
        st = { z, E: ev.E, B: ev.B, H: ev.H };
        if (!(spec.seedPenalty && spec.seedPenalty.on)) break;
        const pb = penaltyB(C.normForm(z, Ls[r]), refs, spec.seedPenalty.d0, stats, spec.seedPenalty.mode || pen.mode);
        if (pb.B === 0) break;
        counters.seedRejects++;
      }
      reps.push(st);
    }
    bestE = reps.map(x => x.E); bestZ = reps.map(x => Float64Array.from(x.z));
    polishLog = []; polishBudgetUsed = new Array(R).fill(0);
  }
  const t0 = Date.now();
  const doPolish = (z, r, E, why, sweep) => {
    const F = C.normForm(z, Ls[r]);
    for (const p of polishLog.slice(-spec.polish.dedupWindow)) {
      if (C.trimDist(F, p.F, spec.polish.dedupRadius) <= spec.polish.dedupRadius) { counters.polishSkippedDedup++; return; }
      if (p.Fo && C.trimDist(F, p.Fo, spec.polish.dedupRadiusOut) <= spec.polish.dedupRadiusOut) { counters.polishSkippedDedupOut = (counters.polishSkippedDedupOut || 0) + 1; return; }
    }
    if (polishBudgetUsed[r] >= spec.polish.budgetPerReplica) { counters.polishSkippedBudget++; return; }
    polishBudgetUsed[r]++; counters.polishes++;
    const plEntry = { F, z: zToList(z), L: Ls[r] }; polishLog.push(plEntry);
    // polish input: quenched state at L_r; if infeasible (L_r < U or E > 0) dilate first to float feasibility
    let zin = Float64Array.from(z), Lin = Ls[r];
    const res0 = C.residuals(zin, Lin);
    const k0 = C.dilationFactor(res0, 1e-12);
    if (k0 > 1) { const d = C.dilate(zin, Lin, k0 * (1 + 1e-15)); zin = d.z; Lin = d.L; }
    const q = S.slp(zin, Lin, spec.polish.slp || {});
    const Fo = C.normForm(q.z, q.L); plEntry.Fo = Fo; plEntry.zo = zToList(q.z); plEntry.Lo = q.L;
    let lab = null;
    if (refs) { let best = Infinity, id = null; for (const rf of refs) { const d = C.trimDist(Fo, rf.F, best); if (d < best) { best = d; id = rf.id; } } lab = { nearest_ref: id, dist: best }; }
    const rec = { sweep, replica: r, L_r: Ls[r], why, E_in: E, L_in_repaired: Lin, L_out: q.L, L_out_str: q.L.toString(), L_minus_Ufloat: q.L - U_FLOAT,
      min_wall: q.res.minWall, min_pair: q.res.minPair, slp_iters: q.iters, slp_accepted: q.accepted, slp_lpFail: q.lpFail,
      dist_E1_posthoc: C.trimDist(Fo, FE1, Infinity), label: lab, z_in: zToList(z), z_out: zToList(q.z) };
    const cls = ret.retain({ kind: 'polish_output(slp_v1)', L: q.L, z: q.z, res: q.res, E: C.energy(q.z, q.L, 0, null, null),
      provenance: Object.assign({ sweep, replica: r, L_r: Ls[r], why }, provenance) });
    rec.retention_class = cls;
    fs.appendFileSync(polishPath, JSON.stringify(rec) + '\n');
  };
  const checkState = (r, sweep, why) => {
    const x = reps[r];
    if (Ls[r] < U_FLOAT && x.E <= E_RETAIN) { counters.retainedStates++; ret.retain({ kind: 'replica_state', L: Ls[r], z: x.z, res: C.residuals(x.z, Ls[r]), E: x.E, provenance: Object.assign({ sweep, replica: r, why }, provenance) }); }
    if (x.E < bestE[r]) {
      const rec = x.E < 0.98 * bestE[r];
      bestE[r] = x.E; bestZ[r] = Float64Array.from(x.z);
      if (Ls[r] <= spec.polish.Lmax && Ls[r] < U_FLOAT && rec && sweep >= spec.polish.recordWarmup) doPolish(x.z, r, x.E, 'record_low', sweep);
    }
    if (Ls[r] <= spec.polish.Lmax && x.E <= spec.polish.eFeas) doPolish(x.z, r, x.E, 'feasible_at_Lr', sweep);
  };
  let sweep = sweep0, reason = 'sweep_budget';
  for (; sweep < spec.sweeps; sweep++) {
    // within-replica basin-hopping Metropolis
    for (let r = 0; r < R; r++) {
      for (let s = 0; s < spec.movesPerSweep; s++) {
        const mv = pickMove(rng, spec.moveWeights);
        const z = Float64Array.from(reps[r].z);
        applyMove(mv, z, Ls[r], rng, { Traw: Traws[r], thermalSteps: spec.thermalSteps, sigPos: spec.sigPos, sigAng: spec.sigAng, relocateSamples: spec.relocateSamples });
        const ev = evalState(z, r);
        counters.moves[mv][r]++;
        const dH = ev.H - reps[r].H;
        if (ev.H === Infinity) counters.penaltyRejections = (counters.penaltyRejections || 0) + 1;
        if (dH <= 0 || rng.rand() < Math.exp(-dH)) { reps[r] = { z, E: ev.E, B: ev.B, H: ev.H }; counters.acc[mv][r]++; checkState(r, sweep, 'move:' + mv); }
      }
    }
    // replica exchange between neighbours (alternating parity)
    if ((sweep + 1) % spec.swapEvery === 0) {
      const par = ((sweep + 1) / spec.swapEvery) % 2;
      for (let r = par; r + 1 < R; r += 2) {
        const s = r + 1;
        const ys = scaleZ(reps[s].z, Ls[r] / Ls[s]); const evs = evalState(ys, r);
        const yr = scaleZ(reps[r].z, Ls[s] / Ls[r]); const evr = evalState(yr, s);
        const D = evs.H + evr.H - reps[r].H - reps[s].H;
        counters.swapsTried[r]++;
        if (evs.H === Infinity || evr.H === Infinity) counters.swapPenaltyRejections = (counters.swapPenaltyRejections || 0) + 1;
        if (D <= 0 || rng.rand() < Math.exp(-D)) {
          reps[r] = { z: ys, E: evs.E, B: evs.B, H: evs.H }; reps[s] = { z: yr, E: evr.E, B: evr.B, H: evr.H };
          counters.swapsAcc[r]++;
          checkState(r, sweep, 'swap'); checkState(s, sweep, 'swap');
        }
      }
    }
    if ((sweep + 1) % spec.logEvery === 0 || sweep + 1 === spec.sweeps) {
      fs.appendFileSync(tracePath, JSON.stringify({ sweep: sweep + 1, wall_s: (Date.now() - t0) / 1000, E: reps.map(x => x.E), B: reps.map(x => x.B), bestE,
        swapRate: counters.swapsTried.map((t, i) => t ? counters.swapsAcc[i] / t : null), polishes: counters.polishes, quenches: stats.quenches, retained: ret.counts }) + '\n');
    }
    if ((sweep + 1) % spec.checkpointEvery === 0) saveState(sweep + 1);
    if (a.maxSweepsThisRun && sweep + 1 - sweep0 >= +a.maxSweepsThisRun) { sweep++; reason = 'maxSweepsThisRun (resumable)'; break; }
  }
  function saveState(sw) {
    const st = { sweep: sw, rng: rng.getState(), reps: reps.map(x => ({ z: zToList(x.z), E: x.E, B: x.B, H: x.H })), counters, bestE, bestZ: bestZ.map(zToList),
      polishLog: polishLog.map(p => ({ z: p.z, L: p.L, zo: p.zo, Lo: p.Lo })), polishBudgetUsed, stats };
    fs.writeFileSync(statePath + '.tmp', JSON.stringify(st));
    // Windows: renameSync can fail with EPERM while another process (scanner/indexer) holds the target;
    // retry with back-off, then fall back to a direct write (the .tmp copy stays complete either way).
    for (let t = 0; ; t++) {
      try { fs.renameSync(statePath + '.tmp', statePath); break; }
      catch (e) {
        if (t >= 30) { fs.writeFileSync(statePath, JSON.stringify(st)); counters.checkpointRenameFallbacks = (counters.checkpointRenameFallbacks || 0) + 1; break; }
        Atomics.wait(new Int32Array(new SharedArrayBuffer(4)), 0, 0, 100 + 50 * t);
      }
    }
  }
  // end of batch: polish final and best states of every replica with L_r <= Lmax
  if (reason === 'sweep_budget') {
    for (let r = 0; r < R; r++) if (Ls[r] <= spec.polish.Lmax) {
      polishBudgetUsed[r] = Math.min(polishBudgetUsed[r], spec.polish.budgetPerReplica - 2);
      doPolish(reps[r].z, r, reps[r].E, 'end_final_state', sweep);
      doPolish(bestZ[r], r, bestE[r], 'end_best_state', sweep);
    }
  }
  const fin = { campaign_id: spec.campaign_id, proc: path.basename(outDir), algo: ALGO_VERSION, provenance, sweeps_done: sweep, termination_reason: reason,
    wall_seconds_this_run: (Date.now() - t0) / 1000, stats, counters, retention_counts: ret.counts, bestE, finalE: reps.map(x => x.E),
    rng_state_final: rng.getState(), final_states: reps.map(x => zToList(x.z)), best_states: bestZ.map(zToList) };
  fs.writeFileSync(path.join(outDir, 'final.json'), JSON.stringify(fin) + '\n');
  saveState(sweep);
  console.log(JSON.stringify({ done: spec.campaign_id, proc: path.basename(outDir), sweeps: sweep, reason, wall_s: fin.wall_seconds_this_run, polishes: counters.polishes, retained: ret.counts, bestE }));
}

// ---------------------------------------------------------------- negative control of the retention path
function negativeControl(a) {
  const here = __dirname;
  const ret = new Retention(here, 'NEGATIVE_CONTROL_' + ALGO_VERSION.split(' ')[0]);
  const e1 = JSON.parse(fs.readFileSync(path.join(here, 'refs', 'E1_float.json'), 'utf8'));
  const z = listToZ(e1.squares.map(s => [s.x, s.y, s.theta]));
  const out = [];
  for (const [label, L] of [['synthetic U-1e-12', U_FLOAT - 1e-12], ['synthetic U+5e-7', U_FLOAT + 5e-7], ['synthetic U+2e-6 (must NOT be retained unless residual in (-1e-9,0))', U_FLOAT + 2e-6]]) {
    const zz = scaleZ(z, L / e1.L);
    const res = C.residuals(zz, L);
    const cls = ret.retain({ kind: 'NEGATIVE_CONTROL ' + label, L, z: zz, res, E: C.energy(zz, L, 0, null, null), provenance: { algo: ALGO_VERSION, synthetic: true } });
    out.push({ label, L: L.toString(), L_minus_Ufloat: L - U_FLOAT, minWall: res.minWall, minPair: res.minPair, class: cls });
  }
  // classification unit cases (synthetic residual objects; exercise the residual rule)
  out.push({ classify_cases: [
    ['L=4.70, pair residual -5e-10', ret.classify(4.70, { minWall: 0, minPair: -5e-10 })],
    ['L=4.70, wall residual -1e-12', ret.classify(4.70, { minWall: -1e-12, minPair: 0 })],
    ['L=4.70, pair residual -2e-9', ret.classify(4.70, { minWall: 0, minPair: -2e-9 })],
    ['L=4.70, residuals 0', ret.classify(4.70, { minWall: 0, minPair: 0 })],
    ['L=U_float, residuals 0', ret.classify(U_FLOAT, { minWall: 0, minPair: 0 })],
    ['L=4.60, residual -0.3', ret.classify(4.60, { minWall: -0.3, minPair: -0.3 })]] });
  out.push({ counts: ret.counts, frozen_file: path.relative(here, ret.frozenPath), near_file: path.relative(here, ret.nearPath) });
  console.log(JSON.stringify(out, null, 1));
}

main();
