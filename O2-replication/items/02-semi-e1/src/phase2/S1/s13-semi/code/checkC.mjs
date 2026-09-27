// p2-s13-semi CHECKER C (JavaScript / Node.js, BigInt only). Third, independent implementation in another language.
//
// Independent of the producer and of checkers A and B: no Python, no python-flint, no shared code.
//   * own reader of the certificate files (.npz = ZIP (incl. ZIP64 extra fields) of .npy arrays, inflated with zlib);
//   * own E1 loader: e1_exact.json (P_t, isolating interval of t0, K-coordinates of the squares); exact sign change of
//     P_t at the interval ends, sign-definite interval enclosure of P_t' on the interval, U from (t+1)(t+5)/(1+2t-t^2)
//     intersected with the certified U interval after an exact sign change of P_L;
//   * own dyadic interval arithmetic (scale 2^-160, outward rounding), own Taylor enclosures of cos/sin;
//   * own hard-coded chart B' (35 fixed rows + 6 multi-line pairs) and branch enumeration; systems.json is validated as a
//     bijective cover of the own branches (row sets), independent of any branch numbering;
//   * rows in vertex form; values/gradients at the node centre and Hessian bounds over B(r) by own forward interval
//     automatic differentiation (second order);
//   * replay of the node lemma in exact BigInt rational arithmetic; tiling by containment, pairwise disjoint interiors
//     and exact volume.
// HARD-CODED: pose P13 = (0:t, 3:t, 8:t, 7:t); profile D03: D = RH = 3/100 (default) or D05: D = RH = 1/20 (switch
// --profile D05); cuts +-9/1000; HINF = 21/20; grids 2^-48 (lambda) and 2^-40 (beta); TIGHT3 / ALT rows.
// Usage:
//   node checkC.mjs leaves  <run dir> <DL>                 fixed side, central box excluded
//   node checkC.mjs level   <run dir> <G> <delta_k>        growth level, all 81 level-1 boxes
//   node checkC.mjs central <shard base> <DL> <fibre target>
//   node checkC.mjs nodes   <run dir> <DL>                 explicit boxes (negative controls), no tiling
//   node checkC.mjs inventory                              derive the E1 contact inventory, compare with the chart
// Exit code 0 iff everything verifies.
import fs from 'fs';
import path from 'path';
import zlib from 'zlib';
import { fileURLToPath } from 'url';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const t0cpu = process.cpuUsage();
function cpuS() { const u = process.cpuUsage(t0cpu); return (u.user + u.system) / 1e6; }
function fail(msg) { console.log('CHECK-C REJECT: ' + msg); process.exit(1); }
function assert(c, msg) { if (!c) throw new Error(msg); }

// ------------------------------------------------------------------ rationals ------------------------------------
function babs(a) { return a < 0n ? -a : a; }
function gcd(a, b) { a = babs(a); b = babs(b); while (b) { const t = a % b; a = b; b = t; } return a; }
function floorDiv(a, b) { // b > 0
  assert(b > 0n, 'floorDiv');
  const q = a / b;
  return (a % b !== 0n && a < 0n) ? q - 1n : q;
}
function ceilDiv(a, b) { return -floorDiv(-a, b); }
class Q {
  constructor(n, d = 1n) {
    assert(d !== 0n, 'zero denominator');
    if (d < 0n) { n = -n; d = -d; }
    const g = gcd(n, d) || 1n;
    this.n = n / g; this.d = d / g;
  }
  static parse(s) {
    s = String(s).trim();
    const k = s.indexOf('/');
    if (k < 0) return new Q(BigInt(s), 1n);
    return new Q(BigInt(s.slice(0, k)), BigInt(s.slice(k + 1)));
  }
  add(o) { return new Q(this.n * o.d + o.n * this.d, this.d * o.d); }
  sub(o) { return new Q(this.n * o.d - o.n * this.d, this.d * o.d); }
  mul(o) { return new Q(this.n * o.n, this.d * o.d); }
  div(o) { return new Q(this.n * o.d, this.d * o.n); }
  neg() { return new Q(-this.n, this.d); }
  sign() { return this.n > 0n ? 1 : (this.n < 0n ? -1 : 0); }
  cmp(o) { return this.sub(o).sign(); }
  abs() { return new Q(babs(this.n), this.d); }
  eq(o) { return this.n === o.n && this.d === o.d; }
  toString() { return this.d === 1n ? String(this.n) : this.n + '/' + this.d; }
  toNumber() { return Number(this.n) / Number(this.d); }
}
const Q0 = new Q(0n), Q1 = new Q(1n);

// ------------------------------------------------------------------ dyadic intervals -----------------------------
const PREC = 160n;
const ONE = 1n << PREC;
function shrFloor(a) { return a >> PREC; }                 // BigInt >> is floor for negative numbers
function shrCeil(a) { return -((-a) >> PREC); }
class I {
  constructor(lo, hi) { assert(lo <= hi, 'interval order'); this.lo = lo; this.hi = hi; }
  static q(q) { return new I(floorDiv(q.n * ONE, q.d), ceilDiv(q.n * ONE, q.d)); }
  static int(k) { return new I(BigInt(k) * ONE, BigInt(k) * ONE); }
  static pm(q) { const u = ceilDiv(babs(q.n) * ONE, q.d); return new I(-u, u); }
  add(o) { return new I(this.lo + o.lo, this.hi + o.hi); }
  sub(o) { return new I(this.lo - o.hi, this.hi - o.lo); }
  neg() { return new I(-this.hi, -this.lo); }
  mul(o) {
    const a = this.lo * o.lo, b = this.lo * o.hi, c = this.hi * o.lo, d = this.hi * o.hi;
    let mn = a, mx = a;
    for (const x of [b, c, d]) { if (x < mn) mn = x; if (x > mx) mx = x; }
    return new I(shrFloor(mn), shrCeil(mx));
  }
  hull(o) { return new I(this.lo < o.lo ? this.lo : o.lo, this.hi > o.hi ? this.hi : o.hi); }
  absUp() { const a = babs(this.lo), b = babs(this.hi); return a > b ? a : b; }
  contains0() { return this.lo <= 0n && this.hi >= 0n; }
  width() { return this.hi - this.lo; }
}
const IZERO = new I(0n, 0n);

