// p2-s13-semi CHECKER 3 for STRUT-4 certificates in the format of p2-s12a-strut4 (search.py output).
// Third checker, written independently in JavaScript (Node.js, BigInt only); no code shared with s12a's check1.py
// (python-flint arb, support form) or check2.py (arb, vertex form). It implements the leaf tests of
// s12a-strut4/tex/strut4_lemma.tex, Lemma 6 (T0-T3) in VERTEX form with its own interval arithmetic:
//   * own E1 loader (e1_exact.json, SHA-256 checked; exact sign change of P_t on the isolating interval of t0);
//   * dyadic intervals at 2^-160 with outward rounding; cos/sin of the pose angles by EXACT RANGE via monotonicity
//     (all angles lie in (-pi/2, pi/2) or (0, pi/2), checked), endpoints by Taylor series with a rigorous remainder;
//     theta_B = 2 atan(t0) by the alternating series with remainder; pi from rational bounds (38 digits);
//   * tiling: exact volume (BigInt) AND a top-down reconstruction splitting at the FIRST admissible dimension (every
//     node must be either exactly one leaf or split at a midpoint that no leaf straddles; no empty node);
//   * domain constants HARD-CODED (never read from the certificate) and compared with the stored parameters.
// Leaf codes: 1 = T0 (u_B.(a_Q - a_8^E1) < u_min), 2 = T1 (h >= 3/2), 10+j = T2 (Q certainly overlaps obstacle j of
// (8, 16, 5, 0, 12, 3, 11)), 3 = T3 (STRUT hypotheses (i)-(v)). An undecided leaf is bisected (widest weighted
// dimension, depth <= 12); every part must verify with the same code.
// Usage: node check3.mjs <cert.npz> <DOMAIN> [--sample K] [--seed S]     exit 0 iff everything verifies (full mode)
import fs from 'fs';
import path from 'path';
import zlib from 'zlib';
import crypto from 'crypto';
import { fileURLToPath } from 'url';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const t0cpu = process.cpuUsage();
function cpuS() { const u = process.cpuUsage(t0cpu); return (u.user + u.system) / 1e6; }
function assert(c, msg) { if (!c) throw new Error('ASSERT ' + msg); }

// ---------------------------------------------------------------- rationals
function babs(a) { return a < 0n ? -a : a; }
function gcd(a, b) { a = babs(a); b = babs(b); while (b) { const t = a % b; a = b; b = t; } return a; }
function floorDiv(a, b) { assert(b > 0n, 'floorDiv'); const q = a / b; return (a % b !== 0n && a < 0n) ? q - 1n : q; }
function ceilDiv(a, b) { return -floorDiv(-a, b); }
class Q {
  constructor(n, d = 1n) {
    assert(d !== 0n, 'zero denominator');
    if (d < 0n) { n = -n; d = -d; }
    const g = gcd(n, d) || 1n; this.n = n / g; this.d = d / g;
  }
  static parse(s) {
    s = String(s).trim(); const k = s.indexOf('/');
    return k < 0 ? new Q(BigInt(s)) : new Q(BigInt(s.slice(0, k)), BigInt(s.slice(k + 1)));
  }
  add(o) { return new Q(this.n * o.d + o.n * this.d, this.d * o.d); }
  sub(o) { return new Q(this.n * o.d - o.n * this.d, this.d * o.d); }
  mul(o) { return new Q(this.n * o.n, this.d * o.d); }
  sign() { return this.n > 0n ? 1 : (this.n < 0n ? -1 : 0); }
  cmp(o) { return this.sub(o).sign(); }
  toNumber() { return Number(this.n) / Number(this.d); }
}
function polyQ(cAsc, t) { let r = new Q(0n); for (let k = cAsc.length - 1; k >= 0; k--) r = r.mul(t).add(cAsc[k]); return r; }

