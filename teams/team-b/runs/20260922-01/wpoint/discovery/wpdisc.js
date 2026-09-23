'use strict';
// DISCOVERY ONLY (floating point, not a proof).
// Double column generation for the D4-symmetric weighted-point LP with float points:
//   cover LP:  min sum_o n_o u_o   s.t.  sum_o |o cap S^h| u_o >= 1  for all placements S
//   pack  LP:  max sum_S x_S       s.t.  sum_S |o cap S^h| x_S <= n_o for all point orbits o
// S^h = closed square concentric with S, half-side h = 1/2 - delta
//   (delta > 0: robust cover side (A);  delta < 0: enlarged squares, pack side (B)).
// Oracles: placement B&B (continuum), lattice scan of coverage, continuum cell oracle.
const fs = require('fs');
const { vOracle } = require('./vorcl.js');
const { solveLP } = require((process.argv.includes('--lp') ? './' + process.argv[process.argv.indexOf('--lp') + 1] : './lp') + '.js');

function parseArgs() { const a = process.argv.slice(2); const o = {}; for (let i = 0; i < a.length; i += 2) o[a[i].replace(/^--/, '')] = a[i + 1]; return o; }
const args = parseArgs();
const VMARGIN = args.voracle ? parseFloat(args.voracle) : null;   // use the float verifier mirror as placement oracle
const L = args.L.includes('/') ? Number(args.L.split('/')[0]) / Number(args.L.split('/')[1]) : parseFloat(args.L);
const DELTA = parseFloat(args.delta || '0.0005');
const HIN = 0.5 - DELTA;
const OUT = args.out || 'state.json';
const MAXROUNDS = parseInt(args.rounds || '300');
const HMIN = parseFloat(args.hmin || '0.003');
const TOLP = parseFloat(args.tolp || '1e-6');
const TOLQ = parseFloat(args.tolq || '1e-6');
const MAXADDP = parseInt(args.maxaddp || '150');
const MAXADDQ = parseInt(args.maxaddq || '20');
const MAXADDC = parseInt(args.maxaddc || '20');
const NLAT = parseInt(args.nlat || '256');       // lattice for the scan oracle (points X/NLAT)
const CELLS = (args.cells || '1') === '1';
const SCAN = (args.scan || '1') === '1';
const AGE = parseInt(args.age || '2');
const FREEZE = (args.freeze || '0') === '1';
const BPERT = parseFloat(args.bpert || '1e-5');
const TIMELIMIT = parseFloat(args.minutes || '35') * 60000;
const T_START = Date.now();
const log = (...s) => console.log(new Date().toISOString().slice(11, 19), ...s);

// ---------------- point orbits (float) ----------------
const KEY = 1e9;
const keyOf = (x, y) => Math.round(x * KEY) + ',' + Math.round(y * KEY);
function orbitOf(x, y) {
  const im = [[x, y], [L - x, y], [x, L - y], [L - x, L - y], [y, x], [L - y, x], [y, L - x], [L - y, L - x]];
  const seen = new Set(); const pts = [];
  for (const [a, b] of im) { const k = keyOf(a, b); if (!seen.has(k)) { seen.add(k); pts.push([a, b]); } }
  return pts;
}
function canon(x, y) { let a = Math.min(x, L - x), b = Math.min(y, L - y); if (a > b) { const t = a; a = b; b = t; } return [a, b]; }
let orbits = []; let orbitKey = new Map(); let nextOid = 0, nextPid = 0, roundNo = 0;
function addOrbit(x, y) {
  const [a, b] = canon(x, y); const k = keyOf(a, b);
  if (orbitKey.has(k)) return -1;
  const pts = orbitOf(a, b);
  orbits.push({ x: a, y: b, pts, n: pts.length, u: 0, id: nextOid++, last: roundNo + 1 });
  orbitKey.set(k, orbits.length - 1);
  return orbits.length - 1;
}

