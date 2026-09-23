'use strict';
// cons-lpx walk core v2 (DISCOVERY floats only).  Versioned copy of walkcore.js (v1 is unchanged; it was used
// by E1S-MAP, E1S-COLD, FAM, SA5-8, S971, S881, S971-POWER; gate b used the standalone walk.js).  Changes against v1:
//  * every LP optimum computed by the walk (initial layouts, local search, pivots, relocations, swaps, shakes,
//    rebranch descent) passes the v2 retention path (retain_v2.js): no tolerance gate, no dedup before retention;
//  * deterministic budget: a fixed number of starts per phase (no wall-clock stop); optional wall cap only as a
//    safety net, and a batch that hits it is labelled wall-clock-truncated;
//  * one RNG per start, seeded by a recorded 32-bit start seed (replay of a single start needs only its seed,
//    the stratum and, for seeded starts, the seed states listed in the log);
//  * catalogue key = L.toFixed(11) + stressed-row class signature (v1: L.toFixed(9) only).
// Model and moves are those of walkcore.js / lpx.js (lpx.js is used unchanged).
const X = require('./lpx.js');
const { N, NP, NW, NV, PI, PJ } = X;
const ALGO_VERSION = 'cons-lpx-walkcore-v2 (PT over branch cells; moves pivot/relocate/swap/shake/localshake; v1 move set)';