// ---------------------------------------------------------------- dyadic intervals (value = integer / 2^PREC)
const PREC = 160n, ONE = 1n << PREC;
const shrF = a => a >> PREC;
const shrC = a => -((-a) >> PREC);
class I {
  constructor(lo, hi) { assert(lo <= hi, 'interval order'); this.lo = lo; this.hi = hi; }
  static q(q) { return new I(floorDiv(q.n * ONE, q.d), ceilDiv(q.n * ONE, q.d)); }
  static int(k) { const v = BigInt(k) * ONE; return new I(v, v); }
  add(o) { return new I(this.lo + o.lo, this.hi + o.hi); }
  sub(o) { return new I(this.lo - o.hi, this.hi - o.lo); }
  neg() { return new I(-this.hi, -this.lo); }
  mul(o) {
    const a = this.lo * o.lo, b = this.lo * o.hi, c = this.hi * o.lo, d = this.hi * o.hi;
    let mn = a, mx = a;
    for (const x of [b, c, d]) { if (x < mn) mn = x; if (x > mx) mx = x; }
    return new I(shrF(mn), shrC(mx));
  }
  sqr() {                                  // x^2 >= 0
    const a = this.lo * this.lo, b = this.hi * this.hi;
    if (this.lo <= 0n && this.hi >= 0n) return new I(0n, shrC(a > b ? a : b));
    return new I(shrF(a < b ? a : b), shrC(a > b ? a : b));
  }
  div(o) {                                 // o > 0
    assert(o.lo > 0n, 'division by a non-positive interval');
    const c = [this.lo * ONE, this.hi * ONE];
    const lo = [floorDiv(c[0], o.lo), floorDiv(c[0], o.hi)], hi = [ceilDiv(c[1], o.lo), ceilDiv(c[1], o.hi)];
    return new I(lo[0] < lo[1] ? lo[0] : lo[1], hi[0] > hi[1] ? hi[0] : hi[1]);
  }
  abs() {
    if (this.lo >= 0n) return this;
    if (this.hi <= 0n) return this.neg();
    return new I(0n, -this.lo > this.hi ? -this.lo : this.hi);
  }
  half() { return new I(this.lo >> 1n, -((-this.hi) >> 1n)); }
  hull(o) { return new I(this.lo < o.lo ? this.lo : o.lo, this.hi > o.hi ? this.hi : o.hi); }
  overlaps(o) { return this.lo <= o.hi && o.lo <= this.hi; }
}
const IZ = new I(0n, 0n);
const HALF = I.q(new Q(1n, 2n)), THREEHALF = I.q(new Q(3n, 2n)), IONE = I.int(1);
function hornerI(cAsc, t) { let r = IZ; for (let k = cAsc.length - 1; k >= 0; k--) r = r.mul(t).add(cAsc[k]); return r; }

// Taylor enclosures at a THIN point x (|x| <= 2): partial sums up to degree N-1, remainder <= |x|^N / N!
function cosSinPoint(x, N = 60) {
  const r = (-x.lo > x.hi ? -x.lo : x.hi);
  assert(r <= 2n * ONE, 'cosSinPoint: argument too large');
  let c = IZ, s = IZ, term = I.int(1);
  for (let k = 0; k < N; k++) {
    if (k > 0) term = term.mul(x).mul(I.q(new Q(1n, BigInt(k))));
    if (k % 2 === 0) c = ((k / 2) % 2 === 0) ? c.add(term) : c.sub(term);
    else s = (((k - 1) / 2) % 2 === 0) ? s.add(term) : s.sub(term);
  }
  let rem = ONE;
  for (let k = 1; k <= N; k++) rem = ceilDiv(shrC(rem * r), BigInt(k));
  rem += 1n;
  return [new I(c.lo - rem, c.hi + rem), new I(s.lo - rem, s.hi + rem)];
}
// atan(t) for thin t in [0, 1/2]: alternating series, remainder <= t^(2N+1)/(2N+1)
function atanPoint(t, N = 80) {
  assert(t.lo >= 0n && 2n * t.hi <= ONE, 'atanPoint range');
  const t2 = t.sqr();
  let p = t, s = IZ;
  for (let k = 0; k < N; k++) {
    const term = p.mul(I.q(new Q(1n, BigInt(2 * k + 1))));
    s = (k % 2 === 0) ? s.add(term) : s.sub(term);
    p = p.mul(t2);
  }
  const rem = p.hi / BigInt(2 * N + 1) + 1n;          // |next term| <= t^(2N+1)/(2N+1)
  return new I(s.lo - rem, s.hi + rem);
}

