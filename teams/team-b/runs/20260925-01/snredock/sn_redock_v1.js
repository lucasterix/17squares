'use strict';
// SN-REDOCK rigid-group engine, version sn_redock_v1. DISCOVERY (floating point only; nothing here is a certificate).
//
// Calls the UNCHANGED kernel inputs/core_v1.js (pinned copy of e51c611d:teams/team-b/runs/20260924-04/cons-obst/lib/core_v1.js,
// sha256 d517369f6d942c49c463112546a7c7ae279628c89e3a3fd84d8a8171eb4257ce, verified at load time) for the energy and the PRNG.
// The L-BFGS below is a generic re-implementation (with attribution) of the core_v1 / cons-free L-BFGS logic for an
// arbitrary parameter vector; core_v1.js itself is not modified.
//
// RIGID PARAMETRIZATION (the groups are a fixed parametrization of the initial pieces; M4: they are NOT invariants).
//   Piece file (make_pieces_v1.py): group q has reference centroid g_q, member squares i with offsets o_i = c_i - g_q and
//   frame angles theta_i (all doubles derived from the exact E1V data).
//   Parameters per group: continuous (X_q, Y_q, phi_q) and a discrete D4 element d_q in 0..7 with r = d & 3 (rotation by
//   r*pi/2) and f = d >> 2 (reflection y -> -y in the group frame, applied first).  M(d) = Rot(r pi/2) diag(1, (-1)^f).
//   Expansion (exact formula; in doubles M(d) o is exact because it only swaps/negates coordinates):
//     centre_i = (X_q, Y_q) + Rot(phi_q) M(d_q) o_i
//     theta_i' = phi_q + s_q theta_i,   s_q = (-1)^f.
//   Justification of theta': A = Rot(phi) Rot(r pi/2) Refl^f maps the square c + R(theta) Q (Q = [-1/2,1/2]^2) to
//   A c + Rot(phi + r pi/2 + s theta) Q because Refl R(theta) = R(-theta) Refl and Refl Q = Q; since Rot(pi/2) Q = Q the
//   term r pi/2 does not change the square, so theta' = phi + s theta describes the identical set.  Internal geometry
//   (all relative centre positions and relative frames of one group) is transformed by one isometry A; reflections
//   (f = 1) are orientation-reversing isometries and preserve all distances and all separating gaps.
//   Redundancy: (phi, r, f) and (phi + r pi/2, 0, f) give the SAME expanded squares; so do all 8 elements for a
//   singleton group.  Duplicates are therefore never counted from parameters, only from expanded poses
//   (sn_classify_v1.same_packing / same_start).
// ENERGY: E_rigid(p, d; L) := core_v1 energy(z(p, d), L), z = expanded 17-square poses (x, y, theta) in label order.
//   E = sum of squared SAT penetrations + squared wall violations; E = 0 iff the double-evaluated configuration has no
//   overlap and no wall violation.  Gradient: chain rule of core_v1's 3N gradient through the expansion
//   (dE/dX = sum g_x, dE/dY = sum g_y, dE/dphi = sum (-ry g_x + rx g_y + g_theta), (rx, ry) = Rot(phi) M(d) o).
//   A zero energy is only the ENGINE flag 'rigid zero overlap'; success additionally needs exact admission
//   (sn_admit_v1.py).  A negative or small residual is never success.
//
// usage:
//   node sn_redock_v1.js start JOB.json OUT.json      one start (JOB: see runStart), record written atomically
//   node sn_redock_v1.js expand PARAMS.json OUT.json  expansion + energy for controls (no search)
//   node sn_redock_v1.js version

const fs = require('fs');
const path = require('path');
const crypto = require('crypto');