// interval Horner of a polynomial with interval coefficients (ascending) at an interval point
function hornerI(coefAsc, t) {
  let r = IZERO;
  for (let k = coefAsc.length - 1; k >= 0; k--) r = r.mul(t).add(coefAsc[k]);
  return r;
}
// exact value of a polynomial (ascending rational coefficients) at a rational point
function polyQ(coefAsc, t) {
  let r = Q0;
  for (let k = coefAsc.length - 1; k >= 0; k--) r = r.mul(t).add(coefAsc[k]);
  return r;
}

// ------------------------------------------------------------------ E1 ---------------------------------------------
const E1 = JSON.parse(fs.readFileSync(path.join(HERE, 'e1_exact.json'), 'utf8'));
const PT = E1.P_t_desc.map(Q.parse).reverse();            // ascending
const [TA, TB] = E1.t0_isolating_interval.map(Q.parse);
assert(TA.cmp(new Q(3n, 8n)) > 0 && TB.cmp(new Q(1n, 2n)) <= 0 && TA.cmp(TB) < 0, 't0 interval');
assert(polyQ(PT, TA).sign() * polyQ(PT, TB).sign() < 0, 'no sign change of P_t on the t0 interval');
const TI = new I(floorDiv(TA.n * ONE, TA.d), ceilDiv(TB.n * ONE, TB.d));
{
  const dP = [];
  for (let k = 1; k < PT.length; k++) dP.push(I.q(PT[k].mul(new Q(BigInt(k)))));
  const e = hornerI(dP, TI);
  assert(!e.contains0(), "P_t' not sign-definite on the t0 interval");
}
function kval(coefs) { return hornerI(coefs.map(c => I.q(Q.parse(c))), TI); }
const SQ = {};
for (const s of E1.squares) SQ[s.i] = { x: kval(s.x), y: kval(s.y), c: kval(s.cos), s: kval(s.sin) };
let UI;
{
  const one = I.int(1), five = I.int(5), two = I.int(2);
  const num = TI.add(one).mul(TI.add(five));
  const den = one.add(two.mul(TI)).sub(TI.mul(TI));
  assert(den.lo > 0n && num.lo > 0n, 'U formula signs');
  UI = new I(floorDiv(num.lo * ONE, den.hi), ceilDiv(num.hi * ONE, den.lo));
  const PL = E1.P_L_desc.map(Q.parse).reverse();
  const [UA, UB] = E1.U_isolating_interval.map(Q.parse);
  assert(polyQ(PL, UA).sign() * polyQ(PL, UB).sign() < 0, 'no sign change of P_L on the U interval');
  const uA = floorDiv(UA.n * ONE, UA.d), uB = ceilDiv(UB.n * ONE, UB.d);
  assert(UI.lo <= uB && UI.hi >= uA, 'U enclosure inconsistent with the U isolating interval');
  UI = new I(UI.lo > uA ? UI.lo : uA, UI.hi < uB ? UI.hi : uB);
  assert(UI.width() < (ONE >> 100n), 'U enclosure too wide');
}

// ------------------------------------------------------------------ chart B' (hard-coded) --------------------------
const CORE = [0, 1, 3, 5, 6, 7, 8, 10, 11, 12, 14, 15, 16];
const VARS = [];
for (const i of CORE) for (const c of 'xyt') VARS.push(i + ':' + c);
const VI = new Map(VARS.map((v, k) => [v, k]));
const POSE = ['0:t', '3:t', '8:t', '7:t'];
const PID = POSE.map(v => VI.get(v));
const FIB = [...Array(39).keys()].filter(k => !PID.includes(k));
const FIXED_WALLS = [
  'wall:1:0:y<=L', 'wall:1:1:x>=0', 'wall:1:1:y<=L', 'wall:1:2:x>=0', 'wall:5:3:x<=L', 'wall:6:1:x>=0', 'wall:6:2:x>=0',
  'wall:10:0:y<=L', 'wall:10:1:y<=L', 'wall:11:0:x<=L', 'wall:11:2:y>=0', 'wall:11:3:y>=0', 'wall:11:3:x<=L',
  'wall:12:2:y>=0', 'wall:12:3:y>=0', 'wall:14:0:x<=L', 'wall:14:0:y<=L', 'wall:14:1:y<=L', 'wall:14:3:x<=L',
  'wall:15:1:x>=0', 'wall:15:2:x>=0', 'wall:16:0:x<=L', 'wall:16:3:x<=L'];
const FIXED_OTHER = ['strut:8:3:16:1', 'strut:3:3:12:1', 'shelfmid:6'];
const FIXED_PAIRS = ['pair:0:1:10:3', 'pair:0:0:14:2', 'pair:7:1:1:3', 'pair:3:2:6:0', 'pair:3:1:15:3', 'pair:16:1:5:2',
  'pair:8:1:7:3', 'pair:7:0:10:2', 'pair:7:2:15:0'];
const MULTI = [
  [['pair:0:3:5:0', 'pair:0:3:5:1'], ['pair:5:1:0:2', 'pair:5:1:0:3']],
  [['pair:0:2:8:0', 'pair:0:2:8:3'], ['pair:8:0:0:1', 'pair:8:0:0:2']],
  [['pair:3:0:8:1', 'pair:3:0:8:2'], ['pair:8:2:3:0', 'pair:8:2:3:3']],
  [['pair:11:2:12:0', 'pair:11:2:12:3'], ['pair:12:0:11:1', 'pair:12:0:11:2']],
  [['pair:11:1:16:2', 'pair:11:1:16:3'], ['pair:16:3:11:0', 'pair:16:3:11:1']],
  [['pair:12:0:16:1', 'pair:12:0:16:2'], ['pair:12:1:16:2', 'pair:12:1:16:3'],
   ['pair:16:2:12:0', 'pair:16:2:12:3'], ['pair:16:3:12:0', 'pair:16:3:12:1']]];