// ---------------- placements ----------------
let placements = [];
function rOf(th) { return (Math.abs(Math.cos(th)) + Math.abs(Math.sin(th))) / 2; }
function inSq(px, py, cx, cy, c, s, h) { const dx = px - cx, dy = py - cy; const a = dx * c + dy * s, b = -dx * s + dy * c; return Math.abs(a) <= h && Math.abs(b) <= h; }
const BK = 0.25; const NB = Math.ceil(L / BK) + 1;
let buckets = null;
function buildBuckets() {
  buckets = Array.from({ length: NB * NB }, () => []);
  orbits.forEach((o, oi) => { for (const [x, y] of o.pts) buckets[Math.min(NB - 1, Math.floor(x / BK)) * NB + Math.min(NB - 1, Math.floor(y / BK))].push([x, y, oi]); });
}
function pointsNear(cx, cy, rad) {
  const res = [];
  const i0 = Math.max(0, Math.floor((cx - rad) / BK)), i1 = Math.min(NB - 1, Math.floor((cx + rad) / BK));
  const j0 = Math.max(0, Math.floor((cy - rad) / BK)), j1 = Math.min(NB - 1, Math.floor((cy + rad) / BK));
  for (let i = i0; i <= i1; i++) for (let j = j0; j <= j1; j++) for (const p of buckets[i * NB + j]) res.push(p);
  return res;
}
const RAD = HIN * Math.SQRT2 + 1e-9;
function columnOf(pl) {
  const c = Math.cos(pl.th), s = Math.sin(pl.th);
  const cnt = new Map();
  for (const [x, y, oi] of pointsNear(pl.cx, pl.cy, RAD)) if (inSq(x, y, pl.cx, pl.cy, c, s, HIN)) cnt.set(oi, (cnt.get(oi) || 0) + 1);
  return { idx: Int32Array.from(cnt.keys()), val: Float64Array.from(cnt.values()) };
}
function weightOf(cx, cy, th) {
  const c = Math.cos(th), s = Math.sin(th); let w = 0;
  for (const [x, y, oi] of pointsNear(cx, cy, RAD)) if (inSq(x, y, cx, cy, c, s, HIN)) w += orbits[oi].u;
  return w;
}

// ---------------- placement oracle ----------------
function placementOracle(thr, hmin, maxRecord) {
  const recs = []; let nodes = 0;
  const G0 = 12, TG = 6, half = L / 2;
  for (let ix = 0; ix < G0; ix++) for (let iy = 0; iy < G0; iy++) for (let it = 0; it < TG; it++) {
    const x0 = half * ix / G0, x1 = half * (ix + 1) / G0, y0 = half * iy / G0, y1 = half * (iy + 1) / G0;
    const t0 = Math.PI / 4 * it / TG, t1 = Math.PI / 4 * (it + 1) / TG;
    const rad = RAD + Math.hypot(x1 - x0, y1 - y0) / 2;
    const cand = pointsNear((x0 + x1) / 2, (y0 + y1) / 2, rad).filter(p => orbits[p[2]].u > 0).map(p => [p[0], p[1], orbits[p[2]].u]);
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
        const ma = hx * (c + ht) + hy * (s + ht) + rho * ht, mb = hx * (s + ht) + hy * (c + ht) + rho * ht;
        if (Math.abs(A) - ma > HIN || Math.abs(B) - mb > HIN) continue;
        if (Math.abs(A) + ma <= HIN && Math.abs(B) + mb <= HIN) sure += p[2]; else und.push(p);
      }
      const tot = inh + sure;
      if (tot >= best) continue;
      const rr = rOf(tm); const cx = Math.max(xm, rr), cy = Math.max(ym, rr);
      if (cx <= half + 1e-12 && cy <= half + 1e-12) {
        let w = inh; for (const p of cd) if (inSq(p[0], p[1], cx, cy, c, s, HIN)) w += p[2];
        if (w < best) { best = w; bestRec = [w, cx, cy, tm]; }
      }
      { // corner evaluations (angle s0 and s1, wall-ward and far corners)
        for (const tt of [s0, s1]) {
          const ct = Math.cos(tt), st = Math.sin(tt), r2 = rOf(tt);
          for (const [ex, ey] of [[a0, b0], [a1, b0], [a0, b1], [a1, b1]]) {
            const cx2 = Math.max(ex, r2), cy2 = Math.max(ey, r2);
            if (cx2 > half + 1e-12 || cy2 > half + 1e-12) continue;
            let w = inh; for (const p of cd) if (inSq(p[0], p[1], cx2, cy2, ct, st, HIN)) w += p[2];
            if (w < best) { best = w; bestRec = [w, cx2, cy2, tt]; }
          }
        }
      }
      if (tot >= best) continue;
      const wmax = Math.max(a1 - a0, b1 - b0, 0.75 * (s1 - s0));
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
    if (chosen.some(q => Math.abs(q[1] - r[1]) < 0.01 && Math.abs(q[2] - r[2]) < 0.01 && Math.abs(q[3] - r[3]) < 0.02)) continue;
    chosen.push(r); if (chosen.length >= maxRecord) break;
  }
  return { chosen, nviol: recs.length, nodes, minw: recs.length ? recs[0][0] : null };
}

