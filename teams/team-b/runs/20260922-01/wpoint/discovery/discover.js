'use strict';
// DISCOVERY ONLY (floating point, not a proof).  Double column generation for the
// weighted-unavoidable-point LP on a D4-symmetric lattice:
//   cover LP:  min sum_o n_o u_o   s.t.  sum_o |o cap S^d| u_o >= 1  for all placements S
//   pack  LP:  max sum_S x_S       s.t.  sum_S |o cap S^d| x_S <= n_o for all point orbits o
// S^d = concentric square of side 1-2d (d>0: robust cover; d<0: enlarged squares).
// Points live on the lattice (X/N, Y/N), 0<=X,Y<=M, L = M/N.
const fs = require('fs');
const { solveLP } = require('./lp.js');

function parseArgs() {
  const a = process.argv.slice(2); const o = {};
  for (let i = 0; i < a.length; i += 2) o[a[i].replace(/^--/, '')] = a[i + 1];
  return o;
}
const args = parseArgs();
const M = parseInt(args.M), N = parseInt(args.N);
const L = M / N;
const DELTA = parseFloat(args.delta || '0.0005');
const HIN = 0.5 - DELTA;                 // membership half-side
const OUT = args.out || 'state.json';
const MAXROUNDS = parseInt(args.rounds || '200');
const HMIN = parseFloat(args.hmin || '0.004');
const TOLP = parseFloat(args.tolp || '1e-6');
const TOLQ = parseFloat(args.tolq || '1e-6');
const MAXADDP = parseInt(args.maxaddp || '150');
const MAXADDQ = parseInt(args.maxaddq || '20');
const PSTEP = parseInt(args.pstep || '32');
const ROWKEEP = parseFloat(args.rowkeep || '0.97');
const WARM = (args.warm || '0') === '1';  // initial point lattice step (in 1/N units)
const log = (...s) => console.log(new Date().toISOString().slice(11, 19), ...s);

// ---------------- point orbits ----------------
function orbitOf(X, Y) {
  const im = [[X, Y], [M - X, Y], [X, M - Y], [M - X, M - Y], [Y, X], [M - Y, X], [Y, M - X], [M - Y, M - X]];
  const seen = new Set(); const pts = [];
  for (const [a, b] of im) { const k = a * (M + 1) + b; if (!seen.has(k)) { seen.add(k); pts.push([a, b]); } }
  return pts;
}
function canon(X, Y) { // representative with X <= Y <= M/2 (X,Y <= M-X etc)
  let a = Math.min(X, M - X), b = Math.min(Y, M - Y);
  if (a > b) { const t = a; a = b; b = t; }
  return [a, b];
}
let orbits = []; const orbitKey = new Map(); let nextOid = 0; let nextPid = 0; let roundNo = 0;
function addOrbit(X, Y) {
  const [a, b] = canon(X, Y); const k = a * (M + 1) + b;
  if (orbitKey.has(k)) return -1;
  const pts = orbitOf(a, b);
  orbits.push({ X: a, Y: b, pts, n: pts.length, u: 0, id: nextOid++, last: roundNo });
  orbitKey.set(k, orbits.length - 1);
  return orbits.length - 1;
}