const FIXED = [...FIXED_WALLS, ...FIXED_OTHER, ...FIXED_PAIRS];
assert(FIXED.length === 35, 'fixed rows');
const TIGHT3 = ['pair:3:2:6:0', 'pair:3:1:15:3', 'pair:8:1:7:3'];
const ALT = {
  '6:0:3': [0, 1, 2, 3].map(k => 'pair:6:0:3:' + k),
  '15:0:3': [0, 1, 2, 3].map(k => 'pair:15:0:3:' + k),
  '7:3:8': [0, 1, 2, 3].map(k => 'pair:7:3:8:' + k)};
const BRANCHES = [];
(function enumerate(k, acc) {
  if (k === MULTI.length) { BRANCHES.push([...FIXED, ...acc]); return; }
  for (const opt of MULTI[k]) enumerate(k + 1, [...acc, ...opt]);
})(0, []);
assert(BRANCHES.length === 128 && BRANCHES.every(b => b.length === 47), 'branches');

// ------------------------------------------------------------------ profiles ---------------------------------------
const PROFILES = { D03: [new Q(3n, 100n), new Q(3n, 100n)], D05: [new Q(1n, 20n), new Q(1n, 20n)] };
let argv = process.argv.slice(2);
let PROFILE = 'D03';
{ const k = argv.indexOf('--profile'); if (k >= 0) { PROFILE = argv[k + 1]; argv.splice(k, 2); } }
assert(PROFILES[PROFILE], 'unknown profile');
const [D, RH] = PROFILES[PROFILE];
const HC = new Q(9n, 1000n);
const HINF = new Q(21n, 20n);
const LDEN = 1n << 48n, BDEN = 1n << 40n;

// ------------------------------------------------------------------ interval AD (2nd order) ------------------------
function hk(a, b) { return a <= b ? a * 64 + b : b * 64 + a; }
class AD {
  constructor(v, g, h) { this.v = v; this.g = g || new Map(); this.h = h === undefined ? null : h; }
  static c(iv, second) { return new AD(iv, new Map(), second ? new Map() : null); }
  add(o) {
    if (!(o instanceof AD)) o = AD.c(o, this.h !== null);
    const g = new Map(this.g);
    for (const [k, x] of o.g) g.set(k, g.has(k) ? g.get(k).add(x) : x);
    let h = null;
    if (this.h !== null) { h = new Map(this.h); for (const [k, x] of o.h) h.set(k, h.has(k) ? h.get(k).add(x) : x); }
    return new AD(this.v.add(o.v), g, h);
  }
  neg() {
    const g = new Map(); for (const [k, x] of this.g) g.set(k, x.neg());
    let h = null; if (this.h !== null) { h = new Map(); for (const [k, x] of this.h) h.set(k, x.neg()); }
    return new AD(this.v.neg(), g, h);
  }
  sub(o) { if (!(o instanceof AD)) o = AD.c(o, this.h !== null); return this.add(o.neg()); }
  scale(iv) {
    const g = new Map(); for (const [k, x] of this.g) g.set(k, x.mul(iv));
    let h = null; if (this.h !== null) { h = new Map(); for (const [k, x] of this.h) h.set(k, x.mul(iv)); }
    return new AD(this.v.mul(iv), g, h);
  }
  mul(o) {
    if (!(o instanceof AD)) return this.scale(o);
    const g = new Map();
    for (const [k, x] of this.g) g.set(k, x.mul(o.v));
    for (const [k, x] of o.g) g.set(k, g.has(k) ? g.get(k).add(this.v.mul(x)) : this.v.mul(x));
    let h = null;
    if (this.h !== null) {
      h = new Map();
      for (const [k, x] of this.h) h.set(k, x.mul(o.v));
      for (const [k, x] of o.h) h.set(k, h.has(k) ? h.get(k).add(this.v.mul(x)) : this.v.mul(x));
      // cross terms f_a g_b + f_b g_a stored once per unordered pair; diagonal 2 f_a g_a
      for (const [a, xa] of this.g) for (const [b, yb] of o.g) {
        const key = hk(a, b);
        const t = a === b ? xa.mul(yb).mul(I.int(2)) : xa.mul(yb);
        h.set(key, h.has(key) ? h.get(key).add(t) : t);
      }
    }
    return new AD(this.v.mul(o.v), g, h);
  }
}

// cos, sin enclosures of an interval phi with |phi| <= 1/10 (Taylor to degree 29 plus remainder |phi|^30)
function cosSin(phiI) {
  const r = phiI.absUp();
  assert(r <= ONE / 10n + 1n, 'angle too large for the Taylor enclosure');
  let c = IZERO, s = IZERO, term = I.int(1);
  for (let k = 0; k <= 29; k++) {
    if (k > 0) term = term.mul(phiI).mul(I.q(new Q(1n, BigInt(k))));
    if (k % 2 === 0) c = ((k / 2) % 2 === 0) ? c.add(term) : c.sub(term);
    else s = (((k - 1) / 2) % 2 === 0) ? s.add(term) : s.sub(term);
  }
  // remainder: |phi|^30/30! <= |phi|^30 ; bound |phi|^30 by (r/ONE)^30 rounded up
  let rem = ONE;
  for (let k = 0; k < 30; k++) rem = shrCeil(rem * r);
  rem += 1n;
  return [new I(c.lo - rem, c.hi + rem), new I(s.lo - rem, s.hi + rem)];
}

