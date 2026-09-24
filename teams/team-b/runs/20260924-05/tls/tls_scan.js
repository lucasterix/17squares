// tls_scan.js -- DISCOVERY ONLY (IEEE floats; no statement of this file is a proof).
// Worker tls, queue task B-20260924-009, session 1.  Searches for apparent TLS evaders: four unit
// squares (tilts in [1 deg, cap], accepted necessary conditions tau1 > 9, tau2 > 5.79, tau3 > 2.9415 deg
// and FC1-RANK enforced as penalties), pairwise disjoint and inside [0,L]^2, whose tight-line capacity
// is >= 13 for all sampled tight quadruples in both directions.  Every apparent evader is re-checked
// EXACTLY by tls_evader.py (Fractions); only the exact check counts.
//
// usage: node tls_scan.js --Lname V --out scan/scan_V.json [--caps 12,14,...] [--starts 16]
//        [--steps 4000] [--ns 160] [--seed 20260924] [--families random,domino,perp,hole,sliver,e1sub]
//        [--objective area|bad]   (pilot 1: area, the default; pilot 2: bad)
// Deterministic: mulberry32 PRNG seeded from (seed, L index, cap index, family index, start).
'use strict';
const fs = require('fs');
const path = require('path');

function arg(name, dflt) {
  const i = process.argv.indexOf('--' + name);
  return i >= 0 ? process.argv[i + 1] : dflt;
}
const LVALS = { EXT461: 461300 / 99853, U_BELOW: 4.675530093, V: 11689 / 2500 };
const LNAMES = ['EXT461', 'U_BELOW', 'V'];
const Lname = arg('Lname', 'V');
const L = arg('Lval', null) ? +arg('Lval') : LVALS[Lname];   // --Lval: method control outside the target range
const CAPS = arg('caps', '12,14,17.45,21,24.5,28,32,36.64,45').split(',').map(Number);
const STARTS = +arg('starts', 16);
const STEPS = +arg('steps', 4000);
const NS = +arg('ns', 160);
const SEED = +arg('seed', 20260924);
const FAMS = arg('families', 'random,domino,perp,hole,sliver,e1sub').split(',');
const OUT = arg('out', 'scan/scan_' + Lname + '.json');
const W0 = 2031 / 2000;
const A = W0 - (W0 * W0 - 1) / 2, ELL = 1 + W0 - W0 * W0, T = 2 * A + 3 * ELL - L;
const TOPS = [0, 1, 2, 3].map(b => A + b * ELL);
const DEG = Math.PI / 180;
const MARGIN = 2e-6;
const NOB = +arg('nobs', 4);                  // number of obstacles (4 = C13; 7 = positive control at the E1 level)
const KMAX = NOB - 1;                         // an evader loses at most NOB - 1 per direction

function mulberry32(a) {
  return function () {
    a |= 0; a = a + 0x6D2B79F5 | 0;
    let t = Math.imul(a ^ a >>> 15, 1 | a);
    t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t;
    return ((t ^ t >>> 14) >>> 0) / 4294967296;
  };
}
function gauss(r) { let u = 0, v = 0; while (u === 0) u = r(); v = r(); return Math.sqrt(-2 * Math.log(u)) * Math.cos(2 * Math.PI * v); }