const VERSION = 'sn_redock_v1';
const HERE = __dirname;
const CORE_PATH = path.join(HERE, 'inputs', 'core_v1.js');
const CORE_SHA = 'd517369f6d942c49c463112546a7c7ae279628c89e3a3fd84d8a8171eb4257ce';
const sha256Bytes = (b) => crypto.createHash('sha256').update(b).digest('hex');
const sha256File = (p) => sha256Bytes(fs.readFileSync(p));
const CORE_SHA_LOAD = sha256File(CORE_PATH);
if (CORE_SHA_LOAD !== CORE_SHA) throw new Error('core_v1.js sha256 mismatch: ' + CORE_SHA_LOAD);
const core = require(CORE_PATH);
const ENGINE_SHA = sha256File(__filename);

// Preregistered engine constants (fixed; never tuned on outcomes).
const P1_ROT = 0.05, P1_TRANS = 0.05;          // proposal: rotation U[-0.05,0.05] rad, translation U[-0.05,0.05]^2
const KICK_LOG10_LO = -4, KICK_LOG10_HI = -1;   // basin-hopping kick scale 10^U[-4,-1]
const MOVE_KICK = 0.5, MOVE_FLIP = 0.7, MOVE_SWAP = 0.85; // cumulative: kick 0.5, flip 0.2, exchange 0.15, re-seat 0.15
const P_ACCEPT_WORSE = 0.05;

function f17(v) { return v.toPrecision(17); }
function hexBits(v) { const b = Buffer.alloc(8); b.writeDoubleBE(v); return b.toString('hex'); }

function loadPieces(p) {
  const raw = fs.readFileSync(p);
  const d = JSON.parse(raw.toString('utf8'));
  const groups = d.groups.map((g) => ({
    members: g.members.slice(), gx: parseFloat(g.gx_f), gy: parseFloat(g.gy_f),
    sq: g.squares.map((s) => ({ label: s.label, ox: parseFloat(s.ox_f), oy: parseFloat(s.oy_f), th: parseFloat(s.theta_f) })),
  }));
  const seen = new Array(d.n).fill(0);
  for (const g of groups) for (const s of g.sq) { if (!(s.label >= 0 && s.label < d.n)) throw new Error('bad label'); seen[s.label]++; }
  if (seen.some((c) => c !== 1)) throw new Error('every label must occur in exactly one group');
  return { N: d.n, groups, sha256: sha256Bytes(raw), file: p };
}

function makeRigid(pieces, L) {
  const N = pieces.N, G = pieces.groups.length;
  const kern = core.makeKernel(N);
  const z = new Float64Array(3 * N), g3 = new Float64Array(3 * N);
  const RX = new Float64Array(N), RY = new Float64Array(N);
  let evals = 0;
  function expand(p, d, zout) {
    for (let q = 0; q < G; q++) {
      const X = p[3 * q], Y = p[3 * q + 1], phi = p[3 * q + 2];
      const c = Math.cos(phi), s = Math.sin(phi);
      const r = d[q] & 3, f = (d[q] >> 2) & 1, sg = f ? -1 : 1;
      for (const sq of pieces.groups[q].sq) {
        let ox = sq.ox, oy = f ? -sq.oy : sq.oy;
        for (let t = 0; t < r; t++) { const tmp = ox; ox = -oy; oy = tmp; }
        const rx = c * ox - s * oy, ry = s * ox + c * oy;
        const i = sq.label;
        RX[i] = rx; RY[i] = ry;
        zout[3 * i] = X + rx; zout[3 * i + 1] = Y + ry; zout[3 * i + 2] = phi + sg * sq.th;
      }
    }
    return zout;
  }
  // rigid energy = core_v1 energy on the expanded poses (the SAME call, same arguments)
  function energy(p, d, grad) {
    expand(p, d, z);
    const E = kern.energy(z, L, grad ? g3 : null);
    evals++;
    if (grad) {
      for (let q = 0; q < G; q++) {
        let gX = 0, gY = 0, gP = 0;
        for (const sq of pieces.groups[q].sq) {
          const i = sq.label;
          gX += g3[3 * i]; gY += g3[3 * i + 1];
          gP += g3[3 * i] * (-RY[i]) + g3[3 * i + 1] * RX[i] + g3[3 * i + 2];
        }
        grad[3 * q] = gX; grad[3 * q + 1] = gY; grad[3 * q + 2] = gP;
      }
    }
    return E;
  }
  return { N, G, L, kern, expand, energy, evals: () => evals, z };
}