// poses as AD: point mode (fibre 0, pose angle deviation phi rational) or box mode (B(RH) around E1)
function poseAD(i, phi, box) {
  const e = SQ[i];
  let X, Y, C, S;
  const second = !!box;
  if (box) {
    const r = RH;
    const cr = new I(floorDiv((r.d * r.d * 2n - r.n * r.n) * ONE, 2n * r.d * r.d), ONE);   // cos phi in [1 - r^2/2, 1]
    const sr = I.pm(r);                                                                    // sin phi in [-r, r]
    C = e.c.mul(cr).sub(e.s.mul(sr));
    S = e.s.mul(cr).add(e.c.mul(sr));
    X = e.x.add(I.pm(r)); Y = e.y.add(I.pm(r));
  } else if (phi && phi.sign() !== 0) {
    const [cp, sp] = cosSin(I.q(phi));
    C = e.c.mul(cp).sub(e.s.mul(sp));
    S = e.s.mul(cp).add(e.c.mul(sp));
    X = e.x; Y = e.y;
  } else { C = e.c; S = e.s; X = e.x; Y = e.y; }
  const ix = VI.get(i + ':x'), iy = VI.get(i + ':y'), it = VI.get(i + ':t');
  const one = I.int(1);
  const ad = (v, g, h) => new AD(v, new Map(g), second ? new Map(h) : null);
  return {
    X: ad(X, [[ix, one]], []), Y: ad(Y, [[iy, one]], []),
    C: ad(C, [[it, S.neg()]], [[hk(it, it), C.neg()]]), S: ad(S, [[it, C]], [[hk(it, it), S.neg()]])};
}
const EPS = [[1, 1], [-1, 1], [-1, -1], [1, -1]];
const HALF = I.q(new Q(1n, 2n));
function vertexAD(P, k) {
  const [e1, e2] = EPS[k];
  const px = P.X.add(P.C.scale(I.int(e1)).sub(P.S.scale(I.int(e2))).scale(HALF));
  const py = P.Y.add(P.S.scale(I.int(e1)).add(P.C.scale(I.int(e2))).scale(HALF));
  return [px, py];
}
function rowAD(rid, poses) {
  const f = rid.split(':');
  if (f[0] === 'wall') {
    const i = +f[1], k = +f[2], w = f[3];
    const [px, py] = vertexAD(poses[i], k);
    if (w === 'x>=0') return [px, 0];
    if (w === 'y>=0') return [py, 0];
    if (w === 'x<=L') return [px.neg().add(UI), 1];
    if (w === 'y<=L') return [py.neg().add(UI), 1];
    throw new Error('wall ' + rid);
  }
  if (f[0] === 'pair' || f[0] === 'strut') {
    const o = +f[1], m = +f[2], q = +f[3], k = +f[4];
    const Po = poses[o], Pq = poses[q];
    const nx = [Po.C, Po.S.neg(), Po.C.neg(), Po.S][m];
    const ny = [Po.S, Po.C, Po.S.neg(), Po.C.neg()][m];
    const [px, py] = vertexAD(Pq, k);
    const off = f[0] === 'pair' ? HALF : I.q(new Q(3n, 2n));
    return [nx.mul(px.sub(Po.X)).add(ny.mul(py.sub(Po.Y))).sub(off), 0];
  }
  if (rid === 'shelfmid:6') { const P = poses[6]; return [P.Y.sub(P.C.scale(HALF)).sub(I.int(1)), 0]; }
  throw new Error('row ' + rid);
}

// Hessian weights over B(RH): diag -> upper bound of the positive part, off-diag -> |.| bound; inflated by HINF
const HCACHE = new Map();
let BOXPOSES = null;
function hessW(rid) {
  if (HCACHE.has(rid)) return HCACHE.get(rid);
  if (!BOXPOSES) { BOXPOSES = {}; for (const i of CORE) BOXPOSES[i] = poseAD(i, null, true); }
  const [r] = rowAD(rid, BOXPOSES);
  const W = new Map();
  for (const [key, x] of r.h) {
    const a = Math.floor(key / 64), b = key % 64;
    let v = a === b ? (x.hi > 0n ? x.hi : 0n) : x.absUp();
    if (v === 0n) continue;
    v = ceilDiv(v * HINF.n, HINF.d);
    W.set(key, v);
  }
  HCACHE.set(rid, W);
  return W;
}

// ------------------------------------------------------------------ systems.json validation ------------------------
function loadSystems() {
  const S = JSON.parse(fs.readFileSync(path.join(HERE, '..', 'data', 'systems.json'), 'utf8'));
  assert(JSON.stringify(S.var) === JSON.stringify(VARS), 'variable order differs from the own chart');
  assert(S.systems.length === 128, 'number of systems');
  const key = rows => [...rows].sort().join('|');
  const own = { cls: new Set(BRANCHES.map(key)) };
  for (const a of Object.keys(ALT)) own[a] = new Set(BRANCHES.map(b => key([...b.filter(r => !TIGHT3.includes(r)), ...ALT[a]])));
  const seen = { cls: new Set(), '6:0:3': new Set(), '15:0:3': new Set(), '7:3:8': new Set() };
  S.systems.forEach((s, si) => {
    assert(s.si === si, 'system index');
    const kind = s.kind === 'cls' ? 'cls' : s.alt;
    assert((s.kind === 'cls') || (s.kind === 'alt' && ALT[s.alt]), 'system kind');
    assert(s.aligned.length >= 1 && s.aligned.length === s.members.length, 'members');
    const m = s.aligned[0].length;
    for (const al of s.aligned) {
      assert(al.length === m, 'aligned length');
      assert(new Set(al).size === m, 'repeated row in a member');
      const k = key(al);
      assert(own[kind].has(k), 'member row set is not an own (relaxed) branch');
      assert(!seen[kind].has(k), 'branch covered twice');
      seen[kind].add(k);
    }
  });
  for (const k of Object.keys(seen)) assert(seen[k].size === 128, 'branches not covered for ' + k);
  return S.systems;
}

