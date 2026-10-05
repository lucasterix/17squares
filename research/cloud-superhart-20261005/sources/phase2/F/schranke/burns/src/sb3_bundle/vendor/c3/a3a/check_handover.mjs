// PATH C (third, independent language): handover conditions (P) and (A) in exact BigInt rationals.
// Own rational arithmetic, own K-arithmetic (reduction mod P_t), own D4 (rotation/reflection matrices about the
// midpoint of [0,T]^2), own E1 angle classification (exact half-angle identities in K).
// Usage: node check_handover.mjs REQUEST.json [...]   -> one line per request: "<file> PASS|FAIL|INPUT_ERROR <detail>"
import fs from 'node:fs';

const E1_JSON = process.env.E1_EXACT_JSON || new URL('../data/e1_exact.json', import.meta.url).pathname;  // c3-adapter: path only
const CORE = [0, 1, 3, 5, 6, 7, 8, 10, 11, 12, 14, 15, 16];
const NONCORE = [2, 4, 9, 13];

// ------------------------------------------------------------------ rationals
const babs = (a) => (a < 0n ? -a : a);
function gcd(a, b) { a = babs(a); b = babs(b); while (b) { [a, b] = [b, a % b]; } return a; }
class Q {
  constructor(n, d = 1n) {
    if (d === 0n) throw new Error('zero denominator');
    if (d < 0n) { n = -n; d = -d; }
    const g = gcd(n, d) || 1n;
    this.n = n / g; this.d = d / g;
  }
  static of(x) {
    if (x instanceof Q) return x;
    if (typeof x === 'bigint') return new Q(x);
    if (typeof x === 'number') { if (!Number.isInteger(x)) throw new Error('non-integer number ' + x); return new Q(BigInt(x)); }
    const s = String(x).trim();
    if (s.includes('/')) { const [a, b] = s.split('/'); return new Q(BigInt(a), BigInt(b)); }
    if (s.includes('.')) {
      const neg = s.startsWith('-'); const t = neg ? s.slice(1) : s;
      const [ip, fp] = t.split('.');
      const q = new Q(BigInt(ip + fp), 10n ** BigInt(fp.length));
      return neg ? q.neg() : q;
    }
    return new Q(BigInt(s));
  }
  add(o) { o = Q.of(o); return new Q(this.n * o.d + o.n * this.d, this.d * o.d); }
  sub(o) { o = Q.of(o); return new Q(this.n * o.d - o.n * this.d, this.d * o.d); }
  mul(o) { o = Q.of(o); return new Q(this.n * o.n, this.d * o.d); }
  div(o) { o = Q.of(o); return new Q(this.n * o.d, this.d * o.n); }
  neg() { return new Q(-this.n, this.d); }
  cmp(o) { o = Q.of(o); const x = this.n * o.d - o.n * this.d; return x < 0n ? -1 : x > 0n ? 1 : 0; }
  lt(o) { return this.cmp(o) < 0; } le(o) { return this.cmp(o) <= 0; } gt(o) { return this.cmp(o) > 0; } ge(o) { return this.cmp(o) >= 0; }
  isZero() { return this.n === 0n; }
}
const qmin = (a, b) => (a.le(b) ? a : b);
const qmax = (a, b) => (a.ge(b) ? a : b);
// intervals [lo, hi]
const iadd = (x, y) => [x[0].add(y[0]), x[1].add(y[1])];
const ineg = (x) => [x[1].neg(), x[0].neg()];
const isub = (x, y) => iadd(x, ineg(y));
function imul(x, y) {
  const p = [x[0].mul(y[0]), x[0].mul(y[1]), x[1].mul(y[0]), x[1].mul(y[1])];
  return [p.reduce(qmin), p.reduce(qmax)];
}
const ipt = (q) => [q, q];