// Generic L-BFGS (re-implementation of the core_v1 / cons-free logic: memory 8, Armijo backtracking 40 halvings,
// first step scaled to length <= 0.05, stall stop after 30 relative decreases < 1e-10), with Etol = 0 and a hard
// evaluation budget: no energy evaluation is made once the start's budget is exhausted.
function lbfgs(n, f, x, maxIter, budget) {
  const M = 8;
  const Sm = [], Ym = [], RHO = new Float64Array(M), ALPHA = new Float64Array(M);
  for (let k = 0; k < M; k++) { Sm.push(new Float64Array(n)); Ym.push(new Float64Array(n)); }
  const G = new Float64Array(n), G2 = new Float64Array(n), D = new Float64Array(n), X2 = new Float64Array(n);
  if (budget.left() <= 0) return { E: NaN, iter: 0, stop: 'max_evals' };
  let E = f(x, G);
  let mcount = 0, mhead = 0, iter = 0, stall = 0, stop = 'max_iter';
  while (true) {
    if (!(E > 0)) { stop = 'zero'; break; }
    if (iter >= maxIter) { stop = 'max_iter'; break; }
    if (budget.left() <= 0) { stop = 'max_evals'; break; }
    iter++;
    for (let k = 0; k < n; k++) D[k] = -G[k];
    let idx = mhead;
    for (let t = 0; t < mcount; t++) {
      idx = (idx - 1 + M) % M;
      let a = 0; const s = Sm[idx]; for (let k = 0; k < n; k++) a += s[k] * D[k];
      a *= RHO[idx]; ALPHA[idx] = a; const y = Ym[idx]; for (let k = 0; k < n; k++) D[k] -= a * y[k];
    }
    if (mcount > 0) {
      const last = (mhead - 1 + M) % M; let sy = 0, yy = 0;
      for (let k = 0; k < n; k++) { sy += Sm[last][k] * Ym[last][k]; yy += Ym[last][k] * Ym[last][k]; }
      const gam = sy / yy; for (let k = 0; k < n; k++) D[k] *= gam;
    } else {
      let gn = 0; for (let k = 0; k < n; k++) gn += G[k] * G[k]; gn = Math.sqrt(gn);
      const sc = Math.min(1, 0.05 / (gn + 1e-300)); for (let k = 0; k < n; k++) D[k] *= sc;
    }
    for (let t = 0; t < mcount; t++) {
      const y = Ym[idx]; let b = 0; for (let k = 0; k < n; k++) b += y[k] * D[k]; b *= RHO[idx];
      const s = Sm[idx]; const a = ALPHA[idx]; for (let k = 0; k < n; k++) D[k] += (a - b) * s[k];
      idx = (idx + 1) % M;
    }
    let gd = 0; for (let k = 0; k < n; k++) gd += G[k] * D[k];
    if (!(gd < 0)) {
      mcount = 0; let gn = 0; for (let k = 0; k < n; k++) gn += G[k] * G[k]; gn = Math.sqrt(gn);
      const sc = Math.min(1, 0.05 / (gn + 1e-300)); gd = 0;
      for (let k = 0; k < n; k++) { D[k] = -G[k] * sc; gd += G[k] * D[k]; }
      if (!(gd < 0)) { stop = 'no_descent'; break; }
    }
    let step = 1, En = 0, ok = false, out = false;
    for (let ls = 0; ls < 40; ls++) {
      if (budget.left() <= 0) { out = true; break; }
      for (let k = 0; k < n; k++) X2[k] = x[k] + step * D[k];
      En = f(X2, G2);
      if (En <= E + 1e-4 * step * gd) { ok = true; break; }
      step *= 0.5;
    }
    if (out) { stop = 'max_evals'; break; }
    if (!ok) { if (mcount === 0) { stop = 'line_search'; break; } mcount = 0; continue; }
    for (let k = 0; k < n; k++) { Sm[mhead][k] = X2[k] - x[k]; Ym[mhead][k] = G2[k] - G[k]; }
    let sy = 0; for (let k = 0; k < n; k++) sy += Sm[mhead][k] * Ym[mhead][k];
    if (sy > 1e-300) { RHO[mhead] = 1 / sy; mhead = (mhead + 1) % M; if (mcount < M) mcount++; }
    const rel = (E - En) / (E + 1e-300);
    x.set(X2); G.set(G2);
    if (rel < 1e-10) { stall++; if (stall > 30) { E = En; stop = 'stall'; break; } } else stall = 0;
    E = En;
  }
  return { E, iter, stop };
}