// ------------------------------------------------------------------ npz reader -------------------------------------
function readNpz(fn) {
  const buf = fs.readFileSync(fn);
  let eocd = -1;
  for (let p = buf.length - 22; p >= Math.max(0, buf.length - 70000); p--) if (buf.readUInt32LE(p) === 0x06054b50) { eocd = p; break; }
  assert(eocd >= 0, 'zip: no end of central directory');
  let n = buf.readUInt16LE(eocd + 10), cdOff = buf.readUInt32LE(eocd + 16);
  if (cdOff === 0xffffffff || n === 0xffff) {      // ZIP64 end of central directory locator
    const loc = eocd - 20;
    assert(buf.readUInt32LE(loc) === 0x07064b50, 'zip64 locator');
    const z64 = Number(buf.readBigUInt64LE(loc + 8));
    assert(buf.readUInt32LE(z64) === 0x06064b50, 'zip64 eocd');
    n = Number(buf.readBigUInt64LE(z64 + 32)); cdOff = Number(buf.readBigUInt64LE(z64 + 48));
  }
  const out = {};
  let p = cdOff;
  for (let e = 0; e < n; e++) {
    assert(buf.readUInt32LE(p) === 0x02014b50, 'zip: central header');
    const method = buf.readUInt16LE(p + 10);
    let csize = buf.readUInt32LE(p + 20), usize = buf.readUInt32LE(p + 24);
    const fl = buf.readUInt16LE(p + 28), xl = buf.readUInt16LE(p + 30), cl = buf.readUInt16LE(p + 32);
    let lho = buf.readUInt32LE(p + 42);
    const name = buf.toString('utf8', p + 46, p + 46 + fl);
    let x = p + 46 + fl;
    const xend = x + xl;
    while (x < xend) {
      const id = buf.readUInt16LE(x), sz = buf.readUInt16LE(x + 2);
      if (id === 0x0001) {
        let q = x + 4;
        if (usize === 0xffffffff) { usize = Number(buf.readBigUInt64LE(q)); q += 8; }
        if (csize === 0xffffffff) { csize = Number(buf.readBigUInt64LE(q)); q += 8; }
        if (lho === 0xffffffff) { lho = Number(buf.readBigUInt64LE(q)); q += 8; }
      }
      x += 4 + sz;
    }
    p = xend + cl;
    assert(buf.readUInt32LE(lho) === 0x04034b50, 'zip: local header');
    const lfl = buf.readUInt16LE(lho + 26), lxl = buf.readUInt16LE(lho + 28);
    const start = lho + 30 + lfl + lxl;
    const raw = buf.subarray(start, start + csize);
    const data = method === 8 ? zlib.inflateRawSync(raw) : (method === 0 ? raw : null);
    assert(data && data.length === usize, 'zip: bad entry ' + name);
    out[name.replace(/\.npy$/, '')] = parseNpy(data);
  }
  return out;
}
function parseNpy(b) {
  assert(b[0] === 0x93 && b.toString('latin1', 1, 6) === 'NUMPY', 'npy magic');
  const major = b[6];
  const hl = major === 1 ? b.readUInt16LE(8) : b.readUInt32LE(8);
  const h0 = major === 1 ? 10 : 12;
  const header = b.toString('latin1', h0, h0 + hl);
  const descr = /'descr':\s*'([^']+)'/.exec(header)[1];
  assert(/'fortran_order':\s*False/.test(header), 'npy fortran order');
  const shape = /'shape':\s*\(([^)]*)\)/.exec(header)[1].split(',').map(s => s.trim()).filter(s => s).map(Number);
  const cnt = shape.reduce((a, c) => a * c, 1);
  const body = b.subarray(h0 + hl);
  let arr;
  if (descr === '<i8') { const ab = new ArrayBuffer(cnt * 8); new Uint8Array(ab).set(body.subarray(0, cnt * 8)); arr = new BigInt64Array(ab); }
  else if (descr === '|u1') { arr = Uint8Array.from(body.subarray(0, cnt)); }
  else throw new Error('npy dtype ' + descr);
  return { shape, arr };
}
function loadShard(base) {
  const meta = JSON.parse(fs.readFileSync(base + '.json', 'utf8'));
  if (meta.lgrid_log2 !== 48 || meta.bgrid_log2 !== 40 || !Q.parse(meta.hinf).eq(HINF) || !Q.parse(meta.D).eq(D))
    throw new Error('header tamper (grids / Hessian reserve / D)');
  const z = readNpz(base + '.npz');
  assert(z.rec && z.idx && z.num && z.rec.shape[1] === 8, 'npz content');
  return { meta, rec: z.rec.arr, nrec: z.rec.shape[0], idx: z.idx.arr, num: z.num.arr };
}

// ------------------------------------------------------------------ boxes and tiling -------------------------------
function boxOf(p) {
  const parts = p.split('/');
  const t = Number(parts[0]);
  assert(Number.isInteger(t) && t >= 0 && t <= 80 && String(t) === parts[0], 'path ' + p);
  const cuts = [[D.neg(), HC.neg()], [HC.neg(), HC], [HC, D]];
  const lo = [], hi = [];
  let tt = t;
  for (let i = 0; i < 4; i++) { const d = tt % 3; tt = (tt - d) / 3; lo.push(cuts[d][0]); hi.push(cuts[d][1]); }
  for (const s of parts.slice(1)) {
    assert(s.length === 2 && '0123'.includes(s[0]) && '+-'.includes(s[1]), 'path step ' + s);
    const d = +s[0];
    const mid = lo[d].add(hi[d]).mul(new Q(1n, 2n));
    if (s[1] === '-') hi[d] = mid; else lo[d] = mid;
  }
  return [lo, hi];
}
function tiling(boxes, withCentral) {
  for (const [lo, hi] of boxes) for (let d = 0; d < 4; d++)
    assert(lo[d].cmp(D.neg()) >= 0 && lo[d].cmp(hi[d]) < 0 && hi[d].cmp(D) <= 0, 'box outside the domain');
  let vol = Q0;
  for (const [lo, hi] of boxes) { let v = Q1; for (let d = 0; d < 4; d++) v = v.mul(hi[d].sub(lo[d])); vol = vol.add(v); }
  const tot = D.add(D);
  let ref = tot.mul(tot).mul(tot).mul(tot);
  if (!withCentral) { const c = HC.add(HC); ref = ref.sub(c.mul(c).mul(c).mul(c)); }
  assert(vol.eq(ref), 'volume mismatch');
  const all = withCentral ? boxes : [...boxes, [[0, 1, 2, 3].map(() => HC.neg()), [0, 1, 2, 3].map(() => HC)]];
  for (let i = 0; i < all.length; i++) for (let j = i + 1; j < all.length; j++) {
    let ov = true;
    for (let d = 0; d < 4; d++) if (!(all[i][0][d].cmp(all[j][1][d]) < 0 && all[j][0][d].cmp(all[i][1][d]) < 0)) { ov = false; break; }
    assert(!ov, 'overlapping interiors');
  }
  return boxes.length;
}

