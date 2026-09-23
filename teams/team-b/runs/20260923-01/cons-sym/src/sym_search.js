'use strict';
// cons-sym batch runner (1): symmetry-subspace search. FLOAT DISCOVERY ONLY.
// For each symmetry cell (subgroup H of the container's dihedral group D4 and an
// admissible orbit-type count), squares are parametrised exactly by orbit
// generators; squares on mirror lines / at the centre are invariant (angle in
// {0, pi/4} for mirrors, free for pure rotation groups). Every exported object is
// the full 17-square configuration with actual-geometry residuals.
// Protocol per start: stratified random start in a fundamental domain -> fixed-L
// overlap minimisation with continuation (shrinking L, affine rescaling) ->
// free-L penalty polish (mu = 1e2..1e11) inside the subspace -> float repair by
// centre scaling -> residuals on all 68 vertices / 136 pairs.
// Usage: node sym_search.js --cells C2_c8,C4_c4 --seed 1 --minutes 25 --out DIR
const fs = require('fs');
const path = require('path');
const C = require('./symcore.js');

const args = {};
for (let i = 2; i < process.argv.length; i += 2) args[process.argv[i].replace(/^--/, '')] = process.argv[i + 1];
const cells = args.cells.split(',');
const seed = parseInt(args.seed || '1', 10);
const minutes = parseFloat(args.minutes || '5');
const outDir = args.out;
const L0 = parseFloat(args.L0 || '5.8');
const TOPK = parseInt(args.topk || '25', 10);
const U = 4.67553009360455; // numeric reference only; exact comparison is done by the master verifier
fs.mkdirSync(outDir, { recursive: true });
const frozenDir = path.join(__dirname, '..', 'FROZEN');

const R = C.rng(seed);
const t0 = Date.now();
const deadline = t0 + minutes * 60000;

// fundamental-domain predicates (centred coordinates)
const DOMAIN = {
  C2: (u, v) => u > 0 || (u === 0 && v >= 0),
  C4: (u, v) => u > 0 && v >= 0,
  D1m: (u) => u >= 0,
  D1d: (u, v) => u >= v,
  D2m: (u, v) => u >= 0 && v >= 0,
  D2d: (u, v) => u >= Math.abs(v),
  D4: (u, v) => u >= v && v >= 0,
};
function toDomain(group, u, v) {
  for (const gn of C.GROUPS[group]) {
    const g = C.G[gn]; const a = g[0] * u + g[1] * v, b = g[2] * u + g[3] * v;
    if (DOMAIN[group](a, b)) return [a, b];
  }
  return [u, v];
}
function lhs(n) { // one stratified sample per stratum, randomly permuted
  const out = []; for (let k = 0; k < n; k++) out.push((k + R()) / n);
  for (let k = n - 1; k > 0; k--) { const j = Math.floor(R() * (k + 1)); [out[k], out[j]] = [out[j], out[k]]; }
  return out;
}
function randomStart(cc, L) {
  const Rr = L / 2 - 0.5;
  const p = new Float64Array(cc.np);
  const gens = cc.slots.filter((s) => s.kind === 'gen');
  const lines = cc.slots.filter((s) => s.npar === 1);
  const A = lhs(Math.max(gens.length, 1)), B = lhs(Math.max(gens.length, 1)), Th = lhs(Math.max(gens.length, 1));
  gens.forEach((s, k) => {
    const [u, v] = toDomain(cc.group, (2 * A[k] - 1) * Rr, (2 * B[k] - 1) * Rr);
    p[s.off] = u; p[s.off + 1] = v; p[s.off + 2] = Th[k] * C.HP;
  });
  const Ls = lhs(Math.max(lines.length, 1));
  lines.forEach((s, k) => {
    if (s.kind === 'cfree') p[s.off] = R() * C.HP;
    else p[s.off] = (2 * Ls[k] - 1) * Rr * (s.kind === 'dl' || s.kind === 'al' ? 0.95 : 1);
  });
  return p;
}
function scaleParams(cc, p, f) {
  for (const s of cc.slots) {
    if (s.kind === 'gen') { p[s.off] *= f; p[s.off + 1] *= f; }
    else if (s.kind !== 'cfree' && s.npar === 1) p[s.off] *= f;
  }
}

// continuation in L with fixed-L overlap minimisation
function continuation(cc, disc, p) {
  let L = L0, step = 0.02, lastP = Float64Array.from(p), lastL = null, evals = 0, steps = 0;
  const ETOL = 1e-13;
  while (steps < 60) {
    steps++;
    const r = C.lbfgs(C.symFixedL(cc, disc, L), p, { maxIter: 600, m: 10, ftarget: ETOL * 0.01 });
    evals += r.evals;
    if (r.f < ETOL) {
      lastP = Float64Array.from(p); lastL = L;
      const f = 1 - step; L *= f; scaleParams(cc, p, f);
    } else {
      if (lastL === null) { // initial size not relaxable: grow
        L *= 1.05; scaleParams(cc, p, 1.05); if (L > 8) break; continue;
      }
      step /= 2; if (step < 0.0015) break;
      p = Float64Array.from(lastP); L = lastL * (1 - step); scaleParams(cc, p, 1 - step);
    }
  }
  return { p: lastL === null ? p : lastP, L: lastL === null ? L : lastL, evals, steps };
}

