// slotcheck.mjs -- a3 part (d): spot-check of a4b's SLOT-CONFINEMENT certificates (stage 1 tiling + sampled
// exclusions, sampled stage-4 (bin,node) overlaps, genuine-pose controls, tampered-certificate control) with a3's own
// rigorous fixed-point interval arithmetic (BigInt, scale 2^FP), vertex-form SAT and 6-D bisection.
// Usage: node slotcheck.mjs <tag e.g. rho0.005_L4> <nsample1> <nsample4> [seed]
import fs from 'node:fs';
import { kbounds, kfloat, ceilDiv, floorDiv, parseQ, Q } from './klib.mjs';
import { SQ, U } from './geom.mjs';

const [tag, NS1s, NS4s, seedS] = process.argv.slice(2);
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
// ---------------- stage 1: tiling (exact) + sampled exclusions ----------------
const maxlev = Number(npy(DIR + 'bb/maxlev.npy').arr[0]);
const rep = { tag, rho: `${RHO.n}/${RHO.d}`, maxlev };
const H = SU / 8n;
const code = (x, y, t) => `${x},${y},${t}`;
let expect = new Set();
for (let x = SU / 2n; x < 17n * SU / 4n; x += H) for (let y = SU / 2n; y < 17n * SU / 4n; y += H) for (let t = -SU; t < 5n * SU / 8n; t += H) expect.add(code(x, y, t));
check('stage1: root grid 30x30x13', expect.size === 11700);
const excl = []; const keptCells = []; const levelCounts = [];
for (let lev = 0; lev <= maxlev; lev++) {
  const C = npy(DIR + `bb/cells${lev}.npy`), st = npy(DIR + `bb/st${lev}.npy`).arr, wit = npy(DIR + `bb/wit${lev}.npy`).arr;
  const n = C.shape[0]; const a = C.arr; const hl = H >> BigInt(lev);
  const got = new Set(); let sizeOK = true; let stOK = true;
  const next = new Set(); let nEx = 0, nKept = 0, nSplit = 0;
  for (let i = 0; i < n; i++) {
    const x0 = a[6 * i], x1 = a[6 * i + 1], y0 = a[6 * i + 2], y1 = a[6 * i + 3], t0 = a[6 * i + 4], t1 = a[6 * i + 5];
    if (x1 - x0 !== hl || y1 - y0 !== hl || t1 - t0 !== hl) sizeOK = false;
    got.add(code(x0, y0, t0));
    const s = st[i];
    if (s === 0) { excl.push({ lev, cell: [x0, x1, y0, y1, t0, t1], wit: wit[i] }); nEx++; }
    else if (s === 1 || s === 3) { keptCells.push([x0, x1, y0, y1, t0, t1]); nKept++; }
    else if (s === 2 && lev < maxlev) { nSplit++; const hh = hl / 2n; for (const dx of [0n, hh]) for (const dy of [0n, hh]) for (const dt of [0n, hh]) next.add(code(x0 + dx, y0 + dy, t0 + dt)); }
    else stOK = false;
  }
  const same = got.size === expect.size && [...expect].every((k) => got.has(k)) && got.size === n;
  check(`stage1 level ${lev}: cell sizes`, sizeOK); check(`stage1 level ${lev}: cell set == root grid / children of split cells`, same, `${got.size} vs ${expect.size}`);
  check(`stage1 level ${lev}: statuses valid`, stOK);
  levelCounts.push({ lev, cells: n, excluded: nEx, kept: nKept, split: nSplit });
  expect = next;
}
check('stage1: no split cells below max level', expect.size === 0);
rep.levels = levelCounts; rep.exclusions_total = excl.length; rep.kept_total = keptCells.length;
console.log('stage1 tiling', JSON.stringify(levelCounts), el());
// sampled exclusions
let nv = 0, nvOK = 0, nDeep = 0; const unver = [];
let picks;
if (NS1 >= excl.length) picks = excl.keys(); // ALL exclusions
else { picks = new Set(); while (picks.size < NS1) picks.add(Math.floor(rnd() * excl.length)); }
for (const idx of picks) {
  const e = excl[idx]; nv++;
  let ok;
  if (e.wit === 100) ok = containerOutSub(e.cell);
  else if (COREBOX[e.wit]) ok = overlapSub(e.cell, COREBOX[e.wit]);
  else ok = false;
  if (!ok && e.wit !== 100 && COREBOX[e.wit]) { ok = overlapSub(e.cell, COREBOX[e.wit], 0, { n: 0 }, 22, 400000); if (ok) nDeep++; }
  if (ok) nvOK++; else if (unver.length < 400) unver.push({ lev: e.lev, cell: e.cell.map(String), wit: e.wit });
}
rep.stage1_sample = { sampled: nv, verified: nvOK, verified_after_deep_6D_bisection: nDeep, unverified: unver.length, unverified_examples: unver };
check(`stage1: sampled exclusions re-verified by own interval test`, nvOK === nv, `${nvOK}/${nv}`);
console.log('stage1 sample', nvOK, '/', nv, el());
// ---------------- genuine-pose controls: E1 poses (and family variants) of 2,4,9,13 must lie in kept cells -------------
// angle representative in [-1, 5/8): theta_B - pi/2 for 4, 13
function locate(x, y, t) { // float pose -> is it inside some kept cell (closed)? and inside some excluded cell (open interior)?
  const X = BigInt(Math.round(x * 65536)), Y = BigInt(Math.round(y * 65536)), T = BigInt(Math.round(t * 65536));
  const inside = (c, strict) => strict ? (c[0] < X && X < c[1] && c[2] < Y && Y < c[3] && c[4] < T && T < c[5]) : (c[0] <= X && X <= c[1] && c[2] <= Y && Y <= c[3] && c[4] <= T && T <= c[5]);
  return { kept: keptCells.some((c) => inside(c, false)), exclStrict: excl.some((e) => inside(e.cell, true)) };
}
const thB = Math.atan2(kfloat(SQ[4].s), kfloat(SQ[4].c));
const poses = [];
for (const i of [2, 9]) poses.push([`E1 sq${i}`, kfloat(SQ[i].x), kfloat(SQ[i].y), 0]);
for (const i of [4, 13]) poses.push([`E1 sq${i}`, kfloat(SQ[i].x), kfloat(SQ[i].y), thB - Math.PI / 2]);
for (const s of [0.02, 0.05, 0.1, 0.11]) poses.push([`sq2 slid +${s}`, kfloat(SQ[2].x) + s, kfloat(SQ[2].y), 0]);
for (const [nm, x, y, t] of poses) { const r = locate(x, y, t); check(`genuine pose ${nm} in a kept cell and not strictly inside an excluded cell`, r.kept && !r.exclStrict, JSON.stringify(r)); }
rep.genuine_pose_controls = poses.length;
// ---- negative control: a cell containing 13's E1 pose must NOT be certifiable as excluded with any core witness ----
{
  const [nm, x, y, t] = poses[3]; const h = 256n; // cell of side 2^-8 around the pose
  const X = BigInt(Math.round(x * 65536)), Y = BigInt(Math.round(y * 65536)), T = BigInt(Math.round(t * 65536));
  const cell = [X - h, X + h, Y - h, Y + h, T - h, T + h];
  let any = false; for (const w of CORE) if (overlapSub(cell, COREBOX[w])) any = true;
  check('NEGCTL: cell around 13\'s E1 pose is not certified excluded by any core square', !any);
  rep.negctl_e1pose13_not_excluded = !any;
}
// ---------------- stage 4: sampled (bin, node) overlaps ----------------
const RES = { '2': 512n, '13': 512n, '4': 512n, '9': 1024n };
const nodeCell = (l, k, b) => { const s = (1n << BigInt(l)) * b; return [k[0] * s, (k[0] + 1n) * s, k[1] * s, (k[1] + 1n) * s, k[2] * s - SU, (k[2] + 1n) * s - SU]; };
function stage4Sample(dir, ns, label) {
  const nsteps = Number(npy(dir + 'nsteps.npy').arr[0]); let tot = 0, ok = 0; const bad = [];
  const perStep = Math.ceil(ns / nsteps);
  for (let st = 0; st < nsteps; st++) {
    const a = npy(dir + `a${st}.npy`).str, b = npy(dir + `b${st}.npy`).str;
    const rem = npy(dir + `rem${st}.npy`).arr, wa = npy(dir + `wa${st}.npy`).arr, wl = npy(dir + `wl${st}.npy`).arr, wk = npy(dir + `wk${st}.npy`).arr;
    const nW = wa.length;
    const ALL = ns >= 1e9;
    for (let q = 0; q < (ALL ? nW : Math.min(perStep, nW)); q++) {
      const j = ALL ? q : Math.floor(rnd() * nW); const r = Number(wa[j]);
      const binA = nodeCell(0, [rem[3 * r], rem[3 * r + 1], rem[3 * r + 2]], RES[a]);
      const nodeB = nodeCell(Number(wl[j]), [wk[3 * j], wk[3 * j + 1], wk[3 * j + 2]], RES[b]);
      tot++; if (overlapSub(binA, { raw: nodeB })) ok++; else if (bad.length < 10) bad.push({ st, a, b, bin: binA.map(String), node: nodeB.map(String) });
    }
  }
  return { tot, ok, bad };
}
const s4 = stage4Sample(DIR + 'slot/', NS4, tag);
rep.stage4_sample = s4;
check('stage4: sampled (bin,node) certain overlaps re-verified', s4.ok === s4.tot, `${s4.ok}/${s4.tot}`);
console.log('stage4 sample', s4.ok, '/', s4.tot, el());
// ---- negative control: TAMPERSLOT certificate (13's E1 bin falsely removed with copied witnesses) ----
if (tag === 'rho0.005_L4') {
  const TD = new URL('./a4b_npz/TAMPERSLOT/slot/', import.meta.url).pathname;
  const orig = DIR + 'slot/';
  // find removed bins that differ from the original certificate and test ALL their witnesses
  const nsteps = Number(npy(TD + 'nsteps.npy').arr[0]); let found = 0, rejected = 0;
  for (let st = 0; st < nsteps; st++) {
    const remT = npy(TD + `rem${st}.npy`).arr, remO = npy(orig + `rem${st}.npy`).arr;
    const setO = new Set(); for (let i = 0; i < remO.length / 3; i++) setO.add(`${remO[3 * i]},${remO[3 * i + 1]},${remO[3 * i + 2]}`);
    const a = npy(TD + `a${st}.npy`).str, b = npy(TD + `b${st}.npy`).str;
    const wa = npy(TD + `wa${st}.npy`).arr, wl = npy(TD + `wl${st}.npy`).arr, wk = npy(TD + `wk${st}.npy`).arr;
    for (let i = 0; i < remT.length / 3; i++) {
      const key = `${remT[3 * i]},${remT[3 * i + 1]},${remT[3 * i + 2]}`; if (setO.has(key)) continue;
      found++;
      const binA = nodeCell(0, [remT[3 * i], remT[3 * i + 1], remT[3 * i + 2]], RES[a]); let allOK = true;
      for (let j = 0; j < wa.length; j++) if (Number(wa[j]) === i) { const nodeB = nodeCell(Number(wl[j]), [wk[3 * j], wk[3 * j + 1], wk[3 * j + 2]], RES[b]); if (!overlapSub(binA, { raw: nodeB })) { allOK = false; break; } }
      if (!allOK) rejected++;
    }
  }
  rep.negctl_tamperslot = { tampered_bins: found, rejected };
  check('NEGCTL: TAMPERSLOT certificate rejected (a falsely removed bin has an unverifiable witness)', found > 0 && rejected === found, JSON.stringify(rep.negctl_tamperslot));
}
// ---------------- stage 2 (capacity) own check ----------------
{
  const K4 = keptCells.filter((c) => (c[0] + c[1]) * 2n > 10n * SU && (c[2] + c[3]) * 20n > 54n * SU);
  let xmin = null, xmax = null, ymin = null, ymax = null;
  for (const c of K4) { if (xmin === null || c[0] < xmin) xmin = c[0]; if (xmax === null || c[1] > xmax) xmax = c[1]; if (ymin === null || c[2] < ymin) ymin = c[2]; if (ymax === null || c[3] > ymax) ymax = c[3]; }
  const dx = xmax - xmin, dy = ymax - ymin; const ok = dx * dx + dy * dy < SU * SU;
  rep.stage2 = { cells4: K4.length, diam: Math.sqrt(Number(dx * dx + dy * dy)) / 65536 };
  check('stage2: 4-region centre bounding box diameter < 1 (exact integers)', ok, JSON.stringify(rep.stage2));
}
// ---------------- stage 5 spot-check: STRUT (4 and 13) and SHELF (2) on ALL final bins, own angle-free formulas -------
{
  const fin = { '2': npy(DIR + 'slot/final_2.npy').arr, '4': npy(DIR + 'slot/final_4.npy').arr, '13': npy(DIR + 'slot/final_13.npy').arr };
  const HALFI = iv(HALF, HALF), ONEI = iv(ONE, ONE);
  const iabsHi = (a) => (a.hi > -a.lo ? a.hi : -a.lo);
  const cosPi4Up = ivq(70711n, 100000n).hi; // > cos(pi/4) = 0.7071067...
  function strutOK(S, H, Kq, bin, pK, pH, depth, stats) {
    stats.n++;
    const [x0, x1, y0, y1, t0, t1] = bin;
    const x = iv(x0 << (FP - 16n), x1 << (FP - 16n)), y = iv(y0 << (FP - 16n), y1 << (FP - 16n));
    const { c: ct, s: st } = trigIv(t0 << (FP - 16n), t1 << (FP - 16n));
    const Hb = coreFromParams(COREBOX[H], [0n, 0n, 0n, 0n, pH[0], pH[1]]);
    const Kb = coreFromParams(COREBOX[Kq], pK);
    const Px = iadd(Kb.x, ihalf(ineg(iadd(Kb.c, Kb.s)))), Py = iadd(Kb.y, ihalf(isub(Kb.c, Kb.s)));
    const beta = iadd(imul(ineg(st), isub(Px, x)), imul(ct, isub(Py, y)));
    const cphiS = iadd(imul(ineg(st), Hb.c), imul(ct, Hb.s)), sphiS = iadd(imul(ct, Hb.c), imul(st, Hb.s));
    const mu = HALF - iabsHi(beta); // lower bound of 1/2 - |beta|
    const lhs = iabsHi(sphiS);       // upper bound of |sin phi|
    const rhsLo = (mu > 0n ? (mu * (ONE + cphiS.lo)) >> FP : -1n);
    const good = cphiS.lo > cosPi4Up && mu > 0n && lhs <= rhsLo;
    if (good) { const sl = Number(mu - (lhs << FP) / (ONE + cphiS.lo)) / 2 ** 60; if (stats.minSlack === null || sl < stats.minSlack) stats.minSlack = sl; return true; }
    if (depth >= 14 || stats.n > 2000000) return false;
    // split widest among bin (2^-16 units -> 2^-FP) and core params
    const wb = [x1 - x0, y1 - y0, t1 - t0].map((w) => w << (FP - 16n)); const wk = [pK[1] - pK[0], pK[3] - pK[2], pK[5] - pK[4]]; const wh = [pH[1] - pH[0]];
    const all = [...wb, ...wk, ...wh]; let m = 0; all.forEach((w, i) => { if (w > all[m]) m = i; });
    if (m < 3) { const lo = bin[2 * m], hi = bin[2 * m + 1]; if (hi - lo < 2n) return false; const mid = (lo + hi) >> 1n; const b1 = bin.slice(), b2 = bin.slice(); b1[2 * m + 1] = mid; b2[2 * m] = mid; return strutOK(S, H, Kq, b1, pK, pH, depth + 1, stats) && strutOK(S, H, Kq, b2, pK, pH, depth + 1, stats); }
    if (m < 6) { const d = m - 3; const mid = (pK[2 * d] + pK[2 * d + 1]) >> 1n; const q1 = pK.slice(), q2 = pK.slice(); q1[2 * d + 1] = mid; q2[2 * d] = mid; return strutOK(S, H, Kq, bin, q1, pH, depth + 1, stats) && strutOK(S, H, Kq, bin, q2, pH, depth + 1, stats); }
    const mid = (pH[0] + pH[1]) >> 1n; return strutOK(S, H, Kq, bin, pK, [pH[0], mid], depth + 1, stats) && strutOK(S, H, Kq, bin, pK, [mid, pH[1]], depth + 1, stats);
  }
  const R0 = [-rhoI.hi, rhoI.hi];
  rep.stage5 = {};
  for (const [S, H, Kq] of [['4', 8, 16], ['13', 3, 12]]) {
    const A = fin[S]; const nb = A.length / 3; let bad = 0; const stats = { n: 0, minSlack: null };
    for (let b = 0; b < nb; b++) {
      const bin = nodeCell(0, [A[3 * b], A[3 * b + 1], A[3 * b + 2]], RES[S]);
      if (!strutOK(S, H, Kq, bin, [...R0, ...R0, ...R0], R0, 0, stats)) bad++;
    }
    // case-B prerequisites (core only): |f| <= 1/2, h >= 1/2
    const Hb = COREBOX[H], Kb = COREBOX[Kq];
    const Px = iadd(Kb.x, ihalf(ineg(iadd(Kb.c, Kb.s)))), Py = iadd(Kb.y, ihalf(isub(Kb.c, Kb.s)));
    const f = iadd(imul(Hb.c, isub(Px, Hb.x)), imul(Hb.s, isub(Py, Hb.y))), h = iadd(imul(Hb.s, isub(Px, Hb.x)), imul(ineg(Hb.c), isub(Py, Hb.y)));
    const caseB = iabsHi(f) <= HALF && h.lo >= HALF;
    rep.stage5[`STRUT_${S}`] = { bins: nb, failing: bad, nodes: stats.n, min_slack_lower: stats.minSlack, caseB_f: [Number(f.lo) / 2 ** 60, Number(f.hi) / 2 ** 60], caseB_h_lo: Number(h.lo) / 2 ** 60 };
    check(`stage5 STRUT slider ${S}: tan(|phi|/2) <= 1/2-|beta| and |phi|<pi/4 on all ${nb} final bins (own interval check)`, bad === 0, JSON.stringify(rep.stage5[`STRUT_${S}`]));
    check(`stage5 STRUT slider ${S}: case-B prerequisites |f|<=1/2, h>=1/2 over the core rho-box`, caseB);
  }
  { // SHELF on bins of 2
    const A = fin['2']; const nb = A.length / 3; let bad = 0; let minM = null;
    const C6 = COREBOX[6]; const xm = iadd(C6.x, ihalf(C6.s));
    for (let b = 0; b < nb; b++) {
      const [x0, x1, , , t0, t1] = nodeCell(0, [A[3 * b], A[3 * b + 1], A[3 * b + 2]], RES['2']);
      const x2 = iv(x0 << (FP - 16n), x1 << (FP - 16n)); const { c, s: sn } = trigIv(t0 << (FP - 16n), t1 << (FP - 16n));
      const absS = iabsHi(sn); const rhs = (c.lo - absS) >> 1n; const lhs = iabsHi(isub(xm, x2));
      const tt = (t0 > -t1 ? t0 : -t1); // not needed; |t| < pi/4 via cos > sin
      const ok = c.lo > absS && lhs <= rhs; if (!ok) bad++; const mg = Number(rhs - lhs) / 2 ** 60; if (minM === null || mg < minM) minM = mg;
    }
    rep.stage5.SHELF_2 = { bins: nb, failing: bad, min_margin_lower: minM };
    check(`stage5 SHELF: |x(M6)-x2| <= (cos phi2-|sin phi2|)/2 on all ${nb} final bins of 2`, bad === 0, JSON.stringify(rep.stage5.SHELF_2));
  }
  console.log('stage2/5', JSON.stringify({ stage2: rep.stage2, stage5: rep.stage5 }), el());
}
rep.nChecks = nChecks; rep.nFail = nFail; rep.fails = fails.slice(0, 50); rep.time = el();
fs.writeFileSync(new URL(`./out/slotcheck_${tag}.json`, import.meta.url), JSON.stringify(rep, (k, v) => (typeof v === 'bigint' ? v.toString() : v), 1));
console.log(`slotcheck ${tag}: ${nChecks} checks, ${nFail} failures, ${el()}`);
process.exit(nFail ? 1 : 0);