// ------------------------------------------------------------------ node data and replay --------------------------
function nodeData(p0, systems, DL) {
  const poses = {};
  for (const i of CORE) {
    const k = POSE.indexOf(i + ':t');
    poses[i] = poseAD(i, k >= 0 ? p0[k] : null, false);
  }
  const cache = new Map();
  const enc = rid => {
    if (!cache.has(rid)) { const [r, aL] = rowAD(rid, poses); cache.set(rid, { v: r.v, aL, g: r.g }); }
    return cache.get(rid);
  };
  const dlu = ceilDiv(DL.n * ONE, DL.d);
  return systems.map(s => {
    const m = s.aligned[0].length;
    const g0hi = [], Glo = [], Ghi = [], Hs = [];
    for (let p = 0; p < m; p++) {
      const rows = [...new Set(s.aligned.map(al => al[p]))];
      const es = rows.map(enc);
      const aLs = new Set(es.map(e => e.aL));
      assert(aLs.size === 1, 'side coefficient differs within a position');
      let v = es[0].v;
      for (const e of es.slice(1)) v = v.hull(e.v);
      const keys = new Set();
      for (const e of es) for (const k of e.g.keys()) keys.add(k);
      const lo = new Map(), hi = new Map();
      for (const k of keys) {
        let x = null;
        for (const e of es) { const y = e.g.get(k) || IZERO; x = x === null ? y : x.hull(y); }
        lo.set(k, x.lo); hi.set(k, x.hi);
      }
      const H = new Map();
      for (const r of rows) for (const [key, w] of hessW(r)) if (!H.has(key) || w > H.get(key)) H.set(key, w);
      g0hi.push(v.hi + ([...aLs][0] === 1 ? dlu : 0n));
      Glo.push(lo); Ghi.push(hi); Hs.push(H);
    }
    return { g0hi, Glo, Ghi, Hs, m };
  });
}
function qvals(Hs, beta) {       // q_p(beta) * ONE * BDEN^2 (exact)
  return Hs.map(H => {
    let q = 0n;
    for (const [key, w] of H) {
      const a = Math.floor(key / 64), b = key % 64;
      q += a === b ? w * beta[a] * beta[a] : 2n * w * beta[a] * beta[b];
    }
    return q;
  });
}
function replay(recs, idx, num, dat, beta0) {
  const { g0hi, Glo, Ghi, Hs, m } = dat;
  const sweeps = new Map();
  let closure = null;
  for (const r of recs) {
    const [kind, sw, j, s, off, nnz] = r;
    assert(nnz >= 1, 'empty multiplier');
    const lam = [];
    const seenI = new Set();
    for (let t = off; t < off + nnz; t++) {
      const i = idx[t], L = num[t];
      assert(i < m && L >= 0n && !seenI.has(i), 'bad multiplier');
      seenI.add(i); lam.push([i, L]);
    }
    if (kind === 0) {
      assert(FIB.includes(j) && (s === 1 || s === -1), 'bad target');
      if (!sweeps.has(sw)) sweeps.set(sw, new Map());
      const key = j * 2 + (s === 1 ? 1 : 0);
      assert(!sweeps.get(sw).has(key), 'duplicate target');
      sweeps.get(sw).set(key, [j, s, lam]);
    } else {
      assert(kind === 1 && closure === null, 'bad closure record');
      closure = [sw, lam];
    }
  }
  const nsw = sweeps.size;
  for (let k = 0; k < nsw; k++) assert(sweeps.has(k), 'sweep numbering');
  if (closure) assert(closure[0] === nsw, 'closure must follow the last sweep');
  const Dn = D.n, Dd = D.d;
  const X = LDEN * ONE;
  let beta = beta0.slice();
  let nl = 0;
  const terms = (lam, jS) => {
    let s1 = 0n;
    const elo = new Map(), ehi = new Map();
    for (const [p, L] of lam) {
      s1 += L * g0hi[p];
      for (const [k, v] of Glo[p]) { elo.set(k, (elo.get(k) || 0n) + L * v); ehi.set(k, (ehi.get(k) || 0n) + L * Ghi[p].get(k)); }
    }
    if (jS) { const [j, s] = jS; const d = BigInt(s) * X; elo.set(j, (elo.get(j) || 0n) + d); ehi.set(j, (ehi.get(j) || 0n) + d); }
    let s2 = 0n;
    for (const [k, lo] of elo) { const a = babs(lo), b = babs(ehi.get(k)); s2 += (a > b ? a : b) * beta[k]; }
    return [s1, s2];
  };
  for (let sw = 0; sw < nsw; sw++) {
    const q = qvals(Hs, beta);
    const nb = beta.slice();
    const byJ = new Map();
    for (const [, [j, s, lam]] of sweeps.get(sw)) { if (!byJ.has(j)) byJ.set(j, []); byJ.get(j).push([s, lam]); }
    for (const [j, lst] of byJ) {
      assert(lst.length === 2 && lst[0][0] !== lst[1][0], 'target needs both signs');
      let bNum = null, bDen = 2n * Dn * Dd * X * BDEN * BDEN;
      for (const [s, lam] of lst) {
        nl++;
        const [s1, s2] = terms(lam, [j, s]);
        let s3 = 0n;
        for (const [p, L] of lam) s3 += L * q[p];
        // b = s1/(D X) + s2/(X BDEN) + (D/2) s3/(X BDEN^2) = num / (2 Dn Dd X BDEN^2)
        const num_ = s1 * Dd * 2n * Dd * BDEN * BDEN + s2 * 2n * Dn * Dd * BDEN + s3 * Dn * Dn;
        if (bNum === null || num_ > bNum) bNum = num_;
      }
      if (bNum < 0n) return [true, beta, nl];
      const bn = ceilDiv(bNum * BDEN, bDen);
      if (bn < nb[j]) nb[j] = bn;
    }
    beta = nb;
  }
  if (closure) {
    nl++;
    const q = qvals(Hs, beta);
    const [s1, s2] = terms(closure[1], null);
    let s3 = 0n;
    for (const [p, L] of closure[1]) s3 += L * q[p];
    // v = s1/X + D s2/(X BDEN) + D^2/2 s3/(X BDEN^2) = num / (2 Dd^2 X BDEN^2)
    const num_ = s1 * 2n * Dd * Dd * BDEN * BDEN + s2 * 2n * Dn * Dd * BDEN + s3 * Dn * Dn;
    if (num_ < 0n) return [true, beta, nl];
  }
  return [false, beta, nl];
}
function indexRecords(sh) {        // leaf -> system -> list of records
  const M = new Map();
  const R = sh.rec;
  for (let r = 0; r < sh.nrec; r++) {
    const li = Number(R[8 * r]), si = Number(R[8 * r + 1]);
    if (!M.has(li)) M.set(li, new Map());
    const m = M.get(li);
    if (!m.has(si)) m.set(si, []);
    m.get(si).push([2, 3, 4, 5, 6, 7].map(c => Number(R[8 * r + c])));
  }
  return M;
}
function beta0Of(lo, hi) {
  const b = new Array(39).fill(BDEN);
  PID.forEach((k, i) => { const h = hi[i].sub(lo[i]).mul(new Q(1n, 2n)).div(D); b[k] = ceilDiv(h.n * BDEN, h.d); });
  return b;
}