// ---------------- placements ----------------
let placements = []; // {cx, cy, th, col:{idx,val}}
function rOf(th) { return (Math.abs(Math.cos(th)) + Math.abs(Math.sin(th))) / 2; }
function inSq(px, py, cx, cy, c, s, h) {
  const dx = px - cx, dy = py - cy;
  const a = dx * c + dy * s, b = -dx * s + dy * c;
  return Math.abs(a) <= h && Math.abs(b) <= h;
}
// bucket grid of active orbit points
const BK = 0.25; const NB = Math.ceil(L / BK) + 1;
let buckets = null;
function buildBuckets() {
  buckets = Array.from({ length: NB * NB }, () => []);
  orbits.forEach((o, oi) => {
    for (const [X, Y] of o.pts) {
      const x = X / N, y = Y / N;
      buckets[Math.floor(x / BK) * NB + Math.floor(y / BK)].push([x, y, oi]);
    }
  });
}
function pointsNear(cx, cy, rad) {
  const res = [];
  const i0 = Math.max(0, Math.floor((cx - rad) / BK)), i1 = Math.min(NB - 1, Math.floor((cx + rad) / BK));
  const j0 = Math.max(0, Math.floor((cy - rad) / BK)), j1 = Math.min(NB - 1, Math.floor((cy + rad) / BK));
  for (let i = i0; i <= i1; i++) for (let j = j0; j <= j1; j++) for (const p of buckets[i * NB + j]) res.push(p);
  return res;
}
function columnOf(pl) {
  const c = Math.cos(pl.th), s = Math.sin(pl.th);
  const cnt = new Map();
  for (const [x, y, oi] of pointsNear(pl.cx, pl.cy, 0.72)) {
    if (inSq(x, y, pl.cx, pl.cy, c, s, HIN)) cnt.set(oi, (cnt.get(oi) || 0) + 1);
  }
  const idx = Int32Array.from(cnt.keys()), val = Float64Array.from(cnt.values());
  return { idx, val };
}
function weightOf(cx, cy, th) { // current cover weight of placement (robust membership)
  const c = Math.cos(th), s = Math.sin(th); let w = 0;
  for (const [x, y, oi] of pointsNear(cx, cy, 0.72)) if (inSq(x, y, cx, cy, c, s, HIN)) w += orbits[oi].u;
  return w;
}

// ---------------- placement oracle: float branch and bound ----------------
function placementOracle(thr, hmin, maxRecord) {
  // per top-level box: branch-and-bound MINIMISATION of the robust cover weight,
  // pruning nodes whose surely-in weight >= min(thr, best-in-this-box).
  const recs = [];
  let nodes = 0;
  const G0 = 12, TG = 6;
  const half = L / 2;
  for (let ix = 0; ix < G0; ix++) for (let iy = 0; iy < G0; iy++) for (let it = 0; it < TG; it++) {
    const x0 = half * ix / G0, x1 = half * (ix + 1) / G0, y0 = half * iy / G0, y1 = half * (iy + 1) / G0;
    const t0 = Math.PI / 4 * it / TG, t1 = Math.PI / 4 * (it + 1) / TG;
    const xm0 = (x0 + x1) / 2, ym0 = (y0 + y1) / 2;
    const rad = 0.72 + Math.hypot(x1 - x0, y1 - y0) / 2;
    const cand = pointsNear(xm0, ym0, rad).filter(p => orbits[p[2]].u > 0).map(p => [p[0], p[1], orbits[p[2]].u]);
    const stack = [[x0, x1, y0, y1, t0, t1, cand, 0]];
    let best = thr, bestRec = null;
    while (stack.length) {
      let [a0, a1, b0, b1, s0, s1, cd, inh] = stack.pop();
      nodes++;
      if (inh >= best) continue;
      const r0 = rOf(s0);
      if (a0 < r0) a0 = r0; if (b0 < r0) b0 = r0;
      if (a0 > a1 || b0 > b1) continue;
      const xm = (a0 + a1) / 2, ym = (b0 + b1) / 2, tm = (s0 + s1) / 2;
      const hx = (a1 - a0) / 2, hy = (b1 - b0) / 2, ht = (s1 - s0) / 2;
      const c = Math.cos(tm), s = Math.sin(tm);
      let sure = 0; const und = [];
      for (const p of cd) {
        const dx = p[0] - xm, dy = p[1] - ym;
        const A = dx * c + dy * s, B = -dx * s + dy * c;
        const rho = Math.hypot(dx, dy);
        const ma = hx * (c + ht) + hy * (s + ht) + rho * ht;
        const mb = hx * (s + ht) + hy * (c + ht) + rho * ht;
        if (Math.abs(A) - ma > HIN || Math.abs(B) - mb > HIN) continue;
        if (Math.abs(A) + ma <= HIN && Math.abs(B) + mb <= HIN) sure += p[2];
        else und.push(p);
      }
      const tot = inh + sure;
      if (tot >= best) continue;
      // upper bound: evaluate at the (clipped) centre
      {
        const rr = rOf(tm);
        const cx = Math.max(xm, rr), cy = Math.max(ym, rr);
        if (cx <= half + 1e-12 && cy <= half + 1e-12) {
          let w = inh;
          for (const p of cd) if (inSq(p[0], p[1], cx, cy, c, s, HIN)) w += p[2];
          if (w < best) { best = w; bestRec = [w, cx, cy, tm]; }
        }
      }
      if (tot >= best) continue;
      const wt = 0.75 * (s1 - s0);
      const wmax = Math.max(a1 - a0, b1 - b0, wt);
      if (wmax < hmin) continue;
      if (wmax === a1 - a0) { const mm = (a0 + a1) / 2; stack.push([a0, mm, b0, b1, s0, s1, und, tot]); stack.push([mm, a1, b0, b1, s0, s1, und, tot]); }
      else if (wmax === b1 - b0) { const mm = (b0 + b1) / 2; stack.push([a0, a1, b0, mm, s0, s1, und, tot]); stack.push([a0, a1, mm, b1, s0, s1, und, tot]); }
      else { const mm = (s0 + s1) / 2; stack.push([a0, a1, b0, b1, s0, mm, und, tot]); stack.push([a0, a1, b0, b1, mm, s1, und, tot]); }
    }
    if (bestRec) recs.push(bestRec);
  }
  recs.sort((p, q) => p[0] - q[0]);
  const chosen = [];
  for (const r of recs) {
    let ok = true;
    for (const q of chosen) { if (Math.abs(q[1] - r[1]) < 0.01 && Math.abs(q[2] - r[2]) < 0.01 && Math.abs(q[3] - r[3]) < 0.02) { ok = false; break; } }
    if (ok) chosen.push(r);
    if (chosen.length >= maxRecord) break;
  }
  return { chosen, nviol: recs.length, nodes, minw: recs.length ? recs[0][0] : null };
}
// NOTE on the leaf evaluation above: inh already contains the weights of points that were
// surely-in at ancestors; those points were removed from cd.  cd = sure-at-this-node + undecided.