// ---------------- family of images of the support ----------------
const MAPS = [
  (a, b, t) => [a, b, t], (a, b, t) => [L - a, b, -t], (a, b, t) => [a, L - b, -t], (a, b, t) => [L - a, L - b, t],
  (a, b, t) => [b, a, -t], (a, b, t) => [L - b, a, t], (a, b, t) => [b, L - a, t], (a, b, t) => [L - b, L - a, -t]];
function sqKey(cx, cy, th) { // square modulo quarter turns
  let t = th % (Math.PI / 2); if (t < 0) t += Math.PI / 2; if (t > Math.PI / 2 - 1e-12) t = 0;
  return Math.round(cx * 1e9) + ',' + Math.round(cy * 1e9) + ',' + Math.round(t * 1e9);
}
function familyOf(x) {
  const fam = []; const reps = [];
  placements.forEach((pl, j) => {
    if (!(x[j] > 1e-12)) return;
    const seen = new Set(); const imgs = [];
    for (const f of MAPS) { const [cx, cy, th] = f(pl.cx, pl.cy, pl.th); const k = sqKey(cx, cy, th); if (!seen.has(k)) { seen.add(k); imgs.push([cx, cy, th]); } }
    const mass = x[j] / imgs.length;
    reps.push(fam.length);
    for (const [cx, cy, th] of imgs) fam.push({ cx, cy, c: Math.cos(th), s: Math.sin(th), m: mass });
  });
  return { fam, reps };
}

// ---------------- lattice scan oracle ----------------
function scanOracle(x, thr, maxAdd) {
  const Mh = Math.floor(L / 2 * NLAT) + 1;    // scan only [0, L/2]^2 (fundamental quarter)
  const cov = new Float64Array(Mh * Mh);
  const { fam } = familyOf(x);
  for (const q of fam) {
    const X0 = Math.max(0, Math.floor((q.cx - RAD) * NLAT)), X1 = Math.min(Mh - 1, Math.ceil((q.cx + RAD) * NLAT));
    const Y0 = Math.max(0, Math.floor((q.cy - RAD) * NLAT)), Y1 = Math.min(Mh - 1, Math.ceil((q.cy + RAD) * NLAT));
    for (let X = X0; X <= X1; X++) {
      const dx = X / NLAT - q.cx;
      for (let Y = Math.max(Y0, X); Y <= Y1; Y++) {
        const dy = Y / NLAT - q.cy;
        const A = dx * q.c + dy * q.s, B = -dx * q.s + dy * q.c;
        if (Math.abs(A) <= HIN && Math.abs(B) <= HIN) cov[X * Mh + Y] += q.m;
      }
    }
  }
  const cands = []; let maxc = 0;
  for (let X = 0; X < Mh; X++) for (let Y = X; Y < Mh; Y++) {
    const v = cov[X * Mh + Y]; if (v > maxc) maxc = v;
    if (v > thr && X / NLAT <= L / 2 && Y / NLAT <= L / 2 && !orbitKey.has(keyOf(...canon(X / NLAT, Y / NLAT)))) cands.push([v, X / NLAT, Y / NLAT]);
  }
  cands.sort((p, q) => q[0] - p[0]);
  const chosen = [];
  for (const cnd of cands) {
    if (chosen.some(q => Math.abs(q[1] - cnd[1]) + Math.abs(q[2] - cnd[2]) < 0.03)) continue;
    chosen.push(cnd); if (chosen.length >= maxAdd) break;
  }
  return { chosen, maxc, ncand: cands.length };
}

