'use strict';
// cons-sym batch runner (3): compression dynamics. FLOAT DISCOVERY ONLY.
// Hard-core Monte Carlo "shaking" of 17 actual unit squares with a slowly
// shrinking container: single-square random translations/rotations are accepted
// only if the moved square stays inside the container and its interior is
// disjoint from every other square (separating-axis test on the 4 edge normals,
// gap >= 0 in float). Container compression moves (affine rescaling of centres)
// are accepted only if the whole configuration stays overlap-free. Step sizes
// adapt to acceptance; each episode compresses to jamming, then a free-L penalty
// polish finds the nearby local optimum, then annealed decompress-shake-compress
// cycles (inflation eta_c = eta0*rho^c) restart from the episode's best state.
// Episodes start from (a) uniform random sequential addition, (b) a random
// symmetric configuration (random cell, stratified start, relaxed in the
// symmetric subspace) that MC moves then release, or (c) global best states, or
// (d) 'relocate' (see startRelocate).
// Usage: node compress_mc.js --families uniform,symrel --seed 301 --minutes 25 --out DIR [--p-restart 0.25] [--deep 1]
// --deep 1 (added after batch B3; default 0 keeps B3 replay identical): after every
// penalty polish, also run the smooth fixed-structure augmented-Lagrangian polish of
// src/deep_polish.js (full space, no restriction) and keep it when it is float-feasible
// and smaller; both sides are recorded (Lf_penalty, Lf). Only states with penalty-polished
// L < --deep-max (default 4.72) are deep-polished.
const fs = require('fs');
const path = require('path');
const C = require('./symcore.js');
const N = C.N;

const args = {};
for (let i = 2; i < process.argv.length; i += 2) args[process.argv[i].replace(/^--/, '')] = process.argv[i + 1];
const families = (args.families || 'uniform').split(',');
const seed = parseInt(args.seed || '1', 10);
const minutes = parseFloat(args.minutes || '5');
const outDir = args.out;
const pRestart = parseFloat(args['p-restart'] || '0.25');
const NCYC = parseInt(args.cycles || '5', 10);
const ETA0 = parseFloat(args.eta0 || '0.04'), RHO = 0.6;
const LINIT = parseFloat(args.Linit || '7.0');
const U = 4.67553009360455;
const DEEP = parseInt(args.deep || '0', 10) === 1;
const DP = DEEP ? require('./deep_polish.js') : null;
const DEEP_MAX = parseFloat(args['deep-max'] || '4.72'); // deep polish only states with penalty-polished L below this
fs.mkdirSync(outDir, { recursive: true });
const frozenDir = path.join(__dirname, '..', 'FROZEN');
const R = C.rng(seed);
const t0 = Date.now(), deadline = t0 + minutes * 60000;