// ---------------------------------------------------------------- geometry (floats)
function chord(cx, cy, c, s, y) {           // horizontal chord of the closed square at height y
  const v = y - cy;
  let lo = (-0.5 - v * s) / c, hi = (0.5 - v * s) / c;
  if (Math.abs(s) < 1e-15) { if (Math.abs(v * c) > 0.5) return null; }
  else if (s > 0) { lo = Math.max(lo, (v * c - 0.5) / s); hi = Math.min(hi, (v * c + 0.5) / s); }
  else { lo = Math.max(lo, (v * c + 0.5) / s); hi = Math.min(hi, (v * c - 0.5) / s); }
  if (lo > hi) return null;
  return [cx + lo, cx + hi];
}
const buf = new Float64Array(2 * NOB + 2);
function capLine(sq, y, transpose) {           // sum of floor of free components of (0,L) x {y}
  let n = 0;
  for (let i = 0; i < NOB; i++) {
    const q = sq[i];
    const ch = transpose ? chord(q.y, q.x, q.c, -q.s, y) : chord(q.x, q.y, q.c, q.s, y);
    if (ch) { buf[2 * n] = ch[0]; buf[2 * n + 1] = ch[1]; n++; }
  }
  // insertion sort by left end
  for (let i = 1; i < n; i++) {
    const a0 = buf[2 * i], a1 = buf[2 * i + 1]; let j = i - 1;
    while (j >= 0 && buf[2 * j] > a0) { buf[2 * j + 2] = buf[2 * j]; buf[2 * j + 3] = buf[2 * j + 1]; j--; }
    buf[2 * j + 2] = a0; buf[2 * j + 3] = a1;
  }
  let tot = 0, cur = 0;
  for (let i = 0; i < n; i++) {
    const lo = Math.max(0, buf[2 * i]), hi = Math.min(L, buf[2 * i + 1]);
    if (lo > cur) tot += Math.floor(lo - cur);
    if (hi > cur) cur = hi;
  }
  if (L > cur) tot += Math.floor(L - cur);
  return tot;
}
const lossBuf = [new Int8Array(NS), new Int8Array(NS), new Int8Array(NS), new Int8Array(NS)];
const dpA = new Float64Array(NS), dpB = new Float64Array(NS);
function dirLoss(sq, transpose) {             // [max over monotone sampled quadruples of total loss, area]
  let area = 0;
  for (let b = 0; b < 4; b++) {
    for (let k = 0; k < NS; k++) {
      const s = T * (k + 0.5) / NS;
      const ls = 4 - capLine(sq, TOPS[b] - s, transpose);
      lossBuf[b][k] = ls; area += ls;
    }
  }
  // DP with non-decreasing sample index (adversarial superset of strict order; conservative)
  for (let k = 0; k < NS; k++) dpA[k] = lossBuf[0][k];
  for (let b = 1; b < 4; b++) {
    let best = -1;
    for (let k = 0; k < NS; k++) { if (dpA[k] > best) best = dpA[k]; dpB[k] = best + lossBuf[b][k]; }
    for (let k = 0; k < NS; k++) dpA[k] = dpB[k];
  }
  let m = 0; for (let k = 0; k < NS; k++) if (dpA[k] > m) m = dpA[k];
  return [m, area / (4 * NS)];
}
function verts(q) {
  const h = 0.5, ux = q.c * h, uy = q.s * h, vx = -q.s * h, vy = q.c * h;
  return [[q.x - ux - vx, q.y - uy - vy], [q.x + ux - vx, q.y + uy - vy], [q.x + ux + vx, q.y + uy + vy], [q.x - ux + vx, q.y - uy + vy]];
}
function geoPenalty(sq) {
  let p = 0;
  const V = sq.map(verts);
  for (let i = 0; i < NOB; i++) for (const [x, y] of V[i]) {
    p += Math.max(0, MARGIN - x) + Math.max(0, MARGIN - y) + Math.max(0, x - L + MARGIN) + Math.max(0, y - L + MARGIN);
  }
  for (let i = 0; i < NOB; i++) for (let j = i + 1; j < NOB; j++) {
    const axes = [[sq[i].c, sq[i].s], [-sq[i].s, sq[i].c], [sq[j].c, sq[j].s], [-sq[j].s, sq[j].c]];
    let pen = Infinity;
    for (const [nx, ny] of axes) {
      let a0 = Infinity, a1 = -Infinity, b0 = Infinity, b1 = -Infinity;
      for (const [x, y] of V[i]) { const d = nx * x + ny * y; if (d < a0) a0 = d; if (d > a1) a1 = d; }
      for (const [x, y] of V[j]) { const d = nx * x + ny * y; if (d < b0) b0 = d; if (d > b1) b1 = d; }
      const ov = Math.min(a1, b1) - Math.max(a0, b0);
      if (ov < pen) pen = ov;
    }
    p += Math.max(0, pen + MARGIN);
  }
  return p;
}
function tiltPenalty(sq, cap) {               // accepted necessary conditions + band [1, cap]
  const t = sq.map(q => Math.abs(q.ph) / DEG).sort((a, b) => b - a);
  let p = 0;
  for (const x of t) p += Math.max(0, 1 - x) + Math.max(0, x - cap);
  p += Math.max(0, 9.001 - t[0]) + Math.max(0, 5.791 - t[1]) + Math.max(0, 2.942 - t[2]);
  const w = sq.map(q => Math.cos(q.ph) + Math.abs(Math.sin(q.ph))).sort((a, b) => b - a);
  p += Math.max(0, 2 + 1 / w[0] + 1 / w[1] + 1 / w[2] - L + 1e-6);
  return p;
}
// pilot 2 objective (--objective bad): fraction of sampled non-decreasing index quadruples whose total
// loss is >= 4 (DP over accumulated loss capped at 4); zero iff the sampled max loss is <= 3.
const OBJ = arg('objective', 'area');
const cntA = Array.from({ length: NOB + 1 }, () => new Float64Array(NS)), cntB = Array.from({ length: NOB + 1 }, () => new Float64Array(NS));
function badFraction() {                     // uses lossBuf of the last dirLoss call
  for (let a = 0; a <= NOB; a++) for (let k = 0; k < NS; k++) cntA[a][k] = 0;
  for (let k = 0; k < NS; k++) cntA[Math.min(NOB, lossBuf[0][k])][k] = 1;
  for (let b = 1; b < 4; b++) {
    const pre = new Array(NOB + 1).fill(0);
    for (let a = 0; a <= NOB; a++) for (let k = 0; k < NS; k++) cntB[a][k] = 0;
    for (let k = 0; k < NS; k++) {
      for (let a = 0; a <= NOB; a++) pre[a] += cntA[a][k];
      const ls = lossBuf[b][k];
      for (let a = 0; a <= NOB; a++) cntB[Math.min(NOB, a + ls)][k] += pre[a];
    }
    for (let a = 0; a <= NOB; a++) for (let k = 0; k < NS; k++) cntA[a][k] = cntB[a][k];
  }
  let bad = 0, tot = 0;
  for (let a = 0; a <= NOB; a++) for (let k = 0; k < NS; k++) { tot += cntA[a][k]; if (a === NOB) bad += cntA[a][k]; }
  return bad / tot;
}
function evaluate(sq, cap) {
  const g = geoPenalty(sq) + tiltPenalty(sq, cap);
  const [mh, ah] = dirLoss(sq, false);
  const bh = OBJ === 'bad' ? badFraction() : 0;
  const [mv, av] = dirLoss(sq, true);
  const bv = OBJ === 'bad' ? badFraction() : 0;
  const J = OBJ === 'bad' ? 60 * g + bh + bv + 0.2 * (Math.max(0, mh - KMAX) + Math.max(0, mv - KMAX))
    : 60 * g + Math.max(0, mh - KMAX) + Math.max(0, mv - KMAX) + 0.05 * (ah + av);
  return { J, g, mh, mv, ah, av, bh, bv };
}
function mk(x, y, ph) { return { x, y, ph, c: Math.cos(ph), s: Math.sin(ph) }; }

