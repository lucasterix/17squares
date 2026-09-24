'use strict';
// DISCOVERY ONLY (floating point; NOT a proof).  Team B worker `thresh`, run 20260924-02.
// mdisc.js = tdisc.js + (a) --wpstate: start from a Team B `wpoint` discovery state (frozen float
// point orbits on the 1/LAT lattice and its placement pool), (b) --noscan 1: no new point orbits
// (identical point set for the point-only / mixed comparison), (c) triple-oracle windows scaled
// by LAT/256.  Everything else is tdisc.js unchanged.
// Row/column generation for the D4-symmetric MIXED charging LP on strict cores:
//   cover: min sum_r b_r y_r   s.t.  sum_r A[r][s] y_r >= 1   for all parent poses s
//   pack : max sum_s x_s       s.t.  sum_s A[r][s] x_s <= b_r for all feature orbits r
// Feature orbits r (under the 8 symmetries of the container):
//   'P' point orbits      : A[r][s] = number of points of the orbit in core(s)
//   'T' 2-of-3 orbits     : A[r][s] = number of triples of the orbit with >= 2 members in core(s)
// b_r = orbit size (capacity floor(m/k) = 1 per feature).  core(s) = concentric square of half
// side HD with the orientation of the parent unit square s.  Sites on the lattice (X,Y)/LAT.
// Oracles: float branch-and-bound over parent poses (rows), lattice coverage scan (new point
// orbits), coordinate-ascent triple search (new 2-of-3 orbits).  The exact certificate is decided
// only by ../thr_verify.py.
const fs = require('fs');
const { solveLP } = require('./lp2.js');

function parseArgs() { const a = process.argv.slice(2); const o = {}; for (let i = 0; i < a.length; i += 2) o[a[i].replace(/^--/, '')] = a[i + 1]; return o; }
const args = parseArgs();
const [LM, LN] = args.L.split('/').map(Number);
const L = LM / LN;
const LAT = parseInt(args.lat || '256');
const MLAT = LM * LAT / LN;                       // container side in lattice units
if (!Number.isInteger(MLAT)) throw new Error('L*LAT must be an integer');
const HD = parseFloat(args.hd || '0.4997');       // discovery core half side
const RADC = HD * Math.SQRT2 + 1e-9;              // circumscribed radius of a core
const TRI = (args.tri || '0') === '1';
const OUT = args.out || 'state.json';
const MAXROUNDS = parseInt(args.rounds || '300');
const HMIN = parseFloat(args.hmin || '0.002');
const TOLP = parseFloat(args.tolp || '1e-6');
const TOLQ = parseFloat(args.tolq || '1e-6');
const TOLT = parseFloat(args.tolt || '1e-4');
const MAXADDP = parseInt(args.maxaddp || '200');
const MAXADDQ = parseInt(args.maxaddq || '30');
const MAXADDT = parseInt(args.maxaddt || '40');
const NSEEDS = parseInt(args.seeds || '400');
const AGE = parseInt(args.age || '3');
const FREEZEP = (args.freezep || '0') === '1';    // never drop point orbits
const TIMELIMIT = parseFloat(args.minutes || '30') * 60000;
const SEED0 = parseInt(args.seed || '12345');
const NOSCAN = (args.noscan || '0') === '1';
const WPBASIS = (args.wpbasis || '0') === '1' && !!args.wpstate && !args.resume;
let resumeBasis = null;  // basis (by placement id / row key) saved in a resumed state
const dupOf = new Map();   // placement id removed as a duplicate column -> kept id
const WSC = Math.max(1, Math.round(LAT / 256));   // triple-oracle window scale
const T_START = Date.now();
const log = (...s) => console.log(new Date().toISOString().slice(11, 19), ...s);

// deterministic RNG (mulberry32)
let rngState = SEED0 >>> 0;
function rnd() { rngState = (rngState + 0x6D2B79F5) >>> 0; let t = rngState; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }

// ---------------- sites ----------------
const SX = [], SY = [], SKEY = new Map();
function lkey(X, Y) { return X * (MLAT + 1) + Y; }
function getSite(X, Y) {
  const k = lkey(X, Y); let i = SKEY.get(k);
  if (i === undefined) { i = SX.length; SX.push(X); SY.push(Y); SKEY.set(k, i); }
  return i;
}
const D4 = [(X, Y) => [X, Y], (X, Y) => [MLAT - X, Y], (X, Y) => [X, MLAT - Y], (X, Y) => [MLAT - X, MLAT - Y],
  (X, Y) => [Y, X], (X, Y) => [MLAT - Y, X], (X, Y) => [Y, MLAT - X], (X, Y) => [MLAT - Y, MLAT - X]];

