// CERTIFICATE GENERATOR (floating point search; NOT a proof by itself).
// Team B worker h16w, run 20260923-01.  Builds a subdivision tree of the parameter domain
//   p = (px, py) in [1/2, L/2]^2 (disk centre, D4 fundamental domain px <= py),
//   c = (cx, cy) in [1/2, L-1/2]^2 (centre of the square Z), h in [-HM, HM] (theta = 2 atan h),
// and a witness for every leaf showing that the rule system of H16W.tex is violated for every
// parameter of the leaf.  Every witness is re-verified in exact rational arithmetic by
// h16w_certificate.py, which also rebuilds the cells from the split codes; floats here only
// choose the witnesses.  Leaves that cannot be certified down to the size limit are reported
// as FAIL cells (survivor candidates).
//
// usage: node cover_search.js <w1num> <w1den> <out.json> [maxSeconds] [minWidth] [L_num L_den]
'use strict';
const fs = require('fs');

const argv = process.argv.slice(2);
const W1N = parseInt(argv[0]), W1D = parseInt(argv[1]);
const OUT = argv[2];
const MAXSEC = parseFloat(argv[3] || '1100');
const MINW = parseFloat(argv[4] || '0.0005');
const LN = parseInt(argv[5] || '11689'), LD = parseInt(argv[6] || '2500');
const L = LN / LD;
const w1 = W1N / W1D;
const A = w1 - (w1 * w1 - 1) / 2;
const ell = 1 + w1 - w1 * w1;
const T = [0, 1, 2, 3].map(k => [L - A - (3 - k) * ell, A + k * ell]);
const A0 = [0, 1, 2, 3].map(k => [L - 4 + k, k + 1]);
const delta = 2 * A + 3 * ell - L;
const NS = parseInt(process.env.NS || '16');   // grid samples per offset coordinate
const NL = parseInt(process.env.NL || '64');   // line samples per tight set
const HMN = 4143, HMD = 10000;                 // HM = 4143/10000 >= tan(pi/8)
const HM = HMN / HMD;
const TOL = 1e-10;
const SHAPEW = parseFloat(process.env.SHAPEW || '0.01');
if (!(delta > 0)) throw new Error('T_k empty');

const sT = i => T[0][0] + (2 * i + 1) / (2 * NS) * delta;
const sA = j => (L - 4) + (2 * j + 1) / (2 * NS) * (5 - L);
const sL = i => T[0][0] + (2 * i + 1) / (2 * NL) * delta;

// ------------------------------------------------------------------ robust membership
// cell: {p:[x0,x1,y0,y1], c:[x0,x1,y0,y1], h:[h0,h1]}
function maxd2(q, b) {
  const dx = Math.max(Math.abs(q[0] - b[0]), Math.abs(q[0] - b[1]));
  const dy = Math.max(Math.abs(q[1] - b[2]), Math.abs(q[1] - b[3]));
  return dx * dx + dy * dy;
}
function inD(cell, q) { return maxd2(q, cell.p) < 0.25 - TOL; }
function inZd(cell, q) { return maxd2(q, cell.c) < 0.25 - TOL; }
const cosv = h => (1 - h * h) / (1 + h * h), sinv = h => 2 * h / (1 + h * h);
function csEncl(h) {
  const [h0, h1] = h;
  let C;
  if (h0 >= 0) C = [cosv(h1), cosv(h0)];
  else if (h1 <= 0) C = [cosv(h0), cosv(h1)];
  else C = [Math.min(cosv(h0), cosv(h1)), 1];
  return { C, S: [sinv(h0), sinv(h1)] };
}
function imul(a, b) {
  const p = [a[0] * b[0], a[0] * b[1], a[1] * b[0], a[1] * b[1]];
  return [Math.min(...p), Math.max(...p)];
}
function inZs(cell, q) {
  if (!cell.cs) cell.cs = csEncl(cell.h);
  const { C, S } = cell.cs;
  const X = [q[0] - cell.c[1], q[0] - cell.c[0]], Y = [q[1] - cell.c[3], q[1] - cell.c[2]];
  const a = imul(X, C), b = imul(Y, S);
  if (!(a[0] + b[0] > -0.5 + TOL && a[1] + b[1] < 0.5 - TOL)) return false;
  const c = imul(Y, C), d = imul(X, S);
  return c[0] - d[1] > -0.5 + TOL && c[1] - d[0] < 0.5 - TOL;
}
const ZDISK = process.env.ZDISK === '1';   // control mode: Z replaced by its inscribed disk
function sqMode(cell) { return !ZDISK && cell.h[1] - cell.h[0] <= 0.25; }
function inZ(cell, q) {
  if (inZd(cell, q)) return 'Zd';
  if (sqMode(cell) && inZs(cell, q)) return 'Zs';
  return null;
}