// ---------------------------------------------------------------- start families
let E1V = null;
try {
  const D = JSON.parse(fs.readFileSync(path.join(__dirname, 'inputs', 'e1v.json'), 'utf8'));
  const fr = s => { const p = String(s).split('/'); return p.length === 2 ? (+p[0]) / (+p[1]) : +p[0]; };
  E1V = D.squares.map(q => ({ x: fr(q.x), y: fr(q.y), c: fr(q.cos), s: fr(q.sin) })).filter(q => q.s !== 0);
} catch (e) { E1V = null; }
function randTilt(r, cap) { const t = (1 + (cap - 1) * Math.sqrt(r())) * DEG; return r() < 0.5 ? t : -t; }
function init(fam, r, cap) {
  const lo = 0.75, hi = L - 0.75, U = () => lo + (hi - lo) * r();
  if (fam === 'random') return Array.from({ length: NOB }, () => mk(U(), U(), randTilt(r, cap)));
  if (fam === 'e1jitter' && E1V && NOB === E1V.length) {   // positive control: E1V's tilted squares, jittered
    return E1V.map(q => { let ph = Math.atan2(q.s, q.c); while (ph > Math.PI / 4) ph -= Math.PI / 2; while (ph <= -Math.PI / 4) ph += Math.PI / 2;
      const rr = 0.35 * Math.sqrt(r()), an = 2 * Math.PI * r();
      return mk(q.x + rr * Math.cos(an), q.y + rr * Math.sin(an), ph + (2 * r() - 1) * 3 * DEG); });
  }
  if (fam === 'domino' || fam === 'perp') {
    const out = [];
    for (let p = 0; p < 2; p++) {
      const ph = randTilt(r, cap), c = Math.cos(ph), s = Math.sin(ph);
      const x = 1 + (L - 2) * r(), y = 1 + (L - 2) * r();
      const along = fam === 'domino' ? (r() < 0.5) : (p === 0);
      const dx = along ? c : -s, dy = along ? s : c;
      out.push(mk(x - dx / 2, y - dy / 2, ph), mk(x + dx / 2, y + dy / 2, ph));
    }
    return out;
  }
  if (fam === 'hole') {
    const cells = []; while (cells.length < 4) { const k = Math.floor(16 * r()); if (!cells.includes(k)) cells.push(k); }
    return cells.map(k => mk((k % 4 + 0.5) * L / 4 + 0.05 * gauss(r), (Math.floor(k / 4) + 0.5) * L / 4 + 0.05 * gauss(r), randTilt(r, cap)));
  }
  if (fam === 'sliver') {
    const G = [L / 2 - ELL, L / 2, L / 2 + ELL];
    return [0, 1, 2, 3].map(() => {
      const ph = randTilt(r, cap), tl = Math.abs(ph), lam = Math.cos(tl) + Math.sin(tl) - (L - 4) * Math.sin(2 * tl);
      const sh = (lam - (L - 2 * A - 2 * ELL)) / 2;
      return mk(G[Math.floor(3 * r())] + (r() < 0.5 ? -sh : sh), G[Math.floor(3 * r())] + (r() < 0.5 ? -sh : sh), ph);
    });
  }
  if (fam === 'e1sub' && E1V) {
    const idx = []; while (idx.length < 4) { const k = Math.floor(E1V.length * r()); if (!idx.includes(k)) idx.push(k); }
    return idx.map(k => {
      let ph = Math.atan2(E1V[k].s, E1V[k].c);
      while (ph > Math.PI / 4) ph -= Math.PI / 2;
      while (ph <= -Math.PI / 4) ph += Math.PI / 2;
      const t = Math.min(Math.abs(ph), cap * DEG);
      return mk(E1V[k].x * L / (11689 / 2500), E1V[k].y * L / (11689 / 2500), Math.sign(ph) * t);
    });
  }
  return Array.from({ length: NOB }, () => mk(U(), U(), randTilt(r, cap)));
}