// ---------------- hard-core geometry ----------------
const X = new Float64Array(N), Y = new Float64Array(N), T = new Float64Array(N);
const cs = new Float64Array(N), sn = new Float64Array(N), ex = new Float64Array(N);
let L = 0;
function setAngle(i, t) { T[i] = t; cs[i] = Math.cos(t); sn[i] = Math.sin(t); ex[i] = (Math.abs(cs[i]) + Math.abs(sn[i])) / 2; }
function separated(dx, dy, ci, si, cj, sj) {
  if (dx * dx + dy * dy >= 2) return true;
  // axes of i: r_i = 1/2, r_j = (|n.u_j| + |n.v_j|)/2
  let nx = ci, ny = si;
  if (Math.abs(dx * nx + dy * ny) >= 0.5 + (Math.abs(nx * cj + ny * sj) + Math.abs(-nx * sj + ny * cj)) / 2) return true;
  nx = -si; ny = ci;
  if (Math.abs(dx * nx + dy * ny) >= 0.5 + (Math.abs(nx * cj + ny * sj) + Math.abs(-nx * sj + ny * cj)) / 2) return true;
  nx = cj; ny = sj;
  if (Math.abs(dx * nx + dy * ny) >= 0.5 + (Math.abs(nx * ci + ny * si) + Math.abs(-nx * si + ny * ci)) / 2) return true;
  nx = -sj; ny = cj;
  if (Math.abs(dx * nx + dy * ny) >= 0.5 + (Math.abs(nx * ci + ny * si) + Math.abs(-nx * si + ny * ci)) / 2) return true;
  return false;
}
function squareOK(i, x, y, c, s, e, h) {
  if (Math.abs(x) + e > h || Math.abs(y) + e > h) return false;
  for (let j = 0; j < N; j++) if (j !== i && !separated(X[j] - x, Y[j] - y, c, s, cs[j], sn[j])) return false;
  return true;
}
function allOK(f, Lp) { // centres scaled by f, container side Lp
  const h = Lp / 2;
  for (let i = 0; i < N; i++) if (Math.abs(X[i] * f) + ex[i] > h || Math.abs(Y[i] * f) + ex[i] > h) return false;
  for (let i = 0; i < N; i++) for (let j = i + 1; j < N; j++) if (!separated((X[j] - X[i]) * f, (Y[j] - Y[i]) * f, cs[i], sn[i], cs[j], sn[j])) return false;
  return true;
}

// ---------------- MC dynamics ----------------
let aT = 0.2, aR = 0.3, dC = 1e-3;
function sweepBlock(nsweep, compress) {
  let accT = 0, propT = 0, accR = 0, propR = 0;
  for (let sw = 0; sw < nsweep; sw++) {
    for (let m = 0; m < N; m++) {
      const i = Math.floor(R() * N);
      const kind = R();
      let x = X[i], y = Y[i], t = T[i];
      const doT = kind < 0.75, doR = kind >= 0.5;
      if (doT) { x += (2 * R() - 1) * aT; y += (2 * R() - 1) * aT; propT++; }
      if (doR) { t += (2 * R() - 1) * aR; propR++; }
      const c = Math.cos(t), s = Math.sin(t), e = (Math.abs(c) + Math.abs(s)) / 2;
      if (squareOK(i, x, y, c, s, e, L / 2)) {
        X[i] = x; Y[i] = y; T[i] = t; cs[i] = c; sn[i] = s; ex[i] = e;
        if (doT) accT++; if (doR) accR++;
      }
    }
    if (compress) {
      const f = 1 - dC * R();
      if (allOK(f, L * f)) { for (let i = 0; i < N; i++) { X[i] *= f; Y[i] *= f; } L *= f; dC = Math.min(dC * 1.25, 5e-3); }
      else dC = Math.max(dC * 0.8, 1e-10);
    }
  }
  const rt = propT ? accT / propT : 0.3, rr = propR ? accR / propR : 0.3;
  aT = Math.min(0.5, Math.max(1e-9, aT * (rt > 0.3 ? 1.15 : 0.85)));
  aR = Math.min(0.8, Math.max(1e-9, aR * (rr > 0.3 ? 1.15 : 0.85)));
  return { rt, rr };
}
function compressToJam(maxSweeps) {
  let sweeps = 0, Lwin = L;
  while (sweeps < maxSweeps) {
    sweepBlock(20, true); sweeps += 20;
    if (sweeps % 400 === 0) { if ((Lwin - L) / L < 2e-6) break; Lwin = L; }
  }
  return sweeps;
}
function shake(nsweep) { let s = 0; while (s < nsweep) { sweepBlock(20, false); s += 20; } return s; }