// ------------------------------------------------------------------ G rule
function labelsNear(box, rad, fam) {
  // labels whose rectangle meets box expanded by rad
  const out = [];
  for (let k = 0; k < 4; k++) for (let m = 0; m < 4; m++) {
    let X, Y;
    if (fam === 0) { X = T[k]; Y = A0[m]; } else { X = A0[k]; Y = T[m]; }
    if (X[1] > box[0] - rad && X[0] < box[1] + rad && Y[1] > box[2] - rad && Y[0] < box[3] + rad) out.push([k, m]);
  }
  return out;
}
function gpoint(fam, k, m, i, j) {
  return fam === 0 ? [sT(i) + k * ell, sA(j) + m] : [sA(i) + k, sT(j) + m * ell];
}
function relOf(a, b) { return a < b ? 1 : (a > b ? -1 : 0); }   // required sign of (idx1 - idx2)
// find (i1,j1) in MA and (i2,j2) in MB with sign(i1-i2) == r1 and sign(j1-j2) == r2
function pairFind(MA, MB, r1, r2) {
  const N = NS;
  if (r1 === 0 || r2 === 0) {
    for (let x = 0; x < N; x++) {
      let aMin = -1, aMax = -1, bMin = -1, bMax = -1;
      for (let y = 0; y < N; y++) {
        const ia = r1 === 0 ? x * N + y : y * N + x;
        if (MA[ia]) { if (aMin < 0) aMin = y; aMax = y; }
        if (MB[ia]) { if (bMin < 0) bMin = y; bMax = y; }
      }
      if (aMin < 0 || bMin < 0) continue;
      const r = r1 === 0 ? r2 : r1;
      if (r > 0 && aMax > bMin) return r1 === 0 ? [x, aMax, x, bMin] : [aMax, x, bMin, x];
      if (r < 0 && aMin < bMax) return r1 === 0 ? [x, aMin, x, bMax] : [aMin, x, bMax, x];
    }
    return null;
  }
  const tr = (i, r) => r > 0 ? i : N - 1 - i;
  // SUF[a][b]: an A point with ti >= a, tj >= b (transformed), as flat index or -1
  const SUF = new Int32Array((N + 1) * (N + 1)).fill(-1);
  for (let a = N - 1; a >= 0; a--) for (let b = N - 1; b >= 0; b--) {
    const i = r1 > 0 ? a : N - 1 - a, j = r2 > 0 ? b : N - 1 - b;
    let v = MA[i * N + j] ? i * N + j : -1;
    if (v < 0) v = SUF[(a + 1) * (N + 1) + b];
    if (v < 0) v = SUF[a * (N + 1) + b + 1];
    SUF[a * (N + 1) + b] = v;
  }
  for (let i = 0; i < N; i++) for (let j = 0; j < N; j++) {
    if (!MB[i * N + j]) continue;
    const a = tr(i, r1) + 1, b = tr(j, r2) + 1;
    if (a > N || b > N) continue;
    const v = SUF[a * (N + 1) + b];
    if (v >= 0) return [Math.floor(v / N), v % N, i, j];
  }
  return null;
}
function gRule(cell) {
  for (let fam = 0; fam < 2; fam++) {
    const labs = new Map();
    const add = (k, m, obj) => {
      const key = k * 4 + m;
      if (!labs.has(key)) labs.set(key, { k, m, M: new Uint8Array(NS * NS), O: new Array(NS * NS) });
      const E = labs.get(key);
      for (let i = 0; i < NS; i++) for (let j = 0; j < NS; j++) {
        if (E.M[i * NS + j]) continue;
        const q = gpoint(fam, k, m, i, j);
        const o = obj === 'D' ? (inD(cell, q) ? 'D' : null) : inZ(cell, q);
        if (!o) continue;
        E.M[i * NS + j] = 1; E.O[i * NS + j] = o;
      }
    };
    for (const [k, m] of labelsNear(cell.p, 0.5, fam)) add(k, m, 'D');
    for (const [k, m] of labelsNear(cell.c, 0.7072, fam)) add(k, m, 'Z');
    const L2 = [...labs.values()].filter(E => E.M.some(v => v));
    for (let a = 0; a < L2.length; a++) for (let b = a + 1; b < L2.length; b++) {
      const A1 = L2[a], B1 = L2[b];
      const r = pairFind(A1.M, B1.M, relOf(A1.k, B1.k), relOf(A1.m, B1.m));
      if (r) {
        const [i1, j1, i2, j2] = r;
        return ['G', fam, A1.k, A1.m, i1, j1, A1.O[i1 * NS + j1], B1.k, B1.m, i2, j2, B1.O[i2 * NS + j2]];
      }
    }
  }
  return null;
}