// ------------------------------------------------------------------ inventory (FLOAT-type cross-check) ------------
function inventory() {
  // derive, from the exact E1 data (tight enclosures), the wall zeros and the E1-tight separating lines of core pairs
  const pos = {};
  for (const i of CORE) pos[i] = poseAD(i, null, false);
  const TOL = ONE >> 100n;
  const isZero = iv => iv.lo >= -TOL && iv.hi <= TOL;
  const walls = [];
  for (const i of CORE) for (let k = 0; k < 4; k++) for (const w of ['x>=0', 'y>=0', 'x<=L', 'y<=L']) {
    const [r] = rowAD('wall:' + i + ':' + k + ':' + w, pos);
    if (isZero(r.v)) walls.push('wall:' + i + ':' + k + ':' + w);
    else assert(r.v.lo > 0n, 'E1 vertex outside the container: ' + i);
  }
  const lines = [];
  for (const o of CORE) for (const q of CORE) if (o !== q) for (let m = 0; m < 4; m++) {
    const vals = [0, 1, 2, 3].map(k => rowAD('pair:' + o + ':' + m + ':' + q + ':' + k, pos)[0].v);
    const zeros = vals.map((v, k) => isZero(v) ? k : -1).filter(k => k >= 0);
    const sep = vals.every(v => isZero(v) || v.lo > 0n);
    if (sep && zeros.length) {
      // contact: some zero vertex of q lies on the closed edge segment of o (tangential |t| <= 1/2)
      const Po = pos[o];
      const tx = [Po.S.neg(), Po.C.neg(), Po.S, Po.C][m], ty = [Po.C, Po.S.neg(), Po.C.neg(), Po.S][m];
      const contact = zeros.some(k => { const [px, py] = vertexAD(pos[q], k); const t = tx.mul(px.sub(Po.X)).add(ty.mul(py.sub(Po.Y))).v; return t.hi <= HALF.lo + TOL && t.lo >= -HALF.hi - TOL; });
      lines.push({ o, m, q, zeros, contact, rows: zeros.map(k => 'pair:' + o + ':' + m + ':' + q + ':' + k) });
    }
  }
  const pairKey = l => Math.min(l.o, l.q) + '-' + Math.max(l.o, l.q);
  const contactPairs = new Set(lines.filter(l => l.contact).map(pairKey));
  const used = lines.filter(l => contactPairs.has(pairKey(l)));
  const byPair = new Map();
  for (const l of used) { const k = pairKey(l); if (!byPair.has(k)) byPair.set(k, []); byPair.get(k).push(l.rows.slice().sort()); }
  const derivedSingle = [], derivedMulti = [];
  for (const [k, ls] of byPair) (ls.length === 1 ? derivedSingle : derivedMulti).push(...(ls.length === 1 ? ls[0] : [k + ':' + ls.map(r => r.join(',')).sort().join(';')]));
  const hardMulti = MULTI.map(opts => {
    const f = opts[0][0].split(':');
    const a = +f[1], b = +f[3];
    return Math.min(a, b) + '-' + Math.max(a, b) + ':' + opts.map(r => r.slice().sort().join(',')).sort().join(';');
  });
  const cmpSets = (a, b) => JSON.stringify([...a].sort()) === JSON.stringify([...b].sort());
  // strut and shelf rows must vanish at E1
  const zeroOther = FIXED_OTHER.every(rid => isZero(rowAD(rid, pos)[0].v));
  const res = {
    wall_zeros: walls.length, walls_match: cmpSets(walls, FIXED_WALLS),
    contact_pairs: contactPairs.size, tight_lines: used.length,
    single_match: cmpSets(derivedSingle, FIXED_PAIRS), multi_match: cmpSets(derivedMulti, hardMulti),
    strut_shelf_zero: zeroOther,
    noncontact_tight_lines: lines.filter(l => !contactPairs.has(pairKey(l))).map(l => l.o + ':' + l.m + '|' + l.q)};
  res.ok = res.walls_match && res.single_match && res.multi_match && res.strut_shelf_zero && res.contact_pairs === 15 && res.tight_lines === 23;
  return res;
}

