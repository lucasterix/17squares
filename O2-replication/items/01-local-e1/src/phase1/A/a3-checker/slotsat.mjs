// slotsat.mjs (library part copied from slotcheck.mjs) -- a3 part (d): spot-check of a4b's SLOT-CONFINEMENT certificates (stage 1 tiling + sampled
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
const RHOF = npy(DIR + 'bb/rho.npy').arr[0];
const RHO = { 0.005: Q(1n, 200n), 0.008: Q(1n, 125n), 0.01: Q(1n, 100n), 0.03: Q(3n, 100n) }[RHOF]; // exact claimed radii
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

// ---------------- stage 5 (a): SAT-branch validity on ALL final bins of 2, 13, 4 (own vertex-form test) ----------------
// designated lines (owner, RAW edge index in the cell frame; for 4 and 13 the cell angle t is near theta_B - pi/2, so
// representative edge m == raw edge m+1): (2,6): 2:1, 6:3 | (13,3): 3:3, 13:raw2 | (13,12): 13:raw0 | (4,8): 8:3, 4:raw2 |
// (4,16): 4:raw0.  Every OTHER line of these pairs must certainly NOT separate for all poses (bin x core rho-box).
const RES = { '2': 512n, '13': 512n, '4': 512n, '9': 1024n };
const nodeCell = (l, k, b) => { const s = (1n << BigInt(l)) * b; return [k[0] * s, (k[0] + 1n) * s, k[1] * s, (k[1] + 1n) * s, k[2] * s - SU, (k[2] + 1n) * s - SU]; };
const DESIG = { '2,6': [['S', 1], ['C', 3]], '13,3': [['C', 3], ['S', 2]], '13,12': [['S', 0]], '4,8': [['C', 3], ['S', 2]], '4,16': [['S', 0]] };
function lineFailsBox(A, B, owner, m) { // A = moving square box, B = core box; true if the line certainly does not separate
  const [O, P, sgn] = owner === 'S' ? [A, B, 1n] : [B, A, 1n];
  const dX = isub(P.x, O.x), dY = isub(P.y, O.y); const n = normals(O)[m];
  const base = iadd(imul(n[0], dX), imul(n[1], dY));
  for (const [rx, ry] of vertsOf(P)) { const val = iadd(base, iadd(imul(n[0], rx), imul(n[1], ry))); if (val.hi < HALF) return true; }
  return false;
}
function lineFailsSub(cellA, boxB, owner, m, depth, budget) {
  budget.n++; if (budget.n > 200000) return false;
  const A = sqFromCell(...cellA); if (lineFailsBox(A, boxB, owner, m)) return true;
  if (depth >= 16) return false;
  const wA = [cellA[1] - cellA[0], cellA[3] - cellA[2], cellA[5] - cellA[4]].map((w) => w << (FP - 16n));
  const p = boxB.core.p; const wB = [p[1] - p[0], p[3] - p[2], p[5] - p[4]];
  const mA = wA.reduce((a, x) => (x > a ? x : a), 0n), mB = wB.reduce((a, x) => (x > a ? x : a), 0n);
  if (mB > mA) { const d = wB.indexOf(mB); const mid = (p[2 * d] + p[2 * d + 1]) >> 1n; const p1 = p.slice(), p2 = p.slice(); p1[2 * d + 1] = mid; p2[2 * d] = mid; return lineFailsSub(cellA, coreFromParams(boxB, p1), owner, m, depth + 1, budget) && lineFailsSub(cellA, coreFromParams(boxB, p2), owner, m, depth + 1, budget); }
  const d = wA.indexOf(mA); const lo = cellA[2 * d], hi = cellA[2 * d + 1]; if (hi - lo < 2n) return false; const mid = (lo + hi) >> 1n;
  const c1 = cellA.slice(), c2 = cellA.slice(); c1[2 * d + 1] = mid; c2[2 * d] = mid;
  return lineFailsSub(c1, boxB, owner, m, depth + 1, budget) && lineFailsSub(c2, boxB, owner, m, depth + 1, budget);
}
const rep = { tag, rho: `${RHO.n}/${RHO.d}` };
for (const [pairKey, des] of Object.entries(DESIG)) {
  const [S, C] = pairKey.split(',');
  const F = npy(DIR + `slot/final_${S}.npy`).arr; const nb = F.length / 3; let undecided = 0, lines = 0; const ex = [];
  for (let b = 0; b < nb; b++) {
    const cell = nodeCell(0, [F[3 * b], F[3 * b + 1], F[3 * b + 2]], RES[S]);
    for (const owner of ['S', 'C']) for (let m = 0; m < 4; m++) {
      if (des.some(([o, mm]) => o === owner && mm === m)) continue;
      lines++;
      if (!lineFailsSub(cell, COREBOX[+C], owner, m, 0, { n: 0 })) { undecided++; if (ex.length < 5) ex.push({ bin: [F[3 * b], F[3 * b + 1], F[3 * b + 2]].map(String), owner, m }); }
    }
  }
  rep[`SAT_${S}-${C}`] = { bins: nb, non_designated_line_bins: lines, undecided, examples: ex };
  check(`stage5 SAT-branch (${S},${C}): all non-designated lines certainly non-separating on all ${nb} final bins`, undecided === 0, JSON.stringify(rep[`SAT_${S}-${C}`]));
}
// negative control: at the exact E1 pose, the DESIGNATED lines must be (near-)tight, so a check that wrongly lists a
// designated line as non-designated must fail: test designated lines on the bin containing the E1 pose -> must NOT fail
{
  const pose = { '13': [kfloat(SQ[13].x), kfloat(SQ[13].y), Math.atan2(kfloat(SQ[13].s), kfloat(SQ[13].c)) - Math.PI / 2] };
  const [x, y, t] = pose['13']; const h = 64n; const X = BigInt(Math.round(x * 65536)), Y = BigInt(Math.round(y * 65536)), T = BigInt(Math.round(t * 65536));
  const cell = [X - h, X + h, Y - h, Y + h, T - h, T + h];
  const failsDesignated = lineFailsSub(cell, COREBOX[3], 'C', 3, 0, { n: 0 }) || lineFailsSub(cell, COREBOX[12], 'S', 0, 0, { n: 0 });
  check('NEGCTL: designated E1-tight lines of (13,3)/(13,12) are NOT certified non-separating near the E1 pose', !failsDesignated);
  rep.negctl_designated_not_excluded = !failsDesignated;
}
rep.nChecks = nChecks; rep.nFail = nFail; rep.fails = fails; rep.time = el();
fs.writeFileSync(new URL(`./out/slotsat_${tag}.json`, import.meta.url), JSON.stringify(rep, null, 1));
console.log(JSON.stringify(rep, null, 0).slice(0, 1500));
console.log(`slotsat ${tag}: ${nChecks} checks, ${nFail} failures, ${el()}`);
process.exit(nFail ? 1 : 0);