// ---------------- start families ----------------
function startUniform() {
  for (let attempt = 0; attempt < 1000; attempt++) {
    L = LINIT; const h = L / 2; let ok = true;
    for (let i = 0; i < N && ok; i++) {
      let placed = false;
      for (let tries = 0; tries < 5000 && !placed; tries++) {
        const t = R() * C.HP, c = Math.cos(t), s = Math.sin(t), e = (Math.abs(c) + Math.abs(s)) / 2;
        const x = (2 * R() - 1) * (h - e), y = (2 * R() - 1) * (h - e);
        let good = true; for (let j = 0; j < i; j++) if (!separated(X[j] - x, Y[j] - y, c, s, cs[j], sn[j])) { good = false; break; }
        if (good) { X[i] = x; Y[i] = y; setAngle(i, t); placed = true; }
      }
      ok = placed;
    }
    if (ok) return { family: 'uniform', detail: `RSA at L=${LINIT}` };
  }
  throw new Error('RSA failed');
}
const CELLNAMES = Object.keys(C.CELLS);
const compiled = Object.fromEntries(CELLNAMES.map((c) => [c, C.compileCell(c)]));
function startSymrel() {
  for (let attempt = 0; attempt < 50; attempt++) {
    const cell = CELLNAMES[Math.floor(R() * CELLNAMES.length)], cc = compiled[cell];
    const disc = []; for (let k = 0; k < cc.ndisc; k++) disc.push(R() < 0.5 ? 0 : 1);
    let Ls = 6.0; const p = C.symRandomStart(cc, Ls, R);
    let feasible = false;
    for (let k = 0; k < 6 && !feasible; k++) {
      const r = C.lbfgs(C.symFixedL(cc, disc, Ls), p, { maxIter: 800, m: 10, ftarget: 1e-20 });
      if (r.f < 1e-14) feasible = true; else { Ls *= 1.04; for (let q = 0; q < cc.np; q++) p[q] *= 1.04; }
    }
    if (!feasible) continue;
    const Xs = new Float64Array(N), Ys = new Float64Array(N), Ts = new Float64Array(N);
    C.expand(cc, p, disc, Xs, Ys, Ts);
    const rep = C.repair(Xs, Ys, Ts, Ls);
    X.set(rep.X); Y.set(rep.Y); for (let i = 0; i < N; i++) setAngle(i, rep.T[i]);
    L = rep.L * 1.002;
    if (!allOK(1, L)) { const f = 1 + 1e-9; for (let i = 0; i < N; i++) { X[i] *= f; Y[i] *= f; } L *= 1.001; if (!allOK(1, L)) continue; }
    return { family: 'symrel', detail: `${cell} disc=${disc.join('')} L_sym_start=${Ls.toFixed(4)}` };
  }
  return startUniform();
}
// (d) 'relocate' family (added for batch B6; unused by B3/B4 so their replay is unchanged):
// take one of the 20 best states found so far in this process, open it by 3% (centres
// and container), then either re-insert 1-2 randomly chosen squares at random free
// positions/angles (random sequential addition, up to 20000 tries each) or exchange the
// orientations of two squares with different folded angles (opening further by 2%
// steps until overlap-free). This changes the adjacency/contact graph; the episode then
// shakes, compresses and polishes as for every other family.
function startRelocate() {
  if (top.length < 3) return startUniform();
  const k = Math.floor(R() * Math.min(20, top.length)); const st = top[k]._state;
  X.set(st.X); Y.set(st.Y); for (let i = 0; i < N; i++) setAngle(i, st.T[i]);
  const f0 = 1.03; for (let i = 0; i < N; i++) { X[i] *= f0; Y[i] *= f0; } L = st.L * f0;
  if (!allOK(1, L)) { for (let i = 0; i < N; i++) { X[i] *= 1 + 1e-9; Y[i] *= 1 + 1e-9; } L *= 1 + 1e-8; }
  let detail;
  if (R() < 0.6) {
    const m = R() < 0.7 ? 1 : 2; const moved = [];
    for (let q = 0; q < m; q++) {
      const i = Math.floor(R() * N); const h = L / 2;
      for (let tries = 0; tries < 20000; tries++) {
        const t = R() * C.HP, c = Math.cos(t), s = Math.sin(t), e = (Math.abs(c) + Math.abs(s)) / 2;
        const x = (2 * R() - 1) * (h - e), y = (2 * R() - 1) * (h - e);
        if (squareOK(i, x, y, c, s, e, h)) { X[i] = x; Y[i] = y; setAngle(i, t); moved.push(i); break; }
      }
    }
    detail = `move [${moved.join(',')}] from top#${k} L=${top[k].Lf.toFixed(9)}`;
  } else {
    let i = 0, j = 0;
    for (let tries = 0; tries < 100; tries++) { i = Math.floor(R() * N); j = Math.floor(R() * N); if (i !== j && Math.abs(C.fold(T[i] - T[j])) > 0.05) break; }
    const Ti = T[i], Tj = T[j], X0 = Float64Array.from(X), Y0 = Float64Array.from(Y), L0 = L;
    setAngle(i, Tj); setAngle(j, Ti);
    let ok = allOK(1, L);
    for (let r = 0; r < 12 && !ok; r++) { for (let q = 0; q < N; q++) { X[q] *= 1.02; Y[q] *= 1.02; } L *= 1.02; ok = allOK(1, L); }
    if (!ok) { setAngle(i, Ti); setAngle(j, Tj); X.set(X0); Y.set(Y0); L = L0; }
    detail = `swap-angles ${i},${j} ${ok ? 'done' : 'reverted'} from top#${k} L=${top[k].Lf.toFixed(9)}`;
  }
  return { family: 'relocate', detail };
}
function loadState(st, inflate) {
  X.set(st.X); Y.set(st.Y); for (let i = 0; i < N; i++) setAngle(i, st.T[i]);
  L = st.L * (1 + inflate);
  if (!allOK(1, L)) { for (let i = 0; i < N; i++) { X[i] *= 1 + 1e-9; Y[i] *= 1 + 1e-9; } L *= 1 + 1e-8; }
}