// ---------------- continuum vertex oracle (float mirror of ../nu_depth_check.py) -------------
function vertexOracle(x, thr, maxAdd, h) {
  const { fam } = familyOf(x);
  const TOL = 1e-10;
  // lines a x + b y + k <= 0, cyclic order; corners
  for (const q of fam) {
    const pu = q.c * q.cx + q.s * q.cy, pv = -q.s * q.cx + q.c * q.cy;
    q.lines = [[q.c, q.s, -pu - h], [-q.s, q.c, -pv - h], [-q.c, -q.s, pu - h], [q.s, -q.c, pv - h]];
    q.corners = [];
    for (let i = 0; i < 4; i++) q.corners.push(meetF(q.lines[(i + 3) % 4], q.lines[i]));
    let x0 = Infinity, x1 = -Infinity, y0 = Infinity, y1 = -Infinity;
    for (const p of q.corners) { x0 = Math.min(x0, p[0]); x1 = Math.max(x1, p[0]); y0 = Math.min(y0, p[1]); y1 = Math.max(y1, p[1]); }
    q.bb = [x0 - 1e-9, x1 + 1e-9, y0 - 1e-9, y1 + 1e-9];
  }
  const GB = 0.125, NG = Math.ceil((L + 2) / GB) + 2;
  const grid = new Map();
  fam.forEach((q, idx) => {
    for (let gx = Math.floor((q.bb[0] + 1) / GB); gx <= Math.floor((q.bb[1] + 1) / GB); gx++)
      for (let gy = Math.floor((q.bb[2] + 1) / GB); gy <= Math.floor((q.bb[3] + 1) / GB); gy++) {
        const k = gx * NG + gy; if (!grid.has(k)) grid.set(k, []); grid.get(k).push(idx);
      }
  });
  const lim = (2 * h * Math.SQRT2) ** 2;
  const found = []; let maxd = 0; let nverts = 0;
  const evl = (g, p) => g[0] * p[0] + g[1] * p[1] + g[2];
  for (let i = 0; i < fam.length; i++) {
    const Q = fam[i];
    // only vertices in the fundamental triangle matter for adding points (symmetry), but we
    // examine all vertices of squares meeting the quarter [0,L/2]^2 to be safe
    if (Q.bb[0] > L / 2 + 1.5 || Q.bb[2] > L / 2 + 1.5) continue;
    const pts = Q.corners.slice();
    for (const j of (grid.get(Math.floor((Q.cx + 1) / GB) * NG + Math.floor((Q.cy + 1) / GB)) || [])) { }
    // neighbours j>i
    const cand = new Set();
    for (let gx = Math.floor((Q.bb[0] + 1) / GB); gx <= Math.floor((Q.bb[1] + 1) / GB); gx++)
      for (let gy = Math.floor((Q.bb[2] + 1) / GB); gy <= Math.floor((Q.bb[3] + 1) / GB); gy++)
        for (const j of (grid.get(gx * NG + gy) || [])) if (j > i) cand.add(j);
    for (const j of cand) {
      const K = fam[j];
      for (let a = 0; a < 4; a++) for (let b = 0; b < 4; b++) {
        const v = meetF(Q.lines[a], K.lines[b]); if (!v) continue;
        let ok = true;
        for (let t = 0; t < 4 && ok; t++) if (t !== a && evl(Q.lines[t], v) > TOL) ok = false;
        for (let t = 0; t < 4 && ok; t++) if (t !== b && evl(K.lines[t], v) > TOL) ok = false;
        if (ok) pts.push(v);
      }
    }
    for (const v of pts) {
      nverts++;
      const gl = grid.get(Math.floor((v[0] + 1) / GB) * NG + Math.floor((v[1] + 1) / GB)) || [];
      let base = 0; const bnd = [];
      for (const k of gl) {
        const K = fam[k];
        if (v[0] < K.bb[0] || v[0] > K.bb[1] || v[1] < K.bb[2] || v[1] > K.bb[3]) continue;
        let out = false, allin = true;
        for (const g of K.lines) { const e = evl(g, v); if (e > TOL) { out = true; break; } if (e > -TOL) allin = false; }
        if (out) continue;
        if (allin) base += K.m; else bnd.push(k);
      }
      if (!bnd.length) { if (base > maxd) maxd = base; if (base > thr) found.push([base, v[0], v[1]]); continue; }
      const rays = [];
      for (const k of bnd) for (const g of fam[k].lines) if (Math.abs(evl(g, v)) <= TOL) { rays.push([-g[1], g[0]]); rays.push([g[1], -g[0]]); }
      for (let a = 0; a < rays.length; a++) for (let b = a + 1; b < rays.length; b++) {
        const d = [rays[a][0] + rays[b][0], rays[a][1] + rays[b][1]];
        const nd = Math.hypot(d[0], d[1]); if (nd < 1e-9) continue;
        let tot = base;
        for (const k of bnd) {
          let ins = true;
          for (const g of fam[k].lines) { const e = evl(g, v); if (e < -TOL) continue; if (g[0] * d[0] + g[1] * d[1] < -1e-12) continue; ins = false; break; }
          if (ins) tot += fam[k].m;
        }
        if (tot > maxd) maxd = tot;
        if (tot > thr) found.push([tot, v[0] + 1e-6 * d[0] / nd, v[1] + 1e-6 * d[1] / nd]);
      }
    }
  }
  found.sort((p, q) => q[0] - p[0]);
  const chosen = [];
  for (const f of found) {
    const [a, b] = canon(f[1], f[2]);
    if (orbitKey.has(keyOf(a, b))) continue;
    if (chosen.some(q => Math.abs(q[1] - a) + Math.abs(q[2] - b) < 0.002)) continue;
    chosen.push([f[0], a, b]); if (chosen.length >= maxAdd) break;
  }
  return { chosen, maxd, nfound: found.length, nverts };
}
function meetF(l1, l2) {
  const W = l1[0] * l2[1] - l1[1] * l2[0]; if (Math.abs(W) < 1e-14) return null;
  return [(l1[1] * l2[2] - l1[2] * l2[1]) / W, (l1[2] * l2[0] - l1[0] * l2[2]) / W];
}