// ---------------------------------------------------------------- E1 (own loader)
const E1PATH = path.join(HERE, 'e1_exact.json');
const E1RAW = fs.readFileSync(E1PATH);
const E1SHA = 'c83fd451bd23447f7990a1cb3b46c9cd14bf6b2d12665e214d81aed84c773f7b';
assert(crypto.createHash('sha256').update(E1RAW).digest('hex') === E1SHA, 'e1_exact.json hash');
const E1 = JSON.parse(E1RAW.toString('utf8'));
const PT = E1.P_t_desc.map(Q.parse).reverse();
const [TA, TB] = E1.t0_isolating_interval.map(Q.parse);
assert(TA.sign() > 0 && TA.cmp(TB) < 0 && TB.cmp(new Q(1n, 2n)) <= 0, 't0 interval');
assert(polyQ(PT, TA).sign() * polyQ(PT, TB).sign() < 0, 'P_t sign change');
const TI = new I(floorDiv(TA.n * ONE, TA.d), ceilDiv(TB.n * ONE, TB.d));
const kval = cs => hornerI(cs.map(c => I.q(Q.parse(c))), TI);
const SQ = {};
for (const s of E1.squares) SQ[s.i] = { x: kval(s.x), y: kval(s.y), c: kval(s.cos), s: kval(s.sin) };
// block angle theta_B = 2 atan(t0), with t0 in [TA, TB] (atan increasing)
const THB = (() => {
  const lo = atanPoint(I.q(TA)), hi = atanPoint(I.q(TB));
  return new I(2n * lo.lo, 2n * hi.hi);
})();
{ // consistency: cos/sin of theta_B enclose E1's cos/sin of square 8 (cos decreasing, sin increasing on (0, pi/2))
  const [cl, sl] = cosSinPoint(new I(THB.lo, THB.lo)), [ch, sh] = cosSinPoint(new I(THB.hi, THB.hi));
  assert(new I(ch.lo, cl.hi).overlaps(SQ[8].c) && new I(sl.lo, sh.hi).overlaps(SQ[8].s), 'theta_B vs E1');
  for (const i of [0, 3, 5]) assert(SQ[i].c.overlaps(SQ[8].c) && SQ[i].s.overlaps(SQ[8].s), 'block angle of ' + i);
  for (const i of [11, 12, 16]) assert(SQ[i].s.lo <= 0n && SQ[i].s.hi >= 0n && SQ[i].c.overlaps(IONE), 'axis square ' + i);
}
const PIQ_LO = new Q(314159265358979323846264338327950288419n, 10n ** 38n);
const PI4 = I.q(PIQ_LO).mul(I.q(new Q(1n, 4n)));     // lower bound of pi/4 (we only need x < pi/4 certainly)
const PI2_LO = I.q(PIQ_LO).mul(HALF);

// ---------------------------------------------------------------- hard-coded domains (delta, umin, thlo, thhi)
const DOMAINS = {
  D03: ['3/100', '-16/100', '52/100', '123/100'],
  D034: ['17/500', '-16/100', '52/100', '123/100'],
  D035: ['7/200', '-16/100', '52/100', '123/100'],          // control domain only
  D034u20: ['17/500', '-20/100', '52/100', '123/100'],      // control domain only (false statement)
};
const QBOX = ['5/2', '39/10', '27/20', '57/20'].map(Q.parse);
const KMAX = 40n, KDEN = 1n << KMAX;
const OBS = [8, 16, 5, 0, 12, 3, 11];
const WTS = [2.2, 2.2, 2.0, 2.2, 2.2, 1.6, 2.0, 2.0, 1.8];   // bisection weights (only for undecided leaves)

