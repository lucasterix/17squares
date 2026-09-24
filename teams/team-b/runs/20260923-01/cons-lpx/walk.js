'use strict';
// cons-lpx inner walk over branch cells with parallel tempering in L (DISCOVERY floats only).
// Usage: node walk.js CONFIG.json
// CONFIG: { campaign_id, stratum:{name, classes:[{cos,sin}], cls:[17]}, seed, time_s, temps:[..],
//           moves_per_sweep, max_sweeps_per_start, stall_sweeps, record_L, hit_L, out_dir,
//           start: "random" | "seeds", seeds:[state JSON...] (for start="seeds"), move_probs:{...} }
// Every state is an exact LP optimum of a branch cell *in float arithmetic*; exact certification of
// any exported state is done separately by exact_lpx.py + the master verifier.
const X = require('./lpx.js');
const fs = require('fs');
const path = require('path');
const { N, NP, NW, NV, PI, PJ } = X;

const cfg = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
const S = X.loadStratum(cfg.stratum);
const g = S.g, cls = S.cls;
const rng = X.makeRng(cfg.seed);
const temps = cfg.temps || [0.0005, 0.002, 0.006, 0.015, 0.04];
const R = temps.length;
const MPS = cfg.moves_per_sweep || 10;
const MAXSW = cfg.max_sweeps_per_start || 400;
const STALL = cfg.stall_sweeps || 120;
const RECL = cfg.record_L || 4.70;
const HITL = cfg.hit_L || 4.6756300936;
const TIME = (cfg.time_s || 60) * 1000;
const outDir = cfg.out_dir; fs.mkdirSync(outDir, { recursive: true });
const logPath = path.join(outDir, `${cfg.campaign_id}.jsonl`);
const logF = fs.openSync(logPath, 'a');
function log(o) { fs.writeSync(logF, JSON.stringify(o) + '\n'); }
const MP = Object.assign({ pivot: 0.35, relocate: 0.2, swap: 0.15, shake: 0.2, localshake: 0.1 }, cfg.move_probs || {});
const U_FLOAT = 4.67553009360455;

function randomLayout() {
  const x = new Float64Array(N), y = new Float64Array(N);
  const Lr = cfg.random_box || 4.7;
  for (let i = 0; i < N; i++) { x[i] = 0.55 + rng() * (Lr - 1.1); y[i] = 0.55 + rng() * (Lr - 1.1); }
  return { x, y };
}
// local search over pivot neighbours: tight pair rows switched to alternative branches (first improvement)
const LS_BUDGET = cfg.ls_budget || 250;
function tightPairs(st) {
  const out = [];
  for (let p = 0; p < NP; p++) { if (X.gapOf(g, st.x, st.y, p, st.beta[p]) < 1e-9) out.push(p); }
  return out;
}
function localSearch(st) {
  if (!st) return st;
  let budget = LS_BUDGET;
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
        const nx = X.solveBeta(g, beta, st.basis);
        if (nx && nx.L < st.L - 1e-10) { st = X.descend(g, nx); moved = true; break outer; }
      }
    }
    if (!moved || budget <= 0) break;
  }
  return st;
}
function evalPositions(x, y) { const st = X.fromPositions(g, x, y); return cfg.local_search === false ? st : localSearch(st); }

function stressedPairs(st) {
  const out = [];
  for (let r = 0; r < NV; r++) if (st.basis[r] >= NW && st.yB[r] > 1e-9) out.push(st.basis[r] - NW);
  return out;
}
function stressedSquares(st) {
  const s = new Uint8Array(N);
  for (let r = 0; r < NV; r++) {
    if (!(st.yB[r] > 1e-9)) continue;
    const row = st.basis[r];
    if (row < NW) s[row >> 2] = 1; else { s[PI[row - NW]] = 1; s[PJ[row - NW]] = 1; }
  }
  return s;
}