// ---------------- main loop ----------------
function newPl(cx, cy, th) { return { cx, cy, th, id: nextPid++, last: roundNo + 1 }; }
function initState() {
  if (args.resume && fs.existsSync(args.resume)) {
    const st = JSON.parse(fs.readFileSync(args.resume));
    const Lold = st.L;
    const s = L / Lold;
    for (const o of st.orbits) {
      let x, y;
      if (st.fpts) { x = o[0]; y = o[1]; } else { x = o[0] / st.N; y = o[1] / st.N; }
      addOrbit(x * s, y * s);
    }
    for (const p of st.placements) {
      const [cx, cy, th] = p; const r = rOf(th);
      placements.push(newPl(Math.max(r, Math.min(L / 2, r + (cx - r) * s)), Math.max(r, Math.min(L / 2, r + (cy - r) * s)), th));
    }
    log('resumed', orbits.length, 'orbits', placements.length, 'placements from', args.resume);
    return;
  }
  for (let x = 0; x <= L / 2 + 1e-9; x += 0.125) for (let y = x; y <= L / 2 + 1e-9; y += 0.125) addOrbit(x, y);
  addOrbit(L / 2, L / 2);
  for (let k = 0; k <= 9; k++) {
    const th = Math.PI / 4 * k / 9; const r = rOf(th);
    for (let cx = r; cx <= L / 2 + 1e-9; cx += 0.2) for (let cy = r; cy <= L / 2 + 1e-9; cy += 0.2) placements.push(newPl(cx, cy, th));
  }
}