function initialState(job, pieces, rng, G) {
  const p = new Float64Array(3 * G), d = new Int32Array(G);
  const L = parseFloat(job.L);
  if (job.arm === 'P1') {
    for (let q = 0; q < G; q++) {
      const g = pieces.groups[q];
      const dphi = rng.range(-P1_ROT, P1_ROT), dx = rng.range(-P1_TRANS, P1_TRANS), dy = rng.range(-P1_TRANS, P1_TRANS);
      p[3 * q] = g.gx + dx; p[3 * q + 1] = g.gy + dy; p[3 * q + 2] = dphi; d[q] = 0;
    }
  } else if (job.arm === 'P2') {
    for (let q = 0; q < G; q++) {
      p[3 * q] = rng.range(0, L); p[3 * q + 1] = rng.range(0, L); p[3 * q + 2] = rng.range(0, Math.PI / 2); d[q] = rng.int(8);
    }
  } else if (job.arm === 'identity') {
    for (let q = 0; q < G; q++) { const g = pieces.groups[q]; p[3 * q] = g.gx; p[3 * q + 1] = g.gy; p[3 * q + 2] = 0; d[q] = 0; }
  } else if (job.arm === 'given') {
    if (job.init.p.length !== 3 * G || job.init.d.length !== G) throw new Error('given init has wrong size');
    for (let k = 0; k < 3 * G; k++) p[k] = parseFloat(job.init.p[k]);
    for (let q = 0; q < G; q++) { d[q] = job.init.d[q] | 0; if (d[q] < 0 || d[q] > 7) throw new Error('bad D4 element'); }
  } else throw new Error('unknown arm ' + job.arm);
  return { p, d };
}

function posesOut(z, N) {
  const out = [];
  for (let i = 0; i < N; i++) out.push([f17(z[3 * i]), f17(z[3 * i + 1]), f17(z[3 * i + 2])]);
  return out;
}

function geometry(R, p, d) {
  const z = R.expand(p, d, new Float64Array(3 * R.N));
  const res = R.kern.residuals(z, R.L);
  let minx = Infinity, maxx = -Infinity, miny = Infinity, maxy = -Infinity;
  for (let i = 0; i < R.N; i++) {
    const c = Math.cos(z[3 * i + 2]), s = Math.sin(z[3 * i + 2]);
    for (const [a, b] of core.CORNERS) {
      const vx = z[3 * i] + c * a - s * b, vy = z[3 * i + 1] + s * a + c * b;
      if (vx < minx) minx = vx; if (vx > maxx) maxx = vx; if (vy < miny) miny = vy; if (vy > maxy) maxy = vy;
    }
  }
  return { z, residual_wall: res.wall, residual_pair: res.pair, worst_pair: res.worstPair,
    tight_side: Math.max(maxx - minx, maxy - miny), bbox: [minx, miny, maxx, maxy] };
}