// ---------------- feature orbits (rows) ----------------
let rows = []; let rowKey = new Map(); let roundNo = 0;
function canonPt(X, Y) { let a = Math.min(X, MLAT - X), b = Math.min(Y, MLAT - Y); if (a > b) { const t = a; a = b; b = t; } return [a, b]; }
function addPointOrbit(X, Y) {
  const [a, b] = canonPt(X, Y); const key = 'P' + lkey(a, b);
  if (rowKey.has(key)) return -1;
  const seen = new Set(); const sites = [];
  for (const f of D4) { const [u, v] = f(a, b); const k = lkey(u, v); if (!seen.has(k)) { seen.add(k); sites.push(getSite(u, v)); } }
  rows.push({ type: 'P', key, rep: [a, b], sites, n: sites.length, y: 0, last: roundNo + 1 });
  rowKey.set(key, rows.length - 1);
  return rows.length - 1;
}
function triImages(P) { // P = [[X,Y],[X,Y],[X,Y]]
  const imgs = new Map();
  for (const f of D4) {
    const ks = P.map(([X, Y]) => { const [u, v] = f(X, Y); return lkey(u, v); }).sort((p, q) => p - q);
    imgs.set(ks.join(','), ks);
  }
  return imgs;
}
function addTriOrbit(P) {
  for (const [X, Y] of P) if (X < 0 || Y < 0 || X > MLAT || Y > MLAT) return -1;
  const ks0 = P.map(([X, Y]) => lkey(X, Y));
  if (new Set(ks0).size < 3) return -1;
  const imgs = triImages(P);
  const keys = Array.from(imgs.keys()).sort();
  const key = 'T' + keys[0];
  if (rowKey.has(key)) return -1;
  const tris = [];
  for (const ks of imgs.values()) tris.push(ks.map(k => getSite(Math.floor(k / (MLAT + 1)), k % (MLAT + 1))));
  rows.push({ type: 'T', key, rep: P.map(p => p.slice()), tris, n: tris.length, y: 0, last: roundNo + 1 });
  rowKey.set(key, rows.length - 1);
  return rows.length - 1;
}

// per-round indices: site -> point row, site -> list of global triple ids
let siteP = null, siteT = null, TRow = null, TList = null;
function buildIndex() {
  siteP = new Int32Array(SX.length).fill(-1);
  siteT = Array.from({ length: SX.length }, () => []);
  TRow = []; TList = [];
  rows.forEach((r, ri) => {
    if (r.type === 'P') for (const i of r.sites) siteP[i] = ri;
    else for (const t of r.tris) { const g = TRow.length; TRow.push(ri); TList.push(t); for (const i of t) siteT[i].push(g); }
  });
}
// buckets of sites that belong to at least one row
const BK = 0.25; const NB = Math.ceil(L / BK) + 2;
let buckets = null;
function buildBuckets() {
  buckets = Array.from({ length: NB * NB }, () => []);
  for (let i = 0; i < SX.length; i++) {
    if (siteP[i] < 0 && siteT[i].length === 0) continue;
    const x = SX[i] / LAT, y = SY[i] / LAT;
    buckets[Math.min(NB - 1, Math.floor(x / BK)) * NB + Math.min(NB - 1, Math.floor(y / BK))].push(i);
  }
}
function sitesNear(cx, cy, rad) {
  const res = [];
  const i0 = Math.max(0, Math.floor((cx - rad) / BK)), i1 = Math.min(NB - 1, Math.floor((cx + rad) / BK));
  const j0 = Math.max(0, Math.floor((cy - rad) / BK)), j1 = Math.min(NB - 1, Math.floor((cy + rad) / BK));
  for (let i = i0; i <= i1; i++) for (let j = j0; j <= j1; j++) for (const p of buckets[i * NB + j]) res.push(p);
  return res;
}
function inCore(px, py, cx, cy, c, s, h) { const dx = px - cx, dy = py - cy; const a = dx * c + dy * s, b = -dx * s + dy * c; return Math.abs(a) <= h && Math.abs(b) <= h; }

// ---------------- placements ----------------
let placements = []; let nextPid = 0;
function rOf(th) { return (Math.abs(Math.cos(th)) + Math.abs(Math.sin(th))) / 2; }
function newPl(cx, cy, th) { return { cx, cy, th, c: Math.cos(th), s: Math.sin(th), id: nextPid++, last: roundNo + 1 }; }
const tcount = new Int32Array(1 << 22); // scratch counters for triple ids
function columnOf(pl) {
  const cnt = new Map(); const touched = [];
  for (const i of sitesNear(pl.cx, pl.cy, RADC)) {
    if (!inCore(SX[i] / LAT, SY[i] / LAT, pl.cx, pl.cy, pl.c, pl.s, HD)) continue;
    if (siteP[i] >= 0) cnt.set(siteP[i], (cnt.get(siteP[i]) || 0) + 1);
    for (const g of siteT[i]) { if (tcount[g] === 0) touched.push(g); if (++tcount[g] === 2) cnt.set(TRow[g], (cnt.get(TRow[g]) || 0) + 1); }
  }
  for (const g of touched) tcount[g] = 0;
  return { idx: Int32Array.from(cnt.keys()), val: Float64Array.from(cnt.values()) };
}