// ------------------------------------------------------------------ chords
// robust chord segment of an object on an axis-parallel line; ori 0: vertical x = t, 1: horizontal y = t
function diskChord(box, ori, t) {
  // intersection of the 4 corner disks' chords
  let lo = -Infinity, hi = Infinity;
  for (const cx of [box[0], box[1]]) for (const cy of [box[2], box[3]]) {
    const a = ori === 0 ? cx : cy, b = ori === 0 ? cy : cx;
    const d = 0.25 - (t - a) * (t - a);
    if (d <= 0) return null;
    const s = Math.sqrt(d);
    lo = Math.max(lo, b - s); hi = Math.min(hi, b + s);
  }
  lo += 1e-9; hi -= 1e-9;
  if (!(hi > lo)) return null;
  return [lo, hi];
}
function sqChord(cell, ori, t) {
  // bisection on the robust square predicate along the line, starting at the projection of the c-box centre
  const cx = (cell.c[0] + cell.c[1]) / 2, cy = (cell.c[2] + cell.c[3]) / 2;
  const mk = v => ori === 0 ? [t, v] : [v, t];
  const s0 = ori === 0 ? cy : cx;
  let mid = null;
  for (const dv of [0, 0.2, -0.2, 0.4, -0.4, 0.6, -0.6]) { if (inZs(cell, mk(s0 + dv))) { mid = s0 + dv; break; } }
  if (mid === null) return null;
  const ext = dir => {
    let a = mid, b = mid + dir * 0.75;
    for (let it = 0; it < 40; it++) { const m = (a + b) / 2; if (inZs(cell, mk(m))) a = m; else b = m; }
    return a;
  };
  let lo = ext(-1), hi = ext(1);
  if (!(hi > lo)) return null;
  return [lo, hi];
}
function objChords(cell, ori, t) {
  const d = diskChord(cell.p, ori, t);
  let z = diskChord(cell.c, ori, t), zo = 'Zd';
  if (sqMode(cell)) {
    const s = sqChord(cell, ori, t);
    if (s && (!z || s[1] - s[0] > z[1] - z[0])) { z = s; zo = 'Zs'; }
  }
  return { d, z, zo };
}
function lineRule(cell, ori) {
  const forced = [];
  for (let k = 0; k < 4; k++) {
    forced.push([]);
    for (let i = 0; i < NL; i++) {
      const t = sL(i) + k * ell;
      const { d, z, zo } = objChords(cell, ori, t);
      const segs = [];
      let len = 0;
      const rin = (a, b) => { const lo = Math.ceil(a * 1e7) / 1e7, hi = Math.floor(b * 1e7) / 1e7; return hi > lo ? [lo, hi] : [a, b]; };
      if (d) { const [lo, hi] = rin(d[0], d[1]); segs.push(['D', lo, hi]); len += hi - lo; }
      if (z) { const [lo, hi] = rin(z[0], z[1]); segs.push([zo, lo, hi]); len += hi - lo; }
      if (len > L - 3 + 1e-8) return ['V1', ori, k, i, segs];
      let reason = null;
      if (len > L - 4 + 1e-8) reason = ['len', segs];
      else {
        for (const [o, lo, hi] of segs) {
          for (const [a, b] of A0) {
            const u = Math.max(lo, a), v = Math.min(hi, b);
            if (v - u > 1e-8) { let y = Math.round((u + v) / 2 * 1e7) / 1e7; if (!(y > u && y < v)) y = (u + v) / 2; reason = ['pt', o, y]; break; }
          }
          if (reason) break;
        }
      }
      forced[k].push(reason);
    }
  }
  for (let k1 = 0; k1 < 4; k1++) for (let k2 = k1 + 1; k2 < 4; k2++) {
    // need i1 > i2 with forced[k1][i1] and forced[k2][i2]
    let i1 = -1; for (let i = NL - 1; i >= 0; i--) if (forced[k1][i]) { i1 = i; break; }
    let i2 = -1; for (let i = 0; i < NL; i++) if (forced[k2][i]) { i2 = i; break; }
    if (i1 >= 0 && i2 >= 0 && i1 > i2) return ['V2', ori, k1, i1, forced[k1][i1], k2, i2, forced[k2][i2]];
  }
  return null;
}