function runStart(job) {
  const t0 = process.cpuUsage(), w0 = process.hrtime.bigint();
  const pieces = loadPieces(path.resolve(HERE, job.pieces));
  if (job.pieces_sha256 && pieces.sha256 !== job.pieces_sha256) throw new Error('pieces sha256 mismatch');
  const L = parseFloat(job.L);
  const R = makeRigid(pieces, L);
  const G = R.G, n = 3 * G;
  const caps = job.caps;
  const rng = core.makeRng(job.seedA, job.seedB);
  const init = initialState(job, pieces, rng, G);
  const initZ = R.expand(init.p, init.d, new Float64Array(3 * R.N));
  const budget = { left: () => caps.max_evals - R.evals() };
  let nlocal = 0;
  const trace = [];
  function localMin(p, d) {
    nlocal++;
    const f = (x, g) => R.energy(x, d, g);
    return lbfgs(n, f, p, caps.max_local_iter, budget);
  }
  let cur = { p: Float64Array.from(init.p), d: Int32Array.from(init.d), E: Infinity };
  const r0 = localMin(cur.p, cur.d);
  cur.E = r0.E;
  let best = { p: Float64Array.from(cur.p), d: Int32Array.from(cur.d), E: cur.E, step: 0 };
  trace.push({ step: 0, E: f17(cur.E), move: 'initial', local_stop: r0.stop, evals: R.evals() });
  let steps = 0;
  while (best.E > 0 && steps < caps.max_steps && budget.left() > 0) {
    steps++;
    const np = Float64Array.from(cur.p), nd = Int32Array.from(cur.d);
    const u = rng.u();
    const q = rng.int(G);
    let move;
    if (u < MOVE_KICK) {
      const sc = Math.pow(10, rng.range(KICK_LOG10_LO, KICK_LOG10_HI));
      np[3 * q + 2] += sc * rng.range(-1, 1); np[3 * q] += sc * rng.range(-1, 1); np[3 * q + 1] += sc * rng.range(-1, 1);
      move = 'kick';
    } else if (u < MOVE_FLIP) {
      nd[q] = rng.int(4) | ((nd[q] & 4) ^ 4);
      move = 'flip';
    } else if (u < MOVE_SWAP) {
      let q2 = rng.int(G - 1); if (q2 >= q) q2++;
      const tx = np[3 * q], ty = np[3 * q + 1];
      np[3 * q] = np[3 * q2]; np[3 * q + 1] = np[3 * q2 + 1]; np[3 * q2] = tx; np[3 * q2 + 1] = ty;
      move = 'exchange';
    } else {
      np[3 * q] = rng.range(0.5, L - 0.5); np[3 * q + 1] = rng.range(0.5, L - 0.5); np[3 * q + 2] = rng.range(0, Math.PI / 2);
      move = 'reseat';
    }
    const r = localMin(np, nd);
    if (Number.isNaN(r.E)) break; // budget exhausted before any evaluation of this proposal
    if (r.E < cur.E || rng.u() < P_ACCEPT_WORSE) cur = { p: np, d: nd, E: r.E };
    if (r.E < best.E) {
      best = { p: Float64Array.from(np), d: Int32Array.from(nd), E: r.E, step: steps };
      trace.push({ step: steps, E: f17(r.E), move, local_stop: r.stop, evals: R.evals() });
    }
  }
  const stop = best.E === 0 ? 'zero_overlap' : (budget.left() <= 0 ? 'max_evals' : (steps >= caps.max_steps ? 'max_steps' : 'other'));
  const geo = geometry(R, best.p, best.d);
  // independent recomputation with a FRESH core_v1 kernel instance, no gradient: must be bit-identical
  const kFresh = core.makeKernel(R.N);
  const Echeck = kFresh.energy(Float64Array.from(geo.z), L, null);
  const recheck_bit_equal = Object.is(Echeck, best.E);
  const cpu = process.cpuUsage(t0);
  const wall_ms = Number(process.hrtime.bigint() - w0) / 1e6;
  const poses = posesOut(geo.z, R.N);
  return {
    schema: 'sn_redock_record_v1', engine: 'sn_redock_v1.js', version: VERSION, engine_sha256: ENGINE_SHA,
    core_sha256_at_load: CORE_SHA_LOAD, core_sha256_at_end: sha256File(CORE_PATH), node: process.version,
    job,
    pieces_sha256: pieces.sha256,
    initial: { params: Array.from(init.p, f17), d: Array.from(init.d), expanded: posesOut(initZ, R.N) },
    best: {
      params: Array.from(best.p, f17), d: Array.from(best.d), E: f17(best.E), E_hex: hexBits(best.E), E_is_zero: best.E === 0,
      found_at_step: best.step, E_fresh_kernel_hex: hexBits(Echeck), fresh_kernel_bit_equal: recheck_bit_equal,
      residual_wall: f17(geo.residual_wall), residual_pair: f17(geo.residual_pair), worst_pair: geo.worst_pair,
      tight_side: f17(geo.tight_side), bbox: geo.bbox.map(f17), expanded: poses,
    },
    rigid_zero_overlap: best.E === 0 && recheck_bit_equal,
    config_for_admission: { L: job.L, squares: poses.map(([x, y, t]) => ({ x, y, theta: t })) },
    evals: R.evals(), steps, local_minimizations: nlocal, stop_reason: stop, trace,
    cpu_us: cpu.user + cpu.system, wall_ms,
  };
}