// ---------------------------------------------------------------- npz reader (own)
function parseNpy(b) {
  assert(b[0] === 0x93 && b.toString('latin1', 1, 6) === 'NUMPY', 'npy magic');
  const major = b[6], hl = major === 1 ? b.readUInt16LE(8) : b.readUInt32LE(8), h0 = major === 1 ? 10 : 12;
  const header = b.toString('latin1', h0, h0 + hl);
  const descr = /'descr':\s*'([^']+)'/.exec(header)[1];
  assert(/'fortran_order':\s*False/.test(header), 'fortran order');
  const shape = /'shape':\s*\(([^)]*)\)/.exec(header)[1].split(',').map(s => s.trim()).filter(s => s).map(Number);
  const cnt = shape.reduce((a, c) => a * c, 1);
  const body = b.subarray(h0 + hl);
  const ab = new ArrayBuffer(cnt * 8);
  new Uint8Array(ab).set(body.subarray(0, cnt * 8));
  if (descr === '<i8') return { shape, arr: new BigInt64Array(ab) };
  if (descr === '<f8') return { shape, arr: new Float64Array(ab) };
  throw new Error('npy dtype ' + descr);
}
function readNpz(fn) {
  const buf = fs.readFileSync(fn);
  let eocd = -1;
  for (let p = buf.length - 22; p >= Math.max(0, buf.length - 70000); p--) if (buf.readUInt32LE(p) === 0x06054b50) { eocd = p; break; }
  assert(eocd >= 0, 'zip eocd');
  let n = buf.readUInt16LE(eocd + 10), cd = buf.readUInt32LE(eocd + 16);
  if (cd === 0xffffffff || n === 0xffff) {
    const loc = eocd - 20; assert(buf.readUInt32LE(loc) === 0x07064b50, 'zip64 locator');
    const z = Number(buf.readBigUInt64LE(loc + 8)); assert(buf.readUInt32LE(z) === 0x06064b50, 'zip64 eocd');
    n = Number(buf.readBigUInt64LE(z + 32)); cd = Number(buf.readBigUInt64LE(z + 48));
  }
  const out = {}; let p = cd;
  for (let e = 0; e < n; e++) {
    assert(buf.readUInt32LE(p) === 0x02014b50, 'zip central header');
    const method = buf.readUInt16LE(p + 10);
    let cs = buf.readUInt32LE(p + 20), us = buf.readUInt32LE(p + 24), lho = buf.readUInt32LE(p + 42);
    const fl = buf.readUInt16LE(p + 28), xl = buf.readUInt16LE(p + 30), cl = buf.readUInt16LE(p + 32);
    const name = buf.toString('utf8', p + 46, p + 46 + fl);
    let x = p + 46 + fl; const xe = x + xl;
    while (x < xe) {
      const id = buf.readUInt16LE(x), sz = buf.readUInt16LE(x + 2);
      if (id === 0x0001) {
        let q = x + 4;
        if (us === 0xffffffff) { us = Number(buf.readBigUInt64LE(q)); q += 8; }
        if (cs === 0xffffffff) { cs = Number(buf.readBigUInt64LE(q)); q += 8; }
        if (lho === 0xffffffff) { lho = Number(buf.readBigUInt64LE(q)); q += 8; }
      }
      x += 4 + sz;
    }
    p = xe + cl;
    assert(buf.readUInt32LE(lho) === 0x04034b50, 'zip local header');
    const st = lho + 30 + buf.readUInt16LE(lho + 26) + buf.readUInt16LE(lho + 28);
    const raw = buf.subarray(st, st + cs);
    const data = method === 8 ? zlib.inflateRawSync(raw) : (method === 0 ? raw : null);
    assert(data && data.length === us, 'zip entry ' + name);
    out[name.replace(/\.npy$/, '')] = parseNpy(data);
  }
  return out;
}