// ---------------------------------------------------------------- annealing
function run(fam, cap, r) {
  let sq = init(fam, r, cap);
  let cur = evaluate(sq, cap), best = { ...cur, sq: sq.map(q => ({ ...q })) };
  for (let it = 0; it < STEPS; it++) {
    const frac = it / STEPS, temp = 0.3 * Math.pow(0.003, frac), sc = 0.15 * Math.pow(0.02, frac) + 0.002;
    const i = Math.floor(NOB * r());
    const q = sq[i];
    let nx = q.x, ny = q.y, nph = q.ph;
    const mode = r();
    if (mode < 0.45) { nx += sc * gauss(r); ny += sc * gauss(r); }
    else if (mode < 0.75) { nph += sc * 0.3 * gauss(r); }
    else if (mode < 0.95) { nx += sc * gauss(r); ny += sc * gauss(r); nph += sc * 0.3 * gauss(r); }
    else { nx = 0.75 + (L - 1.5) * r(); ny = 0.75 + (L - 1.5) * r(); }
    while (nph > Math.PI / 4) nph -= Math.PI / 2;
    while (nph <= -Math.PI / 4) nph += Math.PI / 2;
    const old = sq[i];
    sq[i] = mk(nx, ny, nph);
    const e = evaluate(sq, cap);
    const d = e.J - cur.J;
    if (d <= 0 || r() < Math.exp(-d / temp)) {
      cur = e;
      if (e.J < best.J) best = { ...e, sq: sq.map(q2 => ({ ...q2 })) };
    } else sq[i] = old;
  }
  return best;
}