// ---------------- point oracle: coverage on the full lattice ----------------
function pointOracle(x, thr, maxAdd) {
  const cov = new Float64Array((M + 1) * (M + 1));
  const maps = [
    (a, b, t) => [a, b, t], (a, b, t) => [L - a, b, -t], (a, b, t) => [a, L - b, -t], (a, b, t) => [L - a, L - b, t],
    (a, b, t) => [b, a, -t], (a, b, t) => [L - b, a, t], (a, b, t) => [b, L - a, t], (a, b, t) => [L - b, L - a, -t]];
  placements.forEach((pl, j) => {
    if (!(x[j] > 1e-12)) return;
    const m8 = x[j] / 8;  // (1/8) sum over group elements (with multiplicity) -- see header
    for (const f of maps) {
      const [cx, cy, th] = f(pl.cx, pl.cy, pl.th);
      const c = Math.cos(th), s = Math.sin(th);
      const X0 = Math.max(0, Math.floor((cx - 0.72) * N)), X1 = Math.min(M, Math.ceil((cx + 0.72) * N));
      const Y0 = Math.max(0, Math.floor((cy - 0.72) * N)), Y1 = Math.min(M, Math.ceil((cy + 0.72) * N));
      for (let X = X0; X <= X1; X++) {
        const dx = X / N - cx;
        for (let Y = Y0; Y <= Y1; Y++) {
          const dy = Y / N - cy;
          const A = dx * c + dy * s, B = -dx * s + dy * c;
          if (Math.abs(A) <= HIN && Math.abs(B) <= HIN) cov[X * (M + 1) + Y] += m8;
        }
      }
    }
  });
  // coverage of the orbit (average over distinct images) = cov at rep since symmetric
  const cands = [];
  let maxc = 0;
  const H = Math.floor(M / 2);
  for (let X = 0; X <= H; X++) for (let Y = X; Y <= H; Y++) {
    const v = cov[X * (M + 1) + Y];
    if (v > maxc) maxc = v;
    if (v > thr && !orbitKey.has(X * (M + 1) + Y)) cands.push([v, X, Y]);
  }
  cands.sort((p, q) => q[0] - p[0]);
  const chosen = [];
  for (const cnd of cands) {
    let ok = true;
    for (const q of chosen) if (Math.abs(q[1] - cnd[1]) + Math.abs(q[2] - cnd[2]) < 0.03 * N) { ok = false; break; }
    if (ok) chosen.push(cnd);
    if (chosen.length >= maxAdd) break;
  }
  return { chosen, maxc, ncand: cands.length };
}