// ------------------------------------------------------------------ other rules
function overlapRule(cell) {
  const dx = Math.max(Math.abs(cell.p[1] - cell.c[0]), Math.abs(cell.c[1] - cell.p[0]));
  const dy = Math.max(Math.abs(cell.p[3] - cell.c[2]), Math.abs(cell.c[3] - cell.p[2]));
  if (dx * dx + dy * dy < 1 - TOL) return ['O'];
  if (sqMode(cell)) {
    // a point of D_in inside Z_in: try points on the segment from p-centre towards c-centre
    const px = (cell.p[0] + cell.p[1]) / 2, py = (cell.p[2] + cell.p[3]) / 2;
    const cx = (cell.c[0] + cell.c[1]) / 2, cy = (cell.c[2] + cell.c[3]) / 2;
    const dd = Math.hypot(cx - px, cy - py);
    if (dd < 1e-12) return null;
    for (const r of [0.45, 0.4, 0.3, 0.2, 0.1, 0.0]) {
      const q = [Math.round((px + (cx - px) * r / dd) * 1e7) / 1e7, Math.round((py + (cy - py) * r / dd) * 1e7) / 1e7];
      if (inD(cell, q) && inZs(cell, q)) return ['OQ', q[0], q[1]];
    }
  }
  return null;
}
function wOf(t) { return (1 - t * t + 2 * t) / (1 + t * t); }
function contRule(cell) {
  const [h0, h1] = cell.h;
  const tmin = (h0 <= 0 && h1 >= 0) ? 0 : Math.min(Math.abs(h0), Math.abs(h1));
  const tmax = Math.max(Math.abs(h0), Math.abs(h1));
  const wmin = Math.min(wOf(tmin), wOf(tmax));
  const c = cell.c;
  if (c[1] < wmin / 2 - TOL || c[0] > L - wmin / 2 + TOL || c[3] < wmin / 2 - TOL || c[2] > L - wmin / 2 + TOL) return ['K'];
  return null;
}

function certifyCell(cell) {
  if (cell.p[0] > cell.p[3] + TOL) return ['S'];
  return overlapRule(cell) || contRule(cell) || gRule(cell) || lineRule(cell, 0) || lineRule(cell, 1);
}