// ---------------- charge (for the oracle) ----------------
let siteW = null, TW = null;
function setWeights() {
  siteW = new Float64Array(SX.length);
  for (let i = 0; i < SX.length; i++) siteW[i] = siteP[i] >= 0 ? rows[siteP[i]].y : 0;
  TW = new Float64Array(TRow.length);
  for (let g = 0; g < TRow.length; g++) TW[g] = rows[TRow[g]].y;
}
function chargeAt(cx, cy, th, cand) {
  const c = Math.cos(th), s = Math.sin(th); let w = 0; const touched = [];
  for (const i of cand) {
    if (!inCore(SX[i] / LAT, SY[i] / LAT, cx, cy, c, s, HD)) continue;
    w += siteW[i];
    for (const g of siteT[i]) { if (TW[g] <= 0) continue; if (tcount[g] === 0) touched.push(g); if (++tcount[g] === 2) w += TW[g]; }
  }
  for (const g of touched) tcount[g] = 0;
  return w;
}

// ---------------- placement oracle: float branch and bound ----------------
function placementOracle(thr, hmin, maxRecord) {
  const recs = []; let nodes = 0;
  const G0 = 12, TG = 6, half = L / 2;
  for (let ix = 0; ix < G0; ix++) for (let iy = 0; iy < G0; iy++) for (let it = 0; it < TG; it++) {
    const x0 = half * ix / G0, x1 = half * (ix + 1) / G0, y0 = half * iy / G0, y1 = half * (iy + 1) / G0;
    const t0 = Math.PI / 4 * it / TG, t1 = Math.PI / 4 * (it + 1) / TG;
    const rad = RADC + Math.hypot(x1 - x0, y1 - y0) / 2 + 0.01;
    const all = sitesNear((x0 + x1) / 2, (y0 + y1) / 2, rad).filter(i => siteW[i] > 0 || siteT[i].some(g => TW[g] > 0));
    const stack = [[x0, x1, y0, y1, t0, t1, all, 0, new Map()]];
    let best = thr, bestRec = null;
    while (stack.length) {
      let [a0, a1, b0, b1, s0, s1, cd, inh, tc] = stack.pop();
      nodes++;
      if (inh >= best) continue;
      const r0 = rOf(s0);
      if (a0 < r0) a0 = r0; if (b0 < r0) b0 = r0;
      if (a0 > a1 || b0 > b1) continue;
      const xm = (a0 + a1) / 2, ym = (b0 + b1) / 2, tm = (s0 + s1) / 2;
      const hx = (a1 - a0) / 2, hy = (b1 - b0) / 2, ht = (s1 - s0) / 2;
      const c = Math.cos(tm), s = Math.sin(tm);
      let sure = 0; const und = []; let ntc = tc; let copied = false;
      for (const i of cd) {
        const dx = SX[i] / LAT - xm, dy = SY[i] / LAT - ym;
        const A = dx * c + dy * s, B = -dx * s + dy * c;
        const rho = Math.hypot(dx, dy) + hx + hy;
        const ma = hx * (Math.abs(c) + ht) + hy * (Math.abs(s) + ht) + rho * ht;
        const mb = hx * (Math.abs(s) + ht) + hy * (Math.abs(c) + ht) + rho * ht;
        if (Math.abs(A) - ma > HD || Math.abs(B) - mb > HD) continue;
        if (Math.abs(A) + ma <= HD && Math.abs(B) + mb <= HD) {
          sure += siteW[i];
          for (const g of siteT[i]) {
            if (TW[g] <= 0) continue;
            if (!copied) { ntc = new Map(tc); copied = true; }
            const v = (ntc.get(g) || 0) + 1; ntc.set(g, v); if (v === 2) sure += TW[g];
          }
        } else und.push(i);
      }
      const tot = inh + sure;
      if (tot >= best) continue;
      // sample evaluations (actual charge at concrete legal poses)
      for (const tt of [tm, s0, s1]) {
        const r2 = rOf(tt);
        for (const [ex, ey] of (tt === tm ? [[xm, ym]] : [[a0, b0], [a1, b0], [a0, b1], [a1, b1]])) {
          const cx2 = Math.max(ex, r2), cy2 = Math.max(ey, r2);
          if (cx2 > half + 1e-12 || cy2 > half + 1e-12) continue;
          const w = chargeAt(cx2, cy2, tt, all);
          if (w < best) { best = w; bestRec = [w, cx2, cy2, tt]; }
        }
      }
      if (tot >= best) continue;
      const wmax = Math.max(a1 - a0, b1 - b0, 0.75 * (s1 - s0));
      if (wmax < hmin) continue;
      if (wmax === a1 - a0) { const mm = (a0 + a1) / 2; stack.push([a0, mm, b0, b1, s0, s1, und, tot, ntc]); stack.push([mm, a1, b0, b1, s0, s1, und, tot, ntc]); }
      else if (wmax === b1 - b0) { const mm = (b0 + b1) / 2; stack.push([a0, a1, b0, mm, s0, s1, und, tot, ntc]); stack.push([a0, a1, mm, b1, s0, s1, und, tot, ntc]); }
      else { const mm = (s0 + s1) / 2; stack.push([a0, a1, b0, b1, s0, mm, und, tot, ntc]); stack.push([a0, a1, b0, b1, mm, s1, und, tot, ntc]); }
    }
    if (bestRec) recs.push(bestRec);
  }
  recs.sort((p, q) => p[0] - q[0]);
  const chosen = [];
  for (const r of recs) {
    if (chosen.some(q => Math.abs(q[1] - r[1]) < 0.01 && Math.abs(q[2] - r[2]) < 0.01 && Math.abs(q[3] - r[3]) < 0.02)) continue;
    chosen.push(r); if (chosen.length >= maxRecord) break;
  }
  return { chosen, nviol: recs.length, nodes, minw: recs.length ? recs[0][0] : null };
}