// ---------------- main loop ----------------
function newPl(cx, cy, th) { return { cx, cy, th, id: nextPid++, last: roundNo + 1, isNew: true }; }
function initState() {
  if (args.resume && fs.existsSync(args.resume)) {
    const st = JSON.parse(fs.readFileSync(args.resume));
    const s = L / (st.M / st.N);
    for (const [X, Y] of st.orbits) {
      if (st.M === M && st.N === N) addOrbit(X, Y);
      else addOrbit(Math.round(X / st.N * s * N), Math.round(Y / st.N * s * N));
    }
    for (const p of st.placements) {
      const [cx, cy, th] = p; const r = rOf(th);
      placements.push(newPl(Math.max(r, Math.min(L / 2, r + (cx - r) * s)), Math.max(r, Math.min(L / 2, r + (cy - r) * s)), th));
    }
    log('resumed', orbits.length, 'orbits', placements.length, 'placements');
    return;
  }
  const H = Math.floor(M / 2);
  for (let X = 0; X <= H; X += PSTEP) for (let Y = X; Y <= H; Y += PSTEP) addOrbit(X, Y);
  addOrbit(H, H);
  for (let k = 0; k <= 9; k++) {
    const th = Math.PI / 4 * k / 9; const r = rOf(th);
    for (let cx = r; cx <= L / 2 + 1e-9; cx += 0.2) for (let cy = r; cy <= L / 2 + 1e-9; cy += 0.2) placements.push(newPl(cx, cy, th));
  }
}

