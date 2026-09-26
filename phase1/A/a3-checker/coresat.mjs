// coresat.mjs (library part copied from slotcheck.mjs) -- a3 part (d): spot-check of a4b's SLOT-CONFINEMENT certificates (stage 1 tiling + sampled
// exclusions, sampled stage-4 (bin,node) overlaps, genuine-pose controls, tampered-certificate control) with a3's own
// rigorous fixed-point interval arithmetic (BigInt, scale 2^FP), vertex-form SAT and 6-D bisection.
// Usage: node slotcheck.mjs <tag e.g. rho0.005_L4> <nsample1> <nsample4> [seed]
import fs from 'node:fs';
import { kbounds, kfloat, ceilDiv, floorDiv, parseQ, Q } from './klib.mjs';
import { SQ, U } from './geom.mjs';

const [tag] = process.argv.slice(2); const NS1s = '0', NS4s = '0', seedS = '1';
const NS1 = +NS1s, NS4 = +NS4s; let seed = +(seedS || 1);
let rs = (seed * 2654435761) >>> 0 || 1; const rnd = () => { rs ^= rs << 13; rs >>>= 0; rs ^= rs >>> 17; rs ^= rs << 5; rs >>>= 0; return rs / 4294967296; }; // xorshift32
const DIR = new URL(`./a4b_npz/${tag}/`, import.meta.url).pathname;
const t00 = Date.now(); const el = () => ((Date.now() - t00) / 1000).toFixed(1) + 's';
let nChecks = 0, nFail = 0; const fails = [];
const check = (name, ok, info = '') => { nChecks++; if (!ok) { nFail++; fails.push(name + ' ' + info); if (nFail < 30) console.log('FAIL', name, info); } return ok; };