const compiled = {}; for (const c of cells) compiled[c] = C.compileCell(c);
const stats = {}; const top = {};
for (const c of cells) { stats[c] = { starts: 0, ms: 0, evals: 0, best: Infinity, bestDisc: null, Ls: [], infeasibleStarts: 0, discCounts: {} }; top[c] = []; }
const resFile = fs.createWriteStream(path.join(outDir, 'results.jsonl'));
let frozen = 0;

function insertTop(c, rec) {
  const list = top[c];
  if (list.some((q) => Math.abs(q.Lf - rec.Lf) < 1e-7 && q.disc.join('') === rec.disc.join(''))) return;
  list.push(rec); list.sort((a, b) => a.Lf - b.Lf); if (list.length > TOPK) list.length = TOPK;
}
function writeState(done) {
  const summary = { runner: 'src/sym_search.js', seed, minutes, L0, cells, started: new Date(t0).toISOString(), wall_seconds: (Date.now() - t0) / 1000,
    status: done ? 'complete' : 'running', termination_reason: done ? 'wall-time budget exhausted' : null, frozen, per_cell: {} };
  for (const c of cells) {
    const s = stats[c]; const Ls = s.Ls.slice().sort((a, b) => a - b);
    const q = (f) => (Ls.length ? Ls[Math.min(Ls.length - 1, Math.floor(f * Ls.length))] : null);
    summary.per_cell[c] = { group: compiled[c].group, slots: C.CELLS[c].slots.join(','), np: compiled[c].np, starts: s.starts, cpu_seconds: s.ms / 1000,
      energy_evals: s.evals, best_L: isFinite(s.best) ? s.best : null, best_disc: s.bestDisc, q05: q(0.05), median: q(0.5),
      within_1em6_of_best: Ls.filter((x) => x - Ls[0] < 1e-6).length, within_0p01_of_best: Ls.filter((x) => x - Ls[0] < 0.01).length,
      disc_counts: s.discCounts };
  }
  fs.writeFileSync(path.join(outDir, 'summary.json'), JSON.stringify(summary, null, 1));
  fs.writeFileSync(path.join(outDir, 'top.json'), JSON.stringify(top));
}

let lastWrite = Date.now(), gi = 0;
while (Date.now() < deadline) {
  // equal-time allocation: pick the cell with least accumulated time
  let c = cells[0]; for (const x of cells) if (stats[x].ms < stats[c].ms) c = x;
  const cc = compiled[c]; const st = stats[c];
  const combos = 1 << cc.ndisc; const code = st.starts % combos;
  const disc = []; for (let k = 0; k < cc.ndisc; k++) disc.push((code >> k) & 1);
  const ts = Date.now();
  const p0 = randomStart(cc, L0);
  const cont = continuation(cc, disc, p0);
  const pol = C.polishSym(cc, disc, cont.p, cont.L, 400);
  const X = new Float64Array(C.N), Y = new Float64Array(C.N), T = new Float64Array(C.N);
  C.expand(cc, pol.p, disc, X, Y, T);
  const rep = C.repair(X, Y, T, pol.L);
  const ms = Date.now() - ts;
  st.starts++; st.ms += ms; st.evals += cont.evals + pol.evals;
  const dk = disc.join(''); st.discCounts[dk] = (st.discCounts[dk] || 0) + 1;
  const rec = { i: gi, cell: c, disc, Lpen: pol.L, Lf: rep.L, wall: rep.res.wall, pair: rep.res.pair, scale: rep.scale, cont_steps: cont.steps, evals: cont.evals + pol.evals, ms };
  resFile.write(JSON.stringify(rec) + '\n');
  st.Ls.push(rep.L);
  if (rep.L < st.best) { st.best = rep.L; st.bestDisc = dk; }
  insertTop(c, { Lf: rep.L, Lpen: pol.L, disc, params: Array.from(pol.p), start_index: gi, seed, wall: rep.res.wall, pair: rep.res.pair, config: C.exportConfig(rep.X, rep.Y, rep.T, rep.L) });
  if (rep.L < U - 1e-9 && rep.res.pair > -1e-12 && rep.res.wall > -1e-12) {
    frozen++;
    fs.mkdirSync(frozenDir, { recursive: true });
    fs.writeFileSync(path.join(frozenDir, `sym_${c}_seed${seed}_i${gi}.json`), JSON.stringify({ note: 'FREEZE: numerical L<U candidate', runner: 'src/sym_search.js', seed, cell: c, disc, start_index: gi, residuals: rep.res, config: C.exportConfig(rep.X, rep.Y, rep.T, rep.L) }, null, 1));
  }
  gi++;
  if (Date.now() - lastWrite > 60000) { writeState(false); lastWrite = Date.now(); }
}
writeState(true);
resFile.end();
console.log(JSON.stringify({ done: true, starts: gi, frozen, best: Object.fromEntries(cells.map((c) => [c, stats[c].best])) }));