function movePivot(st) {
  const sp = stressedPairs(st);
  if (!sp.length) return null;
  const p = sp[Math.floor(rng() * sp.length)];
  const cur = st.beta[p];
  let nb;
  if (rng() < 0.7) { const a = g.ADJ[p][cur]; nb = a[Math.floor(rng() * 2)]; }
  else { do { nb = Math.floor(rng() * 8); } while (nb === cur); }
  if (nb === cur) return null;
  const beta = Int8Array.from(st.beta); beta[p] = nb;
  const nx = X.solveBeta(g, beta, st.basis);
  if (!nx) return null;
  const d = X.descend(g, nx);
  return cfg.local_search === false ? d : localSearch(d);
}
function bestHole(x, y, i, K = 60) {
  // candidate positions for square i maximising min raw separation margin to the others
  let best = null, bv = -Infinity;
  const L = cfg._Lcur || 4.7;
  for (let k = 0; k < K; k++) {
    const px = g.h[i] + rng() * Math.max(1e-6, L - 2 * g.h[i]), py = g.h[i] + rng() * Math.max(1e-6, L - 2 * g.h[i]);
    let m = Infinity;
    for (let j = 0; j < N; j++) {
      if (j === i) continue;
      const p = X.PIDX[i][j];
      // gap of square i placed at (px,py) vs j
      let gv = -Infinity;
      for (let b = 0; b < 8; b++) {
        const nx = g.BN[p * 16 + 2 * b], ny = g.BN[p * 16 + 2 * b + 1];
        const d = (i < j) ? nx * (x[j] - px) + ny * (y[j] - py) : nx * (px - x[j]) + ny * (py - y[j]);
        if (d > gv) gv = d;
      }
      gv -= g.tau[p];
      if (gv < m) m = gv;
    }
    if (m > bv) { bv = m; best = [px, py]; }
  }
  return best;
}
function moveRelocate(st) {
  const ss = stressedSquares(st);
  const rattlers = []; for (let i = 0; i < N; i++) if (!ss[i]) rattlers.push(i);
  let i;
  if (rattlers.length && rng() < 0.3) i = rattlers[Math.floor(rng() * rattlers.length)];
  else i = Math.floor(rng() * N);
  const x = Float64Array.from(st.x), y = Float64Array.from(st.y);
  cfg._Lcur = st.L;
  const pos = (rng() < 0.7) ? bestHole(x, y, i) : [g.h[i] + rng() * (st.L - 2 * g.h[i]), g.h[i] + rng() * (st.L - 2 * g.h[i])];
  x[i] = pos[0] + 1e-7 * gauss(); y[i] = pos[1] + 1e-7 * gauss();
  return evalPositions(x, y);
}
function gauss() { return X.gauss(rng); }
function moveSwap(st) {
  if (S.nClass < 2) return null;
  let i, j, tries = 0;
  do { i = Math.floor(rng() * N); j = Math.floor(rng() * N); tries++; } while ((cls[i] === cls[j]) && tries < 100);
  if (cls[i] === cls[j]) return null;
  const x = Float64Array.from(st.x), y = Float64Array.from(st.y);
  const tx = x[i], ty = y[i]; x[i] = x[j]; y[i] = y[j]; x[j] = tx; y[j] = ty;
  for (let k = 0; k < N; k++) { x[k] += 1e-7 * gauss(); y[k] += 1e-7 * gauss(); }
  return evalPositions(x, y);
}
function moveShake(st, local) {
  const x = Float64Array.from(st.x), y = Float64Array.from(st.y);
  const sig = Math.exp(Math.log(0.01) + rng() * (Math.log(0.3) - Math.log(0.01)));
  if (local) {
    const cx = rng() * st.L, cy = rng() * st.L, rad = 1.0 + rng();
    for (let k = 0; k < N; k++) if (Math.hypot(x[k] - cx, y[k] - cy) < rad) { x[k] += sig * gauss(); y[k] += sig * gauss(); }
  } else for (let k = 0; k < N; k++) { x[k] += sig * gauss(); y[k] += sig * gauss(); }
  return evalPositions(x, y);
}
function propose(st) {
  const u = rng();
  let acc = 0;
  for (const [name, pr] of Object.entries(MP)) {
    acc += pr;
    if (u < acc) {
      let r = null;
      if (name === 'pivot') r = movePivot(st);
      else if (name === 'relocate') r = moveRelocate(st);
      else if (name === 'swap') r = moveSwap(st);
      else if (name === 'shake') r = moveShake(st, false);
      else if (name === 'localshake') r = moveShake(st, true);
      return [name, r];
    }
  }
  return ['none', null];
}

// catalogue of distinct local optima (post-hoc keyed by L rounded to 1e-9)
const catalogue = new Map();
function signature(st) {
  // stressed-contact signature: sorted list of class pairs / walls of stressed rows (relabel-invariant summary)
  const items = [];
  for (let r = 0; r < NV; r++) {
    if (!(st.yB[r] > 1e-9)) continue;
    const row = st.basis[r];
    if (row < NW) items.push(`W${cls[row >> 2]}`);
    else { const p = row - NW; const a = cls[PI[p]], b = cls[PJ[p]]; items.push(`P${Math.min(a, b)}${Math.max(a, b)}`); }
  }
  items.sort();
  const cnt = {}; for (const it of items) cnt[it] = (cnt[it] || 0) + 1;
  return Object.entries(cnt).map(([k, v]) => `${k}:${v}`).join(',');
}
function record(st, meta) {
  if (!(st.L < RECL)) return;
  const key = st.L.toFixed(9);
  const e = catalogue.get(key);
  if (e) { e.hits++; return; }
  const res = X.minResiduals(g, st);
  const ent = { key, L: st.L, hits: 1, first: meta, sig: signature(st), residuals: res, state: X.stateToJSON(st, { cls: Array.from(cls) }) };
  catalogue.set(key, ent);
  log({ type: 'record', key, L: st.L, sig: ent.sig, first: meta, residuals: res, state: ent.state });
  if (st.L < U_FLOAT - 1e-9 && res.wall > -1e-9 && res.pair > -1e-9) {
    const fz = path.join(outDir, `FREEZE_${cfg.campaign_id}_${key}.json`);
    fs.writeFileSync(fz, JSON.stringify({ campaign: cfg.campaign_id, seed: cfg.seed, stratum: cfg.stratum, meta, residuals: res, state: ent.state }));
    log({ type: 'FREEZE', path: fz, L: st.L });
  }
}