function runPT(o) {
  const g = o.g, cls = o.cls, nClass = o.nClass;
  let rng = null;
  const temps = o.temps || [0.0005, 0.002, 0.006, 0.015, 0.04];
  const R = temps.length, MPS = o.mps || 10, MAXSW = o.maxSweeps || 50, STALL = o.stall || 25;
  const RECL = o.recordL || 4.70, HITL = o.hitL || 4.6756300936, LSB = o.lsBudget || 250;
  const NSTARTS = o.nStarts, WALLCAP = o.wallCapMs || Infinity;
  const MP = Object.assign({ pivot: 0.35, relocate: 0.2, swap: 0.15, shake: 0.2, localshake: 0.1 }, o.moveProbs || {});
  const log = o.log || (() => {});
  const retainer = o.retainer;
  const gauss = () => X.gauss(rng);
  const t0 = Date.now();
  const catalogue = o.catalogue || new Map();
  let ctx = { start: -1, sweep: -1, rep: -1, move: 'none', phase: o.phase, start_seed: null };
  let lpCount = 0;

  function retainCheck(st, where) {
    if (!st || !retainer) return;
    retainer.check(st, Object.assign({ where }, o.metaBase || {}, ctx), () => X.minResiduals(g, st));
  }
  function solve(beta, basis) { const st = X.solveBeta(g, beta, basis); lpCount++; retainCheck(st, 'solveBeta'); return st; }
  // copies of lpx.js descend / fromPositions routed through the retained solve (same logic and tolerances)
  function descend(st, maxRounds = 30) {
    let cur = st;
    for (let round = 0; round < maxRounds; round++) {
      const beta = Int8Array.from(cur.beta); let changed = 0;
      for (let p = 0; p < NP; p++) {
        const g0 = X.gapOf(g, cur.x, cur.y, p, beta[p]);
        const [bb, bvv] = X.bestBranch(g, cur.x, cur.y, p);
        if (bb !== beta[p] && bvv > g0 + 1e-10) { beta[p] = bb; changed++; }
      }
      if (!changed) break;
      const nxt = solve(beta, cur.basis);
      if (!nxt) break;
      if (nxt.L > cur.L + 1e-9) break;
      const improved = nxt.L < cur.L - 1e-12;
      cur = nxt;
      if (!improved && round > 3) break;
    }
    return cur;
  }
  function fromPositions(x, y) {
    const beta = X.branchesFromPositions(g, x, y);
    const st = solve(beta, null);
    if (!st) return null;
    return descend(st);
  }
  function tightPairs(st) { const out = []; for (let p = 0; p < NP; p++) if (X.gapOf(g, st.x, st.y, p, st.beta[p]) < 1e-9) out.push(p); return out; }
  function localSearch(st) {
    if (!st) return st;
    let budget = LSB;
    for (;;) {
      const tp = tightPairs(st);
      for (let k = tp.length - 1; k > 0; k--) { const r = Math.floor(rng() * (k + 1)); const t = tp[k]; tp[k] = tp[r]; tp[r] = t; }
      let moved = false;
      outer:
      for (const p of tp) {
        const cur = st.beta[p];
        const alts = [...new Set([...g.ADJ[p][cur], 0, 1, 2, 3, 4, 5, 6, 7])].filter(b => b !== cur);
        for (const nb of alts) {
          if (budget-- <= 0) break outer;
          const beta = Int8Array.from(st.beta); beta[p] = nb;
          const nx = solve(beta, st.basis);
          if (nx && nx.L < st.L - 1e-10) { st = descend(nx); moved = true; break outer; }
        }
      }
      if (!moved || budget <= 0) break;
    }
    return st;
  }
  function evalPositions(x, y) { return localSearch(fromPositions(x, y)); }
  function evalBeta(beta, x, y) {
    let st = solve(beta, null);
    if (!st) return evalPositions(x, y);
    return localSearch(descend(st));
  }
  function stressedPairs(st) { const out = []; for (let r = 0; r < NV; r++) if (st.basis[r] >= NW && st.yB[r] > 1e-9) out.push(st.basis[r] - NW); return out; }
  function stressedSquares(st) {
    const s = new Uint8Array(N);
    for (let r = 0; r < NV; r++) { if (!(st.yB[r] > 1e-9)) continue; const row = st.basis[r]; if (row < NW) s[row >> 2] = 1; else { s[PI[row - NW]] = 1; s[PJ[row - NW]] = 1; } }
    return s;
  }
  function movePivot(st) {
    const sp = stressedPairs(st); if (!sp.length) return null;
    const p = sp[Math.floor(rng() * sp.length)], cur = st.beta[p];
    let nb;
    if (rng() < 0.7) { const a = g.ADJ[p][cur]; nb = a[Math.floor(rng() * 2)]; } else { do { nb = Math.floor(rng() * 8); } while (nb === cur); }
    if (nb === cur) return null;
    const beta = Int8Array.from(st.beta); beta[p] = nb;
    const nx = solve(beta, st.basis); if (!nx) return null;
    return localSearch(descend(nx));
  }
  function bestHole(x, y, i, L, K = 60) {
    let best = null, bv = -Infinity;
    for (let k = 0; k < K; k++) {
      const px = g.h[i] + rng() * Math.max(1e-6, L - 2 * g.h[i]), py = g.h[i] + rng() * Math.max(1e-6, L - 2 * g.h[i]);
      let m = Infinity;
      for (let j = 0; j < N; j++) {
        if (j === i) continue;
        const p = X.PIDX[i][j]; let gv = -Infinity;
        for (let b = 0; b < 8; b++) {
          const nx = g.BN[p * 16 + 2 * b], ny = g.BN[p * 16 + 2 * b + 1];
          const d = (i < j) ? nx * (x[j] - px) + ny * (y[j] - py) : nx * (px - x[j]) + ny * (py - y[j]);
          if (d > gv) gv = d;
        }
        gv -= g.tau[p]; if (gv < m) m = gv;
      }
      if (m > bv) { bv = m; best = [px, py]; }
    }
    return best;
  }
  function moveRelocate(st) {
    const ss = stressedSquares(st); const rat = []; for (let i = 0; i < N; i++) if (!ss[i]) rat.push(i);
    const i = (rat.length && rng() < 0.3) ? rat[Math.floor(rng() * rat.length)] : Math.floor(rng() * N);
    const x = Float64Array.from(st.x), y = Float64Array.from(st.y);
    const pos = (rng() < 0.7) ? bestHole(x, y, i, st.L) : [g.h[i] + rng() * (st.L - 2 * g.h[i]), g.h[i] + rng() * (st.L - 2 * g.h[i])];
    x[i] = pos[0] + 1e-7 * gauss(); y[i] = pos[1] + 1e-7 * gauss();
    return evalPositions(x, y);
  }
  function moveSwap(st) {
    if (nClass < 2) return null;
    let i, j, tries = 0;
    do { i = Math.floor(rng() * N); j = Math.floor(rng() * N); tries++; } while (cls[i] === cls[j] && tries < 100);
    if (cls[i] === cls[j]) return null;
    const x = Float64Array.from(st.x), y = Float64Array.from(st.y);
    const tx = x[i], ty = y[i]; x[i] = x[j]; y[i] = y[j]; x[j] = tx; y[j] = ty;
    for (let k = 0; k < N; k++) { x[k] += 1e-7 * gauss(); y[k] += 1e-7 * gauss(); }
    return evalPositions(x, y);
  }
  function moveShake(st, local) {
    const x = Float64Array.from(st.x), y = Float64Array.from(st.y);
    const sig = Math.exp(Math.log(0.01) + rng() * (Math.log(0.3) - Math.log(0.01)));
    if (local) { const cx = rng() * st.L, cy = rng() * st.L, rad = 1.0 + rng(); for (let k = 0; k < N; k++) if (Math.hypot(x[k] - cx, y[k] - cy) < rad) { x[k] += sig * gauss(); y[k] += sig * gauss(); } }
    else for (let k = 0; k < N; k++) { x[k] += sig * gauss(); y[k] += sig * gauss(); }
    return evalPositions(x, y);
  }
  function propose(st) {
    const u = rng(); let acc = 0;
    for (const [name, pr] of Object.entries(MP)) {
      acc += pr;
      if (u < acc) {
        ctx.move = name;
        if (name === 'pivot') return [name, movePivot(st)];
        if (name === 'relocate') return [name, moveRelocate(st)];
        if (name === 'swap') return [name, moveSwap(st)];
        if (name === 'shake') return [name, moveShake(st, false)];
        if (name === 'localshake') return [name, moveShake(st, true)];
      }
    }
    return ['none', null];
  }
  function signature(st) {
    const cnt = {};
    for (let r = 0; r < NV; r++) {
      if (!(st.yB[r] > 1e-9)) continue;
      const row = st.basis[r]; let key;
      if (row < NW) key = `W${cls[row >> 2]}`; else { const p = row - NW, a = cls[PI[p]], b = cls[PJ[p]]; key = `P${Math.min(a, b)}${Math.max(a, b)}`; }
      cnt[key] = (cnt[key] || 0) + 1;
    }
    return Object.keys(cnt).sort().map(k => `${k}:${cnt[k]}`).join(',');
  }
  function record(st, meta) {
    if (!(st.L < RECL)) return;
    const sig = signature(st);
    const key = st.L.toFixed(11) + '|' + sig;
    const e = catalogue.get(key);
    if (e) { e.hits++; if (meta.phase === 'cold' && !e.cold) { e.cold = meta; log({ type: 'record_cold_hit', key, meta }); } return; }
    const res = X.minResiduals(g, st);
    const ent = { key, L: st.L, hits: 1, first: meta, cold: meta.phase === 'cold' ? meta : null, sig, residuals: res, state: X.stateToJSON(st, { cls: Array.from(cls) }) };
    catalogue.set(key, ent);
    log({ type: 'record', key, L: st.L, L_p17: st.L.toPrecision(17), sig, first: meta, residuals: res, state: ent.state });
  }
  let best = null, totalMoves = 0, hits = 0, wallTruncated = false;
  const moveStats = {}, starts = [];
  for (let startIdx = 0; startIdx < NSTARTS; startIdx++) {
    if (Date.now() - t0 > WALLCAP) { wallTruncated = true; log({ type: 'wall_cap', at_start: startIdx }); break; }
    const seed = o.seedFor(startIdx);
    rng = X.makeRng(seed);
    const phase = o.phase;
    ctx = { start: startIdx, sweep: -1, rep: -1, move: 'init', phase, start_seed: seed };
    const reps = [];
    for (let r = 0; r < R; r++) {
      ctx.rep = r;
      let st = null, tries = 0;
      while (!st && tries < 20) {
        tries++;
        if (phase === 'seeded') {
          const sd = o.seeds[(startIdx * R + r) % o.seeds.length];
          st = sd.beta ? evalBeta(Int8Array.from(sd.beta), Float64Array.from(sd.x), Float64Array.from(sd.y)) : evalPositions(Float64Array.from(sd.x), Float64Array.from(sd.y));
        } else {
          const x = new Float64Array(N), y = new Float64Array(N), Lr = o.randomBox || 4.7;
          for (let i = 0; i < N; i++) { x[i] = 0.55 + rng() * (Lr - 1.1); y[i] = 0.55 + rng() * (Lr - 1.1); }
          st = evalPositions(x, y);
        }
      }
      reps.push(st);
      if (st) record(st, { start: startIdx, sweep: -1, rep: r, move: 'init', phase, start_seed: seed });
    }
    let sBest = Math.min(...reps.filter(Boolean).map(s => s.L)), lastImp = 0, sw, reason = 'max_sweeps', firstHit = null;
    for (sw = 0; sw < MAXSW; sw++) {
      ctx.sweep = sw;
      for (let r = 0; r < R; r++) for (let m = 0; m < MPS; m++) {
        ctx.rep = r;
        if (!reps[r]) continue;
        const [name, nx] = propose(reps[r]); totalMoves++;
        const ms = moveStats[name] || (moveStats[name] = { tried: 0, valid: 0, accepted: 0, improved: 0 }); ms.tried++;
        if (!nx) continue; ms.valid++;
        record(nx, { start: startIdx, sweep: sw, rep: r, move: name, phase, start_seed: seed });
        const dL = nx.L - reps[r].L;
        if (dL <= 0 || rng() < Math.exp(-dL / temps[r])) { reps[r] = nx; ms.accepted++; if (dL < -1e-12) ms.improved++; }
        if (nx.L < sBest) { if (nx.L < sBest - 1e-10) lastImp = sw; sBest = nx.L; }
        if (!best || nx.L < best.L) best = nx;
        if (nx.L <= HITL && firstHit === null) firstHit = sw;
      }
      for (let r = 0; r + 1 < R; r++) {
        const a = reps[r], b = reps[r + 1];
        if (!a || !b) continue;
        const lp = (a.L - b.L) * (1 / temps[r] - 1 / temps[r + 1]);
        if (lp >= 0 || rng() < Math.exp(lp)) { reps[r] = b; reps[r + 1] = a; }
      }
      if (sw - lastImp > STALL) { reason = 'stall'; break; }
    }
    for (const s of reps) if (s && (!best || s.L < best.L)) best = s;
    if (sBest <= HITL) hits++;
    const s = { type: 'start', start: startIdx, start_seed: seed, phase, bestL: sBest, bestL_p17: sBest.toPrecision(17), sweeps: sw, reason,
      firstHitSweep: firstHit, lp_solves: lpCount, elapsed_s: (Date.now() - t0) / 1000 };
    starts.push(s); log(s);
  }
  return { catalogue, best, starts, moveStats, totalMoves, hits, wallTruncated, lpSolves: lpCount, wall_s: (Date.now() - t0) / 1000 };
}

module.exports = { runPT, ALGO_VERSION };