// ---------------- bookkeeping ----------------
const resFile = fs.createWriteStream(path.join(outDir, 'results.jsonl'));
let top = [], frozen = 0, episode = 0, records = 0, totalSweeps = 0, lastWrite = Date.now();
const fam = {};
function famStat(f) { return fam[f] || (fam[f] = { episodes: 0, polishes: 0, best: Infinity, Ls: [], sweeps: 0, ms: 0 }); }
function insertTop(rec) {
  if (top.some((q) => Math.abs(q.Lf - rec.Lf) < 1e-8)) return;
  top.push(rec); top.sort((a, b) => a.Lf - b.Lf); if (top.length > 60) top.length = 60;
}
function polishAndRecord(info, cycle, eta, sweeps, ms0) {
  const Ljam = L;
  const pol = C.polishFull(X, Y, T, L, 500);
  let rep = C.repair(pol.X, pol.Y, pol.T, pol.L);
  const Lpen_f = rep.L; let deepInfo = null;
  if (DEEP && rep.L < DEEP_MAX) {
    const d = DP.deepPolish(rep.X, rep.Y, rep.T, rep.L, { outer: 30 });
    deepInfo = { L: d.L, pair: d.res.pair, wall: d.res.wall, restructures: d.restructures };
    if (d.res.pair > -1e-12 && d.res.wall > -1e-12 && d.L < rep.L) rep = { X: d.X, Y: d.Y, T: d.T, L: d.L, res: d.res };
  }
  const ms = Date.now() - ms0;
  const fs_ = famStat(info.family); fs_.polishes++; fs_.Ls.push(rep.L); fs_.sweeps += sweeps; fs_.ms += ms; totalSweeps += sweeps;
  if (rep.L < fs_.best) fs_.best = rep.L;
  const rec = { rec: records++, episode, family: info.family, detail: info.detail, cycle, eta, sweeps, L_jam: Ljam, Lpen: pol.L, Lf: rep.L, wall: rep.res.wall, pair: rep.res.pair, ms };
  if (DEEP) { rec.Lf_penalty = Lpen_f; rec.deep = deepInfo; }
  resFile.write(JSON.stringify(rec) + '\n');
  const state = { X: rep.X, Y: rep.Y, T: rep.T, L: rep.L };
  insertTop({ Lf: rep.L, family: info.family, detail: info.detail, episode, cycle, seed, wall: rep.res.wall, pair: rep.res.pair, config: C.exportConfig(rep.X, rep.Y, rep.T, rep.L), _state: state });
  if (rep.L < U - 1e-9 && rep.res.pair > -1e-12 && rep.res.wall > -1e-12) {
    frozen++; fs.mkdirSync(frozenDir, { recursive: true });
    fs.writeFileSync(path.join(frozenDir, `mc_seed${seed}_e${episode}_c${cycle}.json`), JSON.stringify({ note: 'FREEZE: numerical L<U candidate', runner: 'src/compress_mc.js', seed, episode, cycle, family: info.family, detail: info.detail, residuals: rep.res, config: C.exportConfig(rep.X, rep.Y, rep.T, rep.L) }, null, 1));
  }
  return state;
}
function writeState(done) {
  const per = {};
  for (const [f, s] of Object.entries(fam)) {
    const Ls = s.Ls.slice().sort((a, b) => a - b); const q = (x) => (Ls.length ? Ls[Math.min(Ls.length - 1, Math.floor(x * Ls.length))] : null);
    per[f] = { episodes: s.episodes, polishes: s.polishes, mc_sweeps: s.sweeps, cpu_seconds: s.ms / 1000, best_L: isFinite(s.best) ? s.best : null, q05: q(0.05), median: q(0.5), within_1em6_of_best: Ls.filter((x) => x - Ls[0] < 1e-6).length };
  }
  fs.writeFileSync(path.join(outDir, 'summary.json'), JSON.stringify({ runner: 'src/compress_mc.js', seed, minutes, families, p_restart: pRestart, cycles: NCYC, eta0: ETA0, rho: RHO, L_init: LINIT,
    deep_polish: DEEP, deep_max: DEEP ? DEEP_MAX : null, status: done ? 'complete' : 'running', termination_reason: done ? 'wall-time budget exhausted (current episode finished)' : null, wall_seconds: (Date.now() - t0) / 1000,
    episodes: episode, polishes: records, total_mc_sweeps: totalSweeps, frozen, per_family: per }, null, 1));
  fs.writeFileSync(path.join(outDir, 'top.json'), JSON.stringify({ mc: top.map(({ _state, ...r }) => r) }));
}