function main() {
  initState();
  let prevBasis = null;   // array of {t:'c'|'s', id}
  let prevOids = new Set();
  const AGE = parseInt(args.age || '2');
  let hmin = parseFloat(args.hmin0 || '0.02');
  for (let round = 0; round < MAXROUNDS; round++) {
    roundNo = round;
    buildBuckets();
    for (const pl of placements) pl.col = columnOf(pl);
    { // deduplicate identical columns (keep the older placement)
      const seenCol = new Map(); const kept = [];
      for (const pl of placements) {
        const key = Array.from(pl.col.idx).map((r, t) => r + ':' + pl.col.val[t]).sort().join(',');
        if (seenCol.has(key)) { const q = seenCol.get(key); if (pl.isNew) continue; if (q.isNew) { kept[kept.indexOf(q)] = pl; seenCol.set(key, pl); } continue; }
        seenCol.set(key, pl); kept.push(pl);
      }
      placements = kept;
    }
    const empty = placements.filter(pl => pl.col.idx.length === 0);
    if (empty.length) {
      for (const pl of empty) addOrbit(Math.round(pl.cx * N), Math.round(pl.cy * N));
      log('added centre points for', empty.length, 'empty placements');
      round--; continue;
    }
    const m = orbits.length;
    const b = orbits.map(o => o.n);
    // basis hint
    let hint = null;
    if (prevBasis) {
      const pIndex = new Map(placements.map((p, j) => [p.id, j]));
      const oIndex = new Map(orbits.map((o, i) => [o.id, i]));
      const used = new Set(); hint = [];
      for (const e of prevBasis) {
        if (e.t === 'c' && pIndex.has(e.id)) hint.push(pIndex.get(e.id));
        else if (e.t === 's' && oIndex.has(e.id)) { hint.push(-(oIndex.get(e.id) + 1)); used.add(oIndex.get(e.id)); }
      }
      for (let i = 0; i < m; i++) if (!prevOids.has(orbits[i].id)) hint.push(-(i + 1));
      if (hint.length !== m) hint = null;
    }
    const t0 = Date.now();
    const newCols = new Set(); placements.forEach((p, j) => { if (p.last === round && p.isNew) newCols.add(j); });
    const cPert = placements.map(p => 1 + 1e-7 * (((p.id * 0.6180339887498949) % 1)));
    const res = solveLP(m, placements.map(p => p.col), cPert, b, WARM ? { basisHint: hint, newCols } : {});
    res.obj = res.x.reduce((s, v) => s + v, 0);
    placements.forEach(p => { p.isNew = false; });
    prevOids = new Set(orbits.map(o => o.id));
    prevBasis = res.basis.map(j => j >= 0 ? { t: 'c', id: placements[j].id } : { t: 's', id: orbits[-j - 1].id });
    orbits.forEach((o, i) => { o.u = res.y[i]; if (o.u > 1e-12) o.last = round; });
    placements.forEach((p, j) => { if (res.x[j] > 1e-12) p.last = round; });
    const coverVal = orbits.reduce((s, o) => s + o.n * o.u, 0);
    lastSupport = [];
    placements.forEach((p, j) => { if (res.x[j] > 1e-12) lastSupport.push([p.cx, p.cy, p.th, res.x[j]]); });
    // coverage per row
    const covRow = new Float64Array(m);
    placements.forEach((pl, j) => { if (res.x[j] > 0) { const cl = pl.col; for (let t = 0; t < cl.idx.length; t++) covRow[cl.idx[t]] += res.x[j] * cl.val[t]; } });
    const po = placementOracle(1 - TOLP, hmin, MAXADDP);
    const qo = pointOracle(res.x, 1 + TOLQ, MAXADDQ);
    log(`round ${round}: m=${m} n=${placements.length} obj=${res.obj.toFixed(7)} it=${res.iters} ${res.status}${res.hintUsed ? ' warm' : ''}${res.dualFailed ? ' DF:' + res.dualFailed : ''}${res.hintStats || ''} (${Date.now() - t0}ms) | viol=${po.nviol} minw=${po.minw && po.minw.toFixed(5)} nodes=${po.nodes} hmin=${hmin} | maxcov=${qo.maxc.toFixed(5)} ncand=${qo.ncand}`);
    // pruning (age based): nonbasic slack columns / rows
    const basicC = new Set(prevBasis.filter(e => e.t === 'c').map(e => e.id));
    const basicS = new Set(prevBasis.filter(e => e.t === 's').map(e => e.id));
    placements = placements.filter((p, j) => basicC.has(p.id) || round - p.last < AGE || weightOf(p.cx, p.cy, p.th) < 1.003);
    const keepO = orbits.filter((o, i) => !basicS.has(o.id) || round - o.last < AGE || covRow[i] / o.n > 0.997);
    if (keepO.length !== orbits.length) {
      orbits = []; orbitKey.clear();
      for (const o of keepO) { orbits.push(o); orbitKey.set(o.X * (M + 1) + o.Y, orbits.length - 1); }
    }
    for (const r of po.chosen) placements.push(newPl(r[1], r[2], r[3]));
    for (const q of qo.chosen) addOrbit(q[1], q[2]);
    const state = {
      M, N, L, DELTA, round, lpObj: res.obj, coverVal, placementViol: po.nviol, minw: po.minw, maxcov: qo.maxc, hmin,
      orbits: orbits.map(o => [o.X, o.Y, o.n, o.u]),
      placements: placements.map(p => [p.cx, p.cy, p.th]),
      support: placements0support(res),
    };
    fs.writeFileSync(OUT, JSON.stringify(state));
    if (po.chosen.length === 0 && qo.chosen.length === 0) {
      if (hmin > HMIN * 1.0001) { hmin = Math.max(HMIN, hmin / 2); log('refining hmin ->', hmin); continue; }
      log('converged'); break;
    }
  }
}
let lastSupport = [];
function placements0support(res) { return lastSupport; }
main();