// ---------------- the D4-expanded support family ----------------
const MAPS = [
  (a, b, t) => [a, b, t], (a, b, t) => [L - a, b, -t], (a, b, t) => [a, L - b, -t], (a, b, t) => [L - a, L - b, t],
  (a, b, t) => [b, a, -t], (a, b, t) => [L - b, a, t], (a, b, t) => [b, L - a, t], (a, b, t) => [L - b, L - a, -t]];
function sqKey(cx, cy, th) { let t = th % (Math.PI / 2); if (t < 0) t += Math.PI / 2; if (t > Math.PI / 2 - 1e-12) t = 0; return Math.round(cx * 1e9) + ',' + Math.round(cy * 1e9) + ',' + Math.round(t * 1e9); }
function familyOf(x) {
  const fam = [];
  placements.forEach((pl, j) => {
    if (!(x[j] > 1e-12)) return;
    const seen = new Set(); const imgs = [];
    for (const f of MAPS) { const [cx, cy, th] = f(pl.cx, pl.cy, pl.th); const k = sqKey(cx, cy, th); if (!seen.has(k)) { seen.add(k); imgs.push([cx, cy, th]); } }
    const mass = x[j] / imgs.length;
    for (const [cx, cy, th] of imgs) fam.push({ cx, cy, th, c: Math.cos(th), s: Math.sin(th), m: mass, j });
  });
  return fam;
}
// buckets of family members by centre
function famBuckets(fam) {
  const FB = 0.5, NF = Math.ceil(L / FB) + 2; const grid = Array.from({ length: NF * NF }, () => []);
  fam.forEach((q, k) => grid[Math.min(NF - 1, Math.floor(q.cx / FB)) * NF + Math.min(NF - 1, Math.floor(q.cy / FB))].push(k));
  return function near(px, py) {
    const res = [];
    const i0 = Math.max(0, Math.floor((px - RADC) / FB)), i1 = Math.min(NF - 1, Math.floor((px + RADC) / FB));
    const j0 = Math.max(0, Math.floor((py - RADC) / FB)), j1 = Math.min(NF - 1, Math.floor((py + RADC) / FB));
    for (let i = i0; i <= i1; i++) for (let j = j0; j <= j1; j++) for (const k of grid[i * NF + j]) res.push(k);
    return res;
  };
}

// ---------------- point-site oracle: lattice coverage scan ----------------
function scanOracle(fam, thr, maxAdd) {
  const Mh = Math.floor(MLAT / 2) + 1;
  const cov = new Float64Array(Mh * Mh);
  for (const q of fam) {
    const X0 = Math.max(0, Math.floor((q.cx - RADC) * LAT)), X1 = Math.min(Mh - 1, Math.ceil((q.cx + RADC) * LAT));
    const Y0 = Math.max(0, Math.floor((q.cy - RADC) * LAT)), Y1 = Math.min(Mh - 1, Math.ceil((q.cy + RADC) * LAT));
    for (let X = X0; X <= X1; X++) {
      const dx = X / LAT - q.cx;
      for (let Y = Math.max(Y0, X); Y <= Y1; Y++) {
        const dy = Y / LAT - q.cy;
        const A = dx * q.c + dy * q.s, B = -dx * q.s + dy * q.c;
        if (Math.abs(A) <= HD && Math.abs(B) <= HD) cov[X * Mh + Y] += q.m;
      }
    }
  }
  const cands = []; let maxc = 0;
  for (let X = 0; X < Mh; X++) for (let Y = X; Y < Mh; Y++) {
    const v = cov[X * Mh + Y]; if (v > maxc) maxc = v;
    if (v > thr && !rowKey.has('P' + lkey(X, Y))) cands.push([v, X, Y]);
  }
  cands.sort((p, q) => q[0] - p[0]);
  const chosen = [];
  for (const cnd of cands) {
    if (chosen.some(q => Math.abs(q[1] - cnd[1]) + Math.abs(q[2] - cnd[2]) < 0.03 * LAT)) continue;
    chosen.push(cnd); if (chosen.length >= maxAdd) break;
  }
  return { chosen, maxc, ncand: cands.length };
}