// ------------------------------------------------------------------ tree search
function widths(cell) {
  return [cell.p[1] - cell.p[0], cell.p[3] - cell.p[2], cell.c[1] - cell.c[0], cell.c[3] - cell.c[2], cell.h[1] - cell.h[0]];
}
function pointCell(cell, full) {
  // the cell shrunk to 1/4 of its positional widths around its centre (angle: full range)
  const sh = (a, b) => { const m = (a + b) / 2, r = (b - a) / 8; return [m - r, m + r]; };
  const p = [...sh(cell.p[0], cell.p[1]), ...sh(cell.p[2], cell.p[3])];
  const c = [...sh(cell.c[0], cell.c[1]), ...sh(cell.c[2], cell.c[3])];
  return { p, c, h: full ? [-HM, HM] : cell.h.slice() };
}
function diskSurvivorInside(cell) {
  // is there a sample configuration of the cell (Z replaced by its inscribed disk) that is NOT
  // violated?  samples: p-box corners x c-box corners at 3/8 of the widths from the centre
  const f = 1 / 2;
  const pm = [(cell.p[0] + cell.p[1]) / 2, (cell.p[2] + cell.p[3]) / 2], pr = [(cell.p[1] - cell.p[0]) * f, (cell.p[3] - cell.p[2]) * f];
  const cm = [(cell.c[0] + cell.c[1]) / 2, (cell.c[2] + cell.c[3]) / 2], cr = [(cell.c[1] - cell.c[0]) * f, (cell.c[3] - cell.c[2]) * f];
  for (let a = 0; a < 4; a++) for (let b = 0; b < 4; b++) {
    const px = pm[0] + (a & 1 ? pr[0] : -pr[0]), py = pm[1] + (a & 2 ? pr[1] : -pr[1]);
    const cx = cm[0] + (b & 1 ? cr[0] : -cr[0]), cy = cm[1] + (b & 2 ? cr[1] : -cr[1]);
    if (!certifyCell({ p: [px, px, py, py], c: [cx, cx, cy, cy], h: [-HM, HM] })) return true;
  }
  return false;
}
const LOOKW = parseFloat(process.env.LOOKW || '0.03');
function chooseSplit(cell) {
  const w = widths(cell);
  let d = 0; for (let i = 1; i < 4; i++) if (w[i] > w[d]) d = i;
  const posmax = w[d];
  if (cell.needShape === undefined) cell.needShape = !ZDISK && (posmax < SHAPEW || diskSurvivorInside(cell));
  let dflt = d;
  if (cell.needShape) {
    const hw = w[4];
    if (hw > 0.25 || hw * 1.2 > posmax) dflt = 4;
  }
  if (posmax > LOOKW) return dflt;
  // lookahead: prefer the split that certifies most children (children cached)
  let best = dflt, bestScore = -1, bestKids = null;
  const cands = [0, 1, 2, 3];
  if (cell.needShape) cands.push(4);
  for (const e of cands) {
    if (e < 4 && w[e] < MINW) continue;
    if (e === 4 && w[4] < MINW / 4) continue;
    const kids = splitCell(cell, e);
    let sc = 0;
    for (const k of kids) { k.w = certifyCell(k); if (k.w) sc++; }
    // tie-break: default dimension, then larger width
    const better = sc > bestScore || (sc === bestScore && (e === dflt || (best !== dflt && w[e] > w[best])));
    if (better) { best = e; bestScore = sc; bestKids = kids; }
    if (sc === 2) break;
  }
  cell.kids = bestKids; cell.kidsFor = best;
  return best;
}
function splitCell(cell, d) {
  const a = { p: cell.p.slice(), c: cell.c.slice(), h: cell.h.slice() };
  const b = { p: cell.p.slice(), c: cell.c.slice(), h: cell.h.slice() };
  const arr = d < 2 ? 'p' : (d < 4 ? 'c' : 'h');
  const idx = d < 4 ? 2 * (d % 2) : 0;
  const m = (cell[arr][idx] + cell[arr][idx + 1]) / 2;
  a[arr][idx + 1] = m; b[arr][idx] = m;
  return [a, b];
}