function main() {
  initState();
  if (args.extra) {
    for (const f of args.extra.split(',')) {
      if (!fs.existsSync(f)) continue;
      const ex = JSON.parse(fs.readFileSync(f));
      for (const e of ex) { const th = 2 * Math.atan(e[2]); const r = rOf(th); placements.push(newPl(Math.max(e[0], r), Math.max(e[1], r), th)); }
      log('added', ex.length, 'extra placements from', f);
    }
  }
  let hmin = parseFloat(args.hmin0 || '0.01');
  let prevBasis = null, prevM = -1, lpFails = 0;
  for (let round = 0; round < MAXROUNDS; round++) {
    roundNo = round;
    buildBuckets();
    for (const pl of placements) pl.col = columnOf(pl);
    { const seenCol = new Map(); const kept = [];
      for (const pl of placements) {
        const key = Array.from(pl.col.idx).map((r, t) => r + ':' + pl.col.val[t]).sort().join(',');
        if (seenCol.has(key)) continue;
        seenCol.set(key, pl); kept.push(pl);
      }
      placements = kept; }
    const empty = placements.filter(pl => pl.col.idx.length === 0);
    if (empty.length) { for (const pl of empty) addOrbit(pl.cx, pl.cy); log('added centre points for', empty.length, 'empty placements'); round--; continue; }
    const m = orbits.length;
    const t0 = Date.now();
    const cPert = placements.map(p => 1 + 1e-6 * (((p.id * 0.6180339887498949) % 1)));
    let hint = null;
    if (FREEZE && prevBasis && prevM === m) {
      const pIndex = new Map(placements.map((p, j) => [p.id, j]));
      hint = [];
      for (const e of prevBasis) { if (e >= 0) { if (pIndex.has(e)) hint.push(pIndex.get(e)); else { hint = null; break; } } else hint.push(e); }
    }
    if (args.dumplp) { fs.writeFileSync(args.dumplp, JSON.stringify({ m, cols: placements.map(p => [Array.from(p.col.idx), Array.from(p.col.val)]), c: cPert, b: orbits.map(o => o.n) })); log('dumped LP'); process.exit(0); }
    const res = solveLP(m, placements.map(p => p.col), cPert, orbits.map(o => o.n), hint ? { basisHint: hint, bpert: BPERT, devex: true } : { bpert: BPERT, devex: true });
    prevBasis = res.basis.map(j => j >= 0 ? placements[j].id : j); prevM = m;
    res.obj = res.x.reduce((s, v) => s + v, 0);
    if (res.status !== 'optimal') { log(`r${round}: LP status ${res.status} after ${res.iters} iterations -- discarding and retrying cold`); prevBasis = null; round--; if (++lpFails > 3) { log('too many LP failures'); break; } continue; }
    const tlp = Date.now() - t0;
    orbits.forEach((o, i) => { o.u = res.y[i]; if (o.u > 1e-12) o.last = round; });
    placements.forEach((p, j) => { if (res.x[j] > 1e-12) p.last = round; });
    const coverVal = orbits.reduce((s, o) => s + o.n * o.u, 0);
    const support = []; placements.forEach((p, j) => { if (res.x[j] > 1e-12) support.push([p.cx, p.cy, p.th, res.x[j]]); });
    const covRow = new Float64Array(m);
    placements.forEach((pl, j) => { if (res.x[j] > 0) { const cl = pl.col; for (let t = 0; t < cl.idx.length; t++) covRow[cl.idx[t]] += res.x[j] * cl.val[t]; } });
    const po = VMARGIN !== null ? (() => { const r = vOracle(orbits.filter(o => o.u > 1e-13).flatMap(o => o.pts.map(q => [q[0], q[1], o.u])), L, 1 / (1 + VMARGIN), 2e-5, MAXADDP); return { chosen: r.chosen, nviol: r.nfail, minw: r.minw }; })() : placementOracle(1 - TOLP, hmin, MAXADDP);
    const qo = SCAN ? scanOracle(res.x, 1 + TOLQ, MAXADDQ) : { chosen: [], maxc: 0, ncand: 0 };
    const co = CELLS ? vertexOracle(res.x, 1 + TOLQ, MAXADDC, HIN) : { chosen: [], maxd: 0, nfound: 0 };
    log(`r${round}: m=${m} n=${placements.length} obj=${res.obj.toFixed(7)} it=${res.iters} ${res.status}${res.hintUsed ? ' warm' : ''} (${tlp}ms) | viol=${po.nviol} minw=${po.minw && po.minw.toFixed(5)} hmin=${hmin} | scan=${qo.maxc.toFixed(5)}/${qo.ncand} | cell=${co.maxd.toFixed(5)}/${co.nfound} | act u=${orbits.filter(o => o.u > 1e-12).length} x=${support.length}`);
    // pruning
    if (!FREEZE) placements = placements.filter((p, j) => res.x[j] > 1e-12 || round - p.last < AGE || weightOf(p.cx, p.cy, p.th) < 1.003);
    const keepO = FREEZE ? orbits.slice() : orbits.filter((o, i) => o.u > 1e-12 || round - o.last < AGE || covRow[i] / o.n > 0.997);
    orbits = []; orbitKey = new Map();
    for (const o of keepO) { orbits.push(o); orbitKey.set(keyOf(o.x, o.y), orbits.length - 1); }
    for (const r of po.chosen) placements.push(newPl(r[1], r[2], r[3]));
    for (const q of qo.chosen) addOrbit(q[1], q[2]);
    for (const q of co.chosen) addOrbit(q[1], q[2]);
    const state = { L, Lstr: args.L, DELTA, fpts: true, round, lpObj: res.obj, coverVal, minw: po.minw, maxcov: qo.maxc, maxcell: co.maxd, hmin,
      orbits: orbits.map(o => [o.x, o.y, o.n, o.u]), placements: placements.map(p => [p.cx, p.cy, p.th]), support };
    fs.writeFileSync(OUT, JSON.stringify(state));
    const done = po.chosen.length === 0 && qo.chosen.length === 0 && co.chosen.length === 0;
    if (done) {
      if (hmin > HMIN * 1.0001) { hmin = Math.max(HMIN, hmin / 2); log('refining hmin ->', hmin); continue; }
      log('converged'); break;
    }
    if (Date.now() - T_START > TIMELIMIT) { log('time limit'); break; }
  }
}
main();