// ---------------- 2-of-3 oracle: triangle seeds + coordinate ascent ----------------
function triOracle(fam, thr, maxAdd, nSeeds) {
  if (!fam.length) return { chosen: [], best: 0, nviol: 0 };
  const near = famBuckets(fam);
  const memb = (X, Y) => { const px = X / LAT, py = Y / LAT; const r = []; for (const k of near(px, py)) { const q = fam[k]; if (inCore(px, py, q.cx, q.cy, q.c, q.s, HD)) r.push(k); } return r; };
  const f3 = (P) => { const cnt = new Map(); for (const p of P) for (const k of memb(p[0], p[1])) cnt.set(k, (cnt.get(k) || 0) + 1); let v = 0; for (const [k, c] of cnt) if (c >= 2) v += fam[k].m; return v; };
  // cumulative masses for sampling
  const cum = new Float64Array(fam.length); let tot = 0; fam.forEach((q, k) => { tot += q.m; cum[k] = tot; });
  const pick = () => { const u = rnd() * tot; let lo = 0, hi = fam.length - 1; while (lo < hi) { const md = (lo + hi) >> 1; if (cum[md] < u) lo = md + 1; else hi = md; } return lo; };
  const randIn = (q) => { const a = (rnd() * 2 - 1) * HD, b = (rnd() * 2 - 1) * HD; return [q.cx + a * q.c - b * q.s, q.cy + a * q.s + b * q.c]; };
  const inQ = (p, q) => inCore(p[0], p[1], q.cx, q.cy, q.c, q.s, HD);
  const sampleIn = (qa, qb, qnot) => {
    for (let t = 0; t < 60; t++) { const p = randIn(qa); if (inQ(p, qb) && (!qnot || !inQ(p, qnot))) return p; }
    for (let t = 0; t < 60; t++) { const p = randIn(qa); if (inQ(p, qb)) return p; }
    return null;
  };
  const found = new Map(); let best = 0; let evals = 0;
  for (let sd = 0; sd < nSeeds; sd++) {
    const k1 = pick(); const q1 = fam[k1];
    const nb = near(q1.cx, q1.cy).filter(k => k !== k1 && Math.hypot(fam[k].cx - q1.cx, fam[k].cy - q1.cy) < 2 * RADC);
    if (nb.length < 2) continue;
    const q2 = fam[nb[Math.floor(rnd() * nb.length)]];
    const nb2 = nb.filter(k => fam[k] !== q2 && Math.hypot(fam[k].cx - q2.cx, fam[k].cy - q2.cy) < 2 * RADC);
    if (!nb2.length) continue;
    const q3 = fam[nb2[Math.floor(rnd() * nb2.length)]];
    const a = sampleIn(q1, q2, q3), b = sampleIn(q2, q3, q1), c = sampleIn(q1, q3, q2);
    if (!a || !b || !c) continue;
    let P = [a, b, c].map(p => [Math.max(0, Math.min(MLAT, Math.round(p[0] * LAT))), Math.max(0, Math.min(MLAT, Math.round(p[1] * LAT)))]);
    let val = f3(P);
    // coordinate ascent on the lattice with shrinking windows
    for (const [R, st] of [[24 * WSC, 4 * WSC], [8 * WSC, 2 * WSC], [4 * WSC, WSC], [2 * WSC, WSC], [2, 1]]) {
      let improved = true; let guard = 0;
      while (improved && guard++ < 4) {
        improved = false;
        for (let w = 0; w < 3; w++) {
          const o1 = P[(w + 1) % 3], o2 = P[(w + 2) % 3];
          const m1 = new Set(memb(o1[0], o1[1])), m2 = memb(o2[0], o2[1]);
          let base = 0; const one = [];
          for (const k of m2) if (m1.has(k)) base += fam[k].m; else one.push(k);
          const m2s = new Set(m2); for (const k of m1) if (!m2s.has(k)) one.push(k);
          let bv = -1, bp = null;
          for (let dX = -R; dX <= R; dX += st) for (let dY = -R; dY <= R; dY += st) {
            const X = P[w][0] + dX, Y = P[w][1] + dY;
            if (X < 0 || Y < 0 || X > MLAT || Y > MLAT) continue;
            if ((X === o1[0] && Y === o1[1]) || (X === o2[0] && Y === o2[1])) continue;
            const px = X / LAT, py = Y / LAT; let v = base; evals++;
            for (const k of one) { const q = fam[k]; if (inCore(px, py, q.cx, q.cy, q.c, q.s, HD)) v += q.m; }
            if (v > bv + 1e-12) { bv = v; bp = [X, Y]; }
          }
          if (bp && bv > val + 1e-12) { P[w] = bp; val = bv; improved = true; }
        }
      }
    }
    if (val > best) best = val;
    if (val > thr) {
      const imgs = triImages(P); const key = 'T' + Array.from(imgs.keys()).sort()[0];
      if (!rowKey.has(key) && (!found.has(key) || found.get(key)[0] < val)) found.set(key, [val, P]);
    }
  }
  const chosen = Array.from(found.values()).sort((p, q) => q[0] - p[0]).slice(0, maxAdd);
  return { chosen, best, nviol: found.size, evals };
}