// ---------------------------------------------------------------- geometry
// exact range of cos/sin on an angle interval [lo, hi] given by THIN endpoint enclosures (from rational or theta_B
// based endpoints); requires the interval to lie in (-pi/2, pi/2): sin increasing; cos increasing on [lo, 0] and
// decreasing on [0, hi].
const TRIG_CACHE = new Map();
function trigAt(key, angleI) {             // cos/sin at a thin angle, cached
  let v = TRIG_CACHE.get(key);
  if (!v) { v = cosSinPoint(angleI); TRIG_CACHE.set(key, v); }
  return v;
}
// angle interval theta = base + [dlo, dhi] with base = 0 or theta_B, dlo/dhi rational (dyadic-rational) numbers
function poseTrig(base, dloQ, dhiQ) {
  const keyLo = dloQ.n + '/' + dloQ.d, keyHi = dhiQ.n + '/' + dhiQ.d;     // cache keys = exact endpoint values
  let aLo, aHi;
  if (base === 'B') {
    // theta_B + d : cos/sin via addition formula with E1's (c8, s8) = (cos theta_B, sin theta_B) and thin d
    const [cdl, sdl] = trigAt('d:' + keyLo, I.q(dloQ)), [cdh, sdh] = trigAt('d:' + keyHi, I.q(dhiQ));
    const cB = SQ[8].c, sB = SQ[8].s;
    aLo = [cB.mul(cdl).sub(sB.mul(sdl)), sB.mul(cdl).add(cB.mul(sdl))];
    aHi = [cB.mul(cdh).sub(sB.mul(sdh)), sB.mul(cdh).add(cB.mul(sdh))];
    // theta in [theta_B + dlo, theta_B + dhi] subset of (0, pi/2): cos decreasing, sin increasing
    const thLo = THB.add(I.q(dloQ)), thHi = THB.add(I.q(dhiQ));
    assert(thLo.lo > 0n && thHi.hi < PI2_LO.lo, 'block angle range');
    return { c: new I(aHi[0].lo, aLo[0].hi), s: new I(aLo[1].lo, aHi[1].hi), th: new I(thLo.lo, thHi.hi) };
  }
  if (base === 'Q') {                     // absolute angle in (0, pi/2)
    const [cl, sl] = trigAt('q:' + keyLo, I.q(dloQ)), [ch, sh] = trigAt('q:' + keyHi, I.q(dhiQ));
    const thI = new I(I.q(dloQ).lo, I.q(dhiQ).hi);
    assert(thI.lo > 0n && thI.hi < PI2_LO.lo, 'Q angle range');
    return { c: new I(ch.lo, cl.hi), s: new I(sl.lo, sh.hi), th: thI };
  }
  // base 0: angle d in [dlo, dhi] subset of (-pi/2, pi/2)
  const [cl, sl] = trigAt('d:' + keyLo, I.q(dloQ)), [ch, sh] = trigAt('d:' + keyHi, I.q(dhiQ));
  const thI = new I(I.q(dloQ).lo, I.q(dhiQ).hi);
  assert(thI.lo > -PI2_LO.lo && thI.hi < PI2_LO.lo, 'axis angle range');
  let c;
  if (dloQ.sign() >= 0) c = new I(ch.lo, cl.hi);                 // decreasing on [0, pi/2)
  else if (dhiQ.sign() <= 0) c = new I(cl.lo, ch.hi);            // increasing on (-pi/2, 0]
  else c = new I(cl.lo < ch.lo ? cl.lo : ch.lo, ONE);             // max at 0
  return { c, s: new I(sl.lo, sh.hi), th: thI };
}
const EPSV = [[1, 1], [-1, 1], [-1, -1], [1, -1]];
function square(x, y, t) {                 // x, y: intervals; t = {c, s, th}
  const { c, s } = t;
  const hc = c.half(), hs = s.half();
  const V = EPSV.map(([e1, e2]) => {
    const dx = (e1 > 0 ? hc : hc.neg()).sub(e2 > 0 ? hs : hs.neg());
    const dy = (e1 > 0 ? hs : hs.neg()).add(e2 > 0 ? hc : hc.neg());
    return [x.add(dx), y.add(dy)];
  });
  const N = [[c, s], [s.neg(), c], [c.neg(), s.neg()], [s, c.neg()]];
  return { x, y, c, s, th: t.th, V, N };
}
// line (o, m) certainly does NOT separate q: some vertex of q certainly on the near side (n.(p - a_o) < 1/2)
function lineFails(o, m, q) {
  const [nx, ny] = o.N[m];
  for (const [px, py] of q.V) {
    const v = nx.mul(px.sub(o.x)).add(ny.mul(py.sub(o.y)));
    if (v.hi < HALF.lo) return true;
  }
  return false;
}
function overlap(P, R) {                   // interiors certainly intersect
  const dx = P.x.sub(R.x), dy = P.y.sub(R.y);
  if (dx.sqr().add(dy.sqr()).hi < ONE) return true;       // centre distance < 1 (inscribed discs overlap)
  for (let m = 0; m < 4; m++) if (!lineFails(P, m, R) || !lineFails(R, m, P)) return false;
  return true;                                           // no edge line can separate (SAT)
}