const t0 = Date.now();
let startIdx = 0, globalBest = Infinity, totalMoves = 0, hitsCount = 0;
const moveStats = {};
const startsSummary = [];
while (Date.now() - t0 < TIME) {
  // initialise replicas
  const reps = [];
  for (let r = 0; r < R; r++) {
    let st = null, tries = 0;
    while (!st && tries < 20) {
      tries++;
      if (cfg.start === 'seeds' && cfg.seeds && cfg.seeds.length) {
        const sd = cfg.seeds[(startIdx * R + r) % cfg.seeds.length];
        const x = Float64Array.from(sd.x), y = Float64Array.from(sd.y);
        if (sd.kick) for (let k = 0; k < N; k++) { x[k] += sd.kick * gauss(); y[k] += sd.kick * gauss(); }
        st = evalPositions(x, y);
      } else { const l = randomLayout(); st = evalPositions(l.x, l.y); }
    }
    reps.push(st);
  }
  let startBest = Math.min(...reps.map(s => s.L)), lastImp = 0, sw = 0, reason = 'max_sweeps';
  let firstHitSweep = null;
  for (sw = 0; sw < MAXSW; sw++) {
    if (Date.now() - t0 > TIME) { reason = 'time'; break; }
    for (let r = 0; r < R; r++) {
      for (let m = 0; m < MPS; m++) {
        const [name, nx] = propose(reps[r]);
        totalMoves++;
        const ms = moveStats[name] || (moveStats[name] = { tried: 0, valid: 0, accepted: 0, improved: 0 });
        ms.tried++;
        if (!nx) continue;
        ms.valid++;
        record(nx, { start: startIdx, sweep: sw, rep: r, move: name });
        const dL = nx.L - reps[r].L;
        if (dL <= 0 || rng() < Math.exp(-dL / temps[r])) { reps[r] = nx; ms.accepted++; if (dL < -1e-12) ms.improved++; }
        if (nx.L < startBest - 1e-10) { startBest = nx.L; lastImp = sw; }
        if (nx.L <= HITL && firstHitSweep === null) { firstHitSweep = sw; }
      }
    }
    // replica exchange (adjacent temperatures)
    for (let r = 0; r + 1 < R; r++) {
      const a = reps[r], b = reps[r + 1];
      const lp = (a.L - b.L) * (1 / temps[r] - 1 / temps[r + 1]);
      if (lp >= 0 || rng() < Math.exp(lp)) { reps[r] = b; reps[r + 1] = a; }
    }
    if (sw - lastImp > STALL) { reason = 'stall'; break; }
    if (cfg.stop_on_hit && firstHitSweep !== null) { reason = 'hit'; break; }
  }
  if (startBest < globalBest) globalBest = startBest;
  if (startBest <= HITL) hitsCount++;
  const s = { type: 'start', start: startIdx, bestL: startBest, sweeps: sw, reason, firstHitSweep, elapsed_s: (Date.now() - t0) / 1000, moves: totalMoves };
  startsSummary.push(s); log(s);
  startIdx++;
}
const summary = { type: 'summary', campaign_id: cfg.campaign_id, seed: cfg.seed, stratum: cfg.stratum.name, temps, moves_per_sweep: MPS,
  max_sweeps_per_start: MAXSW, stall_sweeps: STALL, starts: startIdx, hits_le_hitL: hitsCount, hit_L: HITL, globalBest, totalMoves,
  lp: X.LPSTAT, moveStats, wall_s: (Date.now() - t0) / 1000, n_catalogue: catalogue.size,
  catalogue_Ls: Array.from(catalogue.values()).map(e => [e.L, e.hits, e.sig]).sort((a, b) => a[0] - b[0]).slice(0, 60) };
log(summary);
fs.writeFileSync(path.join(outDir, `${cfg.campaign_id}.summary.json`), JSON.stringify(summary, null, 1));
console.log(JSON.stringify({ campaign: cfg.campaign_id, starts: startIdx, globalBest, hits: hitsCount, moves: totalMoves, lp: X.LPSTAT, wall_s: summary.wall_s }));