if (arg('evalfile', null)) {                 // cross-check mode: evaluate given float configurations
  const cfgs = JSON.parse(fs.readFileSync(arg('evalfile'), 'utf8'));
  const res = cfgs.map(cf => { const sq = cf.map(q => mk(q.x, q.y, q.ph)); const e = evaluate(sq, 45); return [e.mh, e.mv, e.g]; });
  console.log(JSON.stringify(res));
  process.exit(0);
}
const out = { tool: 'tls_scan.js (DISCOVERY ONLY)', objective: OBJ, nobs: NOB, Lname, L, W0, NS, STARTS, STEPS, SEED, CAPS, FAMS, results: [] };
const t0 = Date.now();
let nev = 0;
for (let ci = 0; ci < CAPS.length; ci++) {
  const cap = CAPS[ci];
  for (let fi = 0; fi < FAMS.length; fi++) {
    for (let st = 0; st < STARTS; st++) {
      const r = mulberry32((SEED ^ (LNAMES.indexOf(Lname) * 1000003) ^ (ci * 7919) ^ (fi * 104729) ^ (st * 15485863)) >>> 0);
      const b = run(FAMS[fi], cap, r);
      nev += STEPS + 1;
      const ok = b.g === 0 && b.mh <= KMAX && b.mv <= KMAX;
      out.results.push({ cap, family: FAMS[fi], start: st, apparent_evader: ok, J: +b.J.toFixed(6), geo: b.g, lossH: b.mh, lossV: b.mv,
        areaH: +b.ah.toFixed(5), areaV: +b.av.toFixed(5), badH: +(b.bh || 0).toFixed(6), badV: +(b.bv || 0).toFixed(6),
        tilts_deg: b.sq.map(q => +(Math.abs(q.ph) / DEG).toFixed(4)),
        squares: b.sq.map(q => ({ x: q.x, y: q.y, ph: q.ph })) });
    }
    const rs = out.results.filter(z => z.cap === cap && z.family === FAMS[fi]);
    console.log(`L=${Lname} cap=${cap} fam=${FAMS[fi]}: apparent evaders ${rs.filter(z => z.apparent_evader).length}/${rs.length}; best J ${Math.min(...rs.map(z => z.J)).toFixed(4)}; t=${((Date.now() - t0) / 1000).toFixed(0)}s`);
  }
  fs.mkdirSync(path.dirname(OUT), { recursive: true });
  out.evaluations = nev; out.seconds = (Date.now() - t0) / 1000;
  fs.writeFileSync(OUT, JSON.stringify(out, null, 0) + '\n');
}
console.log('TLS SCAN DONE evaluations', nev);