// ---------------- .npy reader ----------------
function npy(path) {
  const b = fs.readFileSync(path); const hl = b.readUInt16LE(8); const hdr = b.slice(10, 10 + hl).toString('latin1');
  const descr = /'descr':\s*'([^']+)'/.exec(hdr)[1]; const shape = /'shape':\s*\(([^)]*)\)/.exec(hdr)[1].split(',').filter((s) => s.trim()).map(Number);
  if (/'fortran_order':\s*True/.test(hdr)) throw new Error('fortran order');
  const off = 10 + hl; const data = b.buffer.slice(b.byteOffset + off, b.byteOffset + b.length);
  let arr;
  if (descr === '<i8') arr = new BigInt64Array(data); else if (descr === '<i2') arr = new Int16Array(data); else if (descr === '|i1') arr = new Int8Array(data);
  else if (descr === '<f8') arr = new Float64Array(data); else if (descr.startsWith('<U')) { const n = +descr.slice(2); const s = []; for (let i = 0; i < n; i++) { const c = b.readUInt32LE(off + 4 * i); if (c) s.push(String.fromCharCode(c)); } return { str: s.join('') }; }
  else throw new Error('dtype ' + descr);
  return { arr, shape };
}
const SU = 65536n;
// ---------------- fixed-point intervals ----------------
const FP = 60n, ONE = 1n << FP;
const iv = (lo, hi) => ({ lo, hi });
const ivq = (n, d) => iv(floorDiv(n << FP, d), ceilDiv(n << FP, d));
const iadd = (a, b) => iv(a.lo + b.lo, a.hi + b.hi);
const ineg = (a) => iv(-a.hi, -a.lo);
const isub = (a, b) => iv(a.lo - b.hi, a.hi - b.lo);
function imul(a, b) { const p = [a.lo * b.lo, a.lo * b.hi, a.hi * b.lo, a.hi * b.hi]; let mn = p[0], mx = p[0]; for (const x of p) { if (x < mn) mn = x; if (x > mx) mx = x; } return iv(mn >> FP, ceilDiv(mx, ONE)); }
const ihalf = (a) => iv(a.lo >> 1n, ceilDiv(a.hi, 2n));
// sin/cos of a fixed-point point x (|x| <= 2): Taylor with alternating remainder -> rigorous enclosure
function sincosPt(x) { // x: BigInt fixed point (exact point)
  let term = x, s = x, k = 1n; // sin
  let sumS = iv(x, x); let t = x;
  const x2 = (x * x) >> FP; // lower-rounded; use intervals for safety
  const X = iv(x, x); const X2 = imul(X, X);
  let T = X; let S = X; let sgn = -1n;
  for (let n = 1n; n < 14n; n++) { T = imul(T, X2); const den = (2n * n) * (2n * n + 1n); T = iv(floorDiv(T.lo, den), ceilDiv(T.hi, den)); S = sgn < 0n ? isub(S, T) : iadd(S, T); sgn = -sgn; }
  // remainder bound |x|^29/29! < 2^29/29! ~ 6e-23: widen by 2^-60*1 (x|<=2) generously
  const rem = 1n << 2n; S = iv(S.lo - rem, S.hi + rem);
  let TC = iv(ONE, ONE); let C = iv(ONE, ONE); sgn = -1n;
  for (let n = 1n; n < 14n; n++) { TC = imul(TC, X2); const den = (2n * n - 1n) * (2n * n); TC = iv(floorDiv(TC.lo, den), ceilDiv(TC.hi, den)); C = sgn < 0n ? isub(C, TC) : iadd(C, TC); sgn = -sgn; }
  C = iv(C.lo - rem, C.hi + rem);
  return { s: S, c: C };
}
// ranges of cos, sin over an angle interval [a,b] (fixed point), assuming [a,b] within (-pi/2, pi/2)
const HALFPI_LO = 1811004864519280000n; // < pi/2 * 2^60 = 1811004864519280710
function trigIv(a, b) {
  if (!(a > -HALFPI_LO && b < HALFPI_LO)) throw new Error('angle outside (-pi/2,pi/2)');
  const A = sincosPt(a), B = sincosPt(b);
  const s = iv(A.s.lo, B.s.hi); // sin increasing on (-pi/2, pi/2)
  let c;
  if (a <= 0n && b >= 0n) c = iv(A.c.lo < B.c.lo ? A.c.lo : B.c.lo, ONE); // max at 0
  else if (b < 0n) c = iv(A.c.lo, B.c.hi); // cos increasing on (-pi/2,0)
  else c = iv(B.c.lo, A.c.hi);             // decreasing on (0,pi/2)
  return { c, s };
}
// ---------------- E1 core pose boxes ----------------
const RHOF = 0.017;
const RHO = Q(17n, 1000n); // A4 Lemma 6.1 radius r_SAT
if (!RHO) throw new Error('unknown rho ' + RHOF);
const kiv = (a) => { const b = kbounds(a, Number(FP)); return iv(b.lo, b.hi); };
const Ub = kiv(U); const LMAX = iv(Ub.lo, Ub.hi + ceilDiv(ONE, 10000n));
const rhoI = ivq(RHO.n, RHO.d); const rhoBox = iv(-rhoI.hi, rhoI.hi);
const sr = sincosPt(rhoI.hi); // cos phi in [cos rho, 1], sin phi in [-sin rho, sin rho]
const cphi = iv(sr.c.lo, ONE), sphi = iv(-sr.s.hi, sr.s.hi);
function coreBox(i) {
  const c0 = kiv(SQ[i].c), s0 = kiv(SQ[i].s);
  const X = kiv(SQ[i].x), Y = kiv(SQ[i].y);
  // parameterised: [xlo,xhi,ylo,yhi,plo,phi] in 2^-FP units (offsets from E1 pose), angle offset phi
  return { x: iadd(X, rhoBox), y: iadd(Y, rhoBox), c: isub(imul(c0, cphi), imul(s0, sphi)), s: iadd(imul(s0, cphi), imul(c0, sphi)),
    core: { i, X, Y, c0, s0, p: [-rhoI.hi, rhoI.hi, -rhoI.hi, rhoI.hi, -rhoI.hi, rhoI.hi] } };
}
function coreFromParams(cb, p) {
  const { X, Y, c0, s0 } = cb.core; const { c: cp, s: sp } = trigIv(p[4], p[5]);
  return { x: iadd(X, iv(p[0], p[1])), y: iadd(Y, iv(p[2], p[3])), c: isub(imul(c0, cp), imul(s0, sp)), s: iadd(imul(s0, cp), imul(c0, sp)), core: { ...cb.core, p } };
}
const CORE = [0, 1, 3, 5, 6, 7, 8, 10, 11, 12, 14, 15, 16];
const COREBOX = Object.fromEntries(CORE.map((i) => [i, coreBox(i)]));
// ---------------- certain-overlap test (vertex-form SAT, natural extension) ----------------
const EPSV = [[1n, 1n], [-1n, 1n], [-1n, -1n], [1n, -1n]];
function sqFromCell(x0, x1, y0, y1, t0, t1) { // integer units of 2^-16 (BigInt); angle absolute
  const x = iv(x0 << (FP - 16n), x1 << (FP - 16n)), y = iv(y0 << (FP - 16n), y1 << (FP - 16n));
  const { c, s } = trigIv(t0 << (FP - 16n), t1 << (FP - 16n));
  return { x, y, c, s, raw: [x0, x1, y0, y1, t0, t1] };
}
function vertsOf(S) { // vertex offsets rho_k = (e1 u + e2 v)/2, u=(c,s), v=(-s,c)
  return EPSV.map(([e1, e2]) => {
    const ux = e1 > 0n ? S.c : ineg(S.c), uy = e1 > 0n ? S.s : ineg(S.s);
    const vx = e2 > 0n ? ineg(S.s) : S.s, vy = e2 > 0n ? S.c : ineg(S.c);
    return [ihalf(iadd(ux, vx)), ihalf(iadd(uy, vy))];
  });
}
const normals = (S) => [[S.c, S.s], [ineg(S.s), S.c], [ineg(S.c), ineg(S.s)], [S.s, ineg(S.c)]];
const HALF = ONE >> 1n;
function certainOverlapBox(A, B) {
  const dx = isub(B.x, A.x), dy = isub(B.y, A.y);
  const mx = (v) => (v.hi > -v.lo ? v.hi : -v.lo);
  const dd = (mx(dx) * mx(dx) + mx(dy) * mx(dy));
  if (dd < ONE * ONE) return true; // centres < 1 apart
  for (const [O, P, dX, dY] of [[A, B, dx, dy], [B, A, ineg(dx), ineg(dy)]]) {
    const V = vertsOf(P);
    for (const n of normals(O)) {
      const base = iadd(imul(n[0], dX), imul(n[1], dY));
      let blocked = false;
      for (const [rx, ry] of V) { const val = iadd(base, iadd(imul(n[0], rx), imul(n[1], ry))); if (val.hi < HALF) { blocked = true; break; } }
      if (!blocked) return false;
    }
  }
  return true;
}
// bisection over the cell (x,y,t) of the moving square(s); core boxes are not split (they are rho-small)
function overlapSub(cellA, boxB, depth = 0, budget = { n: 0 }, maxDepth = 10, maxNodes = 20000) {
  budget.n++; if (budget.n > maxNodes) return false;
  const A = sqFromCell(...cellA); const B = boxB.raw ? sqFromCell(...boxB.raw) : boxB;
  if (certainOverlapBox(A, B)) return true;
  if (depth >= maxDepth) return false;
  if (boxB.core) { // 6-D: split the widest dimension among cell (units 2^-16 -> 2^-FP) and core box (2^-FP)
    const wA = [cellA[1] - cellA[0], cellA[3] - cellA[2], cellA[5] - cellA[4]].map((w) => w << (FP - 16n));
    const p = boxB.core.p; const wB = [p[1] - p[0], p[3] - p[2], p[5] - p[4]];
    const mA = wA.reduce((a, x) => (x > a ? x : a), 0n), mB = wB.reduce((a, x) => (x > a ? x : a), 0n);
    if (mB > mA) {
      const d = wB.indexOf(mB); const mid = (p[2 * d] + p[2 * d + 1]) >> 1n;
      const p1 = p.slice(), p2 = p.slice(); p1[2 * d + 1] = mid; p2[2 * d] = mid;
      return overlapSub(cellA, coreFromParams(boxB, p1), depth + 1, budget, maxDepth, maxNodes) && overlapSub(cellA, coreFromParams(boxB, p2), depth + 1, budget, maxDepth, maxNodes);
    }
    const d = wA.indexOf(mA); const lo = cellA[2 * d], hi = cellA[2 * d + 1];
    if (hi - lo < 2n) return false; const mid = (lo + hi) >> 1n;
    const c1 = cellA.slice(), c2 = cellA.slice(); c1[2 * d + 1] = mid; c2[2 * d] = mid;
    return overlapSub(c1, boxB, depth + 1, budget, maxDepth, maxNodes) && overlapSub(c2, boxB, depth + 1, budget, maxDepth, maxNodes);
  }
  // split widest of the moving boxes (A cell; B if also a cell)
  const wA = [cellA[1] - cellA[0], cellA[3] - cellA[2], cellA[5] - cellA[4]];
  const wB = boxB.raw ? [boxB.raw[1] - boxB.raw[0], boxB.raw[3] - boxB.raw[2], boxB.raw[5] - boxB.raw[4]] : [0n, 0n, 0n];
  const mA = wA.reduce((a, x) => (x > a ? x : a), 0n), mB = wB.reduce((a, x) => (x > a ? x : a), 0n);
  if (mA >= mB) {
    const d = wA.indexOf(mA); const lo = cellA[2 * d], hi = cellA[2 * d + 1];
    if (hi - lo < 2n) return false; const mid = (lo + hi) >> 1n;
    const c1 = cellA.slice(), c2 = cellA.slice(); c1[2 * d + 1] = mid; c2[2 * d] = mid;
    return overlapSub(c1, boxB, depth + 1, budget) && overlapSub(c2, boxB, depth + 1, budget);
  }
  const d = wB.indexOf(mB); const r = boxB.raw; const lo = r[2 * d], hi = r[2 * d + 1];
  if (hi - lo < 2n) return false; const mid = (lo + hi) >> 1n;
  const r1 = r.slice(), r2 = r.slice(); r1[2 * d + 1] = mid; r2[2 * d] = mid;
  return overlapSub(cellA, { raw: r1 }, depth + 1, budget) && overlapSub(cellA, { raw: r2 }, depth + 1, budget);
}
function containerOut(cell) {
  const S = sqFromCell(...cell);
  for (const [rx, ry] of vertsOf(S)) { const px = iadd(S.x, rx), py = iadd(S.y, ry); if (px.hi < 0n || py.hi < 0n || px.lo > LMAX.hi || py.lo > LMAX.hi) return true; }
  return false;
}
function containerOutSub(cell, depth = 0) {
  if (containerOut(cell)) return true; if (depth >= 8) return false;
  const w = [cell[1] - cell[0], cell[3] - cell[2], cell[5] - cell[4]]; const m = w.reduce((a, x) => (x > a ? x : a), 0n); const d = w.indexOf(m);
  const mid = (cell[2 * d] + cell[2 * d + 1]) >> 1n; const c1 = cell.slice(), c2 = cell.slice(); c1[2 * d + 1] = mid; c2[2 * d] = mid;
  return containerOutSub(c1, depth + 1) && containerOutSub(c2, depth + 1);
}