// ------------------------------------------------------------------ E1 in K = Q[t]/(P_t)
const E = JSON.parse(fs.readFileSync(E1_JSON, 'utf8'));
const Pt = E.P_t_desc.map((c) => Q.of(c)).reverse();          // ascending, monic, degree 18
if (Pt.length !== 19 || Pt[18].cmp(1) !== 0) throw new Error('P_t not monic of degree 18');
const kel = (lst) => lst.map((s) => Q.of(s));
// outward rounding of an interval to the dyadic grid 2^-BITS (keeps enclosures rigorous and numbers small)
const BITS = 224n, SCALE = 1n << BITS;
function floorDiv(a, b) { const q = a / b; return (a % b !== 0n && ((a < 0n) !== (b < 0n))) ? q - 1n : q; }
function roundOut(x) {
  const lo = new Q(floorDiv(x[0].n * SCALE, x[0].d), SCALE);
  const hi = new Q(-floorDiv(-x[1].n * SCALE, x[1].d), SCALE);
  return [lo, hi];
}
function peval(p, x) { let a = new Q(0n); for (let k = p.length - 1; k >= 0; k--) a = a.mul(x).add(p[k]); return a; }
function ihorner(p, t) { if (!p.length) return ipt(new Q(0n)); let acc = ipt(p[p.length - 1]); for (let k = p.length - 2; k >= 0; k--) acc = roundOut(iadd(imul(acc, t), ipt(p[k]))); return acc; }
function padd(p, q, cp = new Q(1n), cq = new Q(1n)) {
  const n = Math.max(p.length, q.length); const out = [];
  for (let k = 0; k < n; k++) out.push((k < p.length ? p[k].mul(cp) : new Q(0n)).add(k < q.length ? q[k].mul(cq) : new Q(0n)));
  while (out.length && out[out.length - 1].isZero()) out.pop();
  return out;
}
function pmulmod(p, q) {
  if (!p.length || !q.length) return [];
  const out = Array.from({ length: p.length + q.length - 1 }, () => new Q(0n));
  p.forEach((a, i) => q.forEach((b, j) => { out[i + j] = out[i + j].add(a.mul(b)); }));
  for (let k = out.length - 1; k >= 18; k--) {
    const c = out[k]; if (c.isZero()) continue;
    for (let j = 0; j <= 18; j++) out[k - 18 + j] = out[k - 18 + j].sub(c.mul(Pt[j]));
  }
  const r = out.slice(0, 18); while (r.length && r[r.length - 1].isZero()) r.pop();
  return r;
}
const kzero = (p) => p.every((c) => c.isZero());
const keq = (p, q) => kzero(padd(p, q, new Q(1n), new Q(-1n)));

const ta = Q.of(E.t0_isolating_interval[0]), tb = Q.of(E.t0_isolating_interval[1]);
if (!(peval(Pt, ta).lt(0) && peval(Pt, tb).gt(0) && ta.gt(Q.of('3/8')) && tb.lt(Q.of('1/2')))) throw new Error('t0 interval');
const TI = roundOut([ta, tb]);
const K = Object.fromEntries(Object.entries(E.K).map(([k, v]) => [k, kel(v)]));
const U = ihorner(K.L, TI);
const T = Q.of('4675530093604551/1000000000000000');
// exact angle identities
const one = [new Q(1n)], tt = [new Q(0n), new Q(1n)];
const t2 = pmulmod(tt, tt), w2 = pmulmod(K.w, K.w);
if (!keq(pmulmod(K.c, padd(one, t2)), padd(one, t2, new Q(1n), new Q(-1n)))) throw new Error('c identity');
if (!keq(pmulmod(K.s, padd(one, t2)), padd(tt, tt))) throw new Error('s identity');
if (!keq(pmulmod(K.c7, padd(one, w2)), padd(one, w2, new Q(1n), new Q(-1n)))) throw new Error('c7 identity');
if (!keq(pmulmod(K.s7, padd(one, w2)), padd(K.w, K.w))) throw new Error('s7 identity');
const W = ihorner(K.w, TI);
// sqrt2 - 1 < t0 < 1 and 0 < w0 < sqrt2 - 1 (squares compared with 2)
if (!(ta.add(1).mul(ta.add(1)).gt(2) && tb.lt(1) && W[0].gt(0) && W[1].add(1).mul(W[1].add(1)).lt(2))) throw new Error('angle ranges');
const tauB = roundOut([new Q(1n).sub(tb).div(new Q(1n).add(tb)), new Q(1n).sub(ta).div(new Q(1n).add(ta))]);
const SQ = {};
for (const s of E.squares) {
  const c = kel(s.cos), sn = kel(s.sin);
  let kind;
  if (kzero(sn) && keq(c, one)) kind = { t: 'axis' };
  else if (keq(c, K.c) && keq(sn, K.s)) kind = { t: 'B', tau: tauB, sign: -1 };
  else if (keq(c, K.c7) && keq(sn, K.s7)) kind = { t: '7', tau: W, sign: 1 };
  else throw new Error('unclassified square ' + s.i);
  SQ[s.i] = { x: ihorner(kel(s.x), TI), y: ihorner(kel(s.y), TI), kind };
}
function tanLower(x) { return x.add(x.mul(x).mul(x).div(3)).add(x.mul(x).mul(x).mul(x).mul(x).mul(2).div(15)); }

// ------------------------------------------------------------------ D4 as matrices about the midpoint of [0,T]^2
const D4 = { id: [[1, 0], [0, 1]], r90: [[0, -1], [1, 0]], r180: [[-1, 0], [0, -1]], r270: [[0, 1], [-1, 0]],
  mx: [[-1, 0], [0, 1]], my: [[1, 0], [0, -1]], md: [[0, 1], [1, 0]], ma: [[0, -1], [-1, 0]] };
function gmap(M, x, y) {
  const m = T.div(2); const dx = x.sub(m), dy = y.sub(m);
  const f = (a, b) => dx.mul(a).add(dy.mul(b)).add(m);
  return [f(M[0][0], M[0][1]), f(M[1][0], M[1][1])];
}