function writeAtomic(p, obj) {
  const tmp = p + '.tmp';
  fs.writeFileSync(tmp, JSON.stringify(obj, null, 1) + '\n');
  fs.renameSync(tmp, p);
}

function expandMode(spec) {
  // spec: {pieces, pieces_sha256, L, cases: [{p: [..3G strings..], d: [..G..]}]}
  const pieces = loadPieces(path.resolve(HERE, spec.pieces));
  if (spec.pieces_sha256 && pieces.sha256 !== spec.pieces_sha256) throw new Error('pieces sha256 mismatch');
  const L = parseFloat(spec.L);
  const R = makeRigid(pieces, L);
  const out = [];
  for (const cs of spec.cases) {
    const p = Float64Array.from(cs.p.map(parseFloat)), d = Int32Array.from(cs.d);
    const grad = new Float64Array(3 * R.G);
    const Eg = R.energy(p, d, grad);          // the path used inside the search (with gradient)
    const En = R.energy(p, d, null);          // without gradient
    const z = R.expand(p, d, new Float64Array(3 * R.N));
    out.push({ expanded: posesOut(z, R.N), E_engine_grad_hex: hexBits(Eg), E_engine_nograd_hex: hexBits(En), E_engine: f17(Eg),
      grad: Array.from(grad, f17) });
  }
  return { engine: 'sn_redock_v1.js', engine_sha256: ENGINE_SHA, core_sha256: CORE_SHA_LOAD, pieces_sha256: pieces.sha256, L: spec.L, results: out };
}

module.exports = { loadPieces, makeRigid, lbfgs, runStart, expandMode, ENGINE_SHA, CORE_SHA_LOAD, hexBits, f17 };

if (require.main === module) {
  const [cmd, a, b] = process.argv.slice(2);
  if (cmd === 'version') {
    console.log(JSON.stringify({ version: VERSION, engine_sha256: ENGINE_SHA, core_sha256: CORE_SHA_LOAD, node: process.version }));
  } else if (cmd === 'start') {
    const job = JSON.parse(fs.readFileSync(a, 'utf8'));
    const rec = runStart(job);
    writeAtomic(b, rec);
    console.log(JSON.stringify({ id: job.id, E: rec.best.E, zero: rec.rigid_zero_overlap, evals: rec.evals, steps: rec.steps, stop: rec.stop_reason, cpu_us: rec.cpu_us }));
  } else if (cmd === 'expand') {
    const spec = JSON.parse(fs.readFileSync(a, 'utf8'));
    writeAtomic(b, expandMode(spec));
  } else {
    console.error('usage: node sn_redock_v1.js start JOB.json OUT.json | expand PARAMS.json OUT.json | version');
    process.exit(2);
  }
}