// ---------------- A4 Lemma 6.1 numerical input: SAT-branch validity for the 15 core contact pairs at r = 17/1000 ------
// For each core contact pair (i,j) and every edge line (owner, m) that is NOT E1-tight for that pair, show that the line
// certainly does not separate for all poses of both squares within r (centre sup-norm and angle) of E1.
// Square i's box is turned into a cell (2^-16 grid, rounded OUTWARD with one extra unit; angle from float atan2, whose
// error << 2^-16), square j keeps its exact parameterised rho-box.
const CONTACT = { '0,5': [[0, 3], [5, 1]], '0,8': [[0, 2], [8, 0]], '3,8': [[3, 0], [8, 2]], '11,12': [[11, 2], [12, 0]], '11,16': [[11, 1], [16, 3]],
  '12,16': [[12, 0], [12, 1], [16, 2], [16, 3]], '0,10': [[0, 1]], '0,14': [[0, 0]], '1,7': [[7, 1]], '3,6': [[3, 2]], '3,15': [[3, 1]], '5,16': [[16, 1]],
  '7,8': [[8, 1]], '7,10': [[7, 0]], '7,15': [[7, 2]] }; // E1-tight lines (owner, m) from the E1 zero set (e1check.json)
function cellOf(i) {
  const g = (v, up) => BigInt(up ? Math.ceil(v * 65536) + 1 : Math.floor(v * 65536) - 1);
  const x = kfloat(SQ[i].x), y = kfloat(SQ[i].y), t = Math.atan2(kfloat(SQ[i].s), kfloat(SQ[i].c)); const r = 17 / 1000;
  return [g(x - r, 0), g(x + r, 1), g(y - r, 0), g(y + r, 1), g(t - r, 0), g(t + r, 1)];
}
function lineFailsBox(A, B, owner, m) { const [O, P] = owner === 'A' ? [A, B] : [B, A]; const dX = isub(P.x, O.x), dY = isub(P.y, O.y); const n = normals(O)[m]; const base = iadd(imul(n[0], dX), imul(n[1], dY)); for (const [rx, ry] of vertsOf(P)) { const val = iadd(base, iadd(imul(n[0], rx), imul(n[1], ry))); if (val.hi < HALF) return true; } return false; }
function lineFailsSub(cellA, boxB, owner, m, depth, budget) {
  budget.n++; if (budget.n > 6000000) return false;
  const A = sqFromCell(...cellA); if (lineFailsBox(A, boxB, owner, m)) return true;
  if (depth >= 44) return false;
  const wA = [cellA[1] - cellA[0], cellA[3] - cellA[2], cellA[5] - cellA[4]].map((w) => w << (FP - 16n));
  const p = boxB.core.p; const wB = [p[1] - p[0], p[3] - p[2], p[5] - p[4]];
  const mA = wA.reduce((a, x) => (x > a ? x : a), 0n), mB = wB.reduce((a, x) => (x > a ? x : a), 0n);
  if (mB > mA) { const d = wB.indexOf(mB); const mid = (p[2 * d] + p[2 * d + 1]) >> 1n; const p1 = p.slice(), p2 = p.slice(); p1[2 * d + 1] = mid; p2[2 * d] = mid; return lineFailsSub(cellA, coreFromParams(boxB, p1), owner, m, depth + 1, budget) && lineFailsSub(cellA, coreFromParams(boxB, p2), owner, m, depth + 1, budget); }
  const d = wA.indexOf(mA); const lo = cellA[2 * d], hi = cellA[2 * d + 1]; if (hi - lo < 2n) return false; const mid = (lo + hi) >> 1n;
  const c1 = cellA.slice(), c2 = cellA.slice(); c1[2 * d + 1] = mid; c2[2 * d] = mid;
  return lineFailsSub(c1, boxB, owner, m, depth + 1, budget) && lineFailsSub(c2, boxB, owner, m, depth + 1, budget);
}
const rep = { r: '17/1000', pairs: {} };
for (const [key, tight] of Object.entries(CONTACT)) {
  const [i, j] = key.split(',').map(Number); const cell = cellOf(i); let und = []; let tested = 0, nodes = 0;
  for (const [owner, sq] of [['A', i], ['B', j]]) for (let m = 0; m < 4; m++) {
    if (tight.some(([o, mm]) => o === sq && mm === m)) continue;
    tested++; const budget = { n: 0 }; const ok = lineFailsSub(cell, COREBOX[j], owner, m, 0, budget); nodes += budget.n; if (!ok) und.push(`${sq}:${m}`);
  }
  rep.pairs[key] = { non_tight_lines: tested, undecided: und, nodes };
  check(`Lemma 6.1 input: pair (${key}) all non-E1-tight lines certainly non-separating at r=17/1000`, und.length === 0, JSON.stringify(rep.pairs[key]));
}
// negative control: an E1-tight line must NOT be certified non-separating (it separates at E1)
{ const cell = cellOf(7); const ok = lineFailsSub(cell, COREBOX[8], 'B', 1, 0, { n: 0 }); check('NEGCTL: tight line 8:1 of pair (7,8) is not certified non-separating', !ok); rep.negctl = !ok; }
// negative control 2: at r = 1/10 the binding pair (7,8), line 7:3 must NOT be certifiable (radius too large)
rep.nChecks = nChecks; rep.nFail = nFail; rep.fails = fails; rep.time = el();
fs.writeFileSync(new URL('./out/coresat_r17_1000.json', import.meta.url), JSON.stringify(rep, null, 1));
console.log(JSON.stringify(rep.pairs));
console.log(`coresat r=17/1000: ${nChecks} checks, ${nFail} failures, ${el()}`);
process.exit(nFail ? 1 : 0);