// ---------------- state ----------------
function saveState(extra) {
  const st = Object.assign({ L: args.L, LAT, HD, TRI, round: roundNo, nextPid,
    rows: rows.map(r => ({ type: r.type, rep: r.rep, y: r.y, last: r.last })),
    placements: placements.map(p => [p.cx, p.cy, p.th, p.id, p.last]) }, extra || {});
  const txt = JSON.stringify(st);
  fs.writeFileSync(OUT + '.tmp', txt);
  for (let k = 0; ; k++) {   // Windows: the rename can fail transiently (EPERM from a scanner lock)
    try { fs.renameSync(OUT + '.tmp', OUT); break; }
    catch (e) { if (k >= 20) { fs.writeFileSync(OUT, txt); break; } const t = Date.now(); while (Date.now() - t < 250) { /* wait */ } }
  }
}
function loadState(file) {
  const st = JSON.parse(fs.readFileSync(file));
  if (st.L !== args.L || st.LAT !== LAT) {
    // rescale from another L (same LAT): scale site coordinates and placements
    const [a, b] = st.L.split('/').map(Number); const Lold = a / b; const sc = L / Lold;
    for (const r of st.rows) {
      if (r.type === 'P') addPointOrbit(Math.round(r.rep[0] * sc * LAT / st.LAT), Math.round(r.rep[1] * sc * LAT / st.LAT));
      else if (TRI || args.keeptri === '1') addTriOrbit(r.rep.map(p => [Math.round(p[0] * sc * LAT / st.LAT), Math.round(p[1] * sc * LAT / st.LAT)]));
    }
    for (const p of st.placements) { const r = rOf(p[2]); placements.push(newPl(Math.max(r, Math.min(L / 2, r + (p[0] - r) * sc)), Math.max(r, Math.min(L / 2, r + (p[1] - r) * sc)), p[2])); }
  } else {
    for (const r of st.rows) {
      let ri = -1;
      if (r.type === 'P') ri = addPointOrbit(r.rep[0], r.rep[1]);
      else if (TRI || args.keeptri === '1') ri = addTriOrbit(r.rep);
      if (ri >= 0) { rows[ri].y = r.y; rows[ri].last = r.last; }
    }
    for (const p of st.placements) { const pl = newPl(p[0], p[1], p[2]); if (p[3] !== undefined) pl.id = p[3]; placements.push(pl); }
    nextPid = Math.max(nextPid, st.nextPid || 0);
    if (st.basisIds && st.basisRowsSeen) resumeBasis = { ids: st.basisIds, seen: st.basisRowsSeen };
  }
  log('resumed from', file, ':', rows.length, 'rows', placements.length, 'placements');
}
function loadWpState(file) {
  // wpoint state: orbits [x, y, n, u] (float, must lie on the 1/LAT lattice), placements [cx, cy, th]
  const st = JSON.parse(fs.readFileSync(file));
  const [a, b] = args.L.split('/').map(Number);
  if (st.Lstr !== args.L) throw new Error('wpstate L ' + st.Lstr + ' differs from ' + args.L);
  let nr = 0;
  for (const o of st.orbits) {
    const X = Math.round(o[0] * LAT), Y = Math.round(o[1] * LAT);
    if (Math.abs(X - o[0] * LAT) > 1e-6 || Math.abs(Y - o[1] * LAT) > 1e-6) throw new Error('orbit off lattice');
    const ri = addPointOrbit(X, Y);
    if (ri >= 0) { rows[ri].y = o[3]; if (rows[ri].n !== o[2]) throw new Error('orbit size mismatch'); nr++; }
  }
  const pl = args.wpsupport === '1' ? st.support : st.placements;
  for (const p of pl) placements.push(newPl(p[0], p[1], p[2]));
  log('loaded wpoint state', file, ':', nr, 'point orbits,', pl.length, 'placements');
}
function initState() {
  if (args.resume && fs.existsSync(args.resume)) { loadState(args.resume); return; }
  if (args.wpstate) { loadWpState(args.wpstate); return; }
  const step = Math.round(LAT / 8);
  for (let X = 0; X <= MLAT / 2; X += step) for (let Y = X; Y <= MLAT / 2; Y += step) addPointOrbit(X, Y);
  addPointOrbit(Math.floor(MLAT / 2), Math.floor(MLAT / 2));
  for (let k = 0; k <= 9; k++) {
    const th = Math.PI / 4 * k / 9; const r = rOf(th);
    for (let cx = r; cx <= L / 2 + 1e-9; cx += 0.2) for (let cy = r; cy <= L / 2 + 1e-9; cy += 0.2) placements.push(newPl(cx, cy, th));
  }
}