// ---------------------------------------------------------------- checker
class Dom {
  constructor(name) {
    assert(DOMAINS[name], 'unknown domain ' + name);
    const [d, u, tl, th] = DOMAINS[name].map(Q.parse);
    this.name = name; this.delta = d; this.umin = u; this.thlo = tl; this.thhi = th;
    this.lo = [d.mul(new Q(-1n)), d.mul(new Q(-1n)), d.mul(new Q(-1n)), d.mul(new Q(-1n)), d.mul(new Q(-1n)),
      d.mul(new Q(-1n)), QBOX[0], QBOX[2], tl];
    this.hi = [d, d, d, d, d, d, QBOX[1], QBOX[3], th];
    this.span = this.lo.map((l, k) => this.hi[k].sub(l));
    const nd = d.mul(new Q(-1n)), D = I.q(d), Dpm = new I(-D.hi, D.hi);
    this.obs = {};
    for (const s of [5, 0, 3]) this.obs[s] = square(SQ[s].x.add(Dpm), SQ[s].y.add(Dpm), poseTrig('B', nd, d));
    for (const s of [12, 11]) this.obs[s] = square(SQ[s].x.add(Dpm), SQ[s].y.add(Dpm), poseTrig('0', nd, d));
    this.uminI = I.q(u);
  }
  coord(k, a) { return this.lo[k].add(this.span[k].mul(new Q(a, KDEN))); }   // exact rational
  decide(A, B, code) {                     // A, B: arrays of 9 BigInt grid coordinates (possibly refined grid)
    const lo = [], hi = [];
    for (let k = 0; k < 9; k++) { lo.push(this.coord(k, A[k])); hi.push(this.coord(k, B[k])); }
    const iv = k => new I(I.q(lo[k]).lo, I.q(hi[k]).hi);
    const qx = iv(6), qy = iv(7);
    if (code === 1) {
      const u = SQ[8].c.mul(qx.sub(SQ[8].x)).add(SQ[8].s.mul(qy.sub(SQ[8].y)));
      return u.hi < this.uminI.lo;
    }
    const S8 = square(SQ[8].x.add(iv(0)), SQ[8].y.add(iv(1)), poseTrig('B', lo[2], hi[2]));
    const S16 = square(SQ[16].x.add(iv(3)), SQ[16].y.add(iv(4)), poseTrig('0', lo[5], hi[5]));
    const Qs = square(qx, qy, poseTrig('Q', lo[8], hi[8]));
    const P = S16.V[1];                                   // P_{16,1}
    const rx = P[0].sub(S8.x), ry = P[1].sub(S8.y);
    const n8 = S8.N[3], u8 = S8.N[0];
    const h = n8[0].mul(rx).add(n8[1].mul(ry));
    if (code === 2) return h.lo >= THREEHALF.hi;
    if (code >= 10 && code <= 16) {
      const s = OBS[code - 10];
      const C = s === 8 ? S8 : (s === 16 ? S16 : this.obs[s]);
      return overlap(C, Qs);
    }
    if (code === 3) {
      const phi = Qs.th.sub(S8.th), aphi = phi.abs();
      if (!(aphi.hi < PI4.lo)) return false;                       // (i)
      for (const m of [0, 1, 2]) if (!lineFails(Qs, m, S16)) return false;   // (ii) (Q,16): only edge 3 of Q
      for (let m = 0; m < 4; m++) if (!lineFails(S16, m, Qs)) return false;
      for (const m of [0, 1, 2]) if (!lineFails(S8, m, Qs)) return false;    // (iii) (Q,8): only edge 3 of 8
      for (const m of [0, 2, 3]) if (!lineFails(Qs, m, S8)) return false;    //       or edge 1 of Q
      const caseA = !lineFails(S8, 3, Qs), caseB = !lineFails(Qs, 1, S8);
      if (caseA) {                                                   // (iv)
        const beta = Qs.c.mul(P[0].sub(Qs.x)).add(Qs.s.mul(P[1].sub(Qs.y)));
        // tan(|phi|/2) on [0, pi/8): increasing; upper bound from the upper endpoint
        const tU = aphi.half();
        const [cu, su] = cosSinPoint(new I(tU.hi, tU.hi));
        const tanU = su.div(cu).hi;
        const sl = HALF.lo - beta.abs().hi - tanU;
        if (!(sl >= 0n)) return false;
      }
      if (caseB) {                                                   // (v)
        const f = u8[0].mul(rx).add(u8[1].mul(ry));
        if (!(f.abs().hi <= HALF.lo && h.lo >= HALF.hi)) return false;
      }
      return true;
    }
    return false;
  }
  verify(A, B, code, depth, st) {
    if (this.decide(A, B, code)) return true;
    if (depth >= 12) return false;
    st.bisections++;
    // refine the grid by one bit in the widest weighted dimension (coordinates scaled by 2)
    let kb = 0, wb = -1;
    for (let k = 0; k < 9; k++) {
      const w = Number(B[k] - A[k]) * this.span[k].toNumber() * WTS[k];
      if (w > wb) { wb = w; kb = k; }
    }
    const m = A[kb] + B[kb];               // midpoint on the doubled grid
    const A2 = A.map(v => 2n * v), B2 = B.map(v => 2n * v);
    const dd = new Dom2(this, depth + 1);
    const A1 = A2.slice(), B1 = B2.slice(); B1[kb] = m;
    const A3 = A2.slice(), B3 = B2.slice(); A3[kb] = m;
    return dd.verify(A1, B1, code, depth + 1, st) && dd.verify(A3, B3, code, depth + 1, st);
  }
}
// a view of a domain on a finer grid (2^(KMAX+depth))
class Dom2 extends Dom {
  constructor(base, depth) {
    super(base.name);
    this.depth = depth;
  }
  coord(k, a) { return this.lo[k].add(this.span[k].mul(new Q(a, KDEN << BigInt(this.depth)))); }
}