const t0 = Date.now();
const codes = [];       // pre-order: 'a'..'e' split dims 0..4, 'l' leaf (certified), 'f' fail
const wits = [];
const fails = [];
const stats = { leaves: 0, fails: 0, byType: {}, vol: 0 };
let timeout = false;
function rec(cell, depth) {
  if (timeout || (Date.now() - t0) / 1000 > MAXSEC) { timeout = true; codes.push('f'); fails.push({ cell, why: 'timeout' }); return; }
  const w = cell.w !== undefined ? cell.w : certifyCell(cell);
  if (w) {
    codes.push('l'); wits.push(w); stats.leaves++;
    stats.vol += Math.pow(0.5, depth);
    if (stats.leaves % 200000 === 0) process.stderr.write(`leaves ${stats.leaves} vol ${stats.vol.toFixed(6)} t ${((Date.now() - t0) / 1000).toFixed(0)}s
`);
    stats.byType[w[0]] = (stats.byType[w[0]] || 0) + 1;
    return;
  }
  const ws = widths(cell);
  const d = chooseSplit(cell);
  if ((d < 4 && Math.max(ws[0], ws[1], ws[2], ws[3]) < MINW) || (d === 4 && ws[4] < MINW / 4)) {
    codes.push('f'); fails.push({ cell, why: 'minwidth' }); stats.fails++; return;
  }
  codes.push('abcde'[d]);
  const [a, b] = (cell.kids && d === cell.kidsFor) ? cell.kids : splitCell(cell, d);
  cell.kids = null;
  rec(a, depth + 1); rec(b, depth + 1);
}
if (process.env.DEBUGCELL) {
  // debug: DEBUGCELL="px0,px1,py0,py1,cx0,cx1,cy0,cy1,h0,h1"
  const v = process.env.DEBUGCELL.split(',').map(Number);
  const cell = { p: v.slice(0, 4), c: v.slice(4, 8), h: v.slice(8, 10) };
  console.log(JSON.stringify({ overlap: overlapRule(cell), cont: contRule(cell), G: gRule(cell), V: lineRule(cell, 0), H: lineRule(cell, 1) }));
  process.exit(0);
}
const root = { p: [0.5, L / 2, 0.5, L / 2], c: [0.5, L - 0.5, 0.5, L - 0.5], h: [-HM, HM] };
if (process.env.TARGET) {
  // control mode: descend only towards the target parameter (px,py,cx,cy,h); a valid
  // configuration there must never be certified (Proposition RS), down to the minimum width
  const t = process.env.TARGET.split(',').map(Number);
  let cell = root, depth = 0, certified = null;
  const inCell = c => c.p[0] <= t[0] && t[0] <= c.p[1] && c.p[2] <= t[1] && t[1] <= c.p[3] &&
    c.c[0] <= t[2] && t[2] <= c.c[1] && c.c[2] <= t[3] && t[3] <= c.c[3] && c.h[0] <= t[4] && t[4] <= c.h[1];
  if (!inCell(root)) throw new Error('target outside root');
  for (;;) {
    const w = certifyCell(cell);
    if (w) { certified = w; break; }
    const ws = widths(cell);
    const d = chooseSplit(cell);
    if ((d < 4 && Math.max(ws[0], ws[1], ws[2], ws[3]) < MINW) || (d === 4 && ws[4] < MINW / 4)) break;
    const [a, b] = splitCell(cell, d);
    cell = inCell(a) ? a : b; depth++;
  }
  const res = { target: t, L, w1, zdisk: ZDISK, depth, final_cell: cell, certified };
  fs.writeFileSync(OUT, JSON.stringify(res, null, 1));
  console.log(certified ? 'TARGET CELL CERTIFIED (excluded by witness; must never happen for a valid configuration) ' + JSON.stringify(certified)
    : 'TARGET NOT CERTIFIED down to depth ' + depth + ' (as required for a valid configuration)');
  process.exit(0);
}
rec(root, 0);
const out = {
  zdisk_control: ZDISK,
  note: 'Generated by discovery/cover_search.js (floats choose witnesses); verify with h16w_certificate.py',
  w1: [W1N, W1D], L: [LN, LD], NS, NL, HM: [HMN, HMD],
  root: 'p in [1/2,L/2]^2 (cells with px > py discarded by symmetry), c in [1/2,L-1/2]^2, h in [-HM,HM]',
  codes: codes.join(''), witnesses: wits, n_fail: fails.length, timeout,
  stats, seconds: (Date.now() - t0) / 1000,
  fails: fails.slice(0, 2000).map(f => ({ p: f.cell.p, c: f.cell.c, h: f.cell.h, why: f.why }))
};
if (OUT.endsWith('.gz')) fs.writeFileSync(OUT, require('zlib').gzipSync(JSON.stringify(out), { level: 9 }));
else fs.writeFileSync(OUT, JSON.stringify(out));
console.log(JSON.stringify({ w1, vol: stats.vol, leaves: stats.leaves, fails: fails.length, timeout, byType: stats.byType, seconds: out.seconds, codes: codes.length }));