// ---------------- main loop ----------------
function main() {
  initState();
  if (args.extra) {
    for (const f of args.extra.split(',')) {
      if (!fs.existsSync(f)) continue;
      const ex = JSON.parse(fs.readFileSync(f));
      const list = ex.fails || ex;
      let n = 0;
      for (const e of list) { const th = 2 * Math.atan(e[2]); const r = rOf(th); if (th > Math.PI / 4 + 1e-12) continue; placements.push(newPl(Math.min(L / 2, Math.max(e[0], r)), Math.min(L / 2, Math.max(e[1], r)), th)); n++; }
      log('added', n, 'extra placements from', f);
    }
  }
  if (args.inittri && TRI) {  // optional file with triples [[X,Y],[X,Y],[X,Y]] to seed
    const tl = JSON.parse(fs.readFileSync(args.inittri)); for (const P of tl) addTriOrbit(P);
  }
  let hmin = parseFloat(args.hmin0 || '0.01');
  let prevBasis = null;
  if (WPBASIS) {   // warm start from the wpoint state's final basis (placement ids = load order)
    const st = JSON.parse(fs.readFileSync(args.wpstate));
    prevBasis = st.basis.map(e => e >= 0 ? { p: e } : { r: rows[-e - 1].key });
    prevBasis.rowsSeen = new Set(rows.map(r => r.key));
    log('warm basis hint from wpstate:', st.basis.length, 'entries');
  }
  if (!prevBasis && resumeBasis) {
    prevBasis = resumeBasis.ids.map(([t, v]) => t === 'p' ? { p: v } : { r: v });
    prevBasis.rowsSeen = new Set(resumeBasis.seen);
    log('warm basis hint from resumed state:', prevBasis.length, 'entries');
  }
  let lastObj = null;
  for (let round = 0; round < MAXROUNDS; round++) {
    roundNo = round;
    buildIndex(); buildBuckets();
    for (const pl of placements) pl.col = columnOf(pl);
    { // dedupe identical columns
      const seen = new Map(); const kept = [];
      for (const pl of placements) { const key = Array.from(pl.col.idx).map((r, t) => r + ':' + pl.col.val[t]).sort().join(','); if (seen.has(key)) { dupOf.set(pl.id, seen.get(key)); continue; } seen.set(key, pl.id); kept.push(pl); }
      placements = kept;
    }
    const empty = placements.filter(pl => pl.col.idx.length === 0);
    if (empty.length) { for (const pl of empty) addPointOrbit(Math.round(pl.cx * LAT), Math.round(pl.cy * LAT)); log('added centre points for', empty.length, 'empty placements'); round--; continue; }
    const m = rows.length;
    const t0 = Date.now();
    const cPert = placements.map(p => 1 + 1e-7 * (((p.id * 0.6180339887498949) % 1)));
    // warm start hint from the previous basis (by ids), filled with slacks
    let hint = null;
    if (prevBasis) {
      const pIndex = new Map(placements.map((p, j) => [p.id, j]));
      const rIndex = new Map(rows.map((r, i) => [r.key, i]));
      const used = new Set(); const usedP = new Set(); hint = [];
      for (const e of prevBasis) {
        if (e.p !== undefined) { const q = pIndex.has(e.p) ? e.p : dupOf.get(e.p); if (q !== undefined && pIndex.has(q) && !usedP.has(q)) { usedP.add(q); hint.push(pIndex.get(q)); } }
        else if (rIndex.has(e.r)) { const i = rIndex.get(e.r); if (!used.has(i)) { used.add(i); hint.push(-(i + 1)); } }
      }
      for (let i = 0; i < m && hint.length < m; i++) if (!used.has(i)) { const key = rows[i].key; if (!prevBasis.rowsSeen.has(key)) { used.add(i); hint.push(-(i + 1)); } }
      for (let i = 0; i < m && hint.length < m; i++) if (!used.has(i)) { used.add(i); hint.push(-(i + 1)); }
      if (hint.length !== m) hint = null;
    }
    const res = solveLP(m, placements.map(p => p.col), cPert, rows.map(r => r.n), hint ? { basisHint: hint, bpert: 1e-6, devex: true } : { bpert: 1e-6, devex: true });
    if (res.status !== 'optimal') { log(`r${round}: LP status ${res.status}; retry cold`); prevBasis = null; if (hint) { round--; continue; } }
    prevBasis = res.basis.map(j => j >= 0 ? { p: placements[j].id } : { r: rows[-j - 1].key });
    prevBasis.rowsSeen = new Set(rows.map(r => r.key));
    const tlp = Date.now() - t0;
    const obj = res.x.reduce((s, v) => s + v, 0);
    if (args.dumpx) {   // (added on relaunch) float dual placement measure for pdual_check.py
      const outx = { L: args.L, LAT, HD, round, obj, nrows: rows.length, pl: [] };
      placements.forEach((p, j) => { if (res.x[j] > 0) outx.pl.push([p.cx, p.cy, p.th, res.x[j]]); });
      fs.writeFileSync(args.dumpx, JSON.stringify(outx));
    }
    rows.forEach((r, i) => { r.y = res.y[i]; if (r.y > 1e-12) r.last = round; });
    placements.forEach((p, j) => { if (res.x[j] > 1e-12) p.last = round; });
    const coverVal = rows.reduce((s, r) => s + r.n * r.y, 0);
    const covRow = new Float64Array(m);
    placements.forEach((pl, j) => { if (res.x[j] > 0) { const cl = pl.col; for (let t = 0; t < cl.idx.length; t++) covRow[cl.idx[t]] += res.x[j] * cl.val[t]; } });
    setWeights();
    const fam = familyOf(res.x);
    const t1 = Date.now();
    const po = placementOracle(1 - TOLP, hmin, MAXADDP);
    const t2 = Date.now();
    const qo = NOSCAN ? { chosen: [], maxc: 0, ncand: 0 } : scanOracle(fam, 1 + TOLQ, MAXADDQ);
    const t3 = Date.now();
    const to = TRI ? triOracle(fam, 1 + TOLT, MAXADDT, NSEEDS) : { chosen: [], best: 0, nviol: 0 };
    const t4 = Date.now();
    const nP = rows.filter(r => r.type === 'P').length, nT = m - nP;
    const actP = rows.filter(r => r.type === 'P' && r.y > 1e-12).length, actT = rows.filter(r => r.type === 'T' && r.y > 1e-12).length;
    const budT = rows.filter(r => r.type === 'T').reduce((s, r) => s + r.n * r.y, 0);
    log(`r${round}: m=${m} (P${nP}/T${nT}) n=${placements.length} obj=${obj.toFixed(7)} cover=${coverVal.toFixed(7)} [T-budget ${budT.toFixed(4)}] it=${res.iters} ${res.status}${res.hintUsed ? ' warm' : ''} (${tlp}ms) | viol=${po.nviol} minw=${po.minw && po.minw.toFixed(6)} hmin=${hmin} (${t2 - t1}ms) | scan=${qo.maxc.toFixed(6)}/${qo.ncand} (${t3 - t2}ms) | tri best=${to.best.toFixed(5)} new=${to.nviol} (${t4 - t3}ms) | act P${actP} T${actT} x=${fam.length}`);
    // pruning (rows unused for AGE rounds and not tight; placements unused for AGE rounds)
    placements = placements.filter((p, j) => res.x[j] > 1e-12 || round - p.last < AGE);
    const keep = rows.filter((r, i) => r.y > 1e-12 || round - r.last < AGE || covRow[i] / r.n > 0.999 || (FREEZEP && r.type === 'P'));
    rows = []; rowKey = new Map();
    for (const r of keep) { rows.push(r); rowKey.set(r.key, rows.length - 1); }
    for (const r of po.chosen) placements.push(newPl(r[1], r[2], r[3]));
    for (const q of qo.chosen) addPointOrbit(q[1], q[2]);
    for (const t of to.chosen) addTriOrbit(t[1]);
    lastObj = obj;
    saveState({ basisIds: prevBasis.map(e => e.p !== undefined ? ['p', e.p] : ['r', e.r]), basisRowsSeen: Array.from(prevBasis.rowsSeen), lpObj: obj, coverVal, minw: po.minw, maxcov: qo.maxc, tribest: to.best, hmin,
      support: placements.filter(p => p.last === round).map(p => [p.cx, p.cy, p.th]) });
    const done = po.chosen.length === 0 && qo.chosen.length === 0 && to.chosen.length === 0;
    if (done) {
      if (hmin > HMIN * 1.0001) { hmin = Math.max(HMIN, hmin / 2); log('refining hmin ->', hmin); continue; }
      log('converged'); break;
    }
    if (Date.now() - T_START > TIMELIMIT) { log('time limit'); break; }
  }
}
main();