// ---------------------------------------------------------------- tiling
function tilingCheck(Aarr, Barr, n) {
  // exact volume
  let vol = 0n;
  for (let i = 0; i < n; i++) {
    let v = 1n;
    for (let k = 0; k < 9; k++) {
      const a = Aarr[9 * i + k], b = Barr[9 * i + k];
      if (!(a >= 0n && a < b && b <= KDEN)) return [false, 'leaf ' + i + ' outside the root / empty'];
      v *= (b - a);
    }
    vol += v;
  }
  if (vol !== KDEN ** 9n) return [false, 'volume ' + vol + ' != root volume'];
  // top-down reconstruction (first admissible dimension)
  const A = new Float64Array(9 * n), B = new Float64Array(9 * n);
  for (let j = 0; j < 9 * n; j++) { A[j] = Number(Aarr[j]); B[j] = Number(Barr[j]); }
  const stack = [{ lo: new Array(9).fill(0), hi: new Array(9).fill(Number(KDEN)), idx: Int32Array.from({ length: n }, (_, i) => i) }];
  let nodes = 0;
  while (stack.length) {
    const { lo, hi, idx } = stack.pop();
    nodes++;
    if (idx.length === 0) return [false, 'gap at node ' + lo + ' ' + hi];
    if (idx.length === 1) {
      const i = idx[0];
      let eq = true;
      for (let k = 0; k < 9; k++) if (A[9 * i + k] !== lo[k] || B[9 * i + k] !== hi[k]) { eq = false; break; }
      if (eq) continue;
    }
    let split = -1, mid = 0;
    for (let k = 0; k < 9 && split < 0; k++) {
      if (hi[k] - lo[k] < 2) continue;
      const m = (lo[k] + hi[k]) / 2;
      if (!Number.isInteger(m)) continue;
      let ok = true;
      for (let t = 0; t < idx.length; t++) {
        const i = idx[t];
        if (A[9 * i + k] < m && B[9 * i + k] > m) { ok = false; break; }
      }
      if (ok) { split = k; mid = m; }
    }
    if (split < 0) return [false, 'no admissible split (overlap or misaligned leaf) at node ' + lo + ' ' + hi];
    const L = [], R = [];
    for (let t = 0; t < idx.length; t++) { const i = idx[t]; (B[9 * i + split] <= mid ? L : R).push(i); }
    const loR = lo.slice(), hiL = hi.slice(); hiL[split] = mid; loR[split] = mid;
    stack.push({ lo, hi: hiL, idx: Int32Array.from(L) });
    stack.push({ lo: loR, hi, idx: Int32Array.from(R) });
  }
  return [true, nodes + ' tree nodes, exact volume'];
}