// ------------------------------------------------------------------ main ------------------------------------------
function main() {
  const mode = argv[0];
  const res = { checker: 'C', mode, profile: PROFILE };
  let ok = true;
  const fails = [];
  if (mode === 'inventory') {
    Object.assign(res, inventory());
    ok = res.ok;
  } else {
    const systems = loadSystems();
    if (mode === 'leaves' || mode === 'level' || mode === 'nodes') {
      const rdir = argv[1];
      const DL = Q.parse(argv[2]);
      const dk = mode === 'level' ? Q.parse(argv[3]) : null;
      const bases = fs.readdirSync(rdir).filter(f => /^shard_\d+\.json$/.test(f)).sort().map(f => path.join(rdir, f.slice(0, -5)));
      const boxes = [];
      let nleaf = 0, nsys = 0, nlam = 0, ninner = 0;
      for (const base of bases) {
        const sh = loadShard(base);
        const recIdx = indexRecords(sh);
        sh.meta.leaves.forEach((lf, li) => {
          let lo, hi;
          if (mode === 'nodes') {
            lo = lf.lo.map(Q.parse); hi = lf.hi.map(Q.parse);
            for (let d = 0; d < 4; d++) assert(lo[d].cmp(D.neg()) >= 0 && lo[d].cmp(hi[d]) <= 0 && hi[d].cmp(D) <= 0, 'box outside domain');
          } else {
            [lo, hi] = boxOf(lf.path);
            if (mode === 'leaves') assert(lf.path.split('/')[0] !== '40', 'central box inside a fixed-side run');
          }
          assert(Q.parse(lf.DL).eq(DL), 'DL tamper');
          boxes.push([lo, hi]);
          const p0 = [0, 1, 2, 3].map(d => lo[d].add(hi[d]).mul(new Q(1n, 2n)));
          const isIn = dk !== null && [0, 1, 2, 3].every(d => lo[d].abs().cmp(dk) < 0 && hi[d].abs().cmp(dk) < 0);
          const dat = nodeData(p0, systems, DL);
          const b0 = beta0Of(lo, hi);
          let leafOk = true;
          const recsL = recIdx.get(li) || new Map();
          for (let si = 0; si < 128; si++) {
            const recs = recsL.get(si);
            if (!recs || !recs.length) { leafOk = false; fails.push([lf.path, si, 'missing']); break; }
            const [closed, beta, nl] = replay(recs, sh.idx, sh.num, dat[si], b0);
            nsys++; nlam += nl;
            if (closed) continue;
            if (isIn) {
              let mx = 0n; for (const k of FIB) if (beta[k] > mx) mx = beta[k];
              // max beta * D < delta_k  <=>  mx * Dn * dk.d < dk.n * Dd * BDEN
              if (mx * D.n * dk.d < dk.n * D.d * BDEN) { ninner++; continue; }
            }
            leafOk = false; fails.push([lf.path, si, 'not closed']); break;
          }
          nleaf += leafOk ? 1 : 0;
        });
        console.log('  shard ' + path.basename(base) + ': leaves ok ' + nleaf + ' fails ' + fails.length + ' cpu ' + cpuS().toFixed(0) + 's');
      }
      const ntile = mode === 'nodes' ? boxes.length : tiling(boxes, mode === 'level');
      ok = fails.length === 0 && nleaf === boxes.length && ntile === boxes.length && nleaf > 0;
      Object.assign(res, { run: rdir, DL: DL.toString(), delta_k: dk ? dk.toString() : null, leaves: boxes.length,
        leaves_ok: nleaf, systems_verified: nsys, inner_systems: ninner, lambdas: nlam, tiling: mode === 'nodes' ? 'skipped' : ntile });
    } else if (mode === 'central') {
      const base = argv[1], DL = Q.parse(argv[2]), target = Q.parse(argv[3]);
      const sh = loadShard(base);
      assert(sh.meta.leaves.length === 1, 'central: one leaf');
      const lf = sh.meta.leaves[0];
      assert(lf.path === 'C' && Q.parse(lf.DL).eq(DL), 'central tamper');
      const lo = lf.lo.map(Q.parse), hi = lf.hi.map(Q.parse);
      for (let d = 0; d < 4; d++) assert(lo[d].eq(HC.neg()) && hi[d].eq(HC), 'central box tamper');
      const dat = nodeData([Q0, Q0, Q0, Q0], systems, DL);
      const b0 = beta0Of(lo, hi);
      const recIdx = indexRecords(sh).get(0) || new Map();
      let worst = Q0, nsys = 0, nlam = 0;
      for (let si = 0; si < 128; si++) {
        const recs = recIdx.get(si) || [];
        const [closed, beta, nl] = replay(recs, sh.idx, sh.num, dat[si], b0);
        nsys++; nlam += nl;
        if (systems[si].kind === 'alt') { if (!closed) fails.push([si, 'alt not closed']); }
        else {
          if (closed) { fails.push([si, 'cls closed although E1 is feasible']); continue; }
          let mx = 0n; for (const k of FIB) if (beta[k] > mx) mx = beta[k];
          const fb = new Q(mx, BDEN).mul(D);
          if (fb.cmp(worst) > 0) worst = fb;
          if (fb.cmp(target) > 0) fails.push([si, 'fibre bound ' + fb.toNumber()]);
        }
      }
      ok = fails.length === 0;
      Object.assign(res, { base, DL: DL.toString(), target: target.toString(), systems: nsys, lambdas: nlam,
        worst_fibre_bound: worst.toString(), worst_float: worst.toNumber() });
    } else throw new Error('mode');
  }
  Object.assign(res, { ok, nfails: fails.length, fails: fails.slice(0, 20), cpu_s: +cpuS().toFixed(1) });
  const name = argv[1] ? path.basename(path.normalize(argv[1])) : 'E1';
  fs.writeFileSync(path.join(HERE, '..', 'logs', 'checkC_' + mode + '_' + name + (PROFILE === 'D03' ? '' : '_' + PROFILE) + '.json'), JSON.stringify(res, null, 1));
  const { fails: _f, ...short } = res;
  console.log('CHECK-C ' + JSON.stringify(short) + ' fails: ' + JSON.stringify(fails.slice(0, 5)));
  process.exit(ok ? 0 : 1);
}
try { main(); } catch (e) { fail(e.message); }