function checkRequest(req) {
  const node = req.node, classes = node.classes;
  if (node.side_T !== undefined && Q.of(node.side_T).cmp(T) !== 0) return ['INPUT_ERROR', 'side'];
  let width = Q.of('1/6000'), thi = Q.of('20711/50000');
  if (node.chain) { width = Q.of(node.chain.width); thi = Q.of(node.chain.t_hi); if (!Q.of(node.chain.t_lo ?? '0').isZero()) return ['INPUT_ERROR', 'chain']; }
  const q_ = thi.div(width); const nint = -floorDiv(-q_.n, q_.d);
  if (node.chain && node.chain.n !== undefined && BigInt(node.chain.n) !== nint) return ['INPUT_ERROR', 'chain n'];
  for (const c of classes) {
    const b = c.box.map((v) => Q.of(v));
    if (!(b[0].le(b[1]) && b[2].le(b[3]))) return ['INPUT_ERROR', 'box order'];
    if (!(Number.isInteger(c.k0) && Number.isInteger(c.k1) && 0 <= c.k0 && c.k0 < c.k1 && BigInt(c.k1) <= nint)) return ['INPUT_ERROR', 'k range'];
  }
  const r = Q.of(req.r);
  if (!(r.cmp(Q.of('3/100')) === 0 || r.cmp(Q.of('17/500')) === 0)) return ['INPUT_ERROR', 'r'];
  const Lmin = Q.of(req.L_min ?? '466001/100000');
  if (!(Lmin.gt(0) && Lmin.le(Q.of('466001/100000')))) return ['INPUT_ERROR', 'L_min'];
  const M = D4[req.g]; if (!M) return ['INPUT_ERROR', 'g'];
  const det = M[0][0] * M[1][1] - M[0][1] * M[1][0];
  const byName = {}; classes.forEach((c, j) => { (byName[c.name] = byName[c.name] || []).push(j); });
  const lab = {};
  for (const [k, v] of Object.entries(req.labels)) {
    const i = Number(k);
    if (NONCORE.includes(i)) continue;
    if (!CORE.includes(i)) return ['INPUT_ERROR', 'label ' + k];
    let j;
    if (String(v).startsWith('#')) j = Number(String(v).slice(1));
    else { if (!byName[v]) return ['INPUT_ERROR', 'unknown class ' + v]; if (byName[v].length !== 1) return ['INPUT_ERROR', 'ambiguous']; j = byName[v][0]; }
    lab[i] = j;
  }
  const fails = [];
  for (const i of CORE) if (!(i in lab)) fails.push('missing ' + i);
  const used = {};
  for (const [i, j] of Object.entries(lab)) {
    if (classes[j].n !== 1) fails.push('n!=1 ' + i);
    if (used[j] !== undefined) fails.push('non-injective ' + i); used[j] = i;
  }
  const rho = tanLower(r.div(2));
  const bad = [];
  for (const i of CORE) {
    if (!(i in lab)) continue;
    const c = classes[lab[i]];
    const b = c.box.map((v) => Q.of(v));
    const img = [[b[0], b[2]], [b[0], b[3]], [b[1], b[2]], [b[1], b[3]]].map(([x, y]) => gmap(M, x, y));
    const X = [img.map((p) => p[0]).reduce(qmin), img.map((p) => p[0]).reduce(qmax)];
    const Y = [img.map((p) => p[1]).reduce(qmin), img.map((p) => p[1]).reduce(qmax)];
    let ok = true;
    for (const [V2, a] of [[X, SQ[i].x], [Y, SQ[i].y]]) {
      for (const V of V2) {
        // L = Lmin: V*Lmin/T + (U - Lmin)/2 - a ;  L = U: V*U/T - a
        const e1 = isub(iadd(ipt(V.mul(Lmin).div(T).sub(Lmin.div(2))), imul(U, ipt(new Q(1n, 2n)))), a);
        const e2 = isub(imul(U, ipt(V.div(T))), a);
        for (const e of [e1, e2]) if (!(e[0].ge(r.neg()) && e[1].le(r))) ok = false;
      }
    }
    const aT = width.mul(BigInt(c.k0));
    const bT = qmin(width.mul(BigInt(c.k1)), thi);
    const kd = SQ[i].kind;
    if (kd.t === 'axis') { if (!bT.le(rho)) ok = false; }
    else {
      const sgn = new Set(c.signs.map((s) => det * s));
      if (!(sgn.size === 1 && sgn.has(kd.sign))) ok = false;
      const lo = kd.tau[1].sub(rho).div(new Q(1n).add(kd.tau[1].mul(rho)));   // >= tan((|psi|-r)/2)
      const hi = kd.tau[0].add(rho).div(new Q(1n).sub(kd.tau[0].mul(rho)));   // <= tan((|psi|+r)/2)
      if (!(aT.ge(lo) && bT.le(hi))) ok = false;
    }
    if (!ok) bad.push(i);
  }
  if (fails.length || bad.length) return ['FAIL', (fails.join(',') + ' ' + bad.join(',')).trim()];
  return ['PASS', ''];
}

for (const f of process.argv.slice(2)) {
  let res;
  try { res = checkRequest(JSON.parse(fs.readFileSync(f, 'utf8'))); } catch (e) { res = ['INPUT_ERROR', String(e.message).slice(0, 80)]; }
  console.log(f.split('/').pop() + ' ' + res[0] + ' ' + res[1]);
}