// ---------------------------------------------------------------- main
function main() {
  const argv = process.argv.slice(2);
  const cert = argv[0], dname = argv[1];
  const sample = argv.includes('--sample') ? Number(argv[argv.indexOf('--sample') + 1]) : 0;
  const seed = argv.includes('--seed') ? Number(argv[argv.indexOf('--seed') + 1]) : 1;
  const dom = new Dom(dname);
  const Z = readNpz(cert);
  const out = { checker: 'check3 (JavaScript, BigInt)', cert, domain: dname,
    sha256: crypto.createHash('sha256').update(fs.readFileSync(cert)).digest('hex') };
  const dbl = q => Number(q.n) / Number(q.d);
  const pm = Math.abs(Z.delta.arr[0] - dbl(dom.delta)) < 1e-15 && Math.abs(Z.umin.arr[0] - dbl(dom.umin)) < 1e-15 &&
    Math.abs(Z.thlo.arr[0] - dbl(dom.thlo)) < 1e-15 && Math.abs(Z.thhi.arr[0] - dbl(dom.thhi)) < 1e-15 &&
    Z.kmax.arr[0] === KMAX;
  out.params_match = pm;
  const n = Z.code.arr.length;
  assert(Z.a.shape[0] === n && Z.a.shape[1] === 9 && Z.b.shape[0] === n && Z.b.shape[1] === 9, 'shapes');
  out.leaves = n;
  const [tok, tmsg] = sample ? [null, 'skipped (sample mode)'] : tilingCheck(Z.a.arr, Z.b.arr, n);
  out.tiling = tok; out.tiling_msg = tmsg;
  let idx = [...Array(n).keys()];
  if (sample) {                            // deterministic sample: LCG
    let s = BigInt(seed) || 1n; const pick = new Set();
    while (pick.size < Math.min(sample, n)) { s = (s * 6364136223846793005n + 1442695040888963407n) & ((1n << 64n) - 1n); pick.add(Number(s % BigInt(n))); }
    idx = [...pick].sort((x, y) => x - y);
  }
  const st = { bisections: 0 }, counts = {}, fails = [];
  let done = 0;
  for (const i of idx) {
    const A = [], B = [];
    for (let k = 0; k < 9; k++) { A.push(Z.a.arr[9 * i + k]); B.push(Z.b.arr[9 * i + k]); }
    const c = Number(Z.code.arr[i]);
    counts[c] = (counts[c] || 0) + 1;
    if (!dom.verify(A, B, c, 0, st)) { fails.push(i); if (fails.length >= 20) break; }
    done++;
    if (done % 200000 === 0) console.error('  leaves ' + done + ' fails ' + fails.length + ' cpu ' + cpuS().toFixed(0) + 's');
  }
  out.checked = idx.length; out.failed = fails.length; out.fail_idx = fails; out.codes = counts;
  out.bisections = st.bisections; out.trig_cache = TRIG_CACHE.size; out.cpu_s = Math.round(cpuS() * 10) / 10;
  const ok = pm && fails.length === 0 && (sample ? true : tok === true);
  out.mode = sample ? 'sample' : 'full';
  out.exit = ok ? 0 : 1;
  const tag = path.basename(cert).replace(/\.npz$/, '') + '_' + dname + (sample ? '_sample' + sample : '');
  fs.writeFileSync(path.join(HERE, '..', 'logs', 'check3_' + tag + '.json'), JSON.stringify(out, null, 1));
  console.log('CHECK-3 ' + JSON.stringify(out));
  process.exit(ok ? 0 : 1);
}
try { main(); } catch (e) { console.log('CHECK-3 REJECT: ' + e.message); process.exit(1); }