while (Date.now() < deadline) {
  const ms0 = Date.now();
  let info;
  if (top.length >= 3 && R() < pRestart) {
    const k = Math.floor(R() * Math.min(5, top.length));
    loadState(top[k]._state, ETA0 * 1.5);
    info = { family: 'restart-best', detail: `from top#${k} L=${top[k].Lf.toFixed(9)} (${top[k].family})` };
  } else {
    const f = families[episode % families.length];
    info = f === 'symrel' ? startSymrel() : f === 'relocate' ? startRelocate() : startUniform();
  }
  famStat(info.family).episodes++;
  aT = 0.2; aR = 0.3; dC = 1e-3;
  let sweeps = shake(info.family === 'uniform' ? 200 : 100);
  sweeps += compressToJam(120000);
  let best = polishAndRecord(info, 0, 0, sweeps, ms0);
  for (let c = 1; c <= NCYC && Date.now() < deadline; c++) {
    const eta = ETA0 * Math.pow(RHO, c - 1), msc = Date.now();
    loadState(best, eta);
    aT = 0.3 * eta; aR = 0.5 * eta; dC = 1e-4;
    let sw = shake(300);
    sw += compressToJam(120000);
    const st = polishAndRecord(info, c, eta, sw, msc);
    if (st.L < best.L) best = st;
  }
  episode++;
  if (Date.now() - lastWrite > 60000) { writeState(false); lastWrite = Date.now(); }
}
writeState(true); resFile.end();
console.log(JSON.stringify({ done: true, episodes: episode, polishes: records, frozen, best: top.length ? top[0].Lf : null }));
